"""Trener kaldstart-PINN med ulike tidsbudsjett (uavhengige kjoeringer, all tid teller). python pareto_pinn.py n froe,froe sek,sek,..."""
from traingpu import *
import json
n=int(sys.argv[1]);tren(n,99999,1.5);f=f'resultater/pareto_pinn_n{n}{"" if dev=="cuda" else "_cpu"}.npz';o=dict(np.load(f)) if os.path.exists(f) else {};m=f[:-1]+'.json';M=json.load(open(m)) if os.path.exists(m) else {}
for sek in map(float,sys.argv[3].split(',')):
    for sd in map(int,sys.argv[2].split(',')):
        a,i=tren(n,sd,sek);k=f'{sek:g}s_f{sd}';o[k]=a['slutt'].cpu().numpy();M[k]=i
    print(n,sek,i,flush=True)
np.savez(f,**o);json.dump(M,open(m,'w'),indent=1)
