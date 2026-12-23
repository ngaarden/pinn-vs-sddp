"""Ukemodell for SDDP.jl med kaskade. python eksport_kask.py n K"""
import sys,json
from pathlib import Path
import eksport as X, kaskade as KA
def lag(n,K,W=52):
    g=X.sysj.make_system;X.sysj.make_system=KA.kask;nm,d=X.lag(n,K,W);X.sysj.make_system=g
    nm=nm.replace('head','kask');d['name']=nm;d['up']=[i+1 for i in KA.opp(n)];(Path(__file__).parent/'julia/models'/(nm+'.json')).write_text(json.dumps(d));return nm
if __name__=='__main__': print(lag(int(sys.argv[1]),int(sys.argv[2])))
