"""Uten fallhoeyde (FP_BETA=0,0): kaldstart-PINN, d=1 og 2, parallell og kaskade."""
from fp_gnk import *
S=dict(N0=4096,N1=6144,lslutt=1e-5,tau=.3)
for kn in sys.argv[1:]:
    k=kn=='kas';sek=20 if k else 10
    for d in(1,2):
        sy=fpsys(4,k,d);assert max(map(abs,sy.head))==0;w=dict(S);w.update(maks=4,sek=60);tren(sy,k,0,**w)
        for sd in(0,1):
            o,i,g=tren(sy,k,sd,sek=sek,**S);np.save(f'nett/fp0/{kn}4_d{d}_s{sd}.npy',o['slutt'].cpu().numpy());print(kn,d,sd,i['it'],'%.1e'%i['mse'],flush=True)
