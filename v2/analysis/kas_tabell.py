"""Tabeller for V2_SKALERING.md fra v2/results/kasdom_*.npz (parede differanser mot SDDP i %, nett x baner, froe etter hverandre).
Viser per froe, per nett og v2 minus v1 paa samme bane og samme treningsfroe."""
import json,sys,numpy as np
from scipy.stats import t as tf
def s(X): K=len(X);m=X.mean(1);b=X.mean(0).std(ddof=1)/X.shape[1]**.5;return m.mean(),((tf.ppf(.975,K-1)*m.std(ddof=1)/K**.5)**2+(1.96*b)**2)**.5
for me in sys.argv[1:] or ['n16_d3','n16_d4','n32_d1','n32_d4']:
    try: z=np.load('v2/results/kasdom_%s.npz'%me);j=json.load(open('v2/results/kasdom_%s.json'%me))
    except FileNotFoundError: print(me,'mangler');continue
    print('\n%s: SDDP %s %.0f s %d sveip LA %d'%(me,j['sddp']['fil'],j['sddp']['sek'],j['sddp']['sveip'],j['sddp']['LA']));P=j['baner'];F=list(j['froe'])
    for a in z.files:
        X=z[a].astype(float);f=[s(X[:,i*P:(i+1)*P]) for i in range(len(F))];k=[(X[:,i*P:(i+1)*P].mean(1)-1.96*X[:,i*P:(i+1)*P].std(1,ddof=1)/P**.5) for i in range(len(F))]
        print('| %s | %s | %+.4f ± %.4f | %s | %d/%d |'%(a,' | '.join('%+.4f ± %.4f'%q for q in f),*s(X),' '.join('%+.3f'%q for q in X.mean(1)),int(np.all(np.array(k)>0,0).sum()),len(X)))
    for a in z.files:
        if a!='v2': print('   v2 minus %-16s %+.4f ± %.4f'%(a,*s(z['v2'].astype(float)-z[a])))
