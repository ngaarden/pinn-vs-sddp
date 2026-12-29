"""Steg 1: den raske GN-metoden mot eksakt loesning (Riccati) av den enkle kaskaden i storage-floquet/. python kask_fasit.py n froe sek"""
from kaskade import *
import importlib.util,time
def hent(nm,pk):
    p=Path(__file__).resolve().parent.parent/'storage-floquet'/'floquet'/(nm+'.py');sp=importlib.util.spec_from_file_location(pk+'.'+nm,p);m=importlib.util.module_from_spec(sp);sys.modules[pk+'.'+nm]=m;sp.loader.exec_module(m);return m
import types; sys.modules['lq']=types.ModuleType('lq');sys.modules['lq'].__path__=[];MO=hent('model','lq');EX=hent('exact','lq')
class LQ(GNK):
    dl=False
    def sett(s,p):
        f=lambda v:torch.tensor(np.asarray(v),dtype=s.dt,device=dev);s.p=p;s.eta,s.gam,s.cap,s.sh_=map(f,(p.eta,p.gam,p.cap,p.share));s.y.rho=p.rho;s.y.C=s.cap;s.kh=2.;s.Vs=max(1.,p.n**2/2)
    def data(s,t): p=s.p;return 1+p.mu_amp*torch.cos(TP*t),p.sigma_bar*(1+p.sigma_amp*torch.cos(TP*t)),(p.iota_bar*(1+p.iota_amp*torch.cos(TP*(t-p.t_melt))))[...,None]*s.sh_
    @staticmethod
    def _opp(u): return torch.cat([torch.zeros_like(u[...,:1]),u[...,:-1]],-1)
    def pol(s,t,x,S,w):                   # w: vannverdi V_S/c ; heuristikk: gjennomstroemning + trekk mot maalnivaa + pris
        mu,sg,io=s.data(t);we=w-torch.cat([w[...,1:],torch.zeros_like(w[...,:1])],-1);u=(s.eta*(mu+x)[...,None]-we)/s.gam
        if s.ka>0: uh=io.cumsum(-1)+s.kh*(S-.5)*s.cap+.3*x[...,None]/s.gam;u=(1-s.ka)*u+s.ka*uh
        return u,mu,sg,io
    def fys(s,z,g):
        t,x,S=z[:,0],z[:,1],z[:,2:];u,mu,sg,io=s.pol(t,x,S,s.Vs*g[:,1:]/s.cap);p=s.p
        r=((mu+x)[:,None]*s.eta*u-.5*s.gam*u*u-.5*p.kappa*(S-p.sbar)**2)  .sum(1)/s.Vs
        return -p.a*x[:,None],(io-u+s._opp(u))/s.cap,torch.cat([sg[:,None]**2,((p.nu/s.cap)**2).expand_as(S)],1),r
_mem={}
def losn(n,cap):
    if (n,cap) not in _mem: 
        p=MO.Params(n=n,capacity=cap);f=Path(__file__).parent/'resultater'/f'lqfasit_{n}_{cap}.npz'
        if not f.exists(): e=EX.solve(p,N=1000);np.savez(f,**{k:getattr(e,k) for k in e.__dataclass_fields__ if k!='p'})
        _mem[n,cap]=(p,EX.Exact(p=p,**dict(np.load(f))))
    return _mem[n,cap]
def kjor(n,seed,sek,wid=28,N=8192,E=16384,KA=.4,cap='equal',log=True):
    p,ex=losn(n,cap);rng=np.random.default_rng(5);tt=rng.random(4096);zz=ex.cyclo_sample(tt,rng);gV=ex.grad(tt,zz)[:,1:];uu=ex.control(tt,zz);Z=torch.tensor(np.c_[tt,zz],dtype=torch.float32,device=dev);Vx=ex.value(tt,zz)
    synk();t0=time.perf_counter();g=LQ(n,wid,seed,c0=0.);g.sett(p);gen=torch.Generator(dev).manual_seed(1000+seed);t=torch.rand(E,device=dev,generator=gen);x=.3*torch.randn(E,device=dev,generator=gen);S=.5+.3*torch.randn(E,n,device=dev,generator=gen);dt=.02;it=0
    def steg(k):
        nonlocal t,x,S
        for _ in range(k):
            if g.ka>=1: w=torch.zeros_like(S)
            else: g.fwd(g.th,torch.cat([t[:,None],x[:,None],S],1));w=g.Vs*g.gV[:,1:]/g.cap
            u,mu,sg,io=g.pol(t,x,S,w);e=torch.randn(E,n+1,device=dev,generator=gen);S=(S+(io-u+g._opp(u))/g.cap*dt+p.nu/g.cap*math.sqrt(dt)*e[:,1:]).clamp(-1.5,2.5);x=x-p.a*x*dt+sg*math.sqrt(dt)*e[:,0];t=(t+dt)%1
    def feil():
        ka=g.ka;g.ka=0.;_,V=g.fwd(g.th,Z);V=V*g.Vs;w=g.Vs*g.gV[:,1:];u=g.pol(Z[:,0],Z[:,1],Z[:,2:],w/g.cap)[0];g.ka=ka;f=lambda a,b:100*float(np.sqrt(((a.double().cpu().numpy()-b)**2).mean()/(b**2).mean()));return f(w,gV),f(u,uu),f(V,Vx)
    g.ka=1.;steg(100)
    while time.perf_counter()-t0<sek:
        f=(time.perf_counter()-t0)/sek;g.ka=max(0.,min(1.,1.5-1.5*f/KA))
        if it>3: steg(2)
        i=torch.randint(E,(N,),device=dev,generator=gen);z=torch.cat([t[i,None],x[i,None],S[i]],1);m=N//2
        z[:m,1:]+=torch.cat([.3*torch.randn(m,1,device=dev,generator=gen),.25*torch.randn(m,n,device=dev,generator=gen)],1);z[:m//4,0]=torch.rand(m//4,device=dev,generator=gen);L=g.step(z);it+=1
        if log and it%60==0: print('   %.1fs it %d ka %.2f mse %.1e lam %.0e  vannverdi %.2f %% tapping %.2f %% V %.2f %%'%((time.perf_counter()-t0,it,g.ka,L[1],g.lam)+feil()),flush=True)
    print('n=%d %s froe %d %.0fs it %d: vannverdifeil %.3f %%  tappefeil %.3f %%  V-feil %.3f %%'%((n,cap,seed,sek,it)+feil()),flush=True)
if __name__=='__main__': n,fr,sek=int(sys.argv[1]),sys.argv[2],float(sys.argv[3]);kw={a.split('=')[0]:eval(a.split('=')[1]) for a in sys.argv[4:]};[kjor(n,int(a),sek,**kw) for a in fr.split(',')]
