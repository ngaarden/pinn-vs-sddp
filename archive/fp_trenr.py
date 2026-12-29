"""Parallell n=4 med forbitapping tillatt likt i alle ledd (FP_FRI=1). d som argumenter, 10 s, tre froe."""
from fp_gnk import *
assert os.environ.get('FP_FRI')=='1';S=dict(N0=4096,N1=6144,lslutt=1e-5,tau=.3)
for d in map(int,sys.argv[1:]):
    sy=fpsys(4,False,d);w=dict(S);w.update(maks=4,sek=60);tren(sy,False,0,**w)
    for sd in(0,1,2):
        o,i,g=tren(sy,False,sd,sek=10,**S);np.save(f'nett/fpr/par4_d{d}_t10_s{sd}.npy',o['slutt'].cpu().numpy());print('par fri d=%d s%d %d steg mse %.1e'%(d,sd,i['it'],i['mse']),flush=True)
