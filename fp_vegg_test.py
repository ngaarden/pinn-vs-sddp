"""Vannfordeling med prisomraader mot SLSQP: 300 tilstander, kaskade n=4 med ulikt pristillegg per magasin."""
import subprocess,numpy as np,ctypes as ct
from scipy.optimize import minimize
s=open('vegg_cpu.cpp').read().replace('vegg.h"','fp_vegg.h"').replace('const R*h,','const R*h,const R*dp,').replace('fordel(h+k*NN,','fordel(h+k*NN,dp+k*NN,');open('fp_vegg_cpu.cpp','w').write(s)
subprocess.check_call('g++ -O3 -march=native -fopenmp -shared -static -DNN=4 -DLEN=4 -DFRI=1 -DR=double -o fp_vegg_t.dll fp_vegg_cpu.cpp',shell=True)
import vegg_qp as Q
lib=ct.CDLL('./fp_vegg_t.dll',winmode=0);p_=lambda a:a.ctypes.data_as(ct.c_void_p);g=.5;N=300;S,h,W,l,m,e,eb,ub,P,q=Q.data(N,3);r=np.random.default_rng(5);dp=.3*r.normal(size=(N,4));P=P-.5*(r.random(N)<.2);o,u=np.empty((N,4)),np.empty((N,4));it=np.empty(N,np.int32);a=[np.ascontiguousarray(v,float) for v in(h,dp,W,l,m,e,eb,ub,P)];lib.fordelN(N,*[p_(v) for v in a],ct.c_double(g),p_(o),p_(u),p_(it),1)
val=lambda k,o,u:Q.verdi(h[k],W[k],e,eb,P[k],g,q[k],o,u)+(dp[k]*h[k]*u).sum();D=np.eye(4)-np.eye(4,k=-1);DD=np.hstack([D,D]);G=[]
for k in range(N):
    c=[];i=l[k]>-1e20;j=m[k]<1e20
    if i.any(): c.append(dict(type='ineq',fun=lambda z:DD[i]@z-l[k][i],jac=lambda z:DD[i]))
    if j.any(): c.append(dict(type='ineq',fun=lambda z:m[k][j]-DD[j]@z,jac=lambda z:-DD[j]))
    def jac(z): uu,b=z[:4],z[4:];om=W[k]-np.r_[W[k][1:],0];return -np.r_[h[k]*(P[k]+dp[k]-g*(h[k]@uu))-e*uu-om,-eb*b-om]
    b=[-9e9]
    for x0 in(np.r_[u[k],o[k]-u[k]],np.r_[.5*ub,0*ub]):
        z=minimize(lambda z:-val(k,z[:4]+z[4:],z[:4]),x0,jac=jac,bounds=[(0,x) for x in ub]+[(0,None)]*4,constraints=c,method='SLSQP',options=dict(maxiter=500,ftol=1e-14)).x
        if max([0]+[-(cc['fun'](z)).min() for cc in c])<1e-9: b.append(val(k,z[:4]+z[4:],z[:4]))
    G.append(max(b)-val(k,o[k],u[k]))
d=o-np.c_[np.zeros(N),o[:,:-1]];G=np.array(G);print('SLSQP med omraadepris: %d/300 < 5e-5, SLSQP bedre med maks %.1e; brudd paa skranker %.1e; negativ pris i %d'%((G<5e-5).sum(),G.max(),max((l-d).max(),(d-m).max(),(-u).max(),(u-ub).max(),(u-o).max()),(P[:,None]+dp<0).any(1).sum()))
