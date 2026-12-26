"""Dom av kaskadenett mot tunet SDDP. Ingen tuning. python v2/experiments/kas_dom_v2.py merke n d froe,froe baner parfil "navn=moenster" ["navn=moenster+korr"] ..
parfil: v1 sin lagrede tuning (kas_n16_d*_fin.json, par_n32_frys.json) eller v2/results/par_*.json. SDDP med best froe 7-verdi er referanse. Alle faar samme stoey og samme V paa restvannet.
KI95 per nett: 1,96 SE over baner (parvis). KI95 for metoden: t med K-1 frihetsgrader over treningsfroe, i kvadrat sammen med banestoeyen."""
import sys,os;sys.path.insert(0,'v2')
from adjungert_kas import *
from scipy.stats import t as tf
me,n,d,FR,P,pf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),[int(q) for q in sys.argv[4].split(',')],int(sys.argv[5]),sys.argv[6];sy=fpsys(n,True,d);D=Dommer(sy,True);p=json.load(open(pf));t0=time.time();ov=lambda f:f if os.path.exists(f) else str(V1/f)
if 'sddp' in p: b=max(p['sddp'],key=lambda q:q['tunet7']);fil,la,par=b['fil'],b['LA'],b['par'];KR={k:v['korr'] for k,v in p['nett'].items()}
else: S={k:v for k,v in p.items() if k.startswith('SDDP')};k=max(S,key=lambda q:S[q]['tunet7']);fil,la,par='kutt/evk/%s.npz'%k.split()[1],1,S[k]['par'];KR={m:v['par'] for m,v in p.items() if m.startswith('nett')}
c=(KuttZ if fil.endswith('npz') else KuttG)(ov(fil),sy);VS=sddp_v(c,sy);pol,nm,fl=[('kutt',c,torch.cat([c.par([par]),c.par([[0,.85,1]+[0]*8])]))],['SDDP'],[None];LA=[la]
for a in sys.argv[7:]:
    navn,m=a.split('=',1);kr=m.endswith('+korr');m=m.removesuffix('+korr');f=sorted(glob.glob(m));assert f,m;th=torch.stack([torch.tensor(np.load(q),device='cuda').float() for q in f]).contiguous();pol.append(('nettk',medkorr(th,KR[m],n)) if kr else ('nett',th));nm.append(navn);fl.append(f);LA.append(1)
VP=pinn_v(sy,True,fl[-1][0]);ut=dict(n=n,d=d,baner=P,sddp=dict(fil=fil,sek=c.sek,sveip=c.it,LA=la),nett=dict(zip(nm[1:],fl[1:])),froe={});raa={};print('n=%d, %d faktorer. SDDP %s %.0f s, %d sveip, LA %d'%(n,d,os.path.basename(fil),c.sek,c.it,la),flush=True)
ki=lambda x:1.96*float(x.std(ddof=1))/len(x)**.5
def samlet(X):
    """X (K,P) paret differanse i %: snitt, KI-halvbredde"""
    K=len(X);s=X.mean(1);b=float(X.mean(0).std(ddof=1))/X.shape[1]**.5;return float(s.mean()),((tf.ppf(.975,K-1)*float(s.std(ddof=1))/K**.5)**2+(1.96*b)**2)**.5 if K>1 else 1.96*b
for sd in FR:
    o0=D.run(pol,P=P,years=40,seed=sd,my=100,LA=LA);oP=medhale(D,o0,40,VP);o=medhale(D,o0,40,VS);ref=o[0][0];e=dict(sddp=float(ref.mean()),utunet=pct(o[0][1],ref)[0]);ut['froe'][sd]=e;print('froe %d: SDDP %.4f, utunet %+.4f %%'%(sd,ref.mean(),e['utunet']))
    for a,v,vP in zip(nm[1:],o[1:],oP[1:]):
        X=(100*(v-ref)/ref.mean()).cpu().numpy();raa.setdefault(a,[]).append(X);s,h=samlet(X);al=[[float(x.mean()),ki(x)] for x in X];e[a]=dict(snitt=s,ki=h,alle=al,PINNhale=pct(vP.mean(0),oP[0][0])[0]);print('  %-26s %+.4f [%+.4f, %+.4f] | per nett %s | PINN-hale %+.4f'%(a,s,s-h,s+h,' '.join('%+.4f+-%.4f'%tuple(q) for q in al),e[a]['PINNhale']),flush=True)
e=ut['samlet']={};print('samlet over froe %s'%FR)
for a,q in raa.items(): X=np.concatenate(q,1);s,h=samlet(X);al=[[float(x.mean()),ki(x)] for x in X];e[a]=dict(snitt=s,ki=h,alle=al);print('  %-26s %+.4f [%+.4f, %+.4f] | per nett %s'%(a,s,s-h,s+h,' '.join('%+.4f+-%.4f'%tuple(z) for z in al)))
json.dump(ut,open('v2/results/kasdom_%s.json'%me,'w'),indent=1);np.savez_compressed('v2/results/kasdom_%s.npz'%me,**{a:np.concatenate(q,1).astype('f4') for a,q in raa.items()});print('%.0f s'%(time.time()-t0))
