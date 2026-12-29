"""Fordeling med LEN=1, forbitapping tillatt, mot SLSQP og mot SDDPs egen regel (u,b>=0 fritt)."""
import subprocess,numpy as np,ctypes as ct
from scipy.optimize import minimize
subprocess.check_call('g++ -O3 -march=native -fopenmp -shared -static -DNN=4 -DLEN=1 -DFRI=1 -DR=double -o fp_vegg_t1.dll fp_vegg_cpu.cpp',shell=True)
lib=ct.CDLL('./fp_vegg_t1.dll',winmode=0);p_=lambda a:a.ctypes.data_as(ct.c_void_p);r=np.random.default_rng(3);N=300;g=.5;h=1+.3*(r.random((N,4))-.5);W=.6*r.random((N,4))-.15;P=r.random(N)*1.6-.3;dp=.2*r.normal(size=(N,4));q=.6*r.random((N,4));full=r.random((N,4))<.4;l=np.where(full,q,-1e30);m=np.where(~full&(r.random((N,4))<.3),q,1e30);e=np.array([.6,.9,.65,1.46]);eb=.5*e;ub=np.array([.99,.44,.93,.27]);o,u=np.empty((N,4)),np.empty((N,4));it=np.empty(N,np.int32);a=[np.ascontiguousarray(v,float) for v in(h,dp,W,l,m,e,eb,ub,P)]
lib.fordelN(N,*[p_(v) for v in a],ct.c_double(g),p_(o),p_(u),p_(it),1);val=lambda k,u,b:P[k]*h[k]@u+(dp[k]*h[k])@u-.5*g*(h[k]@u)**2-.5*e@(u*u)-.5*eb@(b*b)-W[k]@(u+b);G=[]
for k in range(N):
    c=[dict(type='ineq',fun=lambda z:(z[:4]+z[4:]-l[k])[l[k]>-1e20])]*bool((l[k]>-1e20).any())+[dict(type='ineq',fun=lambda z:(m[k]-z[:4]-z[4:])[m[k]<1e20])]*bool((m[k]<1e20).any());best=-9e9
    for x0 in(np.r_[u[k],o[k]-u[k]],np.r_[.5*ub,.1*ub]):
        z=minimize(lambda z:-val(k,z[:4],z[4:]),x0,bounds=[(0,x) for x in ub]+[(0,None)]*4,constraints=c,method='SLSQP',options=dict(maxiter=500,ftol=1e-14)).x
        if min([0]+[cc['fun'](z).min() for cc in c])>-1e-9: best=max(best,val(k,z[:4],z[4:]))
    G.append(best-val(k,u[k],o[k]-u[k]))
G=np.array(G);print('LEN=1 fri: %d/300 < 5e-5, SLSQP bedre med maks %.1e; brudd %.1e; frivillig forbitapping i %d'%((G<5e-5).sum(),G.max(),max((l-o).max(),(o-m).max(),(-u).max(),(u-ub).max(),(u-o).max()),((o-u>1e-6)&(u<ub-1e-6)).any(1).sum()))
