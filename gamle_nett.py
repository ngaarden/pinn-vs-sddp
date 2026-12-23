"""De lagrede PINN-policyene mot utunet SDDP.jl (xint), uten og med veggregel i simulatoren. python gamle.py n P aar froe"""
import sys,os; import sysj,cpu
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
F=[('arm1 s0','cpi_final_V1_winner_arm1_near_s0_head_from_sddpjl_long_n4_policy.pt',Wn),('arm2 s4','cpi_final_V1_winner_arm2_xint_s4_head_from_sddpjl_long_n4_policy.pt',Wx)] if n==4 else [('arm1','cpi_pv_V1_winner_s0_head_from_sddpjl_long_n8_policy.pt',Wn),('arm2','cpi_pv_V1_winner_xint_s0_head_from_sddpjl_long_n8_policy.pt',Wx)]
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
for rule in(0,1):
    b=None
    for k,W in [('xint',Wx)]+[(k,P(f,W0)) for k,f,W0 in F]:
        d,sp=sim(W,rule);b=d if b is None else b;g=d-b
        print('n',n,'veggregel',rule,k,'%.4f'%d.mean(),'%+.4f%% (se %.4f)'%(100*g.mean()/b.mean(),100*g.std()/NP**.5/b.mean()),'flom %.2f%%'%(100*sp),flush=True)
