"""Felles log-normal vaerfaktor y for Sira-Kvina, kalibrert paa NVE 1991-2020. Laases i data_ekte/vaer.json FOER noen policy er doemt.
tilsig_i(t) = w_i * normal_i(t) * exp(y - v/2),  dy = -a y dt + sqrt(2 a v) dW.  normal_i: 4 harmoniske, minste kvadrater mot dagsnormalen.
(v, a) velges saa modellens standardavvik for k-dagers snitt av samlet tilsig (absolutt, ikke relativt) foelger data for k = 1..365."""
import json,sys,numpy as np
from scipy.optimize import minimize
H=np.load('data_ekte/hist.npz');Hq=H['Hq'];assert list(H['aar'][:30])==list(range(1991,2021));u=json.load(open('data_ekte/sirakvina.json'));w=np.array(u['w']);G=Hq[:,:30];t=(np.arange(365)+.5)/365;NH=4
A=np.concatenate([np.ones((365,1))]+[np.c_[np.cos(2*np.pi*k*t),np.sin(2*np.pi*k*t)] for k in range(1,NH+1)],1);c=np.array([np.linalg.lstsq(A,G[i].mean(0),rcond=None)[0] for i in range(4)]);niv=c[:,0].copy();c/=niv[:,None];sn=c@A.T;assert sn.min()>.03,sn.min()
Q=(w[:,None,None]*G).sum(0);N=(w[:,None]*sn).sum(0);ks=np.array([1,3,7,14,30,91,365]);k1=lambda f,k:f[:len(f)//k*k].reshape(-1,k).mean(1);dat=np.array([k1((Q-N).reshape(-1),k).std() for k in ks])
NN_=np.tile(N,2);lag=np.arange(365)
def mod(v,a):
    cov=np.exp(v*np.exp(-a*lag/365))-1;o=[]
    for k in ks:
        s=0;st=np.arange(0,365,max(1,k//3)) if k<365 else [0]
        for b in st: x=NN_[b:b+k];L=np.abs(np.subtract.outer(np.arange(k),np.arange(k)));s+=x@cov[L]@x/k**2
        o.append(np.sqrt(s/len(st)))
    return np.array(o)
r=minimize(lambda q:((np.log(mod(*np.exp(q)))-np.log(dat))**2).sum(),np.log([.5,50.]),method='Nelder-Mead');v,a=map(float,np.exp(r.x));m=mod(v,a)
R=(Q/N).reshape(-1);L=np.log(np.maximum(R,1e-3))
ut=dict(v=v,a=a,sigma=float(np.sqrt(2*a*v)),harm=c[:,1:].tolist(),nivaa=niv.tolist(),kal=dict(k=ks.tolist(),data=dat.tolist(),modell=m.tolist(),halveringstid_dager=float(np.log(2)/a*365),dags_cv=float(np.sqrt(np.exp(v)-1)),log_sd_data=float(L.std()),log_sd_modell=float(np.sqrt(v)),korr_mellom_serier=np.corrcoef(np.array([(G[i]/sn[i]).reshape(-1) for i in(0,2,3)])).round(3).tolist(),
  kvantiler=dict(p=[.01,.05,.25,.5,.75,.95,.99],data=np.quantile(R,[.01,.05,.25,.5,.75,.95,.99]).round(3).tolist(),modell=np.exp(np.sqrt(v)*np.array([-2.326,-1.645,-.6745,0,.6745,1.645,2.326])-v/2).round(3).tolist())))
if __name__=='__main__':
    print(json.dumps({k:ut[k] for k in('v','a','sigma')},indent=0));print('k     ',ks.tolist());print('data  ',dat.round(3).tolist());print('modell',m.round(3).tolist());print(json.dumps(ut['kal'],indent=0)[-900:]);print('min normal',sn.min().round(3),'middel',niv.round(3))
    if 'laas' in sys.argv:
        import os;assert not os.path.exists('data_ekte/vaer.json'),'allerede laast';json.dump(ut,open('data_ekte/vaer.json','w'),indent=1);print('LAAST')
