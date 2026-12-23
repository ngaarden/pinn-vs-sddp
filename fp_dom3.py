"""Endelig dom, lik regel. Full SDDP-tuning paa froe 7, start fra nattens optimum OG standardstart, beste velges paa froe 7. Kontroll paa nye froe 61 og 67.  python fp_dom3.py n d kuttfil nettmoenster"""
from fp_gpuk import *
import re
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));assert os.environ.get('FP_FRI')=='1' and os.environ.get('FP_EKS')=='3'
n,d,fil,mo=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4];t0=time.time();sy=fpsys(n,False,d);D=Dommer(sy,False);fs=sorted(glob.glob(mo));th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in fs]);c=KuttG(fil,sy)
g,K,P=((14,64,1024) if n<=8 else (8,40,1024) if n==16 else (6,32,1024));old=json.load(open(f'natt/tun_par_n{n}_K5_W52_250.json'))['par'];r=[tun(D,c,False,gen=g,K=K,P=P,start=old)]
if n<=16 and d<=2: r.append(tun(D,c,False,gen=g,K=K,P=P))
b=max(r,key=lambda q:q['verdi']);t1=time.time()-t0;ut=[];pol=[('kutt',c,c.par([b['par'],[0,1,0,0,0,0,.85]])),('nett',th)]
for sd in(61,67): o=D.run(pol,P=4096 if n<=8 else 2048,seed=sd,LA=1);ref=o[0][0];ut.append(dict(froe=sd,ref=float(ref.mean()),utunet=pct(o[0][1],ref)[0],nett=[pct(v,ref) for v in o[1]],snitt=pct(o[1].mean(0),ref)))
print('n=%d d=%d SDDP %d sveip %.0f s, tuning %s froe 7 (%.0f s) | '%(n,d,c.it,c.sek,['%.4f'%q['verdi'] for q in r],t1)+' || '.join('froe %d: snitt %+.4f (se %.4f) verste %+.4f, utunet %+.3f'%(u['froe'],*u['snitt'],min(x[0] for x in u['nett']),u['utunet']) for u in ut)+' | %.0f s'%(time.time()-t0),flush=True)
json.dump(dict(n=n,d=d,fil=fil,it=c.it,sek=c.sek,tun=r,dom=ut,nett=fs),open(f'natt/fp/endelig_n{n}_d{d}_{Path(fil).stem.split("_")[-1]}.json','w'))
