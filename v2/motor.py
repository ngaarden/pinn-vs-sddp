"""Parallelle virtuelle magasiner: K policyer paa samme eksogene bane, med Gram-matrise av handlingene (H-metrikken), og valgfri evaluering av faste blandinger.
Bygger paa v1-kjernen fp_sim.cu (uendret); kildeteksten faar bare et lesende opptak av (u,b,U), som i mix_economics.py."""
import plattform
from ev import *
from hale import *
import fp_gpuk as gpu
ROT,V2=plattform.ROT,plattform.V2
LAAST=(99,101,103)
NT_,NP_=8,22;KORR=NT_*NP_ if os.environ.get('KORR') else 0
KORRKODE=r'''
#define NPAR (NI*HW+HW+(DEP-1)*(HW*HW+HW)+HW+1)
#define DK_ .03f
// T: 1,cos,sin,cos2,sin2,x0,x1,y (skalert). p(S): s_i, s_i^2/2, s_i^3/3 (4 hver), s1 s2 , s3 s4 (s=S-1/2), exp(-S/DK) og exp((S-1)/DK) (4 hver)
FN void netk_(const float*v,float t,const float*x,const float*S,float*W){net_(v,t,x,S,W);const float*c=v+NPAR;float T[8],b[22],s[4];T[0]=1;T[1]=cosf(TPI*t);T[2]=sinf(TPI*t);T[3]=cosf(2*TPI*t);T[4]=sinf(2*TPI*t);for(int k=0;k<3;k++)T[5+k]=XSK_[k]*x[k];
  for(int j=0;j<22;j++){b[j]=0;for(int m=0;m<8;m++)b[j]+=T[m]*c[m*22+j];}for(int i=0;i<4;i++)s[i]=S[i]-.5f;
  for(int i=0;i<4;i++)W[i]+=(b[i]+b[4+i]*s[i]+b[8+i]*s[i]*s[i]+(i==0?b[12]*s[1]:i==1?b[12]*s[0]:i==2?b[13]*s[3]:b[13]*s[2])-b[14+i]*expf(-S[i]/DK_)+b[18+i]*expf((S[i]-1)/DK_))/C_[i];}
'''
class Kilde:
    def __truediv__(s,n): return s if n=='fp_sim.cu' else ROT/n
    def read_text(s):
        q=(ROT/'fp_sim.cu').read_text()
        def b(x,y):
            nonlocal q
            assert q.count(x)==1,x
            q=q.replace(x,y)
        b('float&ub_t){','float&ub_t,float* rec=nullptr){')
        b('ub_t=U;','ub_t=U;if(rec){for(int i=0;i<NN;i++){rec[i]=u[i];rec[NN+i]=o[i]-u[i];}rec[2*NN]=U;}')
        i=q.index('void simK(');j=q.index('){',i);q=q[:j]+',float* rec'+q[j:]
        b('frem_(t,dt,x,S,W,z,P,r,fl,U);','frem_(t,dt,x,S,W,z,P,r,fl,U,rec+((j-j0)*P*npol+k)*(2*NN+1));')
        if KORR:      # eksperiment E: W += grad(phi)/C, koeffisientene ligger bak nettvektene i samme parameterrad. KORR er antall koeffisienter
            i=q.index('FN void heur_(');q=q[:i]+KORRKODE+q[i:]
            a='FN void verdi_('                                # alle bruk av nettet etter dette punktet gaar via netk_
            i=q.index(a);h_,t_=q[:i],q[i:];q=h_+t_.replace('net_(','netk_(')
        return q
gpu.HER=Kilde()
SY=ev_sy();N4=4;MY_=365
KOST=torch.tensor([*SY.eps,*[e/2 for e in SY.eps],SY.gamma],device='cuda',dtype=torch.double)
HK=torch.tensor(SY.hk,device='cuda').double();EPS=torch.tensor(SY.eps,device='cuda').double();UB=torch.tensor(SY.ubar,device='cuda').double();CC=torch.tensor(SY.C,device='cuda').double()
_K={}
def kjerne(HW=28):
    if HW not in _K: _K[HW]=gpu.Kjerne(SY,True,HW,3,0)
    return _K[HW]
class Pol:
    """en gruppe policyer: nett (K,P) eller kutt (par K,14)"""
    def __init__(s,navn,ty,par,HW=28,kutt=None,LA=1): s.navn,s.ty,s.par,s.HW,s.kutt,s.LA=list(navn),ty,par,HW,kutt,LA;s.K=len(par)
def nettpol(filer,HW=28): return Pol([os.path.basename(f)[:-4] for f in filer],0,torch.stack([torch.tensor(np.load(f)).float() for f in filer]).cuda().contiguous(),HW)
def kuttpol(navn,c,par,LA): return Pol(navn,1,c.par(par),28,c,LA)
def pris(x,t): return 1+SY.mu_amp*math.cos(2*math.pi*t)+x[:,0].double()*SY.fac[0][3]+x[:,1].double()*SY.fac[1][3]
def omfordel(o,P):
    """Eksperiment F: maks over u ved fast utloep o (N,4). u_i=clip((k_i(P-gU)+e_i o_i/2)/(1.5 e_i),0,min(o,ub)); skalar rot i U ved halvering (hoeyresiden er ikke-oekende i U)."""
    hi=torch.minimum(o,UB);k=HK;f=lambda U:torch.minimum(((k*(P-SY.gamma*U)[:,None]+.5*EPS*o)/(1.5*EPS)).clamp_min(0),hi)
    a=torch.zeros_like(P);b=hi@k
    for _ in range(40): m=(a+b)/2;g=f(m)@k>m;a=torch.where(g,m,a);b=torch.where(g,b,m)
    return f((a+b)/2)
def inntekt(u,b,P): e=u@HK;return P*e-.5*SY.gamma*e*e-.5*((u*u+.5*b*b)*EPS).sum(-1)
def kjor(grupper,seed,P=1024,years=20,gram=True,W=None,F=False):
    """Returnerer cash (K,P), S (K,P,4), x (P,3), G (P,K,K) mot policy 0. W (M,K): blandinger som ogsaa regnes direkte (uten Gram-identiteten); F: omfordeling av samlet utloep i blandingene.
    Stoeyen trekkes i blokker paa 20 steg som i Dommer, saa samme froe gir samme baner."""
    assert seed not in LAAST;K=sum(g.K for g in grupper);n,d=4,SY.d;gen=torch.Generator('cuda').manual_seed(seed)
    st=[[torch.full((g.K*P,n),.5,device='cuda'),torch.zeros(g.K*P,d,device='cuda'),torch.zeros(g.K*P,device='cuda',dtype=torch.double),torch.zeros(g.K*P,device='cuda',dtype=torch.double)] for g in grupper]
    G=torch.zeros(P,K,K,device='cuda',dtype=torch.double) if gram else None;tot=years*365
    M=0 if W is None else len(W);dir_=torch.zeros(M,P,device='cuda',dtype=torch.double);dF=torch.zeros(M,P,device='cuda',dtype=torch.double);xx=torch.zeros(P,d,device='cuda');gpu.Brems.les()
    for j0 in range(0,tot,20):
        m=min(20,tot-j0);Z=torch.randn(m,n+d,P,device='cuda',generator=gen);B=[]
        for g,(S,x,D,Fl) in zip(grupper,st):
            buf=torch.empty(m,g.K,P,9,device='cuda');q=g.K*P
            if g.ty==0: kjerne(g.HW)('simK',q,g.LA,g.K,P,j0,m,365,0,g.par.shape[1],g.par,None,None,None,None,None,0,0,0,Z,S,x,D,Fl,buf)
            else: k=g.kutt;A_,B_,Jn,xs,sc=k.arr;kjerne()('simK',q,g.LA,g.K,P,j0,m,365,1,g.par.shape[1],g.par,A_,B_,Jn,xs,sc,k.K,k.W,k.J,Z,S,x,D,Fl,buf)
            B.append(buf)
        B=torch.cat(B,1) if len(B)>1 else B[0]
        if gram:
            wt=torch.exp(-SY.rho*torch.arange(j0,j0+m,device='cuda',dtype=torch.double)/365)/365;a=(B.double()-B[:,:1].double()).permute(2,1,0,3);G.baddbmm_((a*KOST*wt[:,None]).flatten(2),a.flatten(2).transpose(1,2))
        if M:
            for q in range(m):
                t=((j0+q)%365)/365;pr=pris(xx,t);a=torch.einsum('mk,kpi->mpi',W,B[q].double());w_=math.exp(-SY.rho*(j0+q)/365)/365;pp=pr.repeat(M);u,b=a[...,:4].reshape(-1,4),a[...,4:8].reshape(-1,4);r=inntekt(u,b,pp);dir_+=w_*r.view(M,P)
                if F: o=u+b;u2=omfordel(o,pp);dF+=w_*(inntekt(u2,o-u2,pp)-r).view(M,P)
                for k_,(a_,s_,c_,*_) in enumerate(SY.fac): xx[:,k_]+=-a_*xx[:,k_]/365+s_*(1+c_*math.cos(2*math.pi*t))*math.sqrt(1/365)*Z[q,k_]
        if gpu.Brems.b<1: gpu.Brems.pust()
        elif j0%200==0: torch.cuda.synchronize()
    r=dict(cash=torch.cat([D.view(g.K,P) for g,(_,_,D,_) in zip(grupper,st)]),S=torch.cat([S.view(g.K,P,n) for g,(S,*_) in zip(grupper,st)]),x=st[0][1][:P].clone(),G=G,navn=sum((g.navn for g in grupper),[]))
    if M: r.update(dir=dir_,dF=dF)
    return r
def hale(Vf,S,x,years=20):
    """e^{-rho T} V(x_T,S_T), S (...,P,4)"""
    s=S.reshape(-1,4).float();return math.exp(-SY.rho*years)*Vf(x.repeat(len(s)//len(x),1),s).double().view(S.shape[:-1])
_VS=None
def VS(fil=os.environ.get('VSFIL','v2/kutt/prove96_slutt.npz')):
    global _VS
    if _VS is None: _VS=sddp_v(KuttZ(fil,SY),SY)
    return _VS
