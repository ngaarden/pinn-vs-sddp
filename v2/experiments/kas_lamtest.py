"""Skyggeprisen lam = Lam + e i tilstander LANGS banene, mot simulering med tilfeldig fortegn paa startvannet. Feil per plass i vassdraget og fyllingsgrad. python .. n d nett"""
import sys;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];A=Adj(n,d);th=torch.tensor(np.load(fil),device='cuda').float().contiguous();VP=pinn_v(A.sy,True,fil);k0=A.D.kjerne();t0=time.time();g=torch.Generator('cuda').manual_seed(12);P=1998;T=100;h=.004;z0=lambda *q:torch.zeros(*q,device='cuda')
b=A.baner(th,30950,P=P//3,years=6,ch=10);S0=torch.cat([b['S'][t] for t in (300,400,500)]).contiguous();x0=torch.cat([b['x'][t] for t in (300,400,500)]).contiguous();del b
L,W=torch.empty(P,n,device='cuda'),torch.empty(P,n,device='cuda');A.kj('lesK',P,P,0,100,th,x0,S0,L,W);e=torch.stack([A.baner(th,31000+q,P=P,T=T,M=2,start=(S0,x0),hale=True,ch=5,tak=float(os.environ.get('TAK','.3')))['e0'] for q in range(1)]).mean(0)
def J(S,seed):
    S,x=S.clone().contiguous(),x0.clone();D=z0(P).double();F=z0(P).double();c=torch.Generator('cuda').manual_seed(seed)
    for j in range(0,T,20): k0('simK',P,1,1,P,j,20,100,0,len(th),th[None].contiguous(),None,None,None,None,None,0,0,0,torch.randn(20,n+A.d,P,device='cuda',generator=c),S,x,D,F)
    return D+math.exp(-A.sy.rho*T/100)*VP(x,S).double()
num=z0(P,n).double();den=z0(P,n).double()
for q in range(24): s=torch.randint(0,2,(P,n),device='cuda',generator=g)*2.-1;a,c=(S0+h*s).clamp(0,1),(S0-h*s).clamp(0,1);dv=((a-c)*A.C).double();R=J(a,800+q)-J(c,800+q)-((L+e)*dv).sum(1);num+=R[:,None]*dv;den+=dv*dv
print('feil i lam (simulert minus adjungert), se i parentes. Rader: plass i vassdraget');B=[0,.002,.05,.2,.8,.95,.998,1.001];r=num/den.clamp_min(1e-30)
for pos in range(4):
    o=[]
    for lo,hi in zip(B[:-1],B[1:]): m=((S0>=lo)&(S0<hi));m[:,[i for i in range(n) if i%4!=pos]]=False;k=int(m.sum());o.append('S%.3g-%.3g (%4.1f %%): %+.4f (%.4f) e %+.3f'%(lo,min(hi,1),100*k/(P*n/4),float(r[m].mean()),float(r[m].std())/max(k,1)**.5,float(e[m].mean())) if k>30 else '-')
    print(pos,' | '.join(o),flush=True)
print('%.0f s'%(time.time()-t0))
