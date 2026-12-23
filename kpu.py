"""CPU-utgave av kjernene i sim.cu (samme kildekode, g++ -O3 AVX2). DEV=cpu i gnk.py bruker denne. Traader = antall kjerner i CORES."""
import cpu,os,sys,math,ctypes as ct,numpy as np,subprocess,hashlib,torch
from pathlib import Path
HER=Path(__file__).resolve().parent
STUB='''#include <cmath>
#include <cstring>
#define __device__
#define __global__
#define __noinline__
#define __restrict__ __restrict
struct I3{int x;};static thread_local I3 blockIdx,threadIdx;static const I3 blockDim={1};
'''
SLUTT0='''
#define X_ extern "C" __declspec(dllexport) void
X_ c_fordelK(int N,const float*t,const float*x,const float*S,const float*W,float*o,float*u){for(int k=0;k<N;k++){threadIdx.x=k;fordelK(N,t,x,S,W,o,u);}}
X_ c_flokkK(int N,int ns,float dt,float ka,int ank,const float*v,const float*v0,const float*Z,float*t,float*x,float*S){for(int k=0;k<N;k++){threadIdx.x=k;flokkK(N,ns,dt,ka,ank,v,v0,Z,t,x,S);}}
X_ c_simK(int LA,int npol,int P,int j0,int jn,int my,int ty,int npar,const float*par,const float*A,const float*B,const int*Jn,const float*xs,const float*sc,int Kp,int Wk,int Jx,const float*Z,float*S,float*x,double*D,double*F){
 for(int k=0;k<P*npol;k++){threadIdx.x=k;simK(LA,npol,P,j0,jn,my,ty,npar,par,A,B,Jn,xs,sc,Kp,Wk,Jx,Z,S,x,D,F);}}
'''
SLUTT1='''
#define X_ extern "C" __declspec(dllexport) void
static const int PT=NI*HW+HW+(DEP-1)*(HW*HW+HW)+HW+1;
X_ c_resK(int N,float rh,float ka,int ank,int off,int NT,const float*v,const float*v0,const float*z,float*R,float*JT){const int B=32;static float buf[PT*32];
 for(int a=0;a<N;a+=B){int m=N-a<B?N-a:B;for(int k=0;k<m;k++){threadIdx.x=k;resK(m,rh,ka,ank,0,B,v,v0,z+(long long)a*(NN+2),R+a,JT?buf:nullptr);}if(JT)for(int p=0;p<PT;p++)memcpy(JT+(long long)p*NT+off+a,buf+p*B,4*m);}}
'''
class KjerneCPU:
    def __init__(s,sys_,kask,HW=28,DEP=3,GEO=0): s.a=(sys_,kask,HW,DEP,GEO);s.m={}
    def modul(s,mo):
        sys_,kask,HW,DEP,GEO=s.a;n=sys_.n;L=4 if kask else 1;C=sys_.C;yk=[sum(C[i-i%L:i+1]) for i in range(n)];f=lambda nm,v:'static const float %s[%d]={%s};'%(nm,n,','.join('%.9ef'%x for x in v))
        hd=''.join('#define %s %s\n'%kv for kv in dict(NN=n,LEN=L,FRI=int(kask),HW=HW,DEP=DEP,GEO=GEO,MODUL=mo,MUA='%.9ef'%sys_.mu_amp,SGB='%.9ef'%sys_.sigma_bar,SGA='%.9ef'%sys_.sigma_amp,GAM='%.9ef'%sys_.gamma,AA='%.9ef'%sys_.a,RHO='%.17e'%sys_.rho,RHO_F='%.9ef'%sys_.rho).items())
        hd+='\n'.join([f('w_',sys_.w),f('C_',C),f('amp_',sys_.amp),f('pk_',sys_.peak),f('ub_',sys_.ubar),f('eps_',sys_.eps),f('eb_',[.5*e for e in sys_.eps]),f('nu_',sys_.nu),f('be_',sys_.head),f('YK_',yk)])+'\n'
        src=STUB+hd+(HER/'sim.cu').read_text().replace('#include "vegg.h"',(HER/'vegg.h').read_text())+(SLUTT1 if mo else SLUTT0);h=hashlib.md5(src.encode()).hexdigest();d=HER/'ptx'/(h+'.dll')
        if not d.exists():
            c=HER/'ptx'/(h+'.cpp');c.write_text(src);r=subprocess.run(['g++','-O3','-march=native','-ffast-math','-funroll-loops','-w','-shared','-static','-o',str(d),str(c)],capture_output=True,text=True)
            if r.returncode: raise RuntimeError(r.stderr[:3000])
        return ct.CDLL(str(d))
    def __call__(s,navn,N,*a,blk=0):
        mo=int(navn=='resK')
        if mo not in s.m: s.m[mo]=s.modul(mo)
        v=[]
        for x in a:
            if x is None: v.append(ct.c_void_p(0))
            elif torch.is_tensor(x): assert x.is_contiguous();v.append(ct.c_void_p(x.data_ptr()))
            elif isinstance(x,int): v.append(ct.c_int(x))
            else: v.append(ct.c_float(x))
        getattr(s.m[mo],'c_'+navn)(*v)
