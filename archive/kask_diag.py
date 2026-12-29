from kaskade import *
n=4;g=GNK(n);y=g.y;gen=torch.Generator(dev).manual_seed(1)
g.th=torch.tensor(np.load('nett/kask_4_s0_15.npy'),device=dev);fl=FlokkK(y,24576,gen);fl.steg(lambda t,x,S:tanh_net_W(g.un(g.th),y,t,x,S),200)
z,m=batch(fl,8192,gen);R,V=g.fwd(g.th,z);print('rms vegg %.1e fri %.1e'%(float(R[:m].pow(2).mean()**.5),float(R[m:].pow(2).mean()**.5)))
S=z[m:,2:];W=g.gV[m:,1:]/y.C;print('kvantiler S',[[round(float(v),2) for v in S[:,i].quantile(torch.tensor([.05,.5,.95],device=dev))] for i in range(n)]);print('W',[[round(float(v),2) for v in W[:,i].quantile(torch.tensor([.05,.5,.95],device=dev))] for i in range(n)])
def dtest(z,lab):                      # numerisk mot analytisk retningsderivert
    R,J=g.rj(g.th,z);d=torch.randn(g.P,device=dev,generator=gen).double();d*=1e-2/d.norm();num=(g.res(g.th+d,z)-g.res(g.th-d,z))/2;an=J@d.float();e=(num-an).abs();print(lab,'derivert: rel feil %.3f'%float((num-an).norm()/num.norm()))
dtest(z[:m],'vegg');dtest(z[m:],'fri')
import time
q=y.q(z[:,0])
for nm,f in [('allok',lambda:g.fys(z,g.gV)),('fwd',lambda:g.fwd(g.th,z)),('rj',lambda:g.rj(g.th,z)),('flokk2',lambda:fl.steg(lambda t,x,S:S,2)),('step',lambda:g.step(z))]:
    g.fwd(g.th,z);synk();t=time.perf_counter();[f() for _ in range(5)];synk();print(nm,'%.1f ms'%((time.perf_counter()-t)*200))
