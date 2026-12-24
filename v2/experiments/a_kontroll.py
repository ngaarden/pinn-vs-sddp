"""A (kort): fem dir-nett mot v1 sine lagrede verdier per bane, froe 7/71/73. Maaler ogsaa hvor mye det korte lokale restvannskuttet forskyver svarene mot ekte W6600."""
import sys;sys.path.insert(0,'v2')
from motor import *
import time
f=[f'nett/ev/t60_w28dir_s{i}.npy' for i in range(5)];g=[nettpol(f)];w=np.load('mix_weights.npy');nz={}
for sd in (7,71,73):
    t=time.time();r=kjor(g,sd,W=torch.tensor(w[None],device='cuda') if sd==7 else None);torch.cuda.synchronize();dt=time.time()-t;z=np.load(f'mix_{sd}.npz');J=(r['cash']+hale(VS(),r['S'],r['x'])).cpu().numpy();G=r['G'].cpu().numpy();ref=z['J']
    G1=G-G[:,1:2,:]-G[:,:,1:2]+G[:,1:2,1:2]
    print('froe %d %.0f s | lokal hale minus W6600-hale: snitt %+.5f, sd %.5f | G maks rel.avvik %.1e'%(sd,dt,(J-ref).mean(),(J-ref).std(),abs(G1-z['G']).mean()/abs(z['G']).mean()))
    print('  nett mot s1 i %%: lokal %s | v1 %s'%(np.round(100*(J.mean(1)/J[1].mean()-1),5),np.round(100*(ref.mean(1)/ref[1].mean()-1),5)))
    Sm=torch.einsum('k,kpi->pi',torch.tensor(w,device='cuda'),r['S'].double());bon=(G.diagonal(axis1=1,axis2=2)@w-w@G@w)/2;y=w@r['cash'].cpu().numpy()+bon+hale(VS(),Sm,r['x']).cpu().numpy()
    print('  blanding mot s1: lokal %+.5f %% | v1 %+.5f %%'%(100*(y.mean()/J[1].mean()-1),100*(z['mix'].mean()/ref[1].mean()-1)))
    if sd==7: print('  direkte evaluert blanding mot Gram-identitet: maks avvik per bane %.1e'%abs(r['dir'][0].cpu().numpy()-w@r['cash'].cpu().numpy()-bon).max())
