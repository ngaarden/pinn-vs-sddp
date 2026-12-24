"""Hvor tunge er halene i normallikningene? python .. n d nett"""
import sys;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];A=Adj(n,d);th=torch.tensor(np.load(fil),device='cuda').double();g=torch.Generator('cuda').manual_seed(3);b=A.baner(th,30500,P=512,years=6);u=A.utvalg(b,20000,g);M,K,Sa=A.metrikk(th,u);q=torch.randn(A.P,1,device='cuda',generator=g);kv=torch.tensor([.5,.9,.99,.999,1.],device='cuda')
v=lambda x:' '.join('%.3g'%y for y in torch.quantile(x.float().flatten()[:8000000],kv))
JJ=[];gj=[]
for i in range(0,20000,1000): s=slice(i,i+1000);J=A.Jf(th.float(),{a:c[s] for a,c in u.items()},K[s],Sa[s]);JJ.append(torch.einsum('nik,nij,njk->n',J,M[s],J));gj.append(torch.einsum('ni,nij,nj->n',u['g'][s],M[s],u['g'][s]))
JJ,gj=torch.cat(JJ),torch.cat(gj);print('kvantiler 50/90/99/99,9/maks');print(' |K| radsum ',v(K.abs().sum(2).amax(1)));print(' |M| maks   ',v(M.abs().amax((1,2))));print(' |g|        ',v(u['g'].abs()));print(' tr J`MJ    ',v(JJ));print(' g`Mg       ',v(gj))
for a,x in (('J`MJ',JJ),('g`Mg',gj)): s=x.sort(descending=True)[0];print(' andel av summen fra de 0,1 %% / 1 %% stoerste, %s: %.2f / %.2f'%(a,float(s[:20].sum()/s.sum()),float(s[:200].sum()/s.sum())))
print(' minste egenverdi av M (kvantiler)',v(torch.linalg.eigvalsh(M[:4000].cpu())[:,0].cuda()*-1))
