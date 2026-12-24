"""Eksporterer Sira-Kvina-ukemodellen til sddpjl_ev.jl og loeser den samme med vaar SDDP. python sddpjl_ev.py 3x1x3 sek"""
import cpu,sys,json,numpy as np
from ev import modell,ev_sy
import ev_sddp as SC
niv=tuple(map(int,sys.argv[1].split('x')));D=modell(ev_sy(),niv,52,4);f=lambda v:v.tolist() if isinstance(v,np.ndarray) else v
json.dump({k:f(v) for k,v in D.items()},open('natt/ev/modell_%s.json'%sys.argv[1],'w'))
SC.lag(D,2000,M=48,lagre='kutt/ev/jl_%s_%%s.npz'%sys.argv[1],maks=float(sys.argv[2]))
