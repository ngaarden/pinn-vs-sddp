import os;os.environ['DEV']='cpu'
from gnk import *
for k in (0,1):
    sy=system(4,bool(k));g=Nett(sy,bool(k),seed=3);g.ka=0.;z=torch.rand(3072,6);z[:,1]=z[:,1]-.5;z[:300,2]=1.;z[300:500,4]=0.
    a=time.perf_counter();JT=torch.empty(g.P,len(z));R=g.res(g.th,z,JT);b=time.perf_counter();A=ata(JT);c=time.perf_counter();g.dt=torch.float64
    for nm in('C','eps','nu','be','w_','amp','pk','eb','YM','H0'): setattr(g,nm,getattr(g,nm).double())
    g.kj=lambda navn,N,N2,t,x,S,W,o,u:(lambda oo,uu:(varm(sy,bool(k),28,3,0)('fordelK',N,N,t.float(),x.float().contiguous(),S.float().contiguous(),W.float().contiguous(),oo,uu),o.copy_(oo),u.copy_(uu)))(torch.empty(N,4),torch.empty(N,4))
    R2,J2=g.rj(g.th,z.double());print('kask',k,'P',g.P,'res+jac %.0f ms ata %.0f ms'%(1e3*(b-a),1e3*(c-b)),'avvik R %.1e J %.1e A %.1e'%(((R-R2).abs()/(1+R2.abs())).max(),((JT.T-J2).abs().max()/J2.abs().max()),((A-JT@JT.T).abs().max()/A.abs().max())))
