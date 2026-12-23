"""Er SDDP konvergert i SIN EGEN modell? Simulerer SDDP-styringen (samme ukeproblem) paa lattisen og sammenlikner med grensen V0.  python ev_egen.py kutt [aar] [P]"""
from ev import *
import ev_sddp as SC
z=np.load(sys.argv[1]);A_=int(sys.argv[2]) if len(sys.argv)>2 else 60;P=int(sys.argv[3]) if len(sys.argv)>3 else 100;sy=ev_sy();m=SC.Mod(modell(sy,tuple(int(q) for q in z['niv']),int(z['W']),int(z['E'])));A,B,Jn=z['A'].astype(float),z['B'].astype(float),z['Jn'].astype(np.int32);r=np.random.default_rng(7);k=r.choice(m.K,P,p=m.p0);S=np.full((P,4),.5);tot=np.zeros(P);hk=np.array(m.d['hk']);t0=time.time();n=0;Sm=np.zeros(4);per=np.zeros(P)
for y in range(A_):
    for w in range(m.W):
        e=r.integers(m.E,size=P);v,pi,u,sp,So=SC.loes(m,w*m.K+k,S,m.c0n(np.full(P,w),k,S,e),A,B,Jn,1e-7);U=u@hk;R=m.D*(m.pris[w,k]*U-.5*m.gam*U*U-.5*(m.eps*u*u).sum(1)-.5*(m.eb*sp*sp).sum(1));tot+=m.dl**n*R;n+=1;S=So;Sm+=S.mean(0);k=(r.random((P,1))>m.cP[k,:-1]).sum(1)
        if y>=A_-5: per+=R/5
# hale: verdien av siste tilstand etter egen grense
i=(m.W-1)*m.K+k;hale=np.array([(A[j,:Jn[j]]+s@B[j][:,:Jn[j]]).min() for j,s in zip(i,S)]);J=tot+m.dl**(n-1)*hale
print('%s: grense V0 %.4f | simulert i egen modell %.4f (se %.4f), derav hale %.4f | aarlig %.4f | S-snitt %s  %.0f s'%(sys.argv[1],float(z['bound']),J.mean(),J.std()/P**.5,(m.dl**n*hale).mean(),per.mean(),(Sm/n).round(3),time.time()-t0))
