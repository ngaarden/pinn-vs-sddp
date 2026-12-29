"""Diskret Bellman paa kaskade med d prisfaktorer. python dbell_fler.py n d "nett" sek   -> samme navn med prefiks b_. Bare froe 7 for sammenligningen foer/etter"""
from dbell import *
from hale import *
import re
n,d=int(sys.argv[1]),int(sys.argv[2]);sy=fpsys(n,True,d);h=1/100;sek=float(sys.argv[4]);kw=dict(N=6144);kw.update(eval('dict('+os.environ.get('DK','')+')'));D=Dommer(sy,True);ny=[];gm=[]
for f in sorted(glob.glob(sys.argv[3])):
    g=Nett(sy,True,28,3,0,0);g.th=torch.tensor(np.load(f),device='cuda').double();gm.append(g.th.float());it,H=finpuss(g,sek,h,LA=1,seed=int(f[-5]),log=int(os.environ.get('LOGG','0')),**kw);ny.append(g.th.float());q=Path(f);np.save(q.with_name('b_'+q.name),g.th.cpu().numpy());print('%s %d steg, tap %.2e -> %.2e, tilbakerullinger %d'%(q.name,it,np.mean(H[:5]),np.mean(H[-20:]),g.rull),flush=True)
VP=pinn_v(sy,True,sorted(glob.glob(sys.argv[3]))[0]);o=medhale(D,D.run([('nett',torch.stack(gm)),('nett',torch.stack(ny))],P=512,years=20,seed=7,my=100,LA=[1,1]),20,VP);r=o[0].mean(0);print('froe 7: etter mot foer %+.4f %% (se %.4f), per nett %s'%(*pct(o[1].mean(0),r),[round(pct(a,b)[0],4) for a,b in zip(o[1],o[0])]),flush=True)
