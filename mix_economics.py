"""Causal schedule combination for fixed-head Sira-Kvina. Run in pinn_vs_sddp."""
import os
os.environ.update(FP_FRI='1',FP_EKS='3')
assert not any(os.getenv(k) for k in ('HISTQ','VANN','YEXP'))
from ev import ev_sy,KuttZ
from hale import *
import fp_gpuk as gpu
from scipy.optimize import minimize
from zipfile import ZipFile
import io

# Add read-only observations to a private CUDA source copy.
root=Path(__file__).resolve().parent
class Sources:
    def __truediv__(self,name):
        return self if name=='fp_sim.cu' else root/name
    def read_text(self):
        s=(root/'fp_sim.cu').read_text()
        def change(a,b):
            nonlocal s
            assert s.count(a)==1,a
            s=s.replace(a,b)
        change('float&ub_t){','float&ub_t,float* rec=nullptr){')
        change('ub_t=U;', '''ub_t=U;
        if(rec){for(int i=0;i<NN;i++){rec[i]=u[i];rec[NN+i]=o[i]-u[i];}rec[2*NN]=U;}''')
        i=s.index('void simK(')
        j=s.index('){',i)
        s=s[:j]+',float* rec'+s[j:]
        change('frem_(t,dt,x,S,W,z,P,r,fl,U);','frem_(t,dt,x,S,W,z,P,r,fl,U,rec+((j-j0)*P*npol+k)*(2*NN+1));')
        return s

def run(seed):
    P=1024
    k=5
    sy=ev_sy()
    assert not any(sy.nu) and not any(sy.head)
    net=torch.tensor(np.stack([np.load(f'nett/ev/t60_w28dir_s{i}.npy') for i in range(k)]),device='cuda').float()
    D=Dommer(sy,True)
    kj=D.kjerne()
    G=torch.zeros(P,k,k,device='cuda',dtype=torch.double)
    costs=torch.tensor([*sy.eps,*[e/2 for e in sy.eps],sy.gamma],device='cuda',dtype=torch.double)
    times=torch.arange(7300,device='cuda',dtype=torch.double)
    wt=torch.exp(-sy.rho*times/365)/365
    buf=torch.empty(20,k,P,9,device='cuda')
    def observe(name,N,la,K,p,j,m,*args):
        assert name=='simK' and K==k and p==P
        kj(name,N,la,K,p,j,m,*args,buf)
        # Subtract network 1 before squaring for cancellation control.
        a=(buf[:m].double()-buf[:m,1:2].double()).permute(2,1,0,3)
        G.add_(torch.bmm((a*costs*wt[j:j+m,None]).flatten(2),a.flatten(2).transpose(1,2)))
    D.kjerne=lambda **kw:observe
    cash=D.run([('nett',net)],P=P,years=20,seed=seed,my=365,LA=1)[0]
    S,x,_=D.slutt[0]
    tail=sddp_v(KuttZ('kutt/ev/W6600_slutt.npz',sy),sy)
    def end(s):
        return math.exp(-20*sy.rho)*tail(x[:len(s)],s)
    J=cash+end(S).view(k,P)
    if seed!=7:
        with ZipFile('../Floquet_WetWall.zip') as z:
            ref=np.load(io.BytesIO(z.read(f'pinn_vs_sddp/rank_4_{seed}_1024_20.npz')))
        diff=np.max(np.abs(J.cpu().numpy()-ref['1']))
        print('max reference error',diff)
        assert diff<1e-5
    g=G.cpu().numpy()
    M=g.mean(0)
    v=J.mean(1).cpu().numpy()
    if seed==7:
        b=v-v[1]+np.diag(M)/2
        sol=minimize(lambda w:w@M@w/2-b@w,np.ones(k)/k,jac=lambda w:M@w-b,
                     bounds=[(0,1)]*k,constraints={'type':'eq','fun':lambda w:w.sum()-1},
                     method='SLSQP',tol=1e-14)
        assert sol.success
        w=sol.x
        np.save('mix_weights.npy',w)
    else:
        w=np.load('mix_weights.npy')
    assert w.min()>=0 and abs(w.sum()-1)<1e-10
    gain=(g.diagonal(axis1=1,axis2=2)@w-w@g@w)/2
    state=torch.einsum('i,ipj->pj',torch.tensor(w,device='cuda'),S.double().view(k,P,4))
    y=w@cash.cpu().numpy()+gain+end(state.float()).cpu().numpy()
    base=J[1].cpu().numpy()
    print(seed,'weights',w,'values',v,'mix',y.mean(),'dividend',gain.mean(),'terminal',y.mean()-w@v-gain.mean())
    print('vs s1 pct, se',100*(y-base).mean()/base.mean(),100*(y-base).std(ddof=1)/np.sqrt(P)/base.mean())
    np.savez(f'mix_{seed}.npz',w=w,G=g,J=J.cpu().numpy(),mix=y,bonus=gain)
if __name__=='__main__':
    gpu.HER=Sources()
    for s in (7,71,73): run(s)
