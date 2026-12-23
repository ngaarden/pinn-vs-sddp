"""Gauss-Newton for periodisk HJB med harde vegger, helt paa GPU (torch, float32 J og Gram).
 1 forward-Laplacian + haandskrevet revers for hele batchen (ingen autodiff, ingen kompilering)
 2 eksakt KKT-loeser: sorterte knekkpunkter i marginalprisen i stedet for 40 biseksjoner
 3 Gram og Cholesky paa GPU; diagonalskalert (Marquardt), saa float32/float64 kan velges"""
import cpu,os,sys,math,time,numpy as np
os.environ.pop('CUDA_VISIBLE_DEVICES',None) if os.environ.get('CUDA_VISIBLE_DEVICES')=='' else None
import torch
from pathlib import Path
REPO=os.environ.get('FLOQUET_REPO',str(Path(__file__).resolve().parent.parent/'storage-floquet-perf')); sys.path.insert(0,REPO)
torch.set_grad_enabled(False); TP=2*math.pi; DL=.08
dev=os.environ.get('DEV','cuda')
synk=torch.cuda.synchronize if dev=='cuda' else (lambda:None)
if dev=='cpu': torch.set_num_threads(cpu.NT)
def alloc(P,W,h,lo,hi,eps,gam):
    """Eksakt argmax_u P U - g/2 U^2 - sum eps/2 u^2 - W u, U=h.u, lo<=u<=hi. phi(l)=l+g*sum h clip((h l-W)/eps,lo,hi) er stykkevis lineaer og voksende: finn segmentet med phi=P."""
    a=(W+eps*lo)/h; b=(W+eps*hi)/h; k=h*h/eps
    bp,ix=torch.cat([a,b],-1).sort(-1); ds=torch.cat([k,-k],-1).expand(bp.shape).gather(-1,ix)
    sl=1+gam*ds.cumsum(-1)                                    # helning etter hvert knekkpunkt
    f0=bp[...,:1]+gam*(h*lo).sum(-1,keepdim=True)             # phi i foerste knekkpunkt
    ph=torch.cat([f0,f0+((bp[...,1:]-bp[...,:-1])*sl[...,:-1]).cumsum(-1)],-1)
    j=(ph<P[...,None]).sum(-1,keepdim=True)-1; j0=j.clamp_min(0)
    l=bp.gather(-1,j0)+(P[...,None]-ph.gather(-1,j0))/torch.where(j<0,torch.ones_like(f0),sl.gather(-1,j0))
    return ((h*l-W)/eps).maximum(lo).minimum(hi)
class SysT:
    def __init__(s,n,dt=torch.float32):
        from floquet.system import make_system
        m=make_system(n,True);s.n=n;s.m=m;f=lambda v:torch.tensor(v,dtype=dt,device=dev);s.dt=dt
        s.w,s.C,s.amp,s.pk,s.ub,s.eps,s.nu,s.be=map(f,(m.w,m.C,m.amp,m.peak,m.ubar,m.eps,m.nu,m.head));s.g=m.gamma;s.a=m.a;s.rho=m.rho
    def mu(s,t): return 1+s.m.mu_amp*torch.cos(TP*t)
    def sig(s,t): return s.m.sigma_bar*(1+s.m.sigma_amp*torch.cos(TP*t))
    def q(s,t): return s.w*(1+s.amp*torch.cos(TP*(t[...,None]-s.pk)))
    def h(s,S): return 1+s.be*(S-.5)
def tanh_net_W(th,y,t,x,S):
    n=y.n;tp=torch.exp((S-1)/DL);bo=torch.exp(-S/DL);T=TP*t[...,None];h=torch.cat([torch.cos(T),torch.sin(T),torch.cos(2*T),torch.sin(2*T),x[...,None],2*S-1,tp,bo],-1);hs=[]
    for W,b in th[:-1]: h=torch.tanh(h@W.T+b);hs.append(h)
    g=th[-1][0][0].expand(h.shape)
    for (W,b),h in zip(th[-2::-1],hs[::-1]): g=(g*(1-h*h))@W
    return (2*g[...,5:5+n]+g[...,5+n:5+2*n]*tp/DL-g[...,5+2*n:]*bo/DL)/y.C
def gram(J,A):
    if dev!='cpu': return A+J.T@J
    from scipy.linalg import blas; B=torch.from_numpy(np.ascontiguousarray(blas.ssyrk(1.,J.numpy().T,lower=1)));return A+B+B.T-torch.diag(B.diagonal())     # halv Gram paa CPU
class GN:
    def __init__(s,n,wid=28,seed=0,c0=15.6,depth=3,dt=torch.float32,sol=torch.float32,hub=2.5):
        s.n=n;s.y=SysT(n,dt);s.dt=dt;s.sol=sol;s.hub=hub;g=torch.Generator().manual_seed(seed);sz=[5+3*n]+[wid]*depth+[1];s.sh=[(sz[i+1],sz[i]) for i in range(depth+1)]
        th=[torch.cat([torch.randn(a,b,generator=g,dtype=torch.float64).mul(math.sqrt(2/(a+b))).reshape(-1),torch.full((a,),c0 if i==depth else 0.,dtype=torch.float64)]) for i,(a,b) in enumerate(s.sh)]
        s.th=torch.cat(th).to(dev);s.P=len(s.th);s.lam=1e-2;s.Wx=None;s.ka=0.;s.nw=0;s.sync=False;s.t=dict(res=0.,J=0.,gram=0.,sol=0.,ls=0.)
    def un(s,v,dt=None):
        v=v.to(dt or s.dt);o=[];i=0
        for a,b in s.sh: o.append((v[i:i+a*b].view(a,b),v[i+a*b:i+a*b+a]));i+=a*b+a
        return o
    def fwd(s,v,z,tape=False,ucoef=None):
        y=s.y;n=s.n;th=s.un(v);t,x,S=z[:,0],z[:,1],z[:,2:];N=len(z);T=TP*t[:,None];c1,s1,c2,s2=torch.cos(T),torch.sin(T),torch.cos(2*T),torch.sin(2*T);tp=torch.exp((S-1)/DL);bo=torch.exp(-S/DL)
        h=torch.cat([c1,s1,c2,s2,x[:,None],2*S-1,tp,bo],1);G=torch.zeros(N,n+1,5+3*n,dtype=z.dtype,device=dev);G[:,0,4]=1;I=torch.arange(n,device=dev);G[:,I+1,5+I]=2;G[:,I+1,5+n+I]=tp/DL;G[:,I+1,5+2*n+I]=-bo/DL
        G0=G;h0=h;tp_=[]
        for W,b in th[:-1]: Y=G@W.T;h_=torch.tanh(h@W.T+b);d1=1-h_*h_;tp_.append((h,G,Y,h_,d1));h=h_;G=Y*d1[:,None]
        W,b=th[-1];V=(h@W.T+b)[:,0];g=(G@W.T)[...,0]
        q=y.q(t);P=y.mu(t)+x;H=y.h(S);full=S>=1;m=torch.minimum(q,y.ub);w=g[:,1:]/y.C
        if s.Wx is not None and s.ka>0: w=(1-s.ka)*w+s.ka*s.Wx(z)
        u=alloc(P,w,H,torch.where(full,m,torch.zeros_like(m)),torch.where(S<=0,m,y.ub.expand_as(m)),y.eps,y.g);U=(H*u).sum(1)
        r=P*U-.5*y.g*U*U-.5*(y.eps*u*u).sum(1);dr=q-u;dr=torch.where(full,dr.clamp_max(0),dr)/y.C
        a=torch.cat([y.sig(t)[:,None]**2,(y.nu/y.C)**2*4*S*(1-S)],1);bS=dr;aS=a[:,1:]
        L=torch.cat([-TP*s1,TP*c1,-2*TP*s2,2*TP*c2,-y.a*x[:,None],2*bS,bS*tp/DL+.5*aS*tp/DL**2,-bS*bo/DL+.5*aS*bo/DL**2],1);tl=[]
        for (W,_),(hi,Gi,Y,h_,d1) in zip(th[:-1],tp_): M=L@W.T;Q=.5*(a[:,:,None]*Y*Y).sum(1);d2=-2*h_*d1;tl.append((L,M,Q,d2));L=d1*M+d2*Q
        R=y.rho*V-(L@th[-1][0].T)[:,0]-r
        return (R,th,tp_,tl,h,L,a) if tape else (R,V)
    def res(s,v,z): return s.fwd(v,z)[0]
    def rj(s,v,z):
        R,th,tp_,tl,h,L,a=s.fwd(v,z,True);N=len(z);y=s.y;w=th[-1][0];out=[torch.cat([y.rho*h-L,torch.full((N,1),y.rho,dtype=z.dtype,device=dev)],1)]
        hb=(y.rho*w).expand(N,-1);Lb=(-w).expand(N,-1);Gb=None
        for (W,_),(hi,Gi,Y,h_,d1),(Li,M,Q,d2) in zip(th[-2::-1],tp_[::-1],tl[::-1]):
            d3=(6*h_*h_-2)*d1;sb=hb*d1+Lb*(d2*M+d3*Q);Yb=(Lb*d2)[:,None]*a[:,:,None]*Y
            if Gb is not None: sb=sb+(Gb*Y).sum(1)*d2;Yb=Yb+Gb*d1[:,None]
            Mb=Lb*d1;A=torch.cat([sb[:,None],Yb,Mb[:,None]],1);B=torch.cat([hi[:,None],Gi,Li[:,None]],1)
            out.append(torch.cat([(A.transpose(1,2)@B).reshape(N,-1),sb],1));hb=sb@W;Gb=Yb@W;Lb=Mb@W
        return R,torch.cat(out[::-1],1)
    def _tick(s,k,t0):
        if s.sync: synk();t=time.perf_counter();s.t[k]+=t-t0;return t
        return t0
    def step(s,z,ch=8192,tries=5):
        t=time.perf_counter();N=len(z);A=0.;g=0.;L=0.;zs=z.split(ch)
        RJ=[s.rj(s.th,c) for c in zs];r=torch.cat([a for a,_ in RJ]);t=s._tick('J',t)
        med=1.4826*r.abs().median()*s.hub;ab=r.abs().clamp_min(1e-12);w=(med/ab).clamp_max(1)
        if s.nw: w[:s.nw]=(10*med/ab[:s.nw]).clamp_max(1)
        L=(w*r*r).mean();i=0;sw=w.sqrt()
        for ri,Ji in RJ: k=len(ri);Jw=Ji*sw[i:i+k,None];A=gram(Jw,A);g=g+Jw.T@(ri*sw[i:i+k]);i+=k
        A=(A/N).to(s.sol);g=(g/N).to(s.sol);t=s._tick('gram',t);d=(A.diagonal()+1e-6).sqrt();A=A/d/d[:,None];g=g/d;l0=s.lam;ok=False
        for _ in range(tries):
            M=A.clone();M.diagonal().add_(s.lam);c,info=torch.linalg.cholesky_ex(M);dl=torch.cholesky_solve(g[:,None],c)[:,0]/d;t=s._tick('sol',t)
            th=s.th-dl.double();L2=(w*torch.cat([s.res(th,c_) for c_ in zs])**2).mean();o=torch.stack([L2,L]).tolist();t=s._tick('ls',t)
            if o[0]<o[1]: s.th=th;s.lam=max(s.lam/3,1e-7 if s.sol==torch.float32 else 1e-11);ok=True;break
            s.lam*=5
        if not ok: s.lam=min(2*l0,1e-1)
        return o[1],o[0]
