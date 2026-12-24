"""CPU-utgave av fp_sim.cu: SAMME kildekode, g++ -O3 AVX2, en eller flere kjerner etter CORES. DEV=cpu i fp_gnk.py bruker denne. Er samtidig en uavhengig kontroll av NVRTC-kompileringen."""
import hashlib,subprocess,ctypes as ct,torch,cpu
from concurrent.futures import ThreadPoolExecutor
NT_=cpu.NT;_ex=ThreadPoolExecutor(NT_) if NT_>1 else None      # flere kjerner: punktene deles i sammenhengende biter, ctypes slipper GIL. Samme tall som en kjerne
from fp_gpuk import Kjerne,HER
from kpu import STUB
S0='''
#define X_ extern "C" __declspec(dllexport) void
X_ c_flokkK(int a,int b,int N,int ns,float dt,float ka,int ank,const float*v,const float*v0,const float*Z,float*t,float*x,float*S){for(int k=a;k<b;k++){threadIdx.x=k;flokkK(N,ns,dt,ka,ank,v,v0,Z,t,x,S);}}
'''
S1='''
#define X_ extern "C" __declspec(dllexport) void
static const int PT=NI*HW+HW+(DEP-1)*(HW*HW+HW)+HW+1;
X_ c_resK(int N,float rh,float ka,int ank,int off,int NT,const float*v,const float*v0,const float*z,float*R,float*JT){const int B=32;static thread_local float buf[PT*32];
 for(int a=0;a<N;a+=B){int m=N-a<B?N-a:B;for(int k=0;k<m;k++){threadIdx.x=k;resK(m,rh,ka,ank,0,B,v,v0,z+(long long)a*(1+CH),R+a,JT?buf:nullptr);}if(JT)for(int p=0;p<PT;p++)memcpy(JT+(long long)p*NT+off+a,buf+p*B,4*m);}}
'''
class KjerneCPU(Kjerne):
    bare_kilde=True
    def modul(s,mo):
        src=STUB+'#define __constant__\n#define _Pragma(x)\n'+Kjerne.modul(s,mo)+(S1 if mo else S0);d=HER/'ptx'/(hashlib.md5(src.encode()).hexdigest()+'.dll')
        if not d.exists():
            c=d.with_suffix('.cpp');c.write_text(src,encoding='utf8');r=subprocess.run(['g++','-O3','-march=native','-ffast-math','-funroll-loops','-w','-shared','-static','-o',str(d),str(c)],capture_output=True,text=True)
            if r.returncode: raise RuntimeError(r.stderr[:3000])
        return ct.CDLL(str(d))
    def __call__(s,navn,N,*a,blk=0):
        mo=int(navn=='resK')
        if mo not in s.m: s.m[mo]=s.modul(mo)
        P=lambda x,o=0:ct.c_void_p(0) if x is None else ct.c_void_p(x.data_ptr()+4*o) if torch.is_tensor(x) else ct.c_int(x) if isinstance(x,int) else ct.c_float(x);f=getattr(s.m[mo],'c_'+navn);f.restype=None;h=32*max(1,-(-N//(32*NT_)));bit=[(a_,min(N,a_+h)) for a_ in range(0,N,h)]
        if mo: M,rh,ka,ank,off,NT,v,v0,z,R,JT=a;w=z.shape[1];kall=[lambda q=q:f(P(q[1]-q[0]),P(rh),P(ka),P(ank),P(off+q[0]),P(NT),P(v),P(v0),P(z,q[0]*w),P(R,q[0]),P(JT)) for q in bit]
        else: v_=[P(x) for x in a];kall=[lambda q=q:f(ct.c_int(q[0]),ct.c_int(q[1]),*v_) for q in bit]
        if _ex is None or len(kall)==1: [k() for k in kall]
        else: [r.result() for r in [_ex.submit(k) for k in kall]]
