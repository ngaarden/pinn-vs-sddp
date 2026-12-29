"""Residual og Jacobi mot autodiff (float64, frosset kontroll), forward-Laplacian mot autodiff-andrederiverte, og steg-tid."""
from gnk import *
for n,kask,geo in((4,True,0),(4,True,1),(8,True,1),(4,False,0)):
    sy=system(n,kask);g=Nett(sy,kask,geo=geo,dt=torch.float64);gen=torch.Generator(dev).manual_seed(0);z=torch.rand(24,2+n,device=dev,generator=gen,dtype=torch.float64);z[:4,2]=1;z[4:8,3]=0;o,u=.1*torch.rand(24,n,device=dev,dtype=torch.float64),.05*torch.rand(24,n,device=dev,dtype=torch.float64);g.ka=0.;R,J=g.rj(g.th,z,fast=(o,u))
    with torch.enable_grad():
        def V(th,z):
            h=g.trekk(z[:,0],z[:,1],z[:,2:])[0]
            for W,b in g.un(th)[:-1]: h=torch.tanh(h@W.T+b)
            W,b=g.un(th)[-1];return (h@W.T+b)[:,0]
        def res(th):
            zz=z.clone().requires_grad_(True);v=V(th,zz);gr,=torch.autograd.grad(v.sum(),zz,create_graph=True);d2=torch.stack([torch.autograd.grad(gr[:,j].sum(),zz,create_graph=True)[0][:,j] for j in range(1,n+2)],1);t,x,S=z[:,0],z[:,1],z[:,2:];q=g.w_*(1+g.amp*torch.cos(TP*(t[:,None]-g.pk)));inn=torch.roll(o,1,1);inn[:,::4]=0;dr=(q-o+(inn if kask else 0))/g.C;H=1+g.be*(S-.5);U=(H*u).sum(1);r=(1+sy.mu_amp*torch.cos(TP*t)+x)*U-.5*sy.gamma*U*U-.5*(g.eps*u*u+g.eb*(o-u)**2).sum(1);a=torch.cat([(sy.sigma_bar*(1+sy.sigma_amp*torch.cos(TP*t)))[:,None]**2,(g.nu/g.C)**2*4*S*(1-S)],1)
            return sy.rho*v-gr[:,0]+sy.a*x*gr[:,1]-(dr*gr[:,2:]).sum(1)-.5*(a*d2).sum(1)-r
        th=g.th.clone().requires_grad_(True);Ra=res(th);Ja=torch.stack([torch.autograd.grad(Ra[i],th,retain_graph=True)[0] for i in range(24)])
    print('n=%d kaskade %d Y-trekk %d: residual %.1e, Jacobi %.1e (rel. maks mot autodiff)'%(n,kask,geo,float((R-Ra).abs().max()/Ra.abs().max()),float((J-Ja).abs().max()/Ja.abs().max())))
for n,kask,geo,ka in((4,True,0,.3),(4,True,1,0.),(8,True,1,.3),(32,True,0,0.),(16,False,0,0.)):          # kjernen (float32) mot torch-koden over i float64
    sy=system(n,kask);g=Nett(sy,kask,geo=geo);g.ka=ka;gen=torch.Generator(dev).manual_seed(0);fl=Flokk(g,4096,gen);fl.steg(50);z,_=batch(fl,2048,gen,(.55,.2,.15,.1));g6=Nett(sy,kask,geo=geo,dt=torch.float64);g6.th=g.th
    g.fwd(g.th,z);R,J=g6.rj(g.th,z.double(),fast=tuple(v.double() for v in g.ou));JT=torch.empty(g.P,2048,device=dev);r=g.res(g.th,z,JT);print('kjerne n=%d kaskade %d Y %d ka %.1f: residual %.1e, Jacobi %.1e'%(n,kask,geo,ka,float((r-R).abs().max()/R.abs().max()),float((JT.T-J).abs().max()/J.abs().max())))
for n in(4,8,16,32):
    for kask in(False,True):
        sy=system(n,kask);g=Nett(sy,kask);gen=torch.Generator(dev).manual_seed(0);fl=Flokk(g,24576,gen);fl.steg(20);g.ka=.5;N=12288;z,g.nw=batch(fl,N,gen,(.55,.2,.15,.1));[g.step(z) for _ in range(3)];synk();t=time.perf_counter()
        for _ in range(15): fl.steg(4);z,g.nw=batch(fl,N,gen,(.55,.2,.15,.1));g.step(z)
        synk();print('n=%d kaskade %d: %.1f ms per GN-steg (N=%d, P=%d), minne %.1f GB'%(n,kask,(time.perf_counter()-t)/15*1e3,N,g.P,torch.cuda.max_memory_allocated()/1e9),flush=True);del g,fl,z;torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats()
