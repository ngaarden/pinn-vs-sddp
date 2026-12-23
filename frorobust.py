"""Paalitelighet: mange treningsfroe ved kort budsjett. Teller nett som feiler. python frorobust.py n sek antall [navn=verdi]"""
from traingpu import *
import json
n,sek,A=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);kw={a.split('=')[0]:eval(a.split('=')[1]) for a in sys.argv[4:]};tren(n,99999,1.5);T=[last(n,f'nett/net_{n}_w28_s0K.npy')] if os.path.exists(f'nett/net_{n}_w28_s0K.npy') else [];k0=len(T)
T+=[tren(n,100+s,sek,**kw)[0]['slutt'] for s in range(A)];g=GN(n);D=DommerT(n).run(T,g,P=1024,seed=31);b=D[0] if k0 else D.mean(0);v=np.array([pct(d,b)[0] for d in D[k0:]])
print('n',n,'%gs'%sek,kw,'mot',('gammelt nett' if k0 else 'snitt'),'median %+.4f min %+.4f maks %+.4f  feilet(<-0.05): %d av %d'%(np.median(v),v.min(),v.max(),(v<-.05).sum(),A));json.dump(dict(n=n,sek=sek,kw=str(kw),verdier=v.tolist()),open(f'resultater/robust_n{n}_{sek:g}s.json','w'))
