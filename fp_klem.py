"""Hva koster det aa holde vannverdien konstant utenfor +-g standardavvik i den lange faktoren, slik et 3-noders gitter gjoer? PINN mot seg selv."""
import sys;src=open('fp_gpuk.py',encoding='utf8').read();g=float(sys.argv[2])
open('fp_gpuk_klem.py','w',encoding='utf8').write(src.replace("f('XM_',[1.8]+[6*q for q in sys_.sd[1:]])","f('XM_',[1.8]+[%r*q for q in sys_.sd[1:]])"%g));assert "%r*q"%g in open('fp_gpuk_klem.py').read()
from fp_gpuk_klem import *
kn=sys.argv[1];k=kn=='kas';sy=fpsys(4,k,2);D=Dommer(sy,k);t=20 if k else 10
o=D.run([('nett',torch.stack([torch.tensor(np.load(f'nett/fp/{kn}4_d2_t{t}_s{s}.npy'),device='cuda').float() for s in(0,1,2)]))],P=2048,seed=53,LA=1)[0];np.save(f'natt/fp/klem_{kn}_{g}.npy',o.cpu().numpy());r=np.load(f'natt/fp/klem_{kn}_6.0.npy');d=(o.cpu().numpy()-r).mean(0);print(kn,'klem',g,'verdi %.4f endring %+.4f %% se %.4f'%(o.mean(),100*d.mean()/r.mean(),100*d.std()/2048**.5/r.mean()))
