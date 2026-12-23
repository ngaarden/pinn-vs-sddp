from gnk import *
n,kask,geo=int(sys.argv[1]),bool(int(sys.argv[2])),int(sys.argv[3]);g=Nett(system(n,kask),kask,geo=geo)
t=time.time();g.kj.m[0]=g.kj.modul(0);a=time.time();g.kj.m[1]=g.kj.modul(1);print('n=%d k%d g%d: modul0 %.1fs modul1 %.1fs'%(n,kask,geo,a-t,time.time()-a),flush=True)
