"""Simpleksoptimal blanding fra lagrede baner. f(w)=(J+diag(G)/2)'w-w'Gw/2 (konkavt); sluttvann evalueres eksplisitt etterpaa der det trengs."""
import numpy as np
def qp(J,G,ridge=0.,it=200000,tol=1e-13):
    """aktiv-sett: maks b'w-w'Aw/2 paa simplekset"""
    A=G+ridge*np.eye(len(J));b=J+np.diag(G)/2;b=b-b.max();K=len(J);w=np.zeros(K);S=[int(np.argmax(J))];w[S[0]]=1
    for _ in range(50*K+100):
        while True:
            n=len(S);M=np.zeros((n+1,n+1));M[:n,:n]=A[np.ix_(S,S)]+1e-14*np.eye(n);M[:n,n]=M[n,:n]=1;z=np.linalg.lstsq(M,np.r_[b[S],1.],rcond=None)[0][:n]
            if z.min()>=-1e-12: w[:]=0;w[S]=np.maximum(z,0);w/=w.sum();break
            c=w[S];neg=z<0;al=np.min(c[neg]/np.maximum(c[neg]-z[neg],1e-300));c=c+al*(z-c);w[:]=0;w[S]=c;S=[s for s,q in zip(S,c) if q>1e-12]
            if not S: S=[int(np.argmax(w))];w[S]=1
        g=b-A@w;lam=g@w;k=int(np.argmax(g))
        if g[k]-lam<tol or k in S: break
        S.append(k)
    return w
def verdi(w,J,G): return J@w+(np.diag(G)@w-w@G@w)/2
