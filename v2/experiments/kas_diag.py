"""dJ/dS0 fra den adjungerte (Lam_0 + e_0) mot parede simuleringer med endret startvann, uendret simK. Samme baner i begge. Verdi per vannenhet."""
import sys;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];A=Adj(n,d);th=torch.tensor(np.load(fil),device='cuda').float().contiguous();VP=pinn_v(A.sy,True,fil);k0=A.D.kjerne();P=8192;t0=time.time();h=.02;mag=[0,1,2,3,4,7]
g0=Nett(A.sy,True,28,3,0,0);VT=lambda t,x,S:torch.cat([g0.V(th,torch.cat([torch.full((len(a),1),t,device='cuda'),a.clamp(-A.XM,A.XM),b],1)) for a,b in zip(x.split(200000),S.split(200000))])
def J(S0,T,seed):
    K=len(S0);S=S0.repeat_interleave(P,0).contiguous();x=torch.zeros(K*P,A.d,device='cuda');D=torch.zeros(K*P,device='cuda').double();F=D.clone();g=torch.Generator('cuda').manual_seed(seed)
    for j in range(0,T,20): m=min(20,T-j);k0('simK',K*P,1,K,P,j,m,100,0,len(th),th[None].contiguous().expand(K,-1).contiguous(),None,None,None,None,None,0,0,0,torch.randn(m,n+A.d,P,device='cuda',generator=g),S,x,D,F)
    return (D+math.exp(-A.sy.rho*T/100)*VT(T%100/100,x,S).double()).view(K,P)
for T in (1,10,100,300):
    S0=torch.full((2*len(mag),n),.5,device='cuda')
    for a,i in enumerate(mag): S0[2*a,i]+=h;S0[2*a+1,i]-=h
    y=J(S0,T,555);q=(y[::2]-y[1::2])/(2*h);sim=q.mean(1)/A.C[mag].double();se=q.std(1)/P**.5/A.C[mag].double()
    S=torch.full((1,n),.5,device='cuda').contiguous();x=torch.zeros(1,A.d,device='cuda');L,W=torch.empty(1,n,device='cuda'),torch.empty(1,n,device='cuda');A.kj('lesK',1,1,0,100,th,x,S,L,W);
    print('T=%3d simulert e0: '%T+' | '.join('%d %+.4f (%.4f)'%(i,sim[a]-L[0,i],se[a]) for a,i in enumerate(mag)),flush=True)
    for tak in (.1,.3,1.,1e9): b=A.baner(th,31000,P=2048,T=T,M=2,start=1,hale=True,tak=tak);e=b['e0'];print('   adj tak %-6.0e: '%tak+' | '.join('%d %+.4f (%.4f)'%(i,e[:,i].mean(),e[:,i].std()/2048**.5) for i in mag)+' | g rms %.4f'%b['g'].pow(2).mean().sqrt(),flush=True)
print('%.0f s'%(time.time()-t0))
