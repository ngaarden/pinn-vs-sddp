"""Uavhengige kontroller av vaerfaktoren. python ev_test.py [nett.npy]
 1 residual mot float64-autodiff + L-BFGS-B   2 simulatoren mot egen python-simulator (scipy-kontroll) med vannbalanse   3 kuttutvalg i C++ mot numpy   4 laast forventning E[exp(y-v/2)]=1"""
import sys;from ev import *
from scipy.optimize import minimize
sy=ev_sy();n,d=4,3;f=sys.argv[1] if len(sys.argv)>1 else 'nett/ev/t10_w28prove_s0.npy';T=lambda v:np.array(v,float);C,w,ub,eps,hk=map(T,(sy.C,sy.w,sy.ubar,sy.eps,sy.hk));eb=.5*eps;v=sy.vaer['v'];wv=np.r_[0,0,0]
def kontroll(P,W,q,lo=None,hi=None):
    """maks P U - g/2U^2 - eps/2 u^2 - eb/2 b^2 + sum W (q+o_{i-1}-o_i) med SLSQP/L-BFGS; lo<=o_i-o_{i-1}<=hi"""
    L=lambda y:-((P*(hk@y[:4])-.5*sy.gamma*(hk@y[:4])**2-.5*(eps*y[:4]**2).sum()-.5*(eb*y[4:]**2).sum())+(W*(q-(y[:4]+y[4:])+np.r_[0,(y[:4]+y[4:])[:3]])).sum());dW=W-np.r_[W[1:],0];dL=lambda y:np.r_[-(P*hk-sy.gamma*(hk@y[:4])*hk-eps*y[:4]-dW),eb*y[4:]+dW];bd=[(0,b) for b in ub]+[(0,None)]*4
    if lo is None: return min((minimize(L,q0,jac=dL,bounds=bd,method='L-BFGS-B',options=dict(ftol=1e-15,gtol=1e-10,maxiter=2000)) for q0 in(np.r_[.5*ub,0*ub],np.r_[0*ub,.1*ub])),key=lambda r:r.fun)
    net=np.eye(4)-np.eye(4,k=-1);A=np.c_[net,net];b0=[];co=[dict(type='ineq',fun=lambda y:A@y-lo,jac=lambda y:A),dict(type='ineq',fun=lambda y:hi-A@y,jac=lambda y:-A)];x=np.minimum(np.cumsum(np.maximum(lo,0))+.0,1e9);y0=np.r_[np.minimum(x,ub),np.maximum(x-ub,0)]
    return min((minimize(L,q0,jac=dL,bounds=bd,constraints=co,method='SLSQP',options=dict(ftol=1e-14,maxiter=500)) for q0 in(y0,np.r_[.5*ub,.1*ub])),key=lambda r:r.fun if r.success and min((A@r.x-lo).min(),(hi-A@r.x).min())>-1e-7 else 1e9)
# 1
g=Nett(sy,True,28,3,0,1);g.ka=0.;g.th=torch.tensor(np.load(f),device='cuda').double();N=400;gen=torch.Generator('cuda').manual_seed(1);sd=torch.tensor(sy.sd,device='cuda').float();z=torch.cat([torch.rand(N,1,device='cuda',generator=gen),sd*torch.randn(N,d,device='cuda',generator=gen),torch.rand(N,4,device='cuda',generator=gen)],1);R=g.res(g.th,z).double().cpu().numpy()
torch.set_grad_enabled(True);y=z.double().clone().requires_grad_(True);g.dt=torch.float64;g.xs=torch.tensor(sy.xs,device='cuda').double();V=g.V(g.th,y);G=torch.autograd.grad(V.sum(),y,create_graph=True)[0];H=[torch.autograd.grad(G[:,1+k].sum(),y,retain_graph=True)[0][:,1+k].detach().cpu().numpy() for k in range(d)];torch.set_grad_enabled(False);G,V,Y=[a.detach().cpu().numpy() for a in(G,V,z.double())];rr=[]
nq=lambda t:np.array([1+sum(h[2*k]*math.cos(2*math.pi*(k+1)*t)+h[2*k+1]*math.sin(2*math.pi*(k+1)*t) for k in range(4)) for h in sy.vaer['harm']])
for i in range(120):
    t,x=Y[i,0],Y[i,1:1+d];P=1+sy.mu_amp*math.cos(2*math.pi*t)+x[0]+x[1];q=w*nq(t)*math.exp(x[2]-v/2);r=kontroll(P,G[i,1+d:]/C,q);rr.append(sy.rho*V[i]-(G[i,0]+sum(-a*x[k]*G[i,1+k]+.5*s*s*H[k][i] for k,(a,s,*_) in enumerate(sy.fac)))+r.fun)
rr=np.array(rr);print('1 residual mot autodiff+L-BFGS-B: maks %.1e, typisk |R| %.1e'%(abs(rr-R[:120]).max(),abs(rr).mean()),flush=True)
# 2 en bane, startregel som policy, 60 dager fra noen starttider
D=Dommer(sy,True);rng=np.random.default_rng(5);Z=torch.randn(120,7,1,device='cuda',generator=gen);KH=np.array([hk[i:].sum() for i in range(4)]);S=np.full(4,.5);x=np.zeros(3);tot=0.;tap=0.;mx=0;feil=0
o=D.run([('heur',)],P=1,years=1,seed=7,my=365,Zf=lambda jn,_c=[0]:(_c.__setitem__(0,_c[0]+jn),Z[_c[0]-jn:_c[0]] if _c[0]<=120 else torch.zeros(jn,7,1,device='cuda'))[1])
Sg=[];kj=D.kjerne();s_=torch.full((1,4),.5,device='cuda');x_=torch.zeros(1,3,device='cuda');d_=torch.zeros(1,device='cuda',dtype=torch.float64);f_=d_.clone();vb=0
for j in range(120):
    t=j/365;P=1+sy.mu_amp*math.cos(2*math.pi*t)+x[0]+x[1];q=w*nq(t)*math.exp(x[2]-v/2);W=KH*(.6-.6*(S-.5));r=kontroll(P,W,q,(S-1)*C*365+q,S*C*365+q);u,b=r.x[:4],r.x[4:];ow=u+b;U=hk@u;rew=P*U-.5*sy.gamma*U*U-.5*(eps*u*u).sum()-.5*(eb*b*b).sum();tot+=math.exp(-sy.rho*j/365)*rew/365;S1=S+(q+np.r_[0,ow[:3]]-ow)*1/365/C;assert S1.min()>-1e-6 and S1.max()<1+1e-6,S1;zz=Z[j,:,0].cpu().numpy();x=x+np.array([-a*x[k]/365+s*math.sqrt(1/365)*zz[k] for k,(a,s,*_) in enumerate(sy.fac)])
    kj('simK',1,0,1,1,j,1,365,2,0,Z,None,None,None,None,None,0,0,0,Z[j:j+1].contiguous(),s_,x_,d_,f_);S=S1.clip(0,1);mx=max(mx,abs(S-s_[0].cpu().numpy()).max(),abs(x-x_[0].cpu().numpy()).max());S=s_[0].double().cpu().numpy();x=x_[0].double().cpu().numpy()
print('2 simulator mot python/SLSQP, 120 doegn: maks avvik i S,x %.1e, verdi %.6f mot %.6f'%(mx,float(d_[0]),tot),flush=True)
# 4
y=math.sqrt(v)*torch.randn(4000000,device='cuda',dtype=torch.float64);print('4 E exp(y-v/2) = %.4f'%float(torch.exp(y-v/2).mean()))
import ev_sddp as SC
class Q: pass
rng=np.random.default_rng(0);K,n_,M=3,4,24;a=SC.Rask.__new__(SC.Rask);m=Q();m.n,m.K,m.W=n_,K,1;a.m=m;a.Jm=40;a.gen=20;J=30;a.A=np.zeros((K,40));a.B=np.zeros((K,n_,40));a.Jn=np.array([J,J-5,J-9],np.int32)
sl=rng.random((K,J,n_))*2;c=rng.random((K,J,n_));a.A[:,:J]=5+(sl*(c-.0)).sum(-1)*-.5+rng.random((K,J))*.1;a.B[:,:,:J]=sl.transpose(0,2,1);a.pool=[rng.random((1,60,n_)) for _ in range(3)];na=5-rng.random((K,M));nb=rng.random((K,M,n_))*2;b=SC.E0.Rask.__new__(SC.E0.Rask);b.__dict__.update({k:(x.copy() if isinstance(x,np.ndarray) else x) for k,x in a.__dict__.items()});a.sett(0,na,nb,False);SC.E0.Rask.sett(b,0,na,nb,False);print('3 kuttutvalg C++ mot numpy:',(a.Jn==b.Jn).all(),max(abs(a.A[k,:a.Jn[k]]-b.A[k,:a.Jn[k]]).max() for k in range(K)),a.Jn)
