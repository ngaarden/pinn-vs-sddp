from gnk import *
from kpu import KjerneCPU
import gpuk
def t(n,k,lbl):
    sy=system(n,k);c=KjerneCPU(sy,k);kj=Kjerne(sy,k);g=Nett(sy,k,seed=1);G=torch.Generator('cuda').manual_seed(3);N=2048;z=torch.rand(N,n+2,device=dev,generator=G);z[:,1]-=.5;th=(g.th*.7).float();r=[]
    for ka in(1.,.4,0.):
        R=torch.empty(N,device=dev);kj('resK',N,N,ka,0,0,N,th,th,z,R,None);Rc=torch.empty(N);c('resK',N,N,sy.rho,ka,0,0,N,th.cpu(),th.cpu(),z.cpu(),Rc,None);d=(R.cpu()-Rc).abs();r.append('ka=%.1f maks %.0e median %.0e'%(ka,d.max(),d.median()))
    print(lbl,'kas' if k else 'par',n,' | '.join(r),flush=True)
v0=(HER/'vegg.h').read_text();s0=(HER/'sim.cu').read_text()
import pathlib
org=pathlib.Path.read_text
def lapp(fv,fs):
    def rd(p,*a,**k):
        s=org(p,*a,**k);return fv(s) if p.name=='vegg.h' else fs(s) if p.name=='sim.cu' else s
    pathlib.Path.read_text=rd
I=lambda s:s
lapp(lambda s:s.replace('FN R kjede_','__device__ __noinline__ static R kjede_'),I);t(8,True,'kjede noinline')
lapp(lambda s:s.replace('FN int fordel(','__device__ __noinline__ static int fordel('),I);t(8,True,'fordel noinline')
lapp(lambda s:s.replace('FN R kjede_','__device__ __noinline__ static R kjede_').replace('FN void inn_','__device__ __noinline__ static void inn_'),I);t(8,True,'kjede+inn noinline')
lapp(I,lambda s:s.replace('_Pragma("nounroll")',''));t(8,True,'uten nounroll')
