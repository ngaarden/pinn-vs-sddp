"""Ny dommer mot gammel (torch, DommerT) paa SAMME tilfeldige tall, parallelle magasiner."""
from gpuk import *
import sddpgpu as SG
from sddpgpu import *
R='../storage-floquet-perf/results/sddpjl/';n=int(sys.argv[1]);P=512;Y=int(sys.argv[2]);sy=system(n,False)
par=json.load(open(f'tunedR_{n}.json'))['mean'];f=R+f'model_head_n{n}_K5_E8_long_it3000.json';nets=['nett/net_%d_w28_s0K.npy'%n,'nett/net_%d_w28_s0G5s.npy'%n]
ku=SG.Kutt(f,n);g=GN(n);T=[last(n,q) for q in nets];d,p=Dom(n).flere([ku.pol(torch.tensor([SG.RAA,par]))],ths=T,g=g,P=P,years=Y,seed=7);gml=list(d)+list(p)
gen=torch.Generator('cuda').manual_seed(7);Zf=lambda j:torch.stack([torch.randn(P,n+1,device='cuda',generator=gen).T for _ in range(j)]).contiguous()
D=Dommer(sy,False);k=KuttG(f,sy);pol=[('kutt',k,k.par([SG.RAA,par])),('nett',torch.stack([t.float() for t in T]))];r=D.run(pol,P=P,years=Y,Zf=Zf);ny=[v for q in r for v in q]
for a,b,nm in zip(gml,ny,['kutt raa','kutt tunet']+nets): print('%-28s gammel %.5f ny %.5f  parvis avvik %+.5f (%.5f) %%'%(nm,a.mean(),b.mean(),*pct(b,a)))
print('mot tunet SDDP: gammel %+.4f ny %+.4f'%(pct(gml[2],gml[1])[0],pct(ny[2],ny[1])[0]))
D.run(pol,P=1024,years=1,seed=7);torch.cuda.synchronize();t=time.perf_counter();D.run(pol,P=1024,years=40,seed=7);torch.cuda.synchronize();print('40 aar, 1024 baner, 4 policyer: %.2fs'%(time.perf_counter()-t))
