"""Uavhengig kryssjekk i torch med repoets koeffisienter, kutt-evaluering og tilfeldige tall: tunet SDDP og GN-PINN. python kryss.py n P aar froe nett.npy tunedR.json
De lagrede PINN-policyene mot utunet SDDP.jl (xint), uten og med veggregel i simulatoren. python gamle.py n P aar froe"""
import sys,os,sysj,cpu
import math,torch
torch.set_num_threads(cpu.NT)
from floquet import system as sy
from floquet.perf_cuda import cut_Wfun_bmm
from floquet.sddpjl import best_checkpoint,load_jl,model_name
from floquet.evaluate import chain_W
torch.set_grad_enabled(False)
n,NP,Y,SEED=map(int,sys.argv[1:5]);assert SEED!=99
s=sy.make_system(n,head=True);T=sy.Torch(s);sd,_=load_jl(s,best_checkpoint(n,True,model_name(n,True)+'_long'))
Wx=cut_Wfun_bmm(sd,T,scale=1/sd.delta,x_interp=True);Wn=cut_Wfun_bmm(sd,T,scale=1/sd.delta,x_interp=False)
P=lambda f,W0:chain_W(T,torch.load(os.path.join(sysj.REPO,'results',f),weights_only=False,map_location='cpu'),W0)
h=lambda S:1+T.head*(S-.5) if hasattr(T,'head') else 1+torch.tensor(s.head,dtype=S.dtype)*(S-.5)
def sim(W,rule,dt=.01):
    g=torch.Generator().manual_seed(SEED);x=torch.zeros(NP,dtype=sy.DT);S=torch.full((NP,n),.5,dtype=sy.DT);D=torch.zeros(NP,dtype=sy.DT);sp=0.
    for j in range(Y*100):
        t=torch.full((NP,),(j*dt)%1.,dtype=sy.DT);Pp=T.mu(t)+x;q=T.q(t);H=h(S);w=W(t,x.clamp(-sy.X_HALF,sy.X_HALF),S)
        lo=torch.minimum(((S-1)*T.C[None]/dt+q).clamp_min(0),T.ubar[None]) if rule else torch.zeros_like(S)
        uf=lambda U:torch.maximum(torch.minimum((H*(Pp-s.gamma*U)[:,None]-w)/T.eps[None],T.ubar[None]),lo)
        a=torch.zeros(NP,dtype=sy.DT);b=(H*T.ubar[None]).sum(1)
        for _ in range(24): m=.5*(a+b);o=(H*uf(m)).sum(1)>m;a=torch.where(o,m,a);b=torch.where(o,b,m)
        u=torch.minimum(uf(.5*(a+b)),S*T.C[None]/dt+q);r,_=sy.reward(T,Pp,u,S);D+=math.exp(-s.rho*j*dt)*r*dt
        z0=torch.randn(NP,generator=g,dtype=sy.DT);z=torch.randn(NP,n,generator=g,dtype=sy.DT)
        Sn=S+(q-u)/T.C[None]*dt+(T.nu/T.C)[None]*torch.sqrt((4*S*(1-S)).clamp_min(0)*dt)*z
        if j>=500: sp+=float((Sn-1).clamp_min(0).mul(T.C[None]).sum(1).mean())
        S=Sn.clamp(0,1);x=x-s.a*x*dt+torch.sqrt(T.sigma2(t)*dt)*z0
    return D,sp/(Y-5)
import json,numpy as np
WK=52
def tint(t,x,S):
    w=(t*WK+1e-9).floor();f=t*WK-w;a=Wx(((w-1)%WK+.5)/WK,x,S);b=Wx((w%WK+.5)/WK,x,S);return a,b,f[:,None]
v=json.load(open(sys.argv[6]))['mean'];co=torch.tensor([i%2 for i in range(n)],dtype=sy.DT);m=lambda a,b:a*(1-co)+b*co
def Wt(t,x,S): a,b,f=tint(t,x,S);W=(1-v[0])*b+v[0]*((1-f)*a+f*b);return v[1]*W-m(v[2],v[3])*(S-.5)-m(v[4],v[5])*(S-v[6]).clamp_min(0)
th=np.load(sys.argv[5])[0];d=5+3*n;w=28;L=[];i=0      # ravel_pytree: (W,b) lag for lag
for a,b in((w,d),(w,w),(w,w),(1,w)): L.append((torch.tensor(th[i:i+a*b].reshape(a,b)),torch.tensor(th[i+a*b:i+a*b+a])));i+=a*b+a
assert i==len(th)
def Wp(t,x,S):
    with torch.enable_grad():
        S=S.double().requires_grad_(True);T2=2*math.pi*t.double()[:,None];h_=torch.cat([torch.cos(T2),torch.sin(T2),torch.cos(2*T2),torch.sin(2*T2),x.double()[:,None],2*S-1,torch.exp((S-1)/.08),torch.exp(-S/.08)],1)
        for A,b in L[:-1]: h_=torch.tanh(h_@A.T+b)
        return (torch.autograd.grad((h_@L[-1][0].T).sum(),S)[0]/T.C[None].double()).to(sy.DT)
R={}
for k,W in(('tunet',Wt),('PINN',Wp),('xint',Wx)): R[k],sp=sim(W,1);print('torch n',n,'froe',SEED,k,'%.4f'%R[k].mean(),'flom %.2f%%'%(100*sp),flush=True)
for k in('PINN','xint'): g=R[k]-R['tunet'];print('  %s mot tunet %+.3f %% (se %.3f)'%(k,100*g.mean()/R['tunet'].mean(),100*g.std()/NP**.5/R['tunet'].mean()),flush=True)
