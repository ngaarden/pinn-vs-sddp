"""Trener harde-vegger-PINN med rask GN paa tilstander fra tunet SDDP, saa fra nettets egen policy. python train.py n bredde froe sek [N/P] [beta]"""
from gnfast import *
from judge import *
COLD=os.environ.get('COLD','0')=='1'      # start uten SDDP: grov heuristikk W = 0.5 - (S-0.5)
def WC(c,a,t,x,S): return .5-(S-.5)
import time,json
@partial(jax.jit,static_argnums=(0,1,3))
def _pool(y,Wf,args,P,cuts,key):      # tilstander aar 6-9, hvert 5. steg
    n=y.n;dt=.01
    def step(st,j):
        S,x=st;t=((j%100)*dt).astype(jnp.float32);Pp=y.mu(t)+x;q=y.q(t);h=y.h(S)
        W=Wf(cuts,args,t,jnp.clip(x,-1.8,1.8),S);u=jnp.minimum(y.alloc(Pp[None],W,h,jnp.clip((S-1)*y.C/dt+q,0,y.ub) if COLD else 0.,y.ub,it=20),S*y.C/dt+q)
        z=jax.random.normal(jax.random.fold_in(key,j),(P,n+1),jnp.float32)
        return (jnp.clip(S+(q-u)/y.C*dt+y.nu/y.C*jnp.sqrt(jnp.maximum(4*S*(1-S),0)*dt)*z[:,1:],0,1),x-y.a*x*dt+y.sig(t)*jnp.sqrt(dt)*z[:,0]),(t,x,S[0])
    _,o=jax.lax.scan(step,(jnp.full((1,P,n),.5,jnp.float32),jnp.zeros(P,jnp.float32)),jnp.arange(900));return jax.tree.map(lambda a:a[600::5],o)
def pool(J,Wf,args,P=2048,seed=5):
    t,x,S=_pool(J.S,Wf,args,P,J.cuts,jax.random.PRNGKey(seed));t=np.broadcast_to(np.asarray(t)[:,None],x.shape)
    return np.concatenate([t.reshape(-1,1),np.asarray(x).reshape(-1,1),np.asarray(S).reshape(-1,J.n)],1).astype(float)
NW2=float(os.environ.get('NW2','.15'))
FR=tuple(float(v) for v in os.environ.get('FR','.6,.15,.25').split(','))
def batch(rng,pl,N,n,fr=FR):
    a=pl[rng.integers(len(pl),size=int(N*(fr[0]+fr[1])))].copy();a[:,0]=(a[:,0]+rng.random(len(a))*.05)%1;a[:,1]+=.03*rng.normal(size=len(a))
    m=int(N*fr[1]);a[np.arange(m),2+rng.integers(n,size=m)]=rng.integers(2,size=m)
    m2=int(N*NW2);u=rng.random(m2)**2*.15;a[m+np.arange(m2),2+rng.integers(n,size=m2)]=np.where(rng.random(m2)<.6,1-u,u)
    k=N-len(a);b=np.concatenate([rng.random((k,1)),np.clip(rng.normal(0,.45,(k,1)),-1.8,1.8),rng.random((k,n))],1);return np.concatenate([a,b])
def NW(c,a,t,x,S): return netW(a[0],a[1],t,x,S)
def BL(c,a,t,x,S):     # a=(nettliste, Cinv, p(K,..), alfa(K)): blanding med (korrigert) SDDP
    al=a[3][:,None,None];return (1-al)*sddpW(c,a[2],t,x,S)+al*sum(netW(th,a[1],t,x,S) for th in a[0])/len(a[0])
def tuned(v,n):
    co=np.array([i%2 for i in range(n)],float);f=lambda a,b:a*(1-co)+b*co;return par(n,1.,v[0],f(v[1],v[2]),f(v[3],v[4]),v[5])
BEST=lambda n:tuned(json.load(open(f'tuned_{n}.json'))['mean'],n)
def evalnet(J,ths,al=(0,.25,.5,.75,1),seed=7,P=int(os.environ.get('EP','512')),years=40,base=None):
    n=J.n;p=np.stack([BEST(n) if base is None else base]*len(al));d,_,sp=J.run(BL,([[(jnp.asarray(W),jnp.asarray(b)) for W,b in th] for th in ths],1/J.S.C,jnp.asarray(p),jnp.asarray(al,jnp.float32)),len(al),P,years,seed)
    return d,sp
if __name__=='__main__':
    n,wid,seed,secs=[int(v) for v in sys.argv[1:5]];mult=float(sys.argv[5]) if len(sys.argv)>5 else 4;beta=float(sys.argv[6]) if len(sys.argv)>6 else .7
    J=Judge(n);pl=pool(J,WC if COLD else WS,jnp.asarray(BEST(n))[None],seed=100+seed);rng=np.random.default_rng(seed)
    E=os.environ.get;grow=float(E('GROW','0'));g=GN(n,wid,seed,f32=E('F32','1')=='1',marq=E('MARQ','1')=='1',feat=E('FEAT','1')=='1',c0=15.6 if n==4 else float(os.environ.get('C0','15.6')));N=int(np.ceil(mult*g.P/2048)*2048);g.hub=float(E('HUB','0'));pb=jnp.asarray(BEST(n))[None]
    sw=jax.jit(lambda t,x,S:jax.vmap(lambda t,x,S:(WC if COLD else sddpW)(J.cuts,pb,t,x[None],S[None,None])[0,0])(t,x,S));KA=float(E('KA','.25'));K1=float(E('K1','0'))
    g.Wx=lambda z:sw(*(jnp.asarray(a,jnp.float32) for a in (z[:,0],z[:,1],z[:,2:]))).astype(float) if g.ka>0 else jnp.zeros((len(z),n))
    val=jnp.asarray(batch(np.random.default_rng(77),pl,8192,n,(.6,.15,.25)))
    HO=int(E('HO','0'));VM=lambda:float(np.mean([float(vv) for vv in g.Vb(g.th,val[:400])]));t0=time.time();it=0;avg=None;na=0;nxt=float(os.environ.get('LOG','60'));ref=False;tag='%d_w%d_s%d%s'%(n,wid,seed,os.environ.get('TAG',''))
    while time.time()-t0<secs:
        fr_=(time.time()-t0)/secs;g.ka=float(max(K1,min(1.,1.5-1.5*fr_/KA)))
        Nk=N if grow==0 else int(min(N,2048*max(1,np.ceil(N/2048*(time.time()-t0)/(grow*secs)))))
        g.nw=int(Nk*FR[1]);L=g.step(jnp.asarray(batch(rng,pl,Nk,n)),min(beta,1-1/(it+1)) if it<20 else beta,jnp.asarray(batch(rng,pl,HO,n)) if HO else None);it+=1;e=time.time()-t0
        if e>.7*secs: avg=g.th if avg is None else avg+(g.th-avg)/(na+1);na+=1
        if not ref and e>float(E('REF','2'))*secs: pl=np.concatenate([pl[::6 if COLD else 3],pool(J,NW,([(jnp.asarray(W),jnp.asarray(b)) for W,b in g.layers()],1/J.S.C),seed=300+seed)]);ref=True
        if e>nxt: r=np.asarray(g.res(g.th,val));k2=int(.75*8192);q=lambda v:'%.1e/%.1e'%((v**2).mean(),np.median(v**2));print('%4.0fs it %d sats %.2e val pool %s (vegg-del %s) boks %s lam %.0e ka %.2f V %.2f'%(e,it,L[1],q(r[1300:k2]),q(r[:1228]),q(r[k2:]),g.lam,g.ka,VM()),flush=True);nxt+=float(os.environ.get('LOG','60'))
    np.save('net_'+tag,np.stack([np.asarray(g.th),np.asarray(avg)]));print({k:round(v/it,3) for k,v in g.t.items()},'P',g.P,'N',N,'it',it)
    if os.environ.get('NOEVAL'): sys.exit()
    for nm,v in(('siste',g.th),):
        d,sp=evalnet(J,[g.layers(v)]);print(tag,nm,'val mse %.2e'%(np.asarray(g.res(v,val))**2).mean(),'vs korr. SDDP (froe 7): '+' '.join('a=%s %+.3f'%(a,pct(d[i],d[0])[0]) for i,a in zip((1,2,3,4),('.25','.5','.75','1'))),'se %.3f'%pct(d[4],d[0])[1],'flom %.2f%%/%.2f%%'%(100*sp[4],100*sp[0]),flush=True)
