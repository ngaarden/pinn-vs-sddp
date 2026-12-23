"""Som floquet.sddpjl.export, men med valgfritt antall steg per aar og pristilstander; skriver kun i pinn_vs_sddp/julia/models.
python eksport.py n K steg   (navn: model_head_n4_K15_W52_E8)"""
import sys,json,os
from pathlib import Path
import sysj,numpy as np
import floquet.sddp as F
def lag(n,K,W=52,E=8,seed=2026):
    F.WEEKS=W; s=sysj.make_system(n,True); sd=F.SDDP(s,K=K); rng=np.random.default_rng(seed); Z=[]
    for _ in range(W):
        z=rng.standard_normal((E//2,n)); z=np.concatenate([z,-z]); Z.append((z/np.sqrt((z*z).mean(0,keepdims=True))).tolist())
    w,v=np.linalg.eig(sd.Pm.T); p0=np.real(v[:,np.argmin(abs(w-1))]); p0=p0/p0.sum(); nm=f'model_head_n{n}_K{K}_W{W}_E{E}'
    d=dict(name=nm,n=n,K=K,E=E,weeks=W,head=True,noise='independent',D=sd.D,delta=sd.delta,eta=s.eta,gamma=s.gamma,C=sd.C.tolist(),ubar=sd.ubar.tolist(),
        eps=sd.eps.tolist(),nu=sd.nu.tolist(),beta=sd.beta.tolist(),hmax=sd.hmax,q=[sd.q(w).tolist() for w in range(W)],price=[[float(sd.price(w,m)) for m in range(K)] for w in range(W)],
        P=sd.Pm.tolist(),p0=p0.tolist(),noise_scenarios=Z,upper_bound=100.)
    F.WEEKS=52; return nm,d
if __name__=='__main__':
    n,K,W=map(int,sys.argv[1:4]); nm,d=lag(n,K,W); (Path(__file__).parent/'julia/models'/(nm+'.json')).write_text(json.dumps(d)); print(nm)
