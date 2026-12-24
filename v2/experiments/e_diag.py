"""Hvor stor er F = dv+/dv, og hvor kommer variansen i g fra?"""
import sys;sys.path.insert(0,'v2')
from adjungert import *
th=torch.tensor(np.load(sys.argv[1]),device='cuda');b=baner(th,43000,P=512,years=5,M=3);F=b['F'];g=flersteg(b);f=F.reshape(-1,16)
q=torch.tensor([.001,.01,.1,.5,.9,.99,.999],device='cuda');k=torch.randint(len(f),(200000,),device='cuda')
for i in range(4): print('F%d%d kvantiler'%(i+1,i+1),[round(z,3) for z in torch.quantile(f[k,5*i],q).tolist()])
n=F.flatten(2).abs().amax(2);print('andel steg med maks|F|>1.05: %.4f, >2: %.4f, >5: %.5f'%tuple(float((n>z).float().mean()) for z in (1.05,2,5)))
print('|g| 50/99/99.9/maks per magasin',[[round(z,4) for z in torch.quantile(g[...,i].reshape(-1)[k].abs(),torch.tensor([.5,.99,.999,1.],device='cuda')).tolist()] for i in range(4)])
print('sd d',b['d'].std((0,1)).tolist(),'sd g',g.std((0,1)).tolist(),'sd g (frosset, kappa .97)',flersteg_frosset(b,.97).std((0,1)).tolist())
# er store F knyttet til knekk (ikke fysisk respons)? del paa om magasinet er naer grense i ettertilstanden
S1=b['S1'];nær=((S1<.01)|(S1>.99)).any(2);print('andel store F (>2) med magasin nær grense: %.3f (alle: %.3f)'%(float(nær[n>2].float().mean()),float(nær.float().mean())))
