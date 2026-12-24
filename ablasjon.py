"""Trengs PINN-treningen? Lager startnett av samme arkitektur UTEN HJB-likningen, som saa faar noeyaktig samme finpuss paa inntekt (direkte.py):
  tilf: tilfeldige vekter   regel: tilpasset startregelens vannverdier   sddp: tilpasset vannverdiene til den tunede SDDP-en (SDDP faar da samme hjelp som PINN)
python ablasjon.py ev|16x3|16x4 kutt parfil sek froe,..   -> nett/abl_<sys>_<type>_s*.npy. Bare froe 7 i vurderingen."""
import sys
from ev import *
from dbell import steg,vj
from hale import *
q=sys.argv[1];EV=q=='ev';n,d=(4,3) if EV else map(int,q.split('x'));sy=ev_sy() if EV else fpsys(n,True,d);H=365 if EV else 100;c=KuttZ(sys.argv[2],sy);j=json.load(open(sys.argv[3]));par,la=(j['sddp'],j['LA']) if EV else ([v['par'] for k,v in j.items() if os.path.basename(sys.argv[2])[:-4] in k and isinstance(v,dict) and 'par' in v][0],int(os.environ.get('LS','-3')));sek=float(sys.argv[4]);D=Dommer(sy,True)
A,B,Jn,xg,sc=c.arr;W_=c.W;niv=[];kp=c.K
while kp: niv.append(kp&15);kp>>=4
Kt=int(np.prod(niv));v=utvid([par],n)[0];sdl=torch.tensor(sy.sdl,device='cuda').float();XE=float(os.environ['FP_EKS'])*sdl;M=torch.arange(c.J,device='cuda')
def kuttW(w,x,S):
    o=torch.zeros(len(x),dtype=torch.long,device='cuda');st=1;lo=[];fr=[]
    for k,L in enumerate(niv):
        X=xg[w,k,:L].contiguous()
        if L==1: lo.append(torch.zeros_like(o));fr.append(torch.zeros(len(x),device='cuda'));continue
        l=(torch.searchsorted(X,x[:,k:k+1].contiguous())[:,0]-1).clamp(0,L-2);a=X.gather(1,l[:,None])[:,0];b=X.gather(1,l[:,None]+1)[:,0];E=torch.maximum(XE[k],X[:,-1]);lo.append(l);fr.append((torch.minimum(torch.maximum(x[:,k],-E),E)-a)/(b-a))
    W=torch.zeros_like(S)
    for e in range(2**d):
        g=torch.ones(len(x),device='cuda');o=w*Kt;st=1
        for k,L in enumerate(niv): b=(e>>k)&1;g=g*(fr[k] if b else 1-fr[k]);o=o+(lo[k]+min(b,L-1))*st;st*=L
        a=A[o]+torch.einsum('njk,nk->nj',B[o],S);a=torch.where(M[None]<Jn[o][:,None],a,torch.full_like(a,1e30));W+=g[:,None]*B[o,a.argmin(1)]*sc
    return W
def sddpW(t,x,S):
    j_=t*W_;w=torch.floor(j_+1e-4).long()%W_;f=(j_-torch.floor(j_+1e-4)).float();b=kuttW(w,x,S);a=kuttW((w-1)%W_,x,S);b=b+(v[0]*(1-f))[:,None]*(a-b);return v[2:2+n]*b-v[2+n:2+2*n]*(S-.5)-v[2+2*n:]*(S-v[1]).clamp_min(0)
KH=torch.tensor([sum((sy.hk[k] if len(sy.hk) else 1.) for k in range(i,(i//4+1)*4)) for i in range(n)],device='cuda').float()
regelW=lambda t,x,S:(KH*(.6-.6*(S-.5))) if EV else KH*.5-(S-.5)
C=torch.tensor(sy.C,device='cuda').float();xm=torch.tensor(sy.xm,device='cuda').float()
def tilstander(N,gen):
    """tilstander langs den tunede SDDP-ens baner (3/4) og jevnt (1/4)"""
    Z=[];st=torch.full((N//50,n),.5,device='cuda');x=torch.zeros(N//50,d,device='cuda');a=torch.zeros(N//50,device='cuda',dtype=torch.float64);f=a.clone();kj=D.kjerne();P=N//50;px=c.par([par])
    for i in range(3*H):
        kj('simK',P,la,1,P,i,1,H,1,px.shape[1],px,A,B,Jn,xg,sc,c.K,c.W,c.J,torch.randn(1,n+d,P,device='cuda',generator=gen),st,x,a,f)
        if i>=H//2 and i%7==0: Z.append(torch.cat([torch.full((P,1),((i+1)%H)/H,device='cuda'),x.clamp(-xm,xm),st],1))
    Z=torch.cat(Z);m=len(Z)//3;U=torch.cat([torch.randint(H,(m,1),device='cuda',generator=gen)/H,(1.5*sdl*torch.randn(m,d,device='cuda',generator=gen)).clamp(-xm,xm),torch.rand(m,n,device='cuda',generator=gen)],1);return torch.cat([Z,U])
gen=torch.Generator('cuda').manual_seed(4000);Z=tilstander(20000 if EV else 60000,gen);print('punkter',len(Z),flush=True);ny={}
for ty in os.environ.get('TYPER','tilf,regel,sddp').split(','):
    fW=sddpW if ty=='sddp' else regelW;ny[ty]=[]
    if ty!='tilf': mal=torch.cat([fW(z[:,0],z[:,1:1+d],z[:,1+d:]) for z in Z.split(20000)])
    for sd in map(int,sys.argv[5].split(',')):
        g=Nett(sy,True,28,3,0,sd);th=g.th.float().clone()
        if ty!='tilf':
            # Gauss-Newton (LM) i float64 paa vannverdien langs en tilfeldig fortegnsretning per punkt: (dV/dS . e/C) = (W_maal . e)
            t0=time.time();i=0;N=6144;g.dt=torch.float64;xs0=g.xs;g.xs=g.xs.double();g.th=th.double();lam=1e-2;eh=1e-3;Cd=C.double();Zd=Z.double();md=mal.double();fv=1.
            def rj(z,e,m,J=True):
                a_=z.clone();b_=z.clone();r=eh*e/Cd;s_=r.norm(dim=1,keepdim=True);r=r/s_*eh;a_[:,1+d:]+=r;b_[:,1+d:]-=r;Va,Ja=vj(g,a_,J);Vb,Jb=vj(g,b_,J);k_=(s_/eh)[:,0]/(2*eh);return (Va-Vb)*k_-(m*e).sum(1),((Ja-Jb)*k_[:,None] if J else None)
            while time.time()-t0<sek:
                ix=torch.randint(len(Z),(N,),device='cuda',generator=gen);e=torch.randint(0,2,(N,n),device='cuda',generator=gen).double()*2-1;R,Jq=rj(Zd[ix],e,md[ix]);hu=(2.5*1.4826*R.abs().median()/R.abs().clamp_min(1e-12)).clamp_max(1);L0=(hu*R*R).mean();Jw=Jq*hu.sqrt()[:,None];A_=Jw.T@Jw/N;gr=Jw.T@(R*hu.sqrt())/N;dd=(A_.diagonal()+1e-9).sqrt();A_=A_/dd/dd[:,None]
                for _ in range(4):
                    M_=A_.clone();M_.diagonal().add_(lam);L_,_i=torch.linalg.cholesky_ex(M_);dl=torch.cholesky_solve((gr/dd)[:,None],L_)[:,0]/dd;gm=g.th;g.th=gm-dl;R2=rj(Zd[ix],e,md[ix],False)[0]
                    if float((hu*R2*R2).mean())<float(L0): lam=max(lam/3,1e-7);break
                    g.th=gm;lam*=5
                i+=1
            ix=torch.randperm(len(Z),device="cuda")[:20000];e=torch.randint(0,2,(len(ix),n),device='cuda').double()*2-1;R=rj(Zd[ix],e,md[ix],False)[0];th=g.th.float();g.dt=torch.float32;g.xs=xs0
            print('%s s%d %d GN-steg, avvik i vannverdi per magasin rms %.4f, median %.4f (typisk vannverdi %.3f)'%(ty,sd,i,float(R.pow(2).mean()/n)**.5,float(R.abs().median())/n**.5,float(mal.abs().mean())),flush=True)
        g.th=th.double();R=steg(g,Z[torch.randperm(len(Z),device='cuda')[:20000]],1/H,1,J=False)[0];g.th[-1]-=float(R.mean())/H/(1-math.exp(-sy.rho/H));np.save('nett/abl_%s_%s_s%d.npy'%(q,ty,sd),g.th.cpu().numpy());ny[ty].append(g.th.float())
VS=sddp_v(c,sy);Y=10 if EV else 20;ps=[('kutt',c,c.par([par]))]+[('nett',torch.stack(t)) for t in ny.values()];o=medhale(D,D.run(ps,P=512,years=Y,seed=7,my=H,LA=[la]+[1]*len(ny)),Y,VS)
for k,a in zip(ny,o[1:]): print('froe 7, FOER finpuss: %-6s mot tunet SDDP %s'%(k,[round(pct(b,o[0][0])[0],3) for b in a]),flush=True)
