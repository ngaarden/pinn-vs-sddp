"""Eksakte kontroller av flerfaktorkoden: (0) d=1 mot gammel kode, (1) splittet faktor mot gammel kode, (2) residual og Jacobi mot autograd i float64 for d=1..4."""
import fp_gnk as F,gpuk as G0,torch,numpy as np,math,dataclasses
from fp_gpuk import *
dev='cuda';TP=2*math.pi;s5=math.sqrt(.5)
def pkt(N,n,d,sd,g):
    S=torch.rand(N,n,device=dev,generator=g);k=torch.rand(N,n,device=dev,generator=g);S[k<.08]=0;S[k>.92]=1;return torch.cat([torch.rand(N,1,device=dev,generator=g),torch.randn(N,d,device=dev,generator=g)*torch.tensor(sd,device=dev).float(),S],1).contiguous()
def res(kj,th,z,rh,P): N=len(z);R=torch.empty(N,device=dev);J=torch.empty(P,N,device=dev);kj('resK',N,N,float(rh),0.,0,0,N,th.float(),th.float(),z,R,J);return R,J
def res64(sy,kask,th,z,o,u):
    n,d=sy.n,sy.d;T=lambda v:torch.tensor(v,dtype=torch.float64,device=dev);nf=4+d+3*n;W=28;a,sb,sa,pc,pz=[T(v) for v in zip(*sy.fac)];xs=T([1.]+[sy.sd[0]/q for q in sy.sd[1:]]);C=T(sy.C)
    def V(y):
        t,x,S=y[0],y[1:1+d],y[1+d:];h=torch.cat([torch.stack([torch.cos(TP*t),torch.sin(TP*t),torch.cos(2*TP*t),torch.sin(2*TP*t)]),x*xs,2*S-1,torch.exp((S-1)/.08),torch.exp(-S/.08)]);i=0
        for r,c,sis in((W,nf,0),(W,W,0),(W,W,0),(1,W,1)): h=(TH[i:i+r*c].view(r,c)@h)+TH[i+r*c:i+r*c+r];i+=r*c+r;h=h if sis else torch.tanh(h)
        return h[0]
    def R(TH_,y,o,u):
        nonlocal TH;TH=TH_;t,x,S=y[0],y[1:1+d],y[1+d:];g=torch.func.grad(V)(y);H=torch.func.hessian(V)(y).diagonal();q=T(sy.w)*(1+T(sy.amp)*torch.cos(TP*(t-T(sy.peak))));P=1+sy.mu_amp*torch.cos(TP*t)+(pc*x).sum()+T(sy.sone)*(pz*x).sum();h=1+T(sy.head)*(S-.5);b=o-u
        inn=torch.cat([torch.zeros(1,dtype=torch.float64,device=dev),o[:-1]])*torch.tensor([float(kask and i%4>0) for i in range(n)],device=dev,dtype=torch.float64);U=(h*u).sum();r=(P*h*u).sum()-.5*sy.gamma*U*U-.5*(T(sy.eps)*u*u+(.5*T(sy.eps)*b*b if kask else 0)).sum();sg=sb*(1+sa*torch.cos(TP*t));nc=(T(sy.nu)/C)**2*4*S*(1-S)
        return sy.rho*V(y)-g[0]+(a*x*g[1:1+d]).sum()-.5*(sg**2*H[1:1+d]).sum()-(g[1+d:]*(q+inn-o)/C).sum()-.5*(nc*H[1+d:]).sum()-r
    TH=th.double();f=torch.func.vmap(R,(None,0,0,0));J=torch.func.vmap(torch.func.jacrev(R),(None,0,0,0));return f(th.double(),z.double(),o.double(),u.double()),J(th.double(),z[:64].double(),o[:64].double(),u[:64].double())
for kask,nm in((False,'par4'),(True,'kas4')):
    n=4;s0=system(n,kask);k0=G0.Kjerne(s0,kask);th=torch.tensor(np.load(f'nett/{nm}_F_s0.npy'),device=dev).float();W0=th[:28*17].view(28,17);g=torch.Generator('cuda').manual_seed(1)
    fs=[(12.,1.5,.4,1.,0.)];fd=[(12.,1.5*.6,.4,1.,0.),(12.,1.5*.8,.4,1.,0.)]
    for navn,fac in(('d=1',fs),('splittet d=2',fd)):
        sy=fpsys(n,kask,fac=fac);d=sy.d;kj=Kjerne(sy,kask);sk=[1.]+[sy.sd[0]/q for q in sy.sd[1:]];th2=torch.cat([torch.cat([W0[:,:4]]+[W0[:,4:5]/q for q in sk]+[W0[:,5:]],1).reshape(-1),th[28*17:]]).contiguous()
        z=pkt(20000,n,d,sy.sd,g);zg=torch.cat([z[:,:1],z[:,1:1+d].sum(1,keepdim=True),z[:,1+d:]],1).contiguous();R,_=res(kj,th2,z,.05,len(th2));R0,_=res(k0,th,zg,.05,len(th))
        Zg={}
        def Zf0(jn): r=torch.randn(jn,n+1,512,device=dev,generator=gg);return r
        gg=torch.Generator('cuda').manual_seed(3);D0=G0.Dommer(s0,kask).run([('nett',th[None])],P=512,years=40,Zf=Zf0,LA=1)[0]
        gg=torch.Generator('cuda').manual_seed(3);ek=torch.Generator('cuda').manual_seed(4)
        def Zf1(jn):
            r=torch.randn(jn,n+1,512,device=dev,generator=gg)
            if d==1: return r
            e=torch.randn(jn,1,512,device=dev,generator=ek);return torch.cat([.6*r[:,:1]+.8*e,.8*r[:,:1]-.6*e,r[:,1:]],1).contiguous()
        D1=Dommer(sy,kask).run([('nett',th2[None])],P=512,years=40,Zf=Zf1,LA=1)[0]
        print('%s %-13s residual mot gammel kode maks %.1e | 40 aar simulering per bane maks %.1e, snitt %.1e (relativt)'%(nm,navn,(R-R0).abs().max(),((D1-D0).abs()/D0.abs()).max(),(D1.mean()/D0.mean()-1).abs()),flush=True)
    for d in(1,2,3,4):
        sy=fpsys(n,kask,d);kj=Kjerne(sy,kask);nt=F.Nett(sy,kask,seed=3);nt.th[:28*(4+d+12)]*=.7;z=pkt(3000,n,d,sy.sd,g);t=nt.th;o,u=torch.empty(3000,n,device=dev),torch.empty(3000,n,device=dev);e=1e-3
        Wv=torch.func.vmap(torch.func.grad(lambda S,y:nt.V(t.float(),torch.cat([y[:1+d],S])[None])[0]))(z[:,1+d:],z)/torch.tensor(sy.C,device=dev).float()
        kj('fordelK',3000,3000,z[:,0].contiguous(),z[:,1:1+d].contiguous(),z[:,1+d:].contiguous(),Wv.contiguous().float(),o,u);R,J=res(kj,t,z,.05,len(t));R6,J6=res64(sy,kask,t,z,o,u);q=(R-R6).abs()
        print('%s d=%d  residual mot autograd: maks %.1e (|R| snitt %.1e) | Jacobi rel. %.1e | V0-sjekk %d parametre'%(nm,d,q.max(),R6.abs().mean(),((J[:,:64].T-J6).norm()/J6.norm()),len(t)),flush=True)
