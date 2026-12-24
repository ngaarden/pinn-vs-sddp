"""Kontroll av adjungert_kas.py foer trening. python v2/experiments/kas_test.py n d nett
1 baneK mot v1 sin simK med samme stoey  2 jac mot differanse  3 adjungert gradient mot parede simuleringer langs flere retninger, ogsaa uten hvert av de nye leddene"""
import sys;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];A=Adj(n,d);th=torch.tensor(np.load(fil),device='cuda').double();t0=time.time();assert len(th)==A.P;print('n=%d d=%d, %d parametre, fallhoeyde %s, nu/C %.3f'%(n,d,A.P,sorted(set(A.sy.head)),A.sy.nu[0]/A.sy.C[0]),flush=True)
VP=pinn_v(A.sy,True,fil)
# 1: samme froe og samme blokker (20 steg) som Dommer.run
P=256;gen=torch.Generator('cuda').manual_seed(4321);S=torch.full((P,n),.5,device='cuda');x=torch.zeros(P,A.d,device='cuda');e=lambda *q:torch.empty(*q,device='cuda')
for j0 in range(0,1000,20): A.kj('baneK',P,P,j0,20,100,th.float().contiguous(),torch.randn(20,n+A.d,P,device='cuda',generator=gen),S,x,e(20,P,n),e(20,P,A.d),e(20,P,n),e(20,P,n))
A.D.run([('nett',th.float()[None].contiguous())],P=P,years=10,seed=4321,my=100,LA=[1]);S2,x2,_=A.D.slutt[0];print('1 baneK mot simK etter 1000 steg: stoerste avvik S %.1e, x %.1e'%(float((S-S2).abs().max()),float((x-x2).abs().max())),flush=True)
# 2
g=torch.Generator('cuda').manual_seed(1);N=64;S=torch.rand(N,n,device='cuda',generator=g).double();x=(torch.randn(N,A.d,device='cuda',generator=g)*A.sd).double();jd=torch.randint(100,(N,),device='cuda',generator=g);q=torch.randn(A.P,device='cuda',generator=g).double();q/=q.norm()
def Wn(t): f=Nett(A.sy,True,28,3,0,0,dt=torch.float64);S_=S.clone();o=[];h=1e-5;z=lambda S_:torch.cat([jd[:,None].double()/100,x.clamp(-A.XM.double(),A.XM.double()),S_],1);return torch.stack([(f.V(t,z(S_+h*torch.eye(n,device='cuda').double()[i]))-f.V(t,z(S_-h*torch.eye(n,device='cuda').double()[i])))/(2*h)/A.C[i] for i in range(n)],1)
a=(Wn(th+1e-4*q)-Wn(th-1e-4*q))/2e-4;b=A.jac(th.float(),jd,x.float(),S.float())@q.float();print('2 jac mot differanse: rel. avvik %.1e'%float((a-b).abs().max()/a.abs().max()),flush=True)
# 3: retninger: to GN-steg (det vi faktisk bruker) og to tilfeldige i GN-metrikken
YR=5;NB=1024;u=A.utvalg(A.baner(th,30000,P=512,years=YR+3,M=2),20000,g);B=A.baner(th,31000,P=NB,years=YR,M=2,start=1,hale=True);Aa,r,_=A.normal_lik(th,u);D=(Aa.diagonal()+1e-9*Aa.diagonal().max()).sqrt();C_=Aa/D/D[:,None];C_.diagonal().add_(1e-3);Lc=torch.linalg.cholesky(C_);dirs=[loes_gn(Aa,r,1e-3),loes_gn(Aa,r,1e-1)]+[torch.linalg.solve_triangular(Lc.T,torch.randn(A.P,1,device='cuda',generator=g).double(),upper=True)[:,0]/D for _ in range(3)]
dirs=torch.stack([q*(4e-3/float((q@Aa@q).sqrt())) for q in dirs]);T=YR*100;w=(A.beta**torch.arange(T,device='cuda',dtype=torch.double))/100;pr=torch.zeros(NB,len(dirs),device='cuda').double();tid=time.time()
for t in range(T):
    if t%3: continue                       # hvert tredje steg, vekt 3
    k=dict(jd=torch.full((NB,),t%100,device='cuda',dtype=torch.int32),x=B['x'][t].contiguous(),S=B['S'][t].contiguous());M,K,Sa=A.metrikk(th,k,1e-3)
    for i in range(0,NB,256): sl=slice(i,i+256);J=A.Jf(th.float(),{a_:b_[sl] for a_,b_ in k.items()},K[sl],Sa[sl])@dirs.float().T;pr[sl]+=3*w[t]*torch.einsum('pik,pij,pj->pk',J,M[sl],B['g'][t][sl]).double()
m=len(dirs);print('3 retning | adjungert (se) | simulert med steg 0,5 (se) | med steg 0,1 (se), i % av verdien');R=[]
for hh in (.5,.1): y=torch.cat([A.verdi(torch.cat([th+hh*dirs,th-hh*dirs]),31100+s,1024,YR,VP) for s in range(4)],1);dv=(y[:m]-y[m:])/(2*hh);b0=float(y.mean());R.append((100*dv.mean(1)/b0,100*dv.std(1)/4096**.5/b0))
for i in range(m): print('   %-10s %+.5f (%.5f)  %+.5f (%.5f)  %+.5f (%.5f)'%(['GN 1e-3','GN 1e-1','tilf 1','tilf 2','tilf 3'][i],100*float(pr[:,i].mean())/b0,100*float(pr[:,i].std())/NB**.5/b0,*(float(q[i]) for r_ in R for q in r_)),flush=True)
print('%.0f s, storste minne %.1f GB'%(time.time()-t0,torch.cuda.max_memory_allocated()/1e9))
