"""Numerisk ekvivalens: gngpu (float64 og float32) mot den autodiff-verifiserte JAX-versjonen, og eksakt KKT mot 60 biseksjoner."""
import cpu
from gngpu import *;import gnfast as F,jax,jax.numpy as jnp
for n in(4,8,16):
    g=F.GN(n,28,3,feat=True);rng=np.random.default_rng(0);N=256;z=np.concatenate([rng.random((N,1)),rng.normal(0,.45,(N,1)),rng.random((N,n))],1);z[:30,2]=0;z[30:60,3]=1;r,J=g.rjb(jnp.asarray(z));o=[]
    for dt in(torch.float64,torch.float32):
        k=GN(n,dt=dt);k.th=torch.tensor(np.asarray(g.th),device=dev);R,Q=k.rj(k.th,torch.tensor(z,dtype=dt,device=dev));o+=[abs(R.cpu().numpy()-r).max(),abs(Q.cpu().numpy()-J).max()/abs(J).max()]
    y=k.y=SysT(n,torch.float64);f=lambda v:torch.tensor(v,device=dev);M=20000;P=f(rng.normal(1,.6,M));W=f(rng.normal(.3,.4,(M,n)));H=y.h(f(rng.random((M,n))));lo=f(rng.random((M,n))*(rng.random((M,n))<.2))*y.ub;hi=y.ub.expand_as(lo)
    u=alloc(P,W,H,lo,hi,y.eps,y.g);uf=lambda U:((H*(P-y.g*U)[:,None]-W)/y.eps).maximum(lo).minimum(hi);a=(H*lo).sum(1)*0;b=(H*hi).sum(1)
    for _ in range(60): m=.5*(a+b);q=(H*uf(m)).sum(1)>m;a=torch.where(q,m,a);b=torch.where(q,b,m)
    e32=(alloc(*[v.float() for v in(P,W,H,lo,hi,y.eps)],y.g).double()-u).abs().max()
    print('n=%d f64: res %.0e J %.0e | f32: res %.0e J %.0e | KKT mot biseksjon %.0e, f32 %.0e'%(n,*o,(u-uf(.5*(a+b))).abs().max(),e32))
    for N in(4096,16384):
        for so in(torch.float32,torch.float64):
            k=GN(n,sol=so);zz=torch.cat([torch.rand(N,1),.45*torch.randn(N,1),torch.rand(N,n)],1).to(dev);k.step(zz);k.step(zz);k.sync=True;k.t={a:0. for a in k.t};t0=time.perf_counter();[k.step(zz) for _ in range(8)];print('   N=%d P=%d loes %s: %.1f ms/steg '%(N,k.P,str(so)[-2:],(time.perf_counter()-t0)/8e-3),{a:round(v/8e-3,1) for a,v in k.t.items()},'VRAM %.1f GB'%(torch.cuda.max_memory_allocated()/1e9))
