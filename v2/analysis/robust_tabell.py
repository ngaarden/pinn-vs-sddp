"""Tabell fra v2/results/robust.json og robust_baner.npz (steg 1). Bare CPU."""
import json,numpy as np
from scipy.stats import t as tf
u=json.load(open('v2/results/robust.json'));Z=np.load('v2/results/robust_baner.npz');G={'v1 (5 nett)':['v1 s%d'%i for i in range(5)],'v2 smale (5)':['v2 S%d'%i for i in range(5)],'W1':['W1'],'W1-3':['W1','W2','W3'],'eW1':['eW1'],'eW1-3':['eW1','eW2','eW3']}
def ki(X): K=len(X);b=1.96*X.mean(0).std(ddof=1)/X.shape[1]**.5;return X.mean(),(b*b+((tf.ppf(.975,K-1)*X.mean(1).std(ddof=1)/K**.5)**2 if K>1 else 0))**.5
print('| Test | '+' | '.join(G)+' |\n|---|'+'---|'*len(G))
for e in u['sim']:
    r=[]
    for a,N in G.items(): m,h=ki(np.stack([np.concatenate([Z['%s|%d|%s'%(e['test'],s,q)] for s in (89,97)]) for q in N]));r.append('%+.3f ± %.3f'%(m,h))
    print('| %s | '%e['test']+' | '.join(r)+' |')
for h in u['hist']:
    print('\n%s, SDDP %.1f mill. euro/aar'%(h['periode'],h['sddp_MEUR']))
    for a,N in G.items(): q=[h['res'][n] for n in N];print('  %-14s ekte %+.3f (fra %+.3f til %+.3f) KI-aar +-%.3f | rekkefoelger %+.3f (min %+.2f maks %+.2f)'%(a,np.mean([z['ekte'] for z in q]),min(z['ekte'] for z in q),max(z['ekte'] for z in q),np.mean([z['ki_aar'] for z in q]),np.mean([z['snitt'] for z in q]),min(z['min'] for z in q),max(z['maks'] for z in q)))
