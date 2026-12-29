"""Samlet parvis test paa kontrollfroe 31,37,47: alle SDDP-sjekkpunkter (raa og tunet) og alle PINN-budsjett, samme baner. python pareto.py n P [nett-moenster]"""
from sddpgpu import *
n,P0=int(sys.argv[1]),int(sys.argv[2]);T=json.load(open('resultater/tun_sddp.json'));T={k:v for k,v in T.items() if v['n']==n};J=Dom(n);g=GN(n);pols=[];nm=[];inf=[]
for k,v in T.items(): ku=Kutt(v['fil'],n);pols.append(ku.pol(torch.tensor([RAA,v['mean']])));nm+=[k[:-5]+' raa',k[:-5]+' tunet'];inf+=[dict(K=v['K'],W=v['W'],it=v['it'],sek=v['sek'],tunet=b) for b in(0,1)]
th=[];tn=[]
for f,h in((f'resultater/pareto_pinn_n{n}.npz','GPU'),(f'resultater/pareto_pinn_n{n}_cpu.npz','CPU1')):
    if os.path.exists(f):
        for k,v in np.load(f).items(): th.append(torch.tensor(v,device=dev));tn.append(f'PINN {h} {k}');inf.append(dict(pinn=h,sek=float(k.split('s_')[0]),froe=int(k.split('_f')[1])))
for s in((0,1) if n<16 else ()): th.append(last(n,f'nett/net_{n}_w28_s{s}K.npy'));tn.append(f'PINN gammel kode s{s}');inf.append(dict(pinn='gammel CPU1',sek=270 if n==4 else 330,froe=s))
D=[]
for s in(31,37,47): t0=time.time();a,b=J.flere(pols,th,g,P=P0,seed=s);D.append(torch.cat([a,b]).cpu().numpy());print('froe',s,'%.0fs'%(time.time()-t0),flush=True)
d=np.concatenate(D,1);nm+=tn;ks=[i for i,x in enumerate(inf) if x.get('tunet')];b=max(ks,key=lambda i:d[i].mean());print('sterkeste SDDP:',nm[b]);R=[]
for i,m in enumerate(nm): q=pct2=(100*(d[i]-d[b]).mean()/d[b].mean(),100*(d[i]-d[b]).std(ddof=1)/d.shape[1]**.5/d[b].mean());R.append(dict(navn=m,**inf[i],mot_sterkeste=q[0],se=q[1],per_froe=[100*(x[i]-x[b]).mean()/x[b].mean() for x in D]))
json.dump(dict(n=n,baner=int(d.shape[1]),froe=[31,37,47],sterkeste=nm[b],rader=R),open(f'resultater/pareto_n{n}.json','w'),indent=1)
for r in R:
    if 'pinn' not in r: print('%-46s %7.0fs %+.3f (%.3f)'%(r['navn'],r['sek'],r['mot_sterkeste'],r['se']))
for h in('GPU','CPU1','gammel CPU1'):
    for sek in sorted({r['sek'] for r in R if r.get('pinn')==h}): v=[r['mot_sterkeste'] for r in R if r.get('pinn')==h and r['sek']==sek];print('PINN %-12s %6.1fs  snitt %+.3f  min %+.3f maks %+.3f (%d froe)'%(h,sek,np.mean(v),min(v),max(v),len(v)))
