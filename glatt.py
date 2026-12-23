"""Ekstra hjelp til SDDP utover de 7 parameterne: myk minimum over kuttene (glatte vannverdier). Velges paa froe 7. python glatt.py n P moenster"""
from tun_alle import *
import copy
n,P0,m=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];T=json.load(open(f));p=finn(m)[-1];k=os.path.basename(p);par=torch.tensor([T[k]['mean']]);J=Dom(n);pol=[];ta=[0.,3e-5,1e-4,3e-4,1e-3,3e-3,1e-2]
for a in ta: ku=Kutt(p,n);ku.tau=a;pol.append(ku.pol(par))
d,_=J.flere(pol,P=P0,years=30,seed=7);v=[pct(x,d[0]) for x in d];print(k,'froe 7:',' '.join('tau=%g %+.4f(%.4f)'%(a,*q) for a,q in zip(ta,v)));b=int(np.argmax([q[0] for q in v]));ku=Kutt(p,n);ku.tau=ta[b];r=tun(ku,gen=4,P=256,years=25,start=T[k]['mean'],sd=[.25,.025,.03,.02,.08,.08,.03])
k0=Kutt(p,n);g=GN(n);D=[J.flere([k0.pol(par),ku.pol(torch.tensor([r['mean']]))],[last(n,f'nett/net_{n}_w28_s0K.npy')] if n<16 else [],g,P=1024,seed=s) for s in(31,37,47)];a=torch.cat([torch.cat(x) for x in D],1)
o=dict(kutt=k,tau=ta[b],par=r['mean'],glattet_mot_tunet=pct(a[1],a[0]),pinn_mot_glattet=pct(a[2],a[1]),pinn_mot_tunet=pct(a[2],a[0]));print(o);json.dump(o,open(f'resultater/glatt_{k}','w'),indent=1)
