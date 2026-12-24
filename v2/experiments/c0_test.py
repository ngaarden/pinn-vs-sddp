"""Kontroll av adjungert-koden: Jacobi mot endelige differanser, fortegn paa skyggepriser, fart, og om residualen er mindre for bedre nett."""
import sys;sys.path.insert(0,'v2')
from adjungert import *
import time
th=torch.tensor(np.load('nett/ev/t60_w28dir_s1.npy'),device='cuda');t=time.time();b=baner(th,5000,P=512,years=5,M=3);torch.cuda.synchronize();print('baner+residual %.1f s'%(time.time()-t));t=time.time();g=flersteg(b);torch.cuda.synchronize();print('bakover %.1f s'%(time.time()-t))
gen=torch.Generator('cuda').manual_seed(1);u=utvalg(b,g,65536,gen);M=metrikk(th,u);n=64;v=th.float();J=jac(v,u['jd'][:n],u['x'][:n],u['S'][:n])
net=Nett(SY,True,28,3,0,0,dt=torch.float64);S=u['S'][:n].double();z=lambda S:torch.cat([(u['jd'][:n].double()/365)[:,None],u['x'][:n].double(),S],1)
e=torch.randn(len(th),device='cuda',dtype=torch.double)*th.abs().mean();W=lambda q:torch.stack([(net.V(q,z(S+1e-5*k))-net.V(q,z(S-1e-5*k)))/2e-5 for k in torch.eye(4,device='cuda').double()],1)/CC;fd=(W(th+1e-4*e)-W(th-1e-4*e))/2e-4;an=(J.double()@e);print('Jacobi rel. avvik %.1e'%float((fd-an).abs().max()/fd.abs().max()))
print('magasin ved grense',[round(float(((b['ac']>>i)&1).float().mean()),4) for i in range(4)],'middel |d|',b['d'].abs().mean((0,1)).tolist(),'middel |g|',g.abs().mean((0,1)).tolist())
ei=torch.linalg.eigvalsh(M[:20000].cpu());print('metrikk middel diag',M.diagonal(dim1=1,dim2=2).mean(0).tolist(),'minste egenverdi',float(ei.min()))
t=time.time();A,r=normal_lik(th,u,M);torch.cuda.synchronize();print('normallikning 65k punkter %.1f s'%(time.time()-t))
for f in ('nett/ev/t60_w28dir_s1.npy','nett/ev/t60_w28dir_s2.npy','nett/ev/t60_w28L_s1.npy','nett/ev/t60_w28cpu4_s0.npy'):
    th=torch.tensor(np.load(f),device='cuda');b=baner(th,5001,P=256,years=5);u=utvalg(b,flersteg(b),65536,gen);A,r=normal_lik(th,u,metrikk(th,u));s=loes_gn(A,r,1e-3);print('%-32s forventet gevinst (GN, lam 1e-3) %.5f %%'%(f,100*float(r@s-.5*s@A@s)/(20.035/12.64*1.0)))
