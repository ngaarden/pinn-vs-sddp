"""Maa importeres foerst: laaser prosessen til utvalgte kjerner (maks 4 totalt) og CPU-JAX i float64."""
import os,ctypes
MASK=int(os.environ.get('CORES','0F'),16); NT=bin(MASK).count('1')
if os.name=='nt':
    k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=ctypes.c_void_p
    k.SetProcessAffinityMask.argtypes=[ctypes.c_void_p,ctypes.c_size_t]
    assert k.SetProcessAffinityMask(k.GetCurrentProcess(),MASK)
for v in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','FLOQUET_THREADS'): os.environ[v]=str(NT)
os.environ.update(JAX_PLATFORMS='cpu',FLOQUET_DEVICE='cpu',CUDA_VISIBLE_DEVICES='')
import jax; jax.config.update('jax_enable_x64',True)
