"""Allokatoren med vegger mot en uavhengig QP-loeser (scipy) i tilfeldige veggtilstander, og derivert-sjekk."""
from kaskade import *
from scipy.optimize import minimize
n=4;y=SysT(n);rng=np.random.default_rng(3);N=150;S=rng.random((N,n));m=rng.random((N,n));S[m<.3]=1;S[m>.75]=0
W=np.stack([2-.3*i+0*S[:,0] for i in range(n)],1)*rng.uniform(.3,1,(N,1))-(S-.5)*.6+.15*rng.normal(size=(N,n))
W=np.maximum.accumulate(np.maximum(W,.02)[:,::-1]+.02*np.arange(n),axis=1)[:,::-1].copy()   # avtagende nedover: frivillig flom loenner seg aldri, saa QP og simulator er samme problem
t=rng.random(N);P=1+.3*np.cos(2*np.pi*t)+.3*rng.normal(size=N);T=lambda v:torch.tensor(v,dtype=torch.float32,device=dev);St=T(S);q=y.q(T(t));H=y.h(St)
Q,Hh,ub,ep=[v.double().cpu().numpy() for v in(q,H,y.ub,y.eps)]
def obj(k,u,sp): dr=Q[k]+np.r_[0,(u+sp)[:-1]]-u-sp;U=Hh[k]@u;return P[k]*U-.25*U*U-.5*(ep*u*u).sum()+W[k]@dr,dr
best=[];X=[]
for k in range(N):
    f,e=S[k]>=1,S[k]<=0;c=[]
    if f.any(): c.append(dict(type='ineq',fun=lambda v:-obj(k,v[:n],v[n:])[1][f]))
    if e.any(): c.append(dict(type='ineq',fun=lambda v:obj(k,v[:n],v[n:])[1][e]))
    r=max((minimize(lambda v:-obj(k,v[:n],v[n:])[0],x0,bounds=[(0,b) for b in ub]+[(0,5 if a else 0) for a in f],constraints=c,method='SLSQP',options=dict(maxiter=300,ftol=1e-11)) for x0 in(np.r_[.5*ub,0*ub],np.r_[ub,.1*f])),key=lambda r:-r.fun if r.success else -9);best.append(-r.fun);X.append(r.x)
best=np.array(best);X=np.array(X);friv=np.array([((X[k,n:]>1e-4)&(obj(k,X[k,:n],X[k,n:])[1]<-1e-4)).any() for k in range(N)]);print('utelatt (QP tapper forbi turbinen):',friv.sum())
for sv in(2,4,8,16):
  for dm in(.4,.6,1.):
    u,qi,sp=[v.double().cpu().numpy() for v in allok(y,T(P),T(W),H,q,torch.where(St>=1,0.,-1e6),torch.where(St<=0,0.,1e6),sv,dm)];g=best-np.array([obj(k,u[k],sp[k])[0] for k in range(N)]);g=np.where(friv,0,g);print('sveip',sv,dm,'gap til QP: snitt %.1e  95%% %.1e  maks %.1e  min %.1e'%(g.mean(),np.quantile(g,.95),g.max(),g.min()))

u,qi,sp=[v.double().cpu().numpy() for v in allok(y,T(P),T(W),H,q,torch.where(St>=1,0.,-1e6),torch.where(St<=0,0.,1e6),10)]
for k in np.argsort(-g)[:4]: print(round(g[k],5),'S',S[k].round(2),'W',W[k].round(2),'P %.2f'%P[k],'q',Q[k].round(3),'u',u[k].round(3),'sp',sp[k].round(3),'QP',X[k].round(3),'ub',ub.round(2))
