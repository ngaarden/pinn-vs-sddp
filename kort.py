"""Kort parvis test: K=15 ved 2000 iterasjoner mot K=5 ved 2000/3000 og PINN, kontrollfroe 31,37,47."""
from sddpgpu import *
T=json.load(open('resultater/tun_sddp.json'));k=['model_head_n4_K5_E8_long_it3000.json','model_head_n4_K5_E8_long_it2000.json','model_head_n4_K15_W52_E8_it1500.json','model_head_n4_K15_W52_E8_it2000.json'];o=np.load('resultater/pareto_pinn_n4.npz');b=['5s','10s','20s'];th=[torch.tensor(o[f'{q}_f{s}'],device=dev) for q in b for s in range(5)]
J=Dom(4);g=GN(4);pol=[Kutt(T[a]['fil'],4).pol(torch.tensor([T[a]['mean']])) for a in k];D=[torch.cat(J.flere(pol,th,g,P=1024,seed=s)) for s in(31,37,47)];d=torch.cat(D,1);R={}
for i,a in enumerate(k): R[a]=dict(mot_K5_3000=pct(d[i],d[0]),per_froe=[pct(x[i],x[0])[0] for x in D],sek=T[a]['sek'])
for r,q in enumerate(b):
    for j,m in((0,'mot_K5_3000'),(3,'mot_K15_2000')): v=[pct(d[4+5*r+s],d[j])[0] for s in range(5)];R.setdefault('PINN '+q,{})[m]=dict(snitt=float(np.mean(v)),min=min(v),maks=max(v))
json.dump(R,open('resultater/kort_K15_2000.json','w'),indent=1)
for a,v in R.items(): print(a,v)
