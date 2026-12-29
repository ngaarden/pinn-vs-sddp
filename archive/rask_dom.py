"""Felles simulering (veggregel, felles tilfeldige tall): rask SDDP mot SDDP.jl. python rask_dom.py n froe fil ...  (foerste fil er referanse). Raa kutt, og med korreksjonen som er tunet for SDDP.jl."""
import os,sys,json
if '_kask_' in ' '.join(sys.argv) or os.environ.get('KASK'): from kaskade import *; D=DomK
else: import sddpgpu as SG; from sddpgpu import *; D=Dom
import sddpgpu as SG
n,fr=int(sys.argv[1]),int(sys.argv[2]);P,Y=int(os.environ.get('P',2048)),int(os.environ.get('Y',20));fs=sys.argv[3:];par=[SG.RAA]
if not os.environ.get('KASK'): t=json.load(open(f'tunedR_{n}.json'));par.append(t['mean'])
else: par.append([.5,1,.08,0,.05,0,.85])
ks=[SG.Kutt(f,n) for f in fs];t0=time.time();d,_=D(n).flere([k.pol(torch.tensor(par)) for k in ks],P=P,years=Y,seed=fr);d=d.view(len(fs),2,-1)
print('n=%d froe %d, %d baner %d aar (%.0fs); referanse %s'%(n,fr,P,Y,time.time()-t0,Path(fs[0]).name))
for f,k,v in zip(fs,ks,d): print('  %-42s %6.1fs  grense/V0 %.3f  raa %+.3f (%.3f) %%   korrigert %+.3f (%.3f) %%'%(Path(f).name[-42:],k.sek,k.bound,*pct(v[0],d[0,0]),*pct(v[1],d[0,1])))
