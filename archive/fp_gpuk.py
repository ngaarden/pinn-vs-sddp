"""Egne CUDA-kjerner via NVRTC (foelger med torch) + systemdefinisjoner for parallelle magasiner og kaskade, og felles dommer."""
import cpu,os,sys,math,json,time,ctypes as ct,numpy as np,dataclasses,glob
if os.environ.get('CUDA_VISIBLE_DEVICES')=='': os.environ.pop('CUDA_VISIBLE_DEVICES')
import torch
from pathlib import Path
HER=Path(__file__).resolve().parent;(HER/'ptx').mkdir(exist_ok=True)
import floquet.system as FS
torch.set_grad_enabled(False)
_gml=FS.make_system
def system(n,kask,beta=None):
    """kask: vassdrag a 4 magasiner. Forbitapping/flom koster eb/2 b^2 med eb=eps/2, likt i simulator, HJB og SDDP. beta: (fjell,kyst) for sterkere fallhoeyde."""
    s=_gml(n,True)
    if kask:
        cum=[]
        for i in range(n): cum.append(s.w[i]+(cum[i-1] if i%4 else 0))
        T=sum(cum);w=[v/T for v in s.w];cum=[v/T for v in cum];s=dataclasses.replace(s,w=w,ubar=[(3. if k=='mountain' else 2.)*c for k,c in zip(s.kind,cum)],eps=[.2/c for c in cum],nu=[.12*v for v in w])
    if beta: s=dataclasses.replace(s,head=[beta[0] if k=='mountain' else beta[1] for k in s.kind])
    return s
class Brems:
    """Stoeydemping: natt/brems.txt (0-1) er stoerste andel av tiden GPU-en faar jobbe. Pausene trekkes fra i treningsklokka."""
    pause=0.;t=0.;b=1.;g=1.;tt=0.;nv=None
    @classmethod
    def les(c):
        try: c.g=float((HER/'natt/brems.txt').read_text())
        except Exception: c.g=.5
        c.t=time.perf_counter();c.varme()
    @classmethod
    def temp(c):
        if c.nv is None:
            c.nv=ct.WinDLL('nvml.dll');c.nv.nvmlInit_v2();c.h=ct.c_void_p();c.nv.nvmlDeviceGetHandleByIndex_v2(0,ct.byref(c.h))
        v=ct.c_uint(0);r=c.nv.nvmlDeviceGetTemperature(c.h,0,ct.byref(v));return v.value if r==0 else 99
    @classmethod
    def varme(c):
        """Temperaturstyring: full kvote under 72 grader, lineaert ned mot 5 % av kvoten ved 78 (viftekurven ble endret 23.12). Gjelder bare naar bremsen er paa (brems.txt < 1)."""
        c.tt=time.perf_counter();c.b=c.g if c.g>=1 else c.g*min(1.,max(.05,(78-c.temp())/6))
    @classmethod
    def pust(c):
        if c.b>=1: return
        torch.cuda.synchronize();a=time.perf_counter();j=a-c.t
        if a-c.tt>.5: c.varme()
        time.sleep(min(3.,j*(1-c.b)/c.b));c.t=time.perf_counter();c.pause+=c.t-a
    @classmethod
    def naa(c): return time.perf_counter()-c.pause
import typing
@dataclasses.dataclass
class SysF(FS.System):
    fac: typing.Any=()          # per faktor: (a, sigma, sesongamplitude, felles vekt, sonevekt)
    sone: typing.Any=()
    hk: typing.Any=()           # energi per vannmengde per kraftverk (tom = 1 overalt). Bare for ekte vassdrag
    vaer: typing.Any=None       # dict(harm: n x 8, v, tf, [w0,harm0,v0: det policyen ble laert med]): siste faktor er felles log-normal vaerfaktor
    @property
    def d(s): return len(s.fac)
    @property
    def sd(s): return [b*math.sqrt((1+c*c/2)/(2*a)) for a,b,c,_,_ in s.fac]
    @property
    def sdl(s): return (s.vaer or {}).get('sd0') or s.sd      # spredningen policyene ble LAERT med (modellfeiltester): skalering, klemming og kant hoerer til policyen, ikke til virkeligheten
    @property
    def xs(s): return [.35/q for q in s.sdl] if s.vaer else [1.]+[s.sd[0]/q for q in s.sd[1:]]      # skalering av x inn i nettet
    @property
    def xm(s): return [6*q for q in s.sdl[:-1]]+[4.5*s.sdl[-1]] if s.vaer else [1.8]+[6*q for q in s.sd[1:]]
FAK=[(12.,1.5,.4,1.,0.),(1.,.2*math.sqrt(2),0.,1.,0.),(6.,.15*math.sqrt(12),0.,0.,1.),(3.,.15*math.sqrt(6),0.,1.,0.),
     # 5-8 (bare for skaleringstest): standardavvik 0,10 hver, ulik hastighet, annenhver omraade/felles
     (2.,.1*math.sqrt(4),0.,0.,1.),(.5,.1*math.sqrt(1),0.,1.,0.),(12.,.1*math.sqrt(24),0.,0.,1.),(24.,.1*math.sqrt(48),0.,1.,0.)]
def fpsys(n,kask,d=1,fac=None):
    """kort pris, langt nivaa, omraadeforskjell, brensel/CO2. Paa kaskade n=4 er det bare en sone: x3 virker da som en felles faktor."""
    b=os.environ.get('FP_BETA');s=system(n,kask,tuple(map(float,b.split(','))) if b else None);z=[(1. if (i//4)%2==0 else -1.) if kask else (1. if i<n//2 else -1.) for i in range(n)];return SysF(**{f.name:getattr(s,f.name) for f in dataclasses.fields(s)},fac=tuple(fac or FAK[:d]),sone=tuple(z))
def _err(r,h): 
    if r: raise RuntimeError('%s feil %d'%(h,r))
class Kjerne:
    """Kompilerer sim.cu for ett system; kaller kjernene paa torch-tensorer."""
    _c={};bare_kilde=False
    def __init__(s,sys_,kask,HW=28,DEP=3,GEO=0):
        s.a=(sys_,kask,HW,DEP,GEO);s.m={};s.fn={}
    def modul(s,mo):
        sys_,kask,HW,DEP,GEO=s.a
        n=sys_.n
        if not s.bare_kilde: torch.cuda.init();torch.zeros(1,device='cuda');s.nv=ct.WinDLL('nvcuda.dll');rt=ct.WinDLL(glob.glob(os.path.dirname(torch.__file__)+'/lib/nvrtc64_120_0.dll')[0])
        L=4 if kask else 1
        f=lambda nm,v:'__device__ static const float %s[%d]={%s};'%(nm,len(v),','.join('%.9ef'%x for x in v));C=sys_.C;yk=[sum(C[i-i%L:i+1]) for i in range(n)]
        hd='\n'.join([f('w_',sys_.w),f('C_',C),f('amp_',sys_.amp),f('pk_',sys_.peak),f('ub_',sys_.ubar),f('eps_',sys_.eps),f('eb_',[.5*e for e in sys_.eps]),f('nu_',sys_.nu),f('be_',sys_.head),f('YK_',yk),f('ZN_',sys_.sone)]+[f(nm,v) for nm,v in zip(('AK_','SB_','SA_','PC_','PZ_'),zip(*sys_.fac))]+[f('XSK_',sys_.xs),f('XM_',sys_.xm)]).replace('__device__ static const','__constant__ static')
        hd=''.join('#define %s %s\n'%kv for kv in dict(NN=n,ND=sys_.d,LEN=L,FRI=int(bool(kask) or bool(os.environ.get('FP_FRI'))),HW=HW,DEP=DEP,GEO=GEO,MODUL=mo,MUA='%.9ef'%sys_.mu_amp,SGB='%.9ef'%sys_.sigma_bar,SGA='%.9ef'%sys_.sigma_amp,GAM='%.9ef'%sys_.gamma,AA='%.9ef'%sys_.a,RHO='%.17e'%sys_.rho,RHO_F='%.9ef'%sys_.rho).items())+hd+'\n'
        if os.environ.get('FP_EKS'): hd+='#define EKSTRA 1\n'+f('XE_',[float(os.environ['FP_EKS'])*q for q in sys_.sdl]).replace('__device__ static const','__constant__ static')+'\n'
        kl=(HER/'fp_sim.cu').read_text()
        if len(sys_.hk):                          # ekte vassdrag: h_i = HK_i (1+be_i (S_i-1/2)), startregel skalert med energien nedstroems, ev. historisk tilsig
            kum=[sum(sys_.hk[j] for j in range(i,(i//L+1)*L)) for i in range(n)];hd+='\n'.join([f('HK_',sys_.hk),f('KH_',kum)]).replace('__device__ static const','__constant__ static')+'\n'
            for x_,y_,m_ in(('=1+be_[i]*(','=HK_[i]*(1-.5f*be_[i])+HK_[i]*be_[i]*(.5f+',6),('W[i]=.5f*(LEN-i%LEN)-(S[i]-.5f)','W[i]=KH_[i]*(.6f-.6f*(S[i]-.5f))',1)): assert kl.count(x_)==m_,(x_,kl.count(x_));kl=kl.replace(x_,y_)
            if os.environ.get('HISTQ'): hd+='#define HIST 1\n'       # Z[ND+i] er (q_hist-q)/w: dagens tilsig er kjent og vannbalansen eksakt
        if sys_.vaer:
            v=sys_.vaer;hd+=('#define YEXP %.9ef\n'%v['yexp'] if v.get('yexp') else '')+'#define VAER 1\n#define VK_ %.9ef\n#define TF_ %.9ef\n'%(v['v']/2,v.get('tf',0.))+f('SN_',[q for h_ in v['harm'] for q in h_]).replace('__device__ static const','__constant__ static')+'\n';assert all(q==0 for q in sys_.nu) and len(v['harm'])==n and len(v['harm'][0])==8
            if 'w0' in v: hd+='#define YPOL 1\n#define VK0_ %.9ef\n#define XM0_ %.9ef\n'%(v['v0']/2,4.5*math.sqrt(v['v0']))+f('W0_',v['w0']).replace('__device__ static const','__constant__ static')+'\n'+f('SN0_',[q for h_ in v['harm'] for q in h_]).replace('__device__ static const','__constant__ static')+'\n'
        if os.environ.get('VANN'):                # vannregnskap (diagnose): gratis vann naar stoeyen klipper ved tomt, tapt ved fullt, i energi nedstroems. 1 gratis, 2 tapt, 4 gratis vann betales til dagens pris
            hk_=sys_.hk or [1.]*n;hd+=f('KV_',[sum(hk_[j] for j in range(i,(i//L+1)*L)) for i in range(n)]).replace('__device__ static const','__constant__ static')+'\n';x_='S[i]=s<0?0:(s>1?1:s);}\n}';assert kl.count(x_)==1
            kl=kl.replace(x_,'gv+=s<0?-s*C_[i]*KV_[i]/dt:0;tv+=s>1?(s-1)*C_[i]*KV_[i]/dt:0;S[i]=s<0?0:(s>1?1:s);}\n  fl='+('tv' if os.environ['VANN']=='2' else 'gv')+';'+('r-=gv*P;' if os.environ['VANN']=='4' else '')+'\n}').replace('float U=0,c=0;fl=0;','float U=0,c=0,gv=0,tv=0;fl=0;')
            assert 'gv=0' in kl
        src=(hd+kl.replace('#include "fp_vegg.h"',(HER/'fp_vegg.h').read_text())).encode()
        if s.bare_kilde: return src.decode()
        import hashlib;pf=HER/'ptx'/(hashlib.md5(src).hexdigest()+'.ptx')
        if not pf.exists():
            pr=ct.c_void_p();_err(rt.nvrtcCreateProgram(ct.byref(pr),src,b'sim.cu',0,None,None),'create');op=[b'--gpu-architecture=compute_75',b'--use_fast_math',b'-w'];r=rt.nvrtcCompileProgram(pr,len(op),(ct.c_char_p*len(op))(*op))
            if r: z=ct.c_size_t();rt.nvrtcGetProgramLogSize(pr,ct.byref(z));b=ct.create_string_buffer(z.value);rt.nvrtcGetProgramLog(pr,b);raise RuntimeError(b.value.decode()[:3000])
            z=ct.c_size_t();rt.nvrtcGetPTXSize(pr,ct.byref(z));b=ct.create_string_buffer(z.value);rt.nvrtcGetPTX(pr,b);pf.write_bytes(b.raw)
        M=ct.c_void_p();_err(s.nv.cuModuleLoadData(ct.byref(M),pf.read_bytes()),'load');return M
    def __call__(s,navn,N,*a,blk=128):
        if navn not in s.fn:
            mo=int(navn=='resK')
            if mo not in s.m: s.m[mo]=s.modul(mo)
            h=ct.c_void_p();_err(s.nv.cuModuleGetFunction(ct.byref(h),s.m[mo],navn.encode()),'fn '+navn);s.fn[navn]=h
        v=[]
        for x in a:
            if x is None: v.append(ct.c_void_p(0))
            elif torch.is_tensor(x): assert x.is_contiguous();v.append(ct.c_void_p(x.data_ptr()))
            elif isinstance(x,int): v.append(ct.c_int(x))
            else: v.append(ct.c_float(x))
        p=(ct.c_void_p*len(v))(*[ct.cast(ct.pointer(x),ct.c_void_p) for x in v]);_err(s.nv.cuLaunchKernel(s.fn[navn],(N+blk-1)//blk,1,1,blk,1,1,0,None,p,None),'launch '+navn)
class KuttG:
    """Kuttfil (SDDP.jl- eller C++-format) paa GPU."""
    def __init__(s,fil,sy):
        import floquet.sddp as F
        d=json.load(open(fil)) if not isinstance(fil,dict) else fil;s.K=max(o['m'] for o in d['nodes'])+1;niv=d['niv'];s.W=max(o['w'] for o in d['nodes'])+1;s.sek,s.it,s.bound=d['seconds'],d['iterations'],d['bound'];n=sy.n;s.J=max(len(o['a']) for o in d['nodes']);A=np.zeros((s.W*s.K,s.J),'f4');B=np.zeros((s.W*s.K,s.J,n),'f4');Jn=np.zeros(s.W*s.K,'i4');s.niva=[0.]*(s.W*s.K)
        for o in d['nodes']:
            i=o['w']*s.K+o['m'];m=len(o['a']);Jn[i]=m
            if m: a=np.array(o['a']);A[i,:m]=a-a.min();s.niva[i]=float(a.min());B[i,:m]=o['b']
        s.Kt=s.K;s.K=sum(L<<(4*k) for k,L in enumerate(niv));xg=np.array(d['xg'],'f4');T=lambda v,t='f4':torch.tensor(np.ascontiguousarray(v,t),device='cuda');s.arr=(T(A),T(B),T(Jn,'i4'),T(xg),T(1/(math.exp(-sy.rho/s.W)*np.array(sy.C))));s.n=n
    def par(s,X): return utvid(X,s.n)
def utvid(X,n):
        """X (K,7): tint,c,th_fjell,th_kyst,hi_fjell,hi_kyst,knekk  eller (K,2+3n) direkte"""
        X=np.atleast_2d(np.asarray(X,float));c=np.arange(n)%2==1
        if X.shape[1]==7: X=np.concatenate([X[:,[0,6]],np.repeat(X[:,1:2],n,1),np.where(c,X[:,3:4],X[:,2:3]),np.where(c,X[:,5:6],X[:,4:5])],1)
        elif X.shape[1]!=2+3*n:                                 # kaskade: tint,knekk,c, th[4], hi[4]
            assert X.shape[1]==11;X=np.concatenate([X[:,:2],np.repeat(X[:,2:3],n,1),np.tile(X[:,3:7],(1,n//4)),np.tile(X[:,7:11],(1,n//4))],1)
        return torch.tensor(X,dtype=torch.float32,device='cuda')
def medkorr(th,X,n):
    """nettparametre (P,) eller (K,P) + korreksjon X (K,7|11) -> (K,P+2+3n) for policy 'nettk'"""
    c=utvid(X,n);th=th.float().reshape(-1,th.shape[-1]);k=max(len(c),len(th));return torch.cat([th.expand(k,-1),c.expand(k,-1)],1).contiguous()
class Dommer:
    """40 aar, dt=.01, S=.5, x=0, felles tilfeldige tall for alle policyer. Policy: ('nett',(K,P)-tensor) | ('kutt',KuttG,par) | ('heur',)"""
    def __init__(s,sy,kask,**k): s.sy,s.kask,s.k=sy,kask,k;s.kj={}
    def kjerne(s,HW=28,DEP=3,GEO=0):
        if (HW,DEP,GEO) not in s.kj: s.kj[HW,DEP,GEO]=Kjerne(s.sy,s.kask,HW,DEP,GEO)
        return s.kj[HW,DEP,GEO]
    def run(s,pol,P=1024,years=40,seed=7,my=100,Zf=None,LA=0):
        """LA: antall fremsynspass, likt for alle policyer, eller liste per policy"""
        assert seed not in(99,101,103) or (seed!=99 and os.environ.get('LAAST_SLUTTEST')=='ja'),'laast testfroe';n=s.sy.n;gen=torch.Generator('cuda').manual_seed(seed);st=[]
        for p in pol:
            K=len(p[1]) if p[0] in('nett','nettk') else len(p[2]) if p[0]=='kutt' else 1;st.append([torch.full((K*P,n),.5,device='cuda'),torch.zeros(K*P,s.sy.d,device='cuda'),torch.zeros(K*P,device='cuda',dtype=torch.float64),torch.zeros(K*P,device='cuda',dtype=torch.float64),K])
        Brems.les();ch=20;tot=years*my;b=128      # stoeyen trekkes ALLTID i blokker paa 20 steg, ellers gir samme froe andre baner naar bremsen er paa (rettet 23.12)
        for j0 in range(0,tot,ch):
            jn=min(ch,tot-j0);Z=Zf(jn) if Zf else torch.randn(jn,n+s.sy.d,P,device='cuda',generator=gen)
            Z0,jN,j00,bl=Z,jn,j0,20 if Brems.b>=1 else 10      # bl settes en gang per blokk, bremsen kan endre seg underveis
            for u in range(0,jN,bl):          # med brems: kortere kjernekall, samme tall
                j0=j00+u;jn=min(bl,jN-u);Z=Z0[u:u+jn].contiguous()
                for p,(S,x,D,F,K),la in zip(pol,st,LA if isinstance(LA,(list,tuple)) else [LA]*len(pol)):
                    if p[0] in('nett','nettk'): kj=s.kjerne(**(p[2] if len(p)>2 else {}));kj('simK',K*P,la,K,P,j0,jn,my,0 if p[0]=='nett' else 3,p[1].shape[1],p[1],None,None,None,None,None,0,0,0,Z,S,x,D,F)
                    elif p[0]=='kutt': k=p[1];A,B,Jn,xs,sc=k.arr;s.kjerne()('simK',K*P,la,K,P,j0,jn,my,1,p[2].shape[1],p[2],A,B,Jn,xs,sc,k.K,k.W,k.J,Z,S,x,D,F)
                    else: s.kjerne()('simK',K*P,la,K,P,j0,jn,my,2,0,Z,None,None,None,None,None,0,0,0,Z,S,x,D,F)
                if Brems.b<1: Brems.pust()
                elif j00%(5*ch)==0: torch.cuda.synchronize()
        s.slutt=[(S,x,K) for S,x,_,_,K in st]                 # sluttilstander, til verdien av vannet som er igjen (hale.py)
        s.flom=[F.view(K,P).mean(1)/years for _,_,_,F,K in st];return [D.view(K,P) for _,_,D,_,K in st]
def pct(d,b): g=d-b;return 100*float(g.mean()/b.mean()),100*float(g.std()/len(g)**.5/b.mean())
