"""vegg.h (eksakt kjede-DP) mot uavhengig QP (SLSQP, og KKT-sjekk i 2e5 tilstander). n=4, fri forbitapping."""
import numpy as np,ctypes as ct
from scipy.optimize import minimize
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).resolve().parent/'vegg_t.dll'),winmode=0);p_=lambda a:a.ctypes.data_as(ct.c_void_p)
def fordel(h,W,l,m,e,eb,ub,P,g):
    N,n=h.shape;o,u=np.empty((N,n)),np.empty((N,n));it=np.empty(N,np.int32);a=[np.ascontiguousarray(v,float) for v in(h,W,l,m,e,eb,ub,P)];lib.fordelN(N,*[p_(v) for v in a],ct.c_double(g),p_(o),p_(u),p_(it),1);return o,u,it
def data(N,seed,n=4,sort=False):
    r=np.random.default_rng(seed);w=np.array([.0963,.0648,.0902,.0399])*1.25;cum=np.cumsum(w);C=np.array([1.6,.3,1.,.45])*w*1.25;ub=np.array([3,2,3,2.])*cum;e=.2/cum;eb=.5*e;be=np.array([.1,.5,.1,.5])
    S=r.random((N,n));k=r.random((N,n));S[k<.3]=1;S[k>.75]=0;W=np.array([2,1.5,1,.5])*r.uniform(.2,1.2,(N,1))-(S-.5)*.6+.2*r.normal(size=(N,n));t=r.random(N);P=1+.3*np.cos(2*np.pi*t)+.35*r.normal(size=N);q=w*(1+np.array([.9,.5,.9,.5])*np.cos(2*np.pi*(t[:,None]-np.array([.45,.85,.45,.85]))))
    kont=r.random((N,1))<.5;l=np.where(kont,np.where(S>=1,0,-1e30),(S-1)*C/.01)+q;m=np.where(kont,np.where(S<=0,0,1e30),S*C/.01)+q;return S,1+be*(S-.5),W,l,m,e,eb,ub,P,q
def verdi(h,W,e,eb,P,g,q,o,u): U=(h*u).sum(-1);b=o-u;oo=np.concatenate([np.zeros_like(o[...,:1]),o[...,:-1]],-1);return P*U-g/2*U*U-.5*(e*u*u+eb*b*b).sum(-1)+(W*(q+oo-o)).sum(-1)
if __name__=='__main__':
    g=.5;N=300;S,h,W,l,m,e,eb,ub,P,q=data(N,3);o,u,it=fordel(h,W,l,m,e,eb,ub,P,g);v=verdi(h,W,e,eb,P,g,q,o,u);D=np.eye(4)-np.eye(4,k=-1);G=[]
    for k in range(N):
        f=lambda z:-verdi(h[k],W[k],e,eb,P[k],g,q[k],z[:4]+z[4:],z[:4]);c=[]
        def jac(z):
            uu,b=z[:4],z[4:];U=h[k]@uu;om=W[k]-np.r_[W[k][1:],0];return -np.r_[h[k]*(P[k]-g*U)-e*uu-om,-eb*b-om]
        i=l[k]>-1e20;j=m[k]<1e20;DD=np.hstack([D,D])
        if i.any(): c.append(dict(type='ineq',fun=lambda z:DD[i]@z-l[k][i],jac=lambda z:DD[i]))
        if j.any(): c.append(dict(type='ineq',fun=lambda z:m[k][j]-DD[j]@z,jac=lambda z:-DD[j]))
        b=[]
        for x0 in(np.r_[u[k],o[k]-u[k]],np.r_[.5*ub,0*ub],np.r_[ub,.2*ub]):
            r=minimize(f,x0,jac=jac,bounds=[(0,x) for x in ub]+[(0,None)]*4,constraints=c,method='SLSQP',options=dict(maxiter=500,ftol=1e-14))
            z=r.x;br=max([0]+[-(cc['fun'](z)).min() for cc in c]);b.append(-r.fun if br<1e-9 else -9e9)
        G.append(max(b)-v[k])
    G=np.array(G);print('SLSQP: %d tilstander, QP bedre enn vegg.h med: maks %.1e, 95%% %.1e; antall < 5e-5: %d'%(N,G.max(),np.quantile(G,.95),(G<5e-5).sum()),' iter snitt %.1f maks %d'%(it.mean(),it.max()),' i bruk b>0: %d'%((o-u)>1e-9).any(1).sum())
    N=200000;S,h,W,l,m,e,eb,ub,P,q=data(N,4);o,u,it=fordel(h,W,l,m,e,eb,ub,P,g);oo=np.c_[np.zeros(N),o[:,:-1]];d=o-oo;print('gjennomfoerbarhet: %.1e'%max((l-d).max(),(d-m).max(),(-u).max(),(u-ub).max(),(u-o).max()))
    # konkav maksimering: retningsderivert oppover langs tilfeldige gjennomfoerbare retninger (mot andre gjennomfoerbare punkter) skal vaere <= 0
    lam=P-g*(h*u).sum(1);gu=h*lam[:,None]-e*u;gb=-eb*(o-u);om=W-np.c_[W[:,1:],np.zeros(N)];worst=-9;r=np.random.default_rng(1)
    for s in range(8):
        W2=W+r.normal(size=W.shape)*[.01,.1,1,3][s%4];P2=P+r.normal(size=N)*[.01,.1,1,3][s%4];o2,u2,_=fordel(h,W2,l,m,e,eb,ub,P2,g);dd=((gu-om)*(u2-u)+(gb-om)*((o2-u2)-(o-u))).sum(1);worst=max(worst,dd.max())
    print('KKT i %d tilstander: stoerste forbedring mulig mot %d andre gjennomfoerbare punkter %.1e; iter snitt %.1f maks %d'%(N,8,worst,it.mean(),it.max()))
