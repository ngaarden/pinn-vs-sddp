import os,sys;sys.path.insert(0,'.')
from ev import *
import fp_kpu
sy=ev_sy();g=Nett(sy,True,28,3,0,1);g.ka=0.;gen=torch.Generator().manual_seed(1);z=torch.cat([torch.rand(4096,1,generator=gen),.3*torch.randn(4096,3,generator=gen),torch.rand(4096,4,generator=gen)],1);JT=torch.empty(g.P,4096);t=time.time();[g.res(g.th,z,JT) for _ in range(5)];t=time.time()-t;R=g.res(g.th,z,JT);fl=Flokk(g,1024,gen,dt=1/365);fl.steg(20);print('kjerner',cpu.NT,'R %.8f JT %.8f S %.8f, %.0f ms per kall'%(float(R.double().pow(2).sum()),float(JT.double().pow(2).sum()),float(fl.S.double().sum()),t*200))
