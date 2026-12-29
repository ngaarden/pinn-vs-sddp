"""Rask vurdering paa froe 7 (tuningfroet): python ev_prov.py "nettmoenster;.." [kutt..]   ett tall per policy, raa og med ulike fremsyn"""
from ev import *
import re
t0=time.time();sy=ev_sy();D=Dommer(sy,True);A=int(os.environ.get('AAR','10'));P=int(os.environ.get('P','512'));RAA=[0,.85,1]+[0]*8;pol=[('heur',)];nm=['startregel'];LA=[1]
for m in [q for q in sys.argv[1].split(';') if q]:
    fs=sorted(glob.glob(m));th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in fs]);HW=int(re.search(r'_w(\d+)',fs[0])[1])
    for la in(1,): pol.append(('nett',th,dict(HW=HW,GEO=int('g60' in m))));nm.append(m+' LA%d'%la);LA.append(la)
for f in sys.argv[2:]:
    c=KuttZ(f,sy)
    for la in(1,-3): pol.append(('kutt',c,c.par([RAA])));nm.append('%s (%d sv %.0f s) LA%d'%(os.path.basename(f),c.it,c.sek,la));LA.append(la)
o=D.run(pol,P=P,years=A,seed=int(os.environ.get('FROE','7')),my=365,LA=LA);ref=max((q for q in o),key=lambda q:float(q.mean())).mean(0)
for a,v in zip(nm,o): print('%-44s %.5f  %s'%(a,v.mean(),[round(pct(x,ref)[0],3) for x in v]))
print('se',round(pct(o[-1].mean(0),ref)[1],4),'%.0f s'%(time.time()-t0))
