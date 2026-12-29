"""Tuner SDDP-korreksjonen paa froe 7 (40 aar) med CEM og den raske dommeren. python ntun.py fil [...]  -> natt/tun_<fil>.json. Uten kaskade 7 parametre, kaskade 11 (egen verdi per plass i vassdraget)."""
from gpuk import *
import re
def sys_av(navn):
    m=re.match(r'(par|kas)_n(\d+)_K(\d+)_W(\d+)(?:_b([\d.]+)_([\d.]+))?',navn);k=m[1]=='kas';return system(int(m[2]),k,(float(m[5]),float(m[6])) if m[5] else None),k
RAA7=[0,1,0,0,0,0,.85];RAA11=[0,.85,1]+[0]*8
def tun(D,ku,kask,gen=14,K=64,P=1024,seed=7,years=40,log=False,start=None):
    raa=np.array(RAA11 if kask else RAA7,float)
    m=np.array([.5,.85,.98]+[.05]*4+[.03]*4) if kask else np.array([.45,.95,.09,-.02,.04,-.03,.85]);sd=np.array([.3,.05,.03]+[.05]*4+[.08]*4) if kask else np.array([.3,.03,.04,.04,.08,.1,.04]);kn=1 if kask else 6;rng=np.random.default_rng(0);best=(-1e9,None);r0=None
    if start is not None: m=np.array(start,float);sd=sd*.35
    for q in range(gen):
        X=m+sd*rng.normal(size=(K,len(m)));X[0]=m;X[1]=raa;X[:,kn]=X[:,kn].clip(.4,.97);X[:,0]=X[:,0].clip(-.2,1.3)
        if best[1] is not None: X[2]=best[1]
        v=D.run([('kutt',ku,ku.par(X))],P=P,years=years,seed=seed)[0].mean(1).cpu().numpy();r0=v[1];i=np.argsort(-v);best=max(best,(v[i[0]],X[i[0]].tolist()),key=lambda a:a[0]);e=i[:12];w=np.log(12.5)-np.log(np.arange(1,13));w/=w.sum();m2=w@X[e];sd=.35*sd+.65*np.sqrt(w@(X[e]-m)**2);m=m2
        if log: print('   gen %d best %+.4f snitt %+.4f'%(q,100*(v.max()/r0-1),100*(v[0]/r0-1)),flush=True)
    v=D.run([('kutt',ku,ku.par(np.array([m,best[1],raa])))],P=P,years=years,seed=seed)[0].mean(1).tolist();x=m.tolist() if v[0]>=v[1] else best[1];return dict(par=x,verdi=max(v[:2]),raa=v[2],gevinst=100*(max(v[:2])/v[2]-1))
def start_av(nm):
    """varm start fra naermeste ferdigtunede slektning (samme K/W med mindre n, ellers K5W52)"""
    k,n,K,W=re.match(r'(par|kas)_n(\d+)_K(\d+)_W(\d+)',nm).groups();c=[f'{k}_n{n}_K{K}_W{W}_125']+[f'{k}_n{a}_K{K}_W{W}_125' for a in (32,16,8,4) if a<int(n)]+[f'{k}_n{a}_K{b}_W52_125' for b in (9,5) for a in (32,16,8,4) if a<=int(n)]
    for a in c:
        p=HER/'natt'/f'tun_{a}.json'
        if p.exists() and a!=nm: return json.load(open(p))['par']
if __name__=='__main__':
    for f in sys.argv[1:]:
        nm=Path(f).stem;ut=HER/'natt'/f'tun_{nm}.json'
        if ut.exists(): continue
        t=time.time();sy,k=sys_av(nm);D=Dommer(sy,k);ku=KuttG(f,sy);st=start_av(nm);r=tun(D,ku,k,start=st,**(dict(gen=int(os.environ.get('GEN',7)),K=40) if st else {}));r['sek']=ku.sek;json.dump(r,open(ut,'w'));print('%-26s %6.0fs loest | froe 7: raa %.4f tunet %.4f (%+.3f %%) | tuning %.0fs %s'%(nm,ku.sek,r['raa'],r['verdi'],r['gevinst'],time.time()-t,np.round(r['par'],2)),flush=True)
