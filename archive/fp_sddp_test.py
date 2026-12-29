"""C++-loeseren mot HiGHS (LP med 401/201/401 tangentplan) og numerisk derivasjon, med og uten kaskade/forbitapping. python sddpcpu_test.py modell sveip"""
import fp_eksport,fp_sddpcpu as SC,numpy as np,sys,math,scipy.sparse as sp
from scipy.optimize import linprog
fil=sys.argv[1:4];s=SC.lag(fp_eksport.lag(fil[0],int(fil[1]),tuple(map(int,fil[2].split('x')))),int(sys.argv[4]),16,log=0);m=s.m;n=m.n;r=np.random.default_rng(0);er=[];ec=[]
NP=24 if n<=8 else 8;nd=r.integers(m.W*m.K,size=NP);S=r.random((NP,n));k=r.random((NP,n));S[k<.2]=0;S[k>.8]=1;c0=m.c0(nd//m.K,S,m.Z[nd//m.K,r.integers(m.E,size=NP)]);v,pi,u,sb,So=SC.loes(m,nd,S,c0,s.A,s.B,s.Jn);bmax=max(4*m.ub.max(),1.5*sb.max())
for j in range(NP):
    i=nd[j];J=s.Jn[i];h=1+m.be*(S[j]-.5);P=m.pris.reshape(-1)[i];nv=4*n+2;R=[];rh=[];I=np.eye(n);z0=np.zeros((n,n))          # u,s,th,cU,ci,cb
    bm=s.B[i,:,:J].T@m.Mt;R.append(np.c_[-bm,-bm,np.ones(J),np.zeros((J,1+2*n))]);rh.append(s.A[i,:J]+c0[j]@s.B[i,:,:J]);z=np.zeros((n,2+2*n));R+=[np.c_[-m.Mt,-m.Mt,z],np.c_[m.Mt,m.Mt,z]];rh+=[c0[j],1-c0[j]]
    U=np.linspace(0,1.3*m.ub.sum(),401)[:,None];R.append(np.c_[m.gam*U*h,np.zeros((401,n+1)),-np.ones(401),np.zeros((401,2*n))]);rh.append(.5*m.gam*U[:,0]**2)
    for a in range(n):
        x=np.linspace(0,m.ub[a],201);q=np.zeros((201,nv));q[:,a]=m.eps[a]*x;q[:,2*n+2+a]=-1;R.append(q);rh.append(.5*m.eps[a]*x*x)
        x=np.linspace(0,bmax,401);q=np.zeros((401,nv));q[:,n+a]=m.eb[a]*x;q[:,3*n+2+a]=-1;R.append(q);rh.append(.5*m.eb[a]*x*x)
    c=np.r_[-m.D*(P+m.dP[i])*h,np.zeros(n),-1,m.D*np.ones(1+2*n)];o=linprog(c,A_ub=sp.csr_matrix(np.vstack(R)),b_ub=np.concatenate(rh),bounds=[(0,b) for b in m.ub]+[(0,None)]*n+[(None,None)]+[(0,None)]*(1+2*n),method='highs');er.append(v[j]+o.fun)
N=400;nd=r.integers(m.W*m.K,size=N);S=.05+.9*r.random((N,n));c0=S+m.q[nd//m.K]*m.D/m.C;pi=SC.loes(m,nd,S,c0,s.A,s.B,s.Jn,1e-10)[1]
for a in range(n):
    e=np.zeros(n);e[a]=1e-5;f=lambda q:SC.loes(m,nd,S+q,c0+q,s.A,s.B,s.Jn,1e-10)[0];ec.append(np.abs((f(e)-f(-e))/2e-5-pi[:,a])/m.C[a])
N=100000;nd=r.integers(m.W*m.K,size=N);S=r.random((N,n));k=r.random((N,n));S[k<.1]=0;S[k>.9]=1;c0=m.c0(nd//m.K,S,m.Z[nd//m.K,r.integers(m.E,size=N)]);SC.loes(m,nd,S,c0,s.A,s.B,s.Jn)
ec=np.array(ec);print('%s: verdi C++ - HiGHS maks %.1e (%d problemer, forbitapping i bruk: %d); vannverdi mot numerisk 95%% %.1e, 99%% %.1e; ikke konvergert %d av %d'%(fil,np.abs(er).max(),NP,(sb>1e-7).any(1).sum(),np.quantile(ec,.95),np.quantile(ec,.99),(m.it>=40).sum(),N))
