import sys;sys.path.insert(0,'.')
from ev import *
import hashlib
o=[]
class K2(Kjerne): bare_kilde=True
for nm,sy in [('ev',ev_sy())]+[('kas%d_d%d'%(n,d),fpsys(n,True,d)) for n,d in((4,1),(4,3),(4,4),(8,1),(16,1),(16,3),(16,4),(32,1))]:
    for mo in (0,1):
        h=hashlib.md5(K2(sy,True).modul(mo).encode()).hexdigest();print(nm,mo,h,'finnes fra foer:',(HER/'ptx'/(h+'.ptx')).exists())
