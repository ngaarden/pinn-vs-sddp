"""Re-evaluate mixed actions and water balance, no Gram identity."""
import mix_economics as m
from mix_economics import np,torch,gpu,Dommer,ev_sy
class Audit(m.Sources):
    def read_text(self):
        s=super().read_text().replace('rec[2*NN]=U;', '''rec[2*NN]=U;
        for(int i=0;i<NN;i++){rec[9+i]=S[i]; rec[13+i]=q[i];rec[17+i]=P+dp[i];}''').replace('*(2*NN+1));','*25);')
        start=s.index('FN void frem_')
        end=s.index('FN void verdi_',start)
        return s[:start]+s[start:end].replace(';S[i]=s<0?0:(s>1?1:s);}', ';S[i]=s<0?0:(s>1?1:s); if(rec)rec[21+i]=S[i];}')+s[end:]
gpu.HER=Audit()
sy=ev_sy()
D=Dommer(sy,True)
kj=D.kjerne()
w=np.load('mix_weights.npy')
net=torch.tensor(np.stack([np.load(f'nett/ev/t60_w28dir_s{i}.npy') for i in range(5)]),device='cuda').float()
P=128
buf=torch.empty(20,5,P,25,device='cuda')
stats=[]
counts=np.zeros(4096,dtype=np.int64)
def watch(name,N,la,K,p,j,m,*args):
    kj(name,N,la,K,p,j,m,*args,buf)
    a=buf[:m].cpu().numpy().astype(float)
    y=np.einsum('i,tijk->tjk',w,a)
    u,b,S,q,price,S1=np.split(y[:,:,[*range(8),*range(9,25)]],6,axis=-1)
    o=u+b
    flow=np.roll(o,1,axis=-1)-o
    flow[:,:,0]=-o[:,:,0]
    def revenue(u,b):
        e=sy.hk*u
        return (price*e-.5*sy.eps_array*(u*u+.5*b*b)).sum(-1)-.5*sy.gamma*e.sum(-1)**2
    individual=np.stack([revenue(a[:,i,:,:4],a[:,i,:,4:8]) for i in range(5)])
    diff=a[:,:,:,:9]-a[:,1:2,:,:9]
    costs=np.r_[sy.eps,sy.eps_array/2,sy.gamma]
    bonus=.5*((w@np.moveaxis(diff**2,1,-2)-np.einsum('i,tijk->tjk',w,diff)**2)*costs).sum(-1)
    # Local derivative for the pilot winner, not for the mixed controls.
    r=a[:,1]
    u0=r[:,:,:4]
    s0=r[:,:,21:25]
    tol=1e-5
    locked=np.concatenate([(u0<tol)|(u0>np.array(sy.ubar)-tol),r[:,:,4:8]<tol,
                           (s0<tol)|(s0>1-tol)],axis=-1)
    counts[:]+=np.bincount((locked@(1<<np.arange(12))).ravel(),minlength=4096)
    stats.append([abs(S+(q+flow)/365/sy.C-S1).max(),max(0,-u.min(),-b.min(),(u-sy.ubar).max()),
                  abs(revenue(u,b)-np.einsum('i,itj->tj',w,individual)-bonus).max()])
sy.eps_array=np.array(sy.eps)
D.kjerne=lambda **kw:watch
D.run([('nett',net)],P=P,years=2,seed=7,my=365,LA=1)
print('max storage residual, action violation, revenue identity error',np.max(stats,axis=0))
assert np.max(stats)<1e-5

B=np.eye(4)-np.eye(4,k=-1)
A=np.hstack([B,B])
H=np.diag(np.r_[sy.eps,sy.eps_array/2])
H[:4,:4]+=sy.gamma*np.outer(sy.hk,sy.hk)
L=np.linalg.inv(np.linalg.cholesky(H).T)
R=np.vstack([np.eye(8),A])
M=np.zeros((4,4))
for i in np.flatnonzero(counts):
    rows=R[(i&(1<<np.arange(12)))!=0]@L
    F=A@L@(np.eye(8)-np.linalg.pinv(rows)@rows)
    M+=counts[i]*(F@F.T)/counts.sum()
print('pilot active frequencies',((np.arange(4096)[:,None]>>np.arange(12))%2).T@counts/counts.sum())
print('active metric',M)
print('eigen',np.linalg.eigh(M))
np.savez('mix_metric.npz',M=M,counts=counts)
