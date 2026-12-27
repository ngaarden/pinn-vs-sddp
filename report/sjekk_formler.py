"""Checks the formulas of Appendix B against the release routine fp_vegg.h on random states (double precision, CPU, a few seconds, needs g++).
 1 constraints and the closed-form split between turbine and bypass   2 the KKT system, with the shadow price measured as a derivative of the optimal value
 3 the branch rule for L_t used in training, against that shadow price     4 the second-order loss 1/2 e'Me
 5 a turbine at capacity does not make a price error free: the reservoir above may react   6 the forward operator and its reverse pass (Appendix C) against automatic differentiation"""
import ctypes as C,subprocess,tempfile
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent;T=Path(tempfile.mkdtemp());(T/'v.cpp').write_text('#include <cmath>\ntypedef double R;\n#define NN 4\n#define LEN 4\n#define FRI 1\n#include "%s"\nextern "C" void run(int N,const R*h,const R*dp,const R*W,const R*l,const R*m,const R*e,const R*eb,const R*ub,const R*P,const R*g,R*o,R*u){for(int k=0;k<N;k++){int a=4*k;fordel(h+a,dp+a,W+a,l+a,m+a,e+a,eb+a,ub+a,P[k],g[k],o+a,u+a);}}\n'%(R/'fp_vegg.h'))
subprocess.run(['g++','-O2','-shared','-fPIC','-o',str(T/'v.so'),str(T/'v.cpp')],check=True);lib=C.CDLL(str(T/'v.so'));D=lambda a:a.ctypes.data_as(C.POINTER(C.c_double))
r=np.random.default_rng(1);N=100000;U=lambda a,b,s=(N,4):r.uniform(a,b,s);h,dp,p,S,Cc,q,ub,e=U(.7,1.3),U(-.3,.3),U(-.3,2.2),U(0,1),U(.02,.6),U(0,.8),U(.3,2),U(.05,1);S[r.random((N,4))<.35]=1;S[r.random((N,4))<.2]=0;P,gm=U(-.2,2,N),U(.02,.6,N);dt=.01;l,m,eb=(S-1)*Cc/dt+q,S*Cc/dt+q,e/2
def los(p,l=l,m=m): o=np.zeros((N,4));u=o.copy();lib.run(N,*map(D,(h,dp,p,l,m,e,eb,ub,P,gm,o,u)));return o,u
nt=lambda o:o-np.c_[np.zeros(N),o[:,:-1]]
def G(p,o,u,p0=None): b=o-u;Q=(h*u).sum(1);return P*Q-gm/2*Q**2+(h*dp*u-e/2*u**2-eb/2*b**2-(p if p0 is None else p0)*nt(o)).sum(1)
o,u=los(p);b,z=o-u,nt(o);lam=P-gm*(h*u).sum(1);a=h*(lam[:,None]+dp);t=1e-9
print('1 largest violation of a constraint %.0e, largest error of the split formula %.0e'%(max((l-z).max(),(z-m).max(),(u-ub).max(),(-u).max(),(-b).max()),abs(np.clip((a+eb*o)/(e+eb),0,np.minimum(o,ub))-u).max()))
# shadow price: derivative of the optimal value when one unit of water is added to reservoir i (moves both l_i and m_i); one-sided values differ at kinks
om,ens=np.zeros((N,4)),np.zeros((N,4));s=1e-6;g0=G(p,o,u)
for i in range(4):
    d=np.zeros(4);d[i]=s;A=[];
    for k in(1,-1): l2,m2=l+k*d,m+k*d;A.append((G(p,*los(p,l2,m2))-g0)/(k*s))
    om[:,i]=p[:,i]+(A[0]+A[1])/2;ens[:,i]=abs(A[0]-A[1])
glatt=(ens<1e-4).all(1);c=om-np.c_[om[:,1:],np.zeros(N)];ru,rb=a-e*u-c,-eb*b-c
vu=np.where(u<=t,np.maximum(ru,0),np.where(u>=ub-t,np.maximum(-ru,0),abs(ru)));vb=np.where(b<=t,np.maximum(rb,0),abs(rb));w=om-p;vm=np.where(z<m-t,np.maximum(w,0),0)+np.where(z>l+t,np.maximum(-w,0),0);v=np.maximum(np.maximum(vu,vb),vm).max(1)
print('2 KKT residual with measured shadow prices: %.0e at worst over the %.1f %% of states with a unique shadow price'%(v[glatt].max(),100*glatt.mean()))
L=np.zeros((N,5));akt=(z<=l+t)|(z>=m-t);mt=a-e*u
for i in(3,2,1,0): n=L[:,i+1];x=np.where((u[:,i]>t)&(u[:,i]<ub[:,i]-t),mt[:,i]+n,np.where(b[:,i]>t,n-eb[:,i]*b[:,i],np.where(o[:,i]<=t,p[:,i],np.clip(p[:,i],n,n+np.maximum(mt[:,i],0)))));L[:,i]=np.where(akt[:,i],x,p[:,i])
f=abs(L[:,:4]-om)>1e-4;k=glatt[:,None]
print('3 branch rule equals the shadow price in %.2f %% of reservoir states (these random states have far more active walls than a real path)'%(100*(~f&k).sum()/(k.sum()*4)))
gr=np.where((u>t)&(u<ub-t),0,np.where(b>t,1,np.where(o<=t,2,3)));kj=np.zeros_like(f);kn=(f&k)
for i in(3,2,1,0): kj[:,i]=kn[:,i]&~(kn[:,i+1:].any(1))
print('  lowest reservoir in the chain where it differs, by branch (u interior, b>0, o=0, u at capacity):',np.bincount(gr[kj],minlength=4),'; with no active wall there:',(kj&~akt).sum())
for s in(.02,.002):
    E=r.normal(size=(N,4))*s;o2,u2=los(p+E);tap=g0-G(None,o2,u2,p);M=np.zeros((N,4,4))
    for j in range(4): d=np.zeros(4);d[j]=1e-5;M[:,:,j]=-(nt(los(p+d)[0])-nt(los(p-d)[0]))/2e-5
    k2=.5*np.einsum('ni,nij,nj->n',E,M,E);j=k2>1e-12;print('4 price error of size %.3f: total loss / total of 1/2 eMe = %.4f, median ratio %.6f, smallest loss %.0e'%(s,tap.sum()/k2.sum(),np.median(tap[j]/k2[j]),tap.min()))
kap=(u>=ub-t)&(b<=t)&(z>l+1e-6)&(z<m-1e-6);v2=np.einsum('nii->ni',M)>1e-6;ovf=np.c_[np.zeros(N,bool),((u<ub-t)|(b>t))[:,:-1]&(o[:,:-1]>t)]
print('5 turbine at capacity, no bypass, off the walls: a price error still costs in %.0f %% of cases when the release above can move, %.0f %% when it cannot'%(100*v2[kap&ovf].mean(),100*v2[kap&~ovf].mean()))
print('  when it cannot: %d of %d cases cost anything'%(v2[kap&~ovf].sum(),(kap&~ovf).sum()))
# 6 the forward operator and its reverse pass as printed in Appendix C, against automatic differentiation (tanh network, linear inputs, float64)
import torch;torch.set_default_dtype(torch.float64);torch.manual_seed(0);nz,H,rho=7,28,.05;e1=e2=0.
for _ in range(20):
    z=torch.randn(nz);be=torch.randn(nz);a=torch.rand(nz);a[0]=0;be[0]=1;sz=[nz,H,H,H];W=[torch.randn(sz[i+1],sz[i])/sz[i]**.5 for i in range(3)]+[torch.randn(H)/H**.5];b=[torch.randn(H) for _ in range(3)]+[torch.randn(())]
    def V(z,W,b):
        h=z
        for i in range(3): h=torch.tanh(W[i]@h+b[i])
        return W[3]@h+b[3]
    def Rf(W,b): g=torch.func.grad(V)(z,W,b);Hs=torch.func.hessian(V)(z,W,b);return rho*V(z,W,b)-be@g-.5*(a*Hs.diagonal()).sum()
    R0=Rf(W,b);gW,gb=torch.func.grad(Rf,argnums=(0,1))(W,b)
    h=[z];G_=[torch.eye(nz)];l_=[be];m=[];Q=[];Y=[]
    for i in range(3): Y.append(W[i]@G_[i]);m.append(W[i]@l_[i]);Q.append(.5*(Y[i]**2*a).sum(1));x=torch.tanh(W[i]@h[i]+b[i]);d1=1-x*x;d2=-2*x*d1;h.append(x);G_.append(d1[:,None]*Y[i]);l_.append(d1*m[i]+d2*Q[i])
    e1=max(e1,abs(rho*(W[3]@h[3]+b[3])-W[3]@l_[3]-R0).item()/abs(R0).item());hb,lb,Gb=rho*W[3],-W[3],torch.zeros(H,nz);er=[(rho*h[3]-l_[3]-gW[3]).abs().max()/gW[3].abs().max()]
    for i in(2,1,0):
        x=h[i+1];d1=1-x*x;d2=-2*x*d1;d3=(6*x*x-2)*d1;fb=hb*d1+lb*(d2*m[i]+d3*Q[i])+(Gb*Y[i]).sum(1)*d2;Yb=(lb*d2)[:,None]*a*Y[i]+Gb*d1[:,None];mb=lb*d1
        gr_=torch.outer(fb,h[i])+torch.outer(mb,l_[i])+Yb@G_[i].T;er+=[(gr_-gW[i]).abs().max()/gW[i].abs().max(),(fb-gb[i]).abs().max()/gb[i].abs().max()];hb,lb,Gb=W[i].T@fb,W[i].T@mb,W[i].T@Yb
    e2=max(e2,max(er).item())
print('6 forward operator against automatic differentiation: relative error %.0e, reverse pass %.0e'%(e1,e2))
