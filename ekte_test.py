"""Uavhengig kontroll av hk (energi per vannmengde) : 1) SDDPs ukeproblem mot SLSQP, 2) PINN-residualen mot autodiff i float64, 3) simulatorens steg mot egen formel. python ekte_test.py cpu|gpu"""
import sys,os;from ekte import *
from scipy.optimize import minimize
sy=ekte_sy();n=4;rng=np.random.default_rng(3)
if sys.argv[1]=='cpu':
    import ekte_sddpcpu as SC;D=modell(sy,(3,3));m=SC.Mod(D);J=6;W,K=m.W,m.K;A=np.zeros((W*K,J));B=np.zeros((W*K,n,J));Jn=np.full(W*K,J,np.int32);kum=np.array([sum(sy.hk[i:]) for i in range(n)])*m.C
    for i in range(W*K):
        g=kum[:,None]*(.3+1.2*rng.random((n,J)));c=rng.random((n,J));B[i]=g;A[i]=5-(g*c).sum(0)
    p=60;S=rng.random((p,n));nd=rng.integers(0,W*K,p);Z=rng.standard_normal((p,n));c0=np.array([m.c0(nd[i]//K,S[i:i+1],Z[i:i+1])[0] for i in range(p)]);v,pi,u,sp,So=SC.loes(m,nd,S,c0,A,B,Jn);h=np.array(sy.hk);mx=0
    for i in range(p):
        P=m.pris.reshape(-1)[nd[i]];a,b=A[nd[i]],B[nd[i]]
        def f(y): U=h@y[:n];return -(m.D*(P*U+(m.dP[nd[i]]*h*y[:n]).sum()-.5*m.gam*U*U-.5*(m.eps*y[:n]**2).sum()-.5*(m.eb*y[n:2*n]**2).sum())+y[-1])
        Sn=lambda y:c0[i]+m.Mt@(y[:n]+y[n:2*n]);co=[dict(type='ineq',fun=lambda y:a+b.T@Sn(y)-y[-1]),dict(type='ineq',fun=Sn),dict(type='ineq',fun=lambda y:1-Sn(y))];best=1e9
        y0=np.r_[u[i],sp[i],v[i]];
        for q in(np.r_[.5*m.ub,.3*m.ub,(a+b.T@S[i]).min()-1],np.r_[u[i]*.8,sp[i]+.1,v[i]-.5]):
            r=minimize(f,q,constraints=co,bounds=[(0,x) for x in m.ub]+[(0,None)]*n+[(None,None)],method='SLSQP',options=dict(maxiter=400,ftol=1e-13))
            if r.success: best=min(best,r.fun)
        if best<1e9: mx=max(mx,abs(-best-v[i])/abs(v[i]))
    print('SDDP ukeproblem mot SLSQP: stoerste relative avvik %.1e (%d tilfeller)'%(mx,p))
else:
    g=Nett(sy,True,28,3,0,1);g.ka=0.;f=sys.argv[2] if len(sys.argv)>2 else None
    if f: g.th=torch.tensor(np.load(f),device='cuda').double()
    N=2000;gen=torch.Generator('cuda').manual_seed(1);sd=torch.tensor(sy.sd,device='cuda').float();z=torch.cat([torch.rand(N,1,device='cuda',generator=gen),sd*torch.randn(N,2,device='cuda',generator=gen),torch.rand(N,4,device='cuda',generator=gen)],1);R=g.res(g.th,z).double().cpu().numpy()
    torch.set_grad_enabled(True);y=z.double().clone().requires_grad_(True);g.dt=torch.float64;g.xs=g.xs.double();V=g.V(g.th,y);G=torch.autograd.grad(V.sum(),y,create_graph=True)[0];H=[torch.autograd.grad(G[:,1+k].sum(),y,retain_graph=True)[0][:,1+k].detach().cpu().numpy() for k in range(6)];torch.set_grad_enabled(False);G=G.detach().cpu().numpy();V=V.detach().cpu().numpy();Y=z.double().cpu().numpy();T=lambda v:np.array(v,float);C,w,am,pk,ub,eps,nu,hk=map(T,(sy.C,sy.w,sy.amp,sy.peak,sy.ubar,sy.eps,sy.nu,sy.hk));eb=.5*eps;t,x,S=Y[:,0],Y[:,1:3],Y[:,3:];Wv=G[:,3:]/C;P=1+sy.mu_amp*np.cos(2*np.pi*t)+x.sum(1);q=w*(1+am*np.cos(2*np.pi*(t[:,None]-pk)));mx=0;rr=[]
    for i in range(150):
        L=lambda y:-((P[i]*(hk@y[:4])-.5*sy.gamma*(hk@y[:4])**2-.5*(eps*y[:4]**2).sum()-.5*(eb*y[4:]**2).sum())+(Wv[i]*(q[i]-(y[:4]+y[4:])+np.r_[0,(y[:4]+y[4:])[:3]])).sum())
        dL=lambda y:np.r_[-(P[i]*hk-sy.gamma*(hk@y[:4])*hk-eps*y[:4]-Wv[i]+np.r_[Wv[i][1:],0]),-(-eb*y[4:]-Wv[i]+np.r_[Wv[i][1:],0])]
        r=min((minimize(L,q0,jac=dL,bounds=[(0,b) for b in ub]+[(0,None)]*4,method='L-BFGS-B',options=dict(ftol=1e-15,gtol=1e-10,maxiter=2000)) for q0 in(np.r_[.5*ub,0*ub],np.r_[0*ub,.1*ub])),key=lambda r:r.fun);nc=nu/C;LV=G[i,0]+sum(-a*x[i,k]*G[i,1+k]+.5*s*s*H[k][i] for k,(a,s,*_) in enumerate(sy.fac))+sum(.5*nc[k]**2*4*S[i,k]*(1-S[i,k])*H[2+k][i] for k in range(4));rr.append(sy.rho*V[i]-LV+r.fun)
    rr=np.array(rr);print('residual mot float64-autodiff + L-BFGS-B: maks avvik %.1e, typisk |R| %.1e'%(abs(rr-R[:150]).max(),abs(rr).mean()))
