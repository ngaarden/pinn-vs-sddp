"""Ukemodell med tensorgitter av Rouwenhorst-kjeder, en per prisfaktor. lag(kn,d,niv) -> dict"""
import cpu,sys,json,math,numpy as np
from fp_gpuk import fpsys
import floquet.sddp as F
def lag(kn,d,niv,n=4,W=52,E=8,seed=2026,fac=None):
    k=kn=='kas';s=fpsys(n,k,d,fac);sd=F.SDDP(s,K=2);rng=np.random.default_rng(seed);Z=[]
    for _ in range(W): z=rng.standard_normal((E//2,n));z=np.concatenate([z,-z]);Z.append((z/np.sqrt((z*z).mean(0,keepdims=True))).tolist())
    Pm=np.ones((1,1));xg=np.zeros((W,d,16));kj=[]
    for j,(L,(a,sb,sa,pc,pz)) in enumerate(zip(niv,s.fac)):
        T,xi=F.rouwenhorst(L,math.exp(-a/W)) if L>1 else (np.ones((1,1)),np.zeros(1));v=sb*sb*(1+sa*sa/2)/(2*a);dt=1/5200;vs=np.empty(5200)
        for r in range(int(3+8/a)):
            for i in range(5200): vs[i]=v;v+=((sb*(1+sa*math.cos(2*math.pi*i*dt)))**2-2*a*v)*dt
        for w in range(W): xg[w,j,:L]=math.sqrt(vs[w*100])*xi
        Pm=np.kron(T,Pm)
    K=len(Pm);ix=np.array([[(m//int(np.prod(niv[:j])))%niv[j] for j in range(d)] for m in range(K)]);pc=np.array([f[3] for f in s.fac]);pz=np.array([f[4] for f in s.fac]);t=(np.arange(W)+.5)/W
    X=np.stack([xg[:,j,ix[:,j]] for j in range(d)],-1);pris=1+s.mu_amp*np.cos(2*math.pi*t)[:,None]+X@pc;dp=(X@pz)[:,:,None]*np.array(s.sone);w_,v_=np.linalg.eig(Pm.T);p0=np.real(v_[:,np.argmin(abs(w_-1))]);p0=np.abs(p0)/np.abs(p0).sum()
    D=dict(name='%s_n%d_d%d_'%(kn,n,d)+'x'.join(map(str,niv)),n=n,K=K,E=E,weeks=W,D=sd.D,delta=sd.delta,eta=1.,gamma=s.gamma,C=sd.C.tolist(),ubar=sd.ubar.tolist(),eps=sd.eps.tolist(),nu=sd.nu.tolist(),beta=sd.beta.tolist(),q=[sd.q(w).tolist() for w in range(W)],price=pris.tolist(),dprice=dp.tolist(),P=Pm.tolist(),p0=p0.tolist(),noise_scenarios=Z,niv=list(niv),xg=xg.tolist())
    if __import__('os').environ.get('FP_FRI'): D['epsb']=[.5*e for e in s.eps]          # forbitapping tillatt og priset likt i simulator, HJB og SDDP
    if k: D['up']=[i if i%4 else 0 for i in range(n)];D['epsb']=[.5*e for e in s.eps]
    return D
if __name__=='__main__':
    import fp_sddpcpu as SC
    kn,d,niv,sv,M,mk=sys.argv[1],int(sys.argv[2]),tuple(map(int,sys.argv[3].split('x'))),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]);m=lag(kn,d,niv,n=int(__import__('os').environ.get('FP_N','4')));nm=m['name']+('' if M==48 else '_M%d'%M);SC.lag(m,sv,M,log=10,lagre=__import__('os').environ.get('FP_UT','kutt/fp/')+nm+'_%s.json',ved=(12,25,40,60,125,250,500,sv),maks=mk)
