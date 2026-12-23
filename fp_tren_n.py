"""PINN for parallelle magasiner med lik forbitappingsregel, samme oppskrift som i natt. Fem froe. """
from fp_gnk import *
assert os.environ.get('FP_FRI')=='1'
for a in sys.argv[1:]:
    n,d,fs=a.split(',');n,d=int(n),int(d);kw=eval('dict('+json.load(open(f'natt/slutt/tren_par{n}_P_s0.json'))['kw']+')');sy=fpsys(n,False,d);w=dict(kw);w.update(maks=4,sek=60);tren(sy,False,0,**w)
    if d>1: kw['sek']*=2
    for sd in range(int(fs)): o,i,g=tren(sy,False,sd,**kw);np.save(f'nett/fpr/P{n}_d{d}_s{sd}.npy',o['slutt'].cpu().numpy());print('par n=%d d=%d s%d %.0f s, %d steg, mse %.1e'%(n,d,sd,i['tid'],i['it'],i['mse']),flush=True)
