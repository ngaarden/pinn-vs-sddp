import sys;sys.path.insert(0,'v2')
import numpy as np
from blanding import *
z=np.load('v2/results/b_7.npz');nv=list(z['navn']);J=z['cash']+z['hS'];JP=z['cash']+z['hP'];G=z['G'].astype(float);P=J.shape[1];s1=J[0].mean();pc=lambda v:100*(v/s1-1)
o=np.argsort(-J.mean(1));print('beste enkeltpolicyer mot s1 (%), hale SDDP / hale PINN');[print('  %-28s %+.4f (se %.4f) / %+.4f'%(nv[i],pc(J[i].mean()),100*(J[i]-J[0]).std()/P**.5/s1,100*(JP[i].mean()/JP[0].mean()-1))) for i in o[:14]]
for i,n in enumerate(nv):
    if 'SDDP' in n: print('  %-28s %+.4f (se %.4f)'%(n,pc(J[i].mean()),100*(J[i]-J[0]).std()/P**.5/s1))
Jm,Gm=J.mean(1),G.mean(0);w=qp(Jm,Gm);print('\nfull blanding: %+.4f %% paa pilot, stoette %d'%(pc(verdi(w,Jm,Gm)),(w>1e-6).sum()));[print('   %.3f %s'%(w[i],nv[i])) for i in np.argsort(-w) if w[i]>1e-4]
# kryssvalidering over baner: vekter paa 3/4, verdi paa 1/4
def cv(ix,ridge=0.,f=8):
    a=[]
    for k in range(f):
        te=np.arange(P)%f==k;tr=~te;w=qp(J[ix][:,tr].mean(1),G[np.ix_(tr,ix,ix)].mean(0),ridge);a.append(verdi(w,J[ix][:,te].mean(1),G[np.ix_(te,ix,ix)].mean(0))-J[0,te].mean())
    return 100*np.mean(a)/s1,100*np.std(a)/f**.5/s1
v1=[nv.index('t60_w28dir_s1')]+[nv.index(f'direkte_ev_a_s{i}') for i in (0,2,3,4)];alle=np.arange(len(nv));ns=np.array([i for i,n in enumerate(nv) if 'SDDP' not in n])
for n,ix in (('v1 fem',np.array(v1)),('alle nett',ns),('alle + SDDP',alle)):
    w=qp(Jm[ix],Gm[np.ix_(ix,ix)]);print('%-12s inn-utvalg %+.5f  kryssvalidert %+.5f (se %.5f)'%(n,pc(verdi(w,Jm[ix],Gm[np.ix_(ix,ix)])),*cv(ix)))
for r in (1e-4,1e-3,1e-2): print('  ridge %.0e kryssvalidert %+.5f'%(r,cv(alle,r)[0]))
# graadig oppbygging
S=[int(np.argmax(Jm))];print('graadig: 1 %+.5f %s'%(pc(Jm[S[0]]),nv[S[0]]))
while len(S)<20:
    b=max((verdi(qp(Jm[S+[k]],Gm[np.ix_(S+[k],S+[k])]),Jm[S+[k]],Gm[np.ix_(S+[k],S+[k])]),k) for k in alle if k not in S);S.append(b[1])
    if len(S) in (2,3,4,5,7,10,15,20): print('graadig: %d %+.5f (kv %+.5f) +%s'%(len(S),pc(b[0]),cv(np.array(S))[0],nv[b[1]]))
