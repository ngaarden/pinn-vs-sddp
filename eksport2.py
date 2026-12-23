"""Ukemodeller for SDDP, alle n. python eksport2.py n K W kask(0/1) [betafjell betakyst]  -> julia/models/{par|kas}_n.._K.._W..[_b..].json"""
import sys,json,numpy as np
from gpuk import system,HER
import floquet.sddp as F
def lag(n,K,W=52,kask=0,beta=None,E=8,seed=2026):
    s=system(n,bool(kask),beta);F.WEEKS=W;sd=F.SDDP(s,K=K);rng=np.random.default_rng(seed);Z=[]
    for _ in range(W): z=rng.standard_normal((E//2,n));z=np.concatenate([z,-z]);Z.append((z/np.sqrt((z*z).mean(0,keepdims=True))).tolist())
    w,v=np.linalg.eig(sd.Pm.T);p0=np.real(v[:,np.argmin(abs(w-1))]);p0=p0/p0.sum();nm='%s_n%d_K%d_W%d'%('kas' if kask else 'par',n,K,W)+('_b%g_%g'%beta if beta else '')
    d=dict(name=nm,n=n,K=K,E=E,weeks=W,head=True,noise='independent',D=sd.D,delta=sd.delta,eta=s.eta,gamma=s.gamma,C=sd.C.tolist(),ubar=sd.ubar.tolist(),eps=sd.eps.tolist(),nu=sd.nu.tolist(),beta=sd.beta.tolist(),hmax=sd.hmax,q=[sd.q(w).tolist() for w in range(W)],price=[[float(sd.price(w,m)) for m in range(K)] for w in range(W)],P=sd.Pm.tolist(),p0=p0.tolist(),noise_scenarios=Z,upper_bound=100.)
    if kask: d['up']=[i if i%4 else 0 for i in range(n)];d['epsb']=[.5*e for e in s.eps]
    F.WEEKS=52;(HER/'julia/models'/(nm+'.json')).write_text(json.dumps(d));return nm
if __name__=='__main__': a=sys.argv[1:];print(lag(int(a[0]),int(a[1]),int(a[2]),int(a[3]),tuple(map(float,a[4:6])) if len(a)>4 else None))
