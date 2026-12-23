"""Absolutte verdier paa samme froe: alle kombinasjoner av (utunet/tunet SDDP, PINN) x veggregel. python absolutt.py n P aar froe merke"""
from train import *
from tuneR import P as tr
import judge
n,P0,Y,s=map(int,sys.argv[1:5]);tg=sys.argv[5];v=np.load(f'net_{tg}.npy')[0];g=GN(n,28,0,feat=True);L=[(jnp.asarray(a),jnp.asarray(b)) for a,b in g.layers(jnp.asarray(v))]
ps=jnp.asarray(np.stack([par(n,0),BEST(n),tr(json.load(open(f'tunedR_{n}.json'))['mean'])]));nm=['raa','tunet-uten-regel','tunet-med-regel','PINN'];O={}
WF=lambda c,a,t,x,S:jnp.concatenate([sddpW(c,a[0],t,x,S[:3]),netW(a[1],a[2],t,x,S[3:])])
for R in(False,True):
    judge.RULE=R;J=Judge(n);d,_,sp=J.run(WF,(ps,L,1/J.S.C),4,P0,Y,s,3)
    for i,m in enumerate(nm):O[m,R]=d[i]
b=O['raa',False]
for (m,R),d in O.items(): print('n',n,'SY',J.SY,'regel',int(R),'%-17s verdi %.4f  mot raa uten regel %+.3f %% (se %.3f)'%(m,d.mean(),*pct(d,b)),flush=True)
print('  PINN+regel mot beste SDDP-variant: %+.3f (se %.3f)'%pct(O['PINN',True],O['tunet-med-regel',True]))
