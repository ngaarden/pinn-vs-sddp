"""Bygger Sira-Kvina-kuttene paa nytt med v1 sin uendrede SDDP. python v2/sddp_kjor.py niv sveip maks merke M seed [varm] [friske nstopp] [log]"""
import plattform,sys
import ev_sddp as SC
from ev import modell,ev_sy
a=sys.argv;niv=tuple(map(int,a[1].split('x')));kw=dict(M=int(a[5]),seed=int(a[6]))
if len(a)>7 and a[7]!='-': kw['varm']=a[7]
if len(a)>8: kw.update(friske=int(a[8]),nstopp=int(a[9]))
if len(a)>10: kw['log']=int(a[10])
SC.lag(modell(ev_sy(),niv,52,4),int(a[2]),lagre='v2/kutt/'+a[4]+'_%s.npz',maks=float(a[3]),ved=(25,60,125,200),**kw)
