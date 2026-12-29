"""Er den lokale kopien (floquet/) lik originalen? python test_frittstaaende.py [mappe med storage-floquet-perf]  Uten mappe kontrolleres bare fingeravtrykket som ble laget mot originalen 23.12.2026."""
import sys,subprocess,hashlib,json,os
KODE='''
import sys,hashlib,dataclasses,math,json;sys.path.insert(0,sys.argv[1]);import os;os.environ['FLOQUET_DEVICE']='cpu'
import numpy as np,floquet.system as FS,floquet.sddp as F
assert os.path.normcase(os.path.abspath(FS.__file__)).startswith(os.path.normcase(os.path.abspath(sys.argv[1]))),FS.__file__
h=hashlib.sha256();ant=0
def inn(*a):
    global ant
    for x in a: h.update(np.asarray(x,float).tobytes());ant+=np.asarray(x).size
for n in (1,2,3,4,6,8,16,32):
    for hd in (False,True):
        s=FS.make_system(n,hd);d=dataclasses.asdict(s);h.update(json.dumps(d,sort_keys=True).encode());inn(s.C)
        if n<=8:
            for K in (2,5):
                for W in (52,100):
                    F.WEEKS=W;m=F.SDDP(s,K=K);inn(m.D,m.delta,m.C,m.ubar,m.eps,m.nu,m.beta,m.hmax,m.Pm,m.xs,[m.q(w) for w in range(W)],[[m.price(w,k) for k in range(K)] for w in range(W)])
for K in range(2,10):
    for a in (.5,1.,3.,12.,50.): inn(*F.rouwenhorst(K,math.exp(-a/52)))
print(h.hexdigest(),ant)
'''
FASIT='6d5370ec6dc1a89b0a1396a591a3c60bb130c987aa73b87ac4c315159872775d'
def hent(m): return subprocess.run([sys.executable,'-c',KODE,m],capture_output=True,text=True,check=True,cwd=os.path.dirname(os.path.abspath(__file__)) if m=='.' else m).stdout.split()
if __name__=='__main__':
    a=hent('.');print('lokal   ',*a)
    if len(sys.argv)>1: b=hent(os.path.abspath(sys.argv[1]));print('original',*b);assert a==b,'ULIK'
    assert a[0]==FASIT,'fingeravtrykket stemmer ikke';print('LIKT, bit for bit')
