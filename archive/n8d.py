import pathlib,sys
org=pathlib.Path.read_text;mo=sys.argv[1]
def fv(s):
    if 'i' in mo: s=s.replace('#define FNI __device__ __noinline__ static ','#define FNI __device__ static inline ')
    return s
def fs(s):
    if 'l' in mo: s=s.replace("fordel(hh,g,l_,m_,eps_,eb_,ub_,P,GAM,o,u);","float ee[NN],bb[NN],uu[NN];for(int i=0;i<NN;i++){ee[i]=eps_[i];bb[i]=eb_[i];uu[i]=ub_[i];}fordel(hh,g,l_,m_,ee,bb,uu,P,GAM,o,u);")
    return s
pathlib.Path.read_text=lambda p,*a,**k:(lambda s:fv(s) if p.name=='vegg.h' else fs(s) if p.name=='sim.cu' else s)(org(p,*a,**k))
import gpuk
if 'd' in mo:
    s=open('gpuk.py',encoding='utf8').read();s=s.replace(".replace('__device__ static const','__constant__ static')","");gpuk.__dict__['Kjerne'].modul=None;ns={'__file__':gpuk.__file__,'__name__':'gpuk'};exec(compile(s,'gpuk.py','exec'),ns);gpuk.Kjerne=ns['Kjerne']
from gnk import *
import gnk;gnk.Kjerne=gpuk.Kjerne;Kjerne=gpuk.Kjerne
from kpu import KjerneCPU
for n in (4,8,16):
    sy=system(n,True);c=KjerneCPU(sy,True);a=time.perf_counter();kj=Kjerne(sy,True);N=4096;G=torch.Generator('cuda').manual_seed(3);z=torch.rand(N,n+2,device=dev,generator=G);z[:,1]-=.5;z[:200,2]=1;z[200:400,1+n]=0;g=Nett.__new__(Nett)
    th=torch.tensor(np.load('nett/kas4_B_s0.npy'),device=dev).float() if n==4 else None
    if th is None: gg=Nett(sy,True,seed=1);th=(gg.th*1.).float();i=gg.sh[-1];th[-(i[1]+1):-1]*=.03
    P=len(th);JT=torch.empty(P,N,device=dev);r=[]
    for ka in(1.,.4,0.):
        R=torch.empty(N,device=dev);kj('resK',N,N,ka,0,0,N,th,th,z,R,JT);Rc=torch.empty(N);Jc=torch.empty(P,N);c('resK',N,N,ka,0,0,N,th.cpu(),th.cpu(),z.cpu(),Rc,Jc);d=(R.cpu()-Rc).abs();r.append('ka=%.1f R %.0e/%.0e J %.0e'%(ka,d.max(),d.median(),(JT.cpu()-Jc).norm()/Jc.norm()))
    torch.cuda.synchronize();t0=time.perf_counter()
    for _ in range(10): kj('resK',N,N,0.,0,0,N,th,th,z,R,JT)
    torch.cuda.synchronize();print(mo,n,' | '.join(r),'| %.2f ms, komp %.0f s'%(100*(time.perf_counter()-t0),0),flush=True)
