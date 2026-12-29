"""Kaldstart (nett trent helt uten SDDP). Endelig, parvis test: rent PINN (hvert treningsfroe + ensemble) mot SDDP.jl tunet med samme veggregel. Froe som aldri er brukt i tuning/valg.
python slutt.py n P froe[,froe] merke..."""
from train import *
from tuneR import P as tr
n,P0=int(sys.argv[1]),int(sys.argv[2]);fr=[int(v) for v in sys.argv[3].split(',')];tags=sys.argv[4:];J=Judge(n);L=[]
for tg in tags:
    v=np.load(f'net_{tg}.npy' if os.path.exists(f'net_{tg}.npy') else f'nett/net_{tg}.npy')[0];w=int(tg.split('_')[1][1:]);g=GN(n,w,0);g=g if g.P==len(v) else GN(n,w,0,feat=True);L.append([(jnp.asarray(a),jnp.asarray(b)) for a,b in g.layers(jnp.asarray(v))])
b=json.load(open(f'tunedR_{n}.json'));ps=jnp.asarray(np.stack([par(n,0),tr(b['mean']),tr(b['best'])]));nm=['raa','tunet','heuristikk']+tags+['ensemble'];K=len(nm)
def WF(c,a,t,x,S):
    o=[sddpW(c,a[1][:2],t,x,S[:2]),WC(c,a,t,x,S[2:3])]+[netW(th,a[2],t,x,S[3+i:4+i]) for i,th in enumerate(a[0])]
    o.append(sum(netW(th,a[2],t,x,S[K-1:]) for th in a[0])/len(a[0]));return jnp.concatenate(o)
D=[];Q=[]
for s in fr:
    t0=time.time();d,a,sp=J.run(WF,(L,ps,1/J.S.C),K,P0,40,s);D.append(d);Q.append(a)
    print('n',n,'regel',RULE,'froe',s,' | '.join('%s %+.3f(%.3f)'%(m,*pct(d[i],d[1])) for i,m in enumerate(nm)),'flom',np.round(100*sp,2),'%.0fs'%(time.time()-t0),flush=True)
d=np.concatenate(D,1);a=np.concatenate(Q,1);res={m:dict(mot_tunet=pct(d[i],d[1]),mot_raa=pct(d[i],d[0]),aarlig_mot_tunet=pct(a[i],a[1]),verdi=d[i].mean()) for i,m in enumerate(nm)}
json.dump(dict(n=n,veggregel=RULE,froe=fr,baner=P0*len(fr),resultat=res),open(f'kald_{n}_{"regel" if RULE else "uten"}.json','w'),indent=1)
for m in nm: print('  SAMLET %-14s mot tunet %+.3f %% (se %.3f)  mot raa %+.3f %%'%(m,*res[m]['mot_tunet'],res[m]['mot_raa'][0]))
