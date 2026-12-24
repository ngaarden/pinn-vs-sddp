"""Steg 2 (F): omfordeling av samlet utloep mellom turbin og forbitapping i blandingen. Vannbalansen er uendret, saa gevinsten er ren driftsinntekt."""
import sys;sys.path.insert(0,'v2')
from motor import *
import time
torch.manual_seed(0);P=torch.rand(20000,device='cuda').double()*2;P[:4000]-=1;o=torch.rand(20000,4,device='cuda').double()*UB*1.6;f=torch.rand(20000,4,device='cuda').double();u0=f*torch.minimum(o,UB);u1=omfordel(o,P)
d=inntekt(u1,o-u1,P)-inntekt(u0,o-u0,P);print('enhetstest: minste gevinst mot tilfeldig fordeling %.2e (skal vaere >= 0)'%float(d.min()))
pg=HK*(P-SY.gamma*(u1@HK))[:,None]-EPS*u1+.5*EPS*(o-u1);hi=torch.minimum(o,UB);k=torch.where(u1<=1e-9,pg.clamp_min(0),torch.where(u1>=hi-1e-9,(-pg).clamp_min(0),pg.abs()));print('stoerste KKT-brudd %.1e'%float(k.max()))
w=np.load('mix_weights.npy');W=torch.tensor(np.stack([w,np.ones(5)/5]),device='cuda');t=time.time();r=kjor([nettpol([f'nett/ev/t60_w28dir_s{i}.npy' for i in range(5)])],7,P=256,years=8,gram=False,W=W,F=True)
b=r['dir']+hale(VS(),torch.einsum('mk,kpi->mpi',W,r['S'].double()),r['x'],8)
for i,n in enumerate(('optimale vekter','like vekter')): q=r['dF'][i];print('%-16s F-gevinst %+.6f %% (se %.6f), minste bane %.1e'%(n,100*float(q.mean()/b[i].mean()),100*float(q.std()/16/b[i].mean()),float(q.min())))
print('%.0f s'%(time.time()-t))
