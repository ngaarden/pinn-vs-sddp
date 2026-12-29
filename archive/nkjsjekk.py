"""Residual/Jacobi-kjernen mot uavhengig float64 (rj, med samme kontroll fra fordelK) for alle n og begge systemer. DEV=cpu tester g++-utgaven."""
from gnk import *
def sjekk(n,k,wid=28,depth=3,N=1024):
    sy=system(n,k);g=Nett(sy,k,wid,depth,seed=1);g.ka=0.;G=torch.Generator(dev).manual_seed(3);z=torch.rand(N,n+2,device=dev,generator=G);z[:,1]=(z[:,1]-.5)*2;z[:N//8,2]=1.;z[N//8:N//4,n+1]=0.;g.th*=.7
    JT=torch.empty(g.P,N,device=dev);R=g.res(g.th,z,JT);R0=g.res(g.th,z);g.dt=torch.float64
    for nm in('C','eps','nu','be','w_','amp','pk','eb','YM','H0'): setattr(g,nm,getattr(g,nm).double())
    kj=g.kj;g.kj=lambda navn,N,N2,t,x,S,W,o,u:(lambda oo,uu:(kj('fordelK',N,N,t.float().contiguous(),x.float().contiguous(),S.float().contiguous(),W.float().contiguous(),oo,uu),o.copy_(oo),u.copy_(uu)))(torch.empty(N,n,device=dev),torch.empty(N,n,device=dev))
    R2,J2=g.rj(g.th,z.double());return ((R-R2).abs()/(1+R2.abs())).max().item(),((JT.T-J2).norm()/J2.norm()).item(),((R0-R).abs()/(1+R.abs())).max().item()
if __name__=='__main__':
    for n in map(int,sys.argv[1].split(',')):
        for k in (False,True): print(dev,'kas' if k else 'par',n,'R %.1e  J %.1e  R uten J mot med J %.1e'%sjekk(n,k),flush=True)
