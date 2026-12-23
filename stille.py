"""Stille nattmodus for EGNE python-prosesser: faa kjerner og EcoQoS (lav klokke). python stille.py maske pid [pid..]"""
import sys,ctypes as ct
k=ct.WinDLL('kernel32',use_last_error=True);k.OpenProcess.restype=ct.c_void_p;k.SetProcessAffinityMask.argtypes=[ct.c_void_p,ct.c_size_t];k.SetProcessInformation.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_uint32];k.SetPriorityClass.argtypes=[ct.c_void_p,ct.c_uint32];k.GetCurrentProcess.restype=ct.c_void_p
class P(ct.Structure): _fields_=[('v',ct.c_uint32),('c',ct.c_uint32),('s',ct.c_uint32)]
def oko(h): p=P(1,1,1);return bool(k.SetProcessInformation(h,4,ct.byref(p),ct.sizeof(p))),bool(k.SetPriorityClass(h,0x4000))
if __name__=='__main__':
    for pid in sys.argv[2:]: h=k.OpenProcess(0x0200|0x0400,False,int(pid));print(pid,'maske',bool(k.SetProcessAffinityMask(h,int(sys.argv[1],16))),'eco/prioritet',oko(h))
