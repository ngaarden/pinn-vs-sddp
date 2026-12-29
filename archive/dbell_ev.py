"""Diskret Bellman paa Sira-Kvina (dagssteg). python dbell_ev.py "nett" sek   -> prefiks b_. Bare froe 7"""
from ev import *
from dbell import *
from hale import *
sy=ev_sy();h=1/MY;sek=float(sys.argv[2]);kw=dict(N=8192,tau=.01,lmin=1e-5,vakt=2.);kw.update(eval('dict('+os.environ.get('DK','')+')'));D=Dommer(sy,True);ny=[];gm=[];fs=sorted(glob.glob(sys.argv[1]))[:int(os.environ.get('ANT','5'))]
for f in fs:
    g=Nett(sy,True,28,3,0,0);g.th=torch.tensor(np.load(f),device='cuda').double();gm.append(g.th.float());it,H=finpuss(g,sek,h,LA=1,seed=int(f[-5]),**kw);ny.append(g.th.float());q=Path(f);np.save(q.with_name('b_'+q.name),g.th.cpu().numpy());print('%s %d steg, tap %.2e -> %.2e, tilbakerullinger %d'%(q.name,it,np.mean(H[:5]),np.mean(H[-20:]),g.rull),flush=True)
VP=pinn_v(sy,True,fs[0]);o=medhale(D,D.run([('nett',torch.stack(gm)),('nett',torch.stack(ny))],P=512,years=20,seed=7,my=MY,LA=[1,1]),20,VP);r=o[0].mean(0);print('froe 7: etter mot foer %+.4f %% (se %.4f), per nett %s'%(*pct(o[1].mean(0),r),[round(pct(a,b)[0],4) for a,b in zip(o[1],o[0])]),flush=True)
