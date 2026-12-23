from sddpcpu import *
f=sys.argv[1];sw=sys.argv[2];m=Mod(HER/'julia/models'/(f+'.json'));d=json.load(open(f'kutt/{f}_{sw}.json'));J=max(len(o['a']) for o in d['nodes']);A=np.zeros((m.W*m.K,J));B=np.zeros((m.W*m.K,m.n,J));Jn=np.zeros(m.W*m.K,np.int32)
for o in d['nodes']: i=o['w']*m.K+o['m'];k=len(o['a']);Jn[i]=k;A[i,:k]=o['a'];B[i,:,:k]=np.array(o['b']).T
s=Rask(m,48);s.A,s.B,s.Jn=A,B,Jn;s.flokk(30);r=np.random.default_rng(1);N=12000;w=r.integers(m.W,size=N);k=r.integers(m.K,size=N);S=s.S[w,r.integers(48,size=N)].copy();e=r.integers(m.E,size=N);c0=m.c0(w,S,m.Z[w,e])
print('flokk nan',np.isnan(s.S).sum(),'S min/maks',S.min(),S.max(),'J',Jn.min(),Jn.max())
for tol in(1e-9,1e-8,1e-7,1e-6):
    v,pi,u,sp,So=loes(m,w*m.K+k,S,c0,A,B,Jn,tol);bad=(m.it>=40)|~np.isfinite(v)|~np.isfinite(pi).all(1);print(tol,'snittsteg %.1f'%m.it.mean(),'feil',bad.sum(),'nan',(~np.isfinite(v)).sum(),np.flatnonzero(bad)[:8])
