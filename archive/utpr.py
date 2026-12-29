"""Utproeving av treningsskjema paa valideringsfroe 7, mot gammelt nett (nett/). """
from traingpu import *
n=int(sys.argv[1]);ref=f'nett/net_{n}_w28_s0K.npy';g=GN(n);T=[last(n,ref)];nm=['ref K']
for spec in sys.argv[2:]:
    kw=eval('dict('+spec+')');sd=kw.pop('seed',0);sek=kw.pop('sek');o,i=tren(n,sd,sek,**kw);print(spec,{k:(round(v,3) if v>1e-2 else '%.1e'%v) for k,v in i.items()},flush=True)
    for k,v in o.items(): T.append(v);nm.append(spec+' @'+str(k))
t0=time.time();D=DommerT(n).run(T,g);print('dom %.0fs'%(time.time()-t0))
for a,d in zip(nm,D): print('  %-60s %+.3f (%.3f)'%(a,*pct(d,D[0])))
