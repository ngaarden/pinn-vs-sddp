"""Linux-/Maxwell-lag for v1-koden. v1-filene er frosne og skrevet for Windows; her tilpasses bare lasting og bygging, ingen matematikk.
Importer denne FOERST. Arbeidsmappen settes til repo-roten."""
import os,sys,ctypes as ct,glob,types,subprocess
from pathlib import Path
ROT=Path(__file__).resolve().parent.parent;V2=ROT/'v2'
os.chdir(ROT)
for p in (str(V2),str(ROT)):
    if p in sys.path: sys.path.remove(p)
sys.path[:0]=[str(ROT),str(V2)]
os.environ.setdefault('FP_FRI','1');os.environ.setdefault('FP_EKS','3');os.environ.setdefault('CORES','0F')
assert not any(os.getenv(k) for k in ('HISTQ','VANN','YEXP','LAAST_SLUTTEST'))
try: import jax
except ModuleNotFoundError:            # cpu.py setter bare et JAX-flagg; Sira-Kvina-stien bruker ikke JAX
    j=types.ModuleType('jax');j.config=types.SimpleNamespace(update=lambda *a:None);sys.modules['jax']=j
if os.name!='nt':
    ARK=os.environ.get('CUARK','compute_52').encode()
    class _Rt:
        """NVRTC med GPU-arkitekturen til dette kortet (v1 ber om compute_75)"""
        def __init__(s,l): s.l=l
        def __getattr__(s,n):
            f=getattr(s.l,n)
            if n!='nvrtcCompileProgram': return f
            def g(pr,k,op): v=[b'--gpu-architecture='+ARK if o.startswith(b'--gpu-architecture') else o for o in op];return f(pr,len(v),(ct.c_char_p*len(v))(*v))
            return g
    def _nvrtc():
        import torch
        return glob.glob(str(Path(torch.__file__).parent.parent/'nvidia/cuda_nvrtc/lib/libnvrtc.so.12'))[0]
    def WinDLL(navn,*a,**k):
        b=os.path.basename(str(navn)).lower()
        if b=='nvcuda.dll': return ct.CDLL('libcuda.so.1')
        if b=='nvml.dll': return ct.CDLL('libnvidia-ml.so.1')
        if b.startswith('nvrtc64'): return _Rt(ct.CDLL(_nvrtc()))
        raise OSError(navn)
    ct.WinDLL=WinDLL
    _g=glob.glob
    def _glob(p,*a,**k): return ['nvrtc64_120_0.dll'] if str(p).endswith('nvrtc64_120_0.dll') else _g(p,*a,**k)
    glob.glob=_glob
    import bygg
    def dll(navn):
        f=V2/'bygg'/navn.replace('.dll','.so');k=ROT/bygg.KILDE[navn]
        if not f.exists() or f.stat().st_mtime<k.stat().st_mtime: subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-w','-shared','-fPIC','-D__declspec(x)=','-o',str(f),str(k)],check=True)
        return str(f)
    bygg.dll=dll
