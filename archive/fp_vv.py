"""Vannverdi (dV/dS_i / C_i) i PINN mot SDDP paa prisnodene, langs lager S_i=s for alle i"""
from fp_gnk import *
import json;torch.set_grad_enabled(True)
fil,nf,d=sys.argv[1],sys.argv[2],int(sys.argv[3]);sy=fpsys(4,False,d);N=Nett(sy,False);th=torch.tensor(np.load(nf),device='cuda');o=json.load(open(fil));K=max(q['m'] for q in o['nodes'])+1;niv=o['niv'];xg=np.array(o['xg']);nd={(q['w'],q['m']):(np.array(q['a']),np.array(q['b'])) for q in o['nodes']};de=math.exp(-sy.rho/52);C=np.array(sy.C);r=np.random.default_rng(1)
for w in(5,18,31,44):
    print('uke',w)
    for k in range(K):
        x=[xg[w,j,(k//int(np.prod(niv[:j])))%niv[j]] for j in range(d)];
        if d==2 and (k%niv[0])!=niv[0]//2: continue
        S=np.stack([np.full(4,s) for s in(.15,.35,.5,.65,.85)]);a,b=nd[w,k];q=a+S@b.T;j=q.argmin(1);Vs=q.min(1)/de;Ws=b[j]/de/C
        z=torch.tensor(np.concatenate([np.full((5,1),(w+1)/52%1),np.tile(x,(5,1)),S],1),device='cuda',dtype=torch.float32).requires_grad_();v=N.V(th,z);g=torch.autograd.grad(v.sum(),z)[0][:,1+d:].cpu().numpy()/C
        print(' x=%s V sddp-pinn %s | vannverdi mag0 pinn %s sddp %s | mag1 pinn %s sddp %s'%(np.round(x,2),np.round(Vs-v.detach().cpu().numpy(),3),np.round(g[:,0],2),np.round(Ws[:,0],2),np.round(g[:,1],2),np.round(Ws[:,1],2)))
