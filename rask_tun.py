"""Tuner 7-parameter-korreksjonen paa froe 7 for en kuttfil og sammenligner med PINN paa kontrollfroe. python rask_tun.py n fil tunetfil_SDDPjl|- nett,nett froe"""
import os,sys,json
KA='kask' in sys.argv[2]
if KA: from kaskade import *; D=DomK
import sddpgpu as SG
from sddpgpu import *
if not KA: D=Dom
n=int(sys.argv[1]);ku=SG.Kutt(sys.argv[2],n);pf=Path('resultater')/('tun_'+Path(sys.argv[2]).stem+'.json');t0=time.time();st=json.load(open('tunedR_%d.json'%(8 if n==8 else 4)))['mean']
if pf.exists(): r=json.load(open(pf))
else: r=SG.tun(ku,gen=int(os.environ.get('GEN',5)),K=24,P=256,years=int(os.environ.get('TY',10)),start=st if not KA else [.5,.98,.04,0,.03,0,.85]);json.dump(r,open(pf,'w'))
print('tunet %.0fs, gevinst paa froe 7 %+.3f %%'%(time.time()-t0,r['gevinst_val']),np.round(r['mean'],3),flush=True)
nt=[f for f in sys.argv[4].split(',') if f];T=[last(n,f) if not KA else torch.tensor(np.load(f),device=dev) for f in nt];pol=[ku.pol(torch.tensor([SG.RAA,r['mean']]))];nm=[Path(sys.argv[2]).stem+' raa','  tunet']
if sys.argv[3]!='-': a,b=sys.argv[3].split(',');pol.append(SG.Kutt(a,n).pol(torch.tensor([SG.RAA,json.load(open(b))['mean']]) if b!='x' else torch.tensor([SG.RAA])));nm+=[Path(a).stem+' raa']+(['  tunet'] if b!='x' else [])
g=GN(n) if not KA else GNK(n);t0=time.time()
for fr in map(int,sys.argv[5].split(',')):
    d,p=D(n).flere(pol,ths=T,g=g,P=int(os.environ.get('P',1024)),years=int(os.environ.get('Y',15)),seed=fr);b=d[1];print('froe %d (%.0fs), alt mot rask SDDP tunet:'%(fr,time.time()-t0))
    for a,v in zip(nm+[Path(f).stem for f in nt],list(d)+list(p)): print('   %-46s %+.3f (%.3f) %%'%(a,*pct(v,b)),flush=True)
