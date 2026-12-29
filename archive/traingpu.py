"""Kaldstart-GN-PINN paa GPU. All tid (tilstander, trening) teller i klokka. python traingpu.py n froe sek [navn=verdi ...]"""
from gngpu import *
def netWk(th,y,t,x,S):                 # th: liste av (K,a,b),(K,a); S (K,P,n); t skalar eller (P,), x (P,)
    K,P,n=S.shape;T=(TP*t).expand(P)[None,:,None].expand(K,P,1);tp=torch.exp((S-1)/DL);bo=torch.exp(-S/DL);h=torch.cat([torch.cos(T),torch.sin(T),torch.cos(2*T),torch.sin(2*T),x[None,:,None].expand(K,P,1),2*S-1,tp,bo],-1);hs=[]
    for W,b in th[:-1]: h=torch.tanh(torch.baddbmm(b[:,None],h,W.mT));hs.append(h)
    g=th[-1][0].expand(K,P,-1)
    for (W,b),h in zip(th[-2::-1],hs[::-1]): g=(g*(1-h*h))@W
    return (2*g[...,5:5+n]+g[...,5+n:5+2*n]*tp/DL-g[...,5+2*n:]*bo/DL)/y.C
def heur(S): return .5-(S-.5)
class Flokk:
    """Partikler med spredte aarstider som foelger gjeldende policy (med veggregel): ferske tilstander i hvert steg."""
    def __init__(s,y,E,gen,dt=.02):
        s.y=y;s.dt=dt;s.g=gen;s.t=torch.rand(E,device=dev,generator=gen);s.x=.3*torch.randn(E,device=dev,generator=gen);s.S=torch.rand(E,y.n,device=dev,generator=gen)
    def steg(s,Wf,k):
        y=s.y;dt=s.dt
        for _ in range(k):
            t,x,S=s.t,s.x,s.S;q=y.q(t);lo=((S-1)*y.C/dt+q).clamp_min(0).minimum(y.ub);u=alloc(y.mu(t)+x,Wf(t,x.clamp(-1.8,1.8),S),y.h(S),lo,y.ub.expand_as(S),y.eps,y.g).minimum(S*y.C/dt+q)
            z=torch.randn(len(t),y.n+1,device=dev,generator=s.g);s.S=(S+(q-u)/y.C*dt+y.nu/y.C*(4*S*(1-S)*dt).clamp_min(0).sqrt()*z[:,1:]).clamp(0,1);s.x=x-y.a*x*dt+y.sig(t)*math.sqrt(dt)*z[:,0];s.t=(t+dt)%1
def batch(fl,N,g,fr=(.55,.2,.15,.10)):
    """frie flokktilstander, tett ved vegg, paa vegg, boks; veggpunktene legges foerst"""
    n=fl.y.n;R=lambda *a:torch.rand(*a,device=dev,generator=g);mw,mn,mb=int(N*fr[2]),int(N*fr[1]),int(N*fr[3]);m=N-mb;i=torch.randint(len(fl.t),(m,),device=dev,generator=g)
    a=torch.cat([fl.t[i,None],fl.x[i,None],fl.S[i]],1);r=torch.arange(mw,device=dev);a[r,2+torch.randint(n,(mw,),device=dev,generator=g)]=(R(mw)<.5).float()
    r=mw+torch.arange(mn,device=dev);u=.15*R(mn)**2;a[r,2+torch.randint(n,(mn,),device=dev,generator=g)]=torch.where(R(mn)<.6,1-u,u)
    b=torch.cat([R(mb,1),(.45*torch.randn(mb,1,device=dev,generator=g)).clamp(-1.8,1.8),R(mb,n)],1);return torch.cat([a,b]),mw
def tren(n,seed,sek,wid=28,N0=6144,N1=12288,KA=.35,K1=None,E=24576,adv=2,snaps=(),log=False,fr=None,sol='32',hub=2.5,vekst=1.,maks=10**9):
    if K1 is None: K1=.1 if n>4 else 0.
    if fr is None: fr=(.55,.2,.15,.10) if n==4 else (.55,.2,.18,.07)
    synk();t0=time.perf_counter();gen=torch.Generator(dev).manual_seed(1000+seed);g=GN(n,wid,seed,hub=hub,sol=torch.float32 if sol=='32' else torch.float64);y=g.y;fl=Flokk(y,E,gen);fl.steg(lambda t,x,S:heur(S),120)
    g.Wx=lambda z:heur(z[:,2:]);it=0;out={};sn=list(snaps);H=[]
    def Wp(t,x,S): w=tanh_net_W(g.un(g.th),y,t,x,S);return (1-g.ka)*w+g.ka*heur(S) if g.ka>0 else w
    while True:
        e=time.perf_counter()-t0
        while sn and e>=sn[0]: out[sn.pop(0)]=g.th.clone()
        if e>=sek or it>=maks: break
        f=e/sek;g.ka=max(K1,min(1.,1.5-1.5*f/KA));N=int(N0+(N1-N0)*min(1,f/vekst))
        if it>3: fl.steg(Wp,adv)
        z,g.nw=batch(fl,N,gen,fr);L=g.step(z);it+=1;H.append(L[1])
        if log and it%25==0: print('  %.1fs it %d mse %.1e lam %.0e ka %.2f'%(e,it,L[1],g.lam,g.ka),flush=True)
    synk();out['slutt']=g.th.clone();return out,dict(it=it,tid=time.perf_counter()-t0,P=g.P,mse=H[-1],lam=g.lam)
class DommerT:
    """Samme simulator som judge.py med RULE=1 (dt=.01, felles tilfeldige tall), paa GPU, mange nett samtidig."""
    def __init__(s,n,cut=None): s.n=n;s.y=SysT(n);s.cut=cut
    def run(s,ths,g,P=1024,years=40,seed=7,ekstra=None):
        assert seed not in(99,101);n=s.n;y=s.y;dt=.01;sh=g.sh;st=torch.stack([t.float() for t in ths]);K=len(ths);th=[];i=0
        for a,b in sh: th.append((st[:,i:i+a*b].reshape(K,a,b),st[:,i+a*b:i+a*b+a]));i+=a*b+a
        gen=torch.Generator(dev).manual_seed(seed);Kt=K+(ekstra[0] if ekstra else 0);S=torch.full((Kt,P,n),.5,device=dev);x=torch.zeros(P,device=dev);D=torch.zeros(Kt,P,device=dev,dtype=torch.float64)
        for j in range(years*100):
            tj=(j%100)*dt;t=torch.tensor(tj,device=dev);q=y.q(t);xc=x.clamp(-1.8,1.8);W=netWk(th,y,t,xc,S[:K])
            if ekstra: W=torch.cat([W,ekstra[1](tj,xc,S[K:])])
            H=y.h(S);Pp=(y.mu(t)+x).expand(Kt,P);lo=((S-1)*y.C/dt+q).clamp_min(0).minimum(y.ub);u=alloc(Pp,W,H,lo,y.ub.expand_as(S),y.eps,y.g).minimum(S*y.C/dt+q);U=(H*u).sum(-1);D+=math.exp(-y.rho*j*dt)*dt*(Pp*U-.5*y.g*U*U-.5*(y.eps*u*u).sum(-1))
            z=torch.randn(P,n+1,device=dev,generator=gen);S=(S+(q-u)/y.C*dt+y.nu/y.C*(4*S*(1-S)*dt).clamp_min(0).sqrt()*z[:,1:]).clamp(0,1);x=x-y.a*x*dt+y.sig(t)*math.sqrt(dt)*z[:,0]
        return D
def last(n,f): v=np.load(f);return torch.tensor(v[0] if v.ndim==2 else v,device=dev)
def pct(d,b): g=d-b;return 100*float(g.mean()/b.mean()),100*float(g.std()/len(g)**.5/b.mean())
if __name__=='__main__':
    n,seed,sek=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]);kw={a.split('=')[0]:eval(a.split('=')[1]) for a in sys.argv[4:]};tag=kw.pop('tag','G')
    o,i=tren(n,seed,sek,log=True,**kw);print(i);np.save(f'net_{n}_w{kw.get("wid",28)}_s{seed}{tag}.npy',np.stack([o['slutt'].cpu().numpy()]))
