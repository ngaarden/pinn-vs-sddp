"""Rask simulator: samme modell som floquet.system.judge, men JIT-et, float32 og mange policyer samtidig (felles tilfeldige tall)."""
from sysj import *
import json
RULE=os.environ.get('RULE','0')=='1'      # veggregel: ikke la vann renne over om det kan kjoeres gjennom turbinen
DL=float(os.environ.get('DL','.08'))
from functools import partial
def load_cuts(n):
    from floquet.sddpjl import best_checkpoint,load_jl,model_name,OUT
    m=make_system(n,True); sd,_=load_jl(m,best_checkpoint(n,True,model_name(n,True)+'_long') if n<16 else OUT/'model_head_n16_K5_E8_it1000.json')
    J=max(len(sd.cuts[w][k]['a']) for w in range(52) for k in range(5)); A=np.full((52,5,J),1e9,'f4'); B=np.zeros((52,5,J,n),'f4')
    for w in range(52):
        for k in range(5):
            c=sd.cuts[w][k]; A[w,k,:len(c['a'])]=c['a']; B[w,k,:len(c['a'])]=np.array(c['b'])
    return dict(A=jnp.asarray(A),B=jnp.asarray(B/(sd.delta*np.array(m.C)),jnp.float32),Braw=jnp.asarray(B),xs=jnp.asarray(sd.xs,jnp.float32))
def cutW(c,w,x,S):
    """(K,P,n): vannverdi ved slutten av uke w, lineaert interpolert i pris."""
    n=S.shape[-1]; A=c['A'][w]; Bs=c['Braw'][w]; M,J=A.shape
    v=S.reshape(-1,n)@Bs.reshape(M*J,n).T+A.reshape(-1)
    j=jnp.argmin(v.reshape(-1,M,J),-1)                                   # (KP,M)
    g=c['B'][w][jnp.arange(M)[None],j]                                   # (KP,M,n)
    xs=c['xs'][w]; xk=jnp.broadcast_to(x,S.shape[:-1]).reshape(-1)
    lo=jnp.clip(jnp.searchsorted(xs,xk)-1,0,M-2); f=jnp.clip((xk-xs[lo])/(xs[lo+1]-xs[lo]),0,1)[:,None]
    r=jnp.arange(len(xk)); return ((1-f)*g[r,lo]+f*g[r,lo+1]).reshape(S.shape)
def sddpW(c,p,t,x,S):
    """p: (K,2+4n) = [tint, c, theta_i, hi_i, knekk_i, tid_i]; korreksjon W' = c W - theta(S-.5) - hi max(S-knekk,0)."""
    n=S.shape[-1]; w=jnp.floor(t*52+1e-4).astype(int)%52; f=t*52-jnp.floor(t*52+1e-4)
    b=cutW(c,w,x,S); a=cutW(c,(w-1)%52,x,S); ti=p[:,0][:,None,None]
    W=b*(1-ti)+ti*((1-f)*a+f*b); q=p[:,None,2:]
    return p[:,1][:,None,None]*W-q[...,:n]*(S-.5)-q[...,n:2*n]*jnp.maximum(S-q[...,2*n:3*n],0)
def netW(th,Cinv,t,x,S):
    """vannverdi fra tanh-nett (lister av (W,b)) ved revers derivasjon."""
    Z=jnp.concatenate([jnp.broadcast_to(jnp.stack([jnp.cos(TP*t),jnp.sin(TP*t),jnp.cos(2*TP*t),jnp.sin(2*TP*t)]),S.shape[:-1]+(4,)),jnp.broadcast_to(x,S.shape[:-1])[...,None],2*S-1],-1)
    n=S.shape[-1];ft=th[0][0].shape[1]>5+n
    if ft: tp=jnp.exp((S-1)/DL);bo=jnp.exp(-S/DL);Z=jnp.concatenate([Z,tp,bo],-1)
    hs=[];h=Z
    for W,b in th[:-1]: h=jnp.tanh(h@W.T+b); hs.append(h)
    g=jnp.broadcast_to(th[-1][0][0],h.shape)
    for (W,b),h in zip(th[-2::-1],hs[::-1]): g=(g*(1-h*h))@W
    r=2*g[...,5:5+n]
    if ft: r=r+g[...,5+n:5+2*n]*tp/DL-g[...,5+2*n:]*bo/DL
    return r*Cinv
class Judge:
    def __init__(s,n): s.SY=int(os.environ.get('SY','100')); s.n=n; s.S=Sys(n); s.cuts=load_cuts(n); s._c={}
    def run(s,Wf,args,K,P=512,years=40,seed=7,burn=5):
        """Wf(cuts,args,t,x,S)->(K,P,n). Returnerer diskontert og stabil aarlig verdi per bane, og flomandel."""
        assert seed!=99,'testfroet er laast'
        key=(Wf,K,P,years,burn)
        if key not in s._c: s._c[key]=jax.jit(partial(s._sim,Wf,K,P,years,burn))
        d,a,sp=s._c[key](s.cuts,args,jax.random.PRNGKey(seed)); return np.asarray(d,float),np.asarray(a,float),np.asarray(sp,float)
    def _sim(s,Wf,K,P,years,burn,cuts,args,key):
        SY=s.SY;y=s.S;n=s.n;dt=1./SY;f4=jnp.float32
        def step(st,j):
            S,x,d,ac,sp=st; t=((j%SY)*dt).astype(f4); Pp=y.mu(t)+x; q=y.q(t); h=y.h(S)
            W=Wf(cuts,args,t,jnp.clip(x,-1.8,1.8),S)
            u=y.alloc(jnp.broadcast_to(Pp,S.shape[:-1]),W,h,jnp.clip((S-1)*y.C/dt+q,0,y.ub) if RULE else 0.,y.ub,it=22); u=jnp.minimum(u,S*y.C/dt+q)
            U=(h*u).sum(-1); r=Pp*U-.5*y.g*U*U-.5*(y.eps*u*u).sum(-1)
            z=jax.random.normal(jax.random.fold_in(key,j),(P,n+1),f4)
            Sn=S+(q-u)/y.C*dt+y.nu/y.C*jnp.sqrt(jnp.maximum(4*S*(1-S),0)*dt)*z[:,1:]
            on=(j>=burn*SY); sp=sp+on*(jnp.maximum(Sn-1,0)*y.C).sum(-1).mean(-1)
            return (jnp.clip(Sn,0,1),x-y.a*x*dt+y.sig(t)*jnp.sqrt(dt)*z[:,0],d+jnp.exp(-y.rho*j*dt).astype(f4)*r*dt,ac+on*r*dt,sp),None
        st=(jnp.full((K,P,n),.5,f4),jnp.zeros(P,f4),jnp.zeros((K,P),f4),jnp.zeros((K,P),f4),jnp.zeros(K,f4))
        st,_=jax.lax.scan(step,st,jnp.arange(years*SY)); return st[2],st[3]/(years-burn),st[4]/(years-burn)
def par(n,tint=1.,c=1.,th=0.,hi=0.,kn=.85): f=lambda v:np.broadcast_to(np.asarray(v,float),(n,)); return np.concatenate([[tint,c],f(th),f(hi),f(kn)]).astype('f4')
def WS(c,a,t,x,S): return sddpW(c,a,t,x,S)
def pct(d,b): g=d-b; return 100*g.mean()/b.mean(),100*g.std(ddof=1)/len(g)**.5/b.mean()
if __name__=='__main__':
    import time
    J=Judge(4); ps=np.stack([par(4,0),par(4,0,th=.05,hi=.2),par(4,1,th=.05,hi=.2),par(4,1)])
    for r in range(2):
        t0=time.time(); d,a,sp=J.run(WS,jnp.asarray(ps),4,512,40,17); print('tid %.1fs for 4 policyer x 512 baner x 40 aar'%(time.time()-t0))
    for k in range(4): print(d[k].mean(),'%+.4f (se %.4f) steady %+.4f'%(*pct(d[k],d[0]),pct(a[k],a[0])[0]),'flom %.2f%%'%(100*sp[k]))
    from floquet import system as sy; 
