"""Tid til kvalitet: SDDP-kutt etter 5..125 sveip (sluttkuttenes tuning, eller utunet hvis det er bedre) mot PINN, froe 37 og 47. Referanse: tunet SDDP etter 125 sveip. python npareto.py par|kas n"""
from ntun import *
kn,n=sys.argv[1],int(sys.argv[2]);k=kn=='kas';sy=system(n,k);D=Dommer(sy,k);m=f'{kn}_n{n}_K5_W52';t=json.load(open(f'natt/tun_{m}_125.json'))['par'];raa=[0,.85,1]+[0]*8 if k else [0,1,0,0,0,0,.85]
sv=[s for s in(5,8,12,18,25,40,60,90,125) if os.path.exists(f'kutt/{m}_{s}.json')];tid={}
p=HER/'natt'/f'en_kjerne_{m}.log'
if p.exists():
    for l in p.read_text(errors='ignore').splitlines():
        q=re.match(r'\s*sveip (\d+) ([\d.]+)s',l)
        if q: tid[int(q[1])]=float(q[2])
R={}
for sd in(37,47):
    V=[]
    for s in sv:
        ku=KuttG(f'kutt/{m}_{s}.json',sy);v=D.run([('kutt',ku,ku.par([t,raa]))],P=2048,seed=sd,LA=1)[0];V.append(v)
    B=V[-1][0]
    for s,v in zip(sv,V): R.setdefault(s,[]).append([pct(v[0],B)[0],pct(v[1],B)[0]])
ut=[]
for s in sv: a=np.array(R[s]).mean(0);ut.append(dict(sveip=s,sek_1kjerne=tid.get(s),tunet=a[0],raa=a[1]));print('%s sveip %3d  1 kjerne %s s  tunet %+.3f %%  utunet %+.3f %%'%(m,s,'%.0f'%tid[s] if s in tid else '-',a[0],a[1]),flush=True)
json.dump(ut,open(f'natt/slutt/pareto_{m}.json','w'))
