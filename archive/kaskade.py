"""Kaskade: vann sluppet (og flomvann) fra magasin i renner inn i neste magasin i samme vassdrag.
Vassdrag med 4 magasiner: n=4 er ett vassdrag, n=8 to parallelle som bare kobles gjennom prisen. Samme GN, allokator og veggregel som foer.
Enheter: energi ved normal fallhoeyde, likt i alle kraftverk. Lokalt tilsig w er skalert slik at vannet i alt gir 1 energienhet per aar gjennom alle kraftverkene."""
import cpu,sys,os,math,dataclasses
from gngpu import *
import floquet.system as FS, floquet.sddp as FD
_gml=FS.make_system; LEN=4
def opp(n): return [i-1 if i%LEN else -1 for i in range(n)]
def kask(n,head=True):
    s=_gml(n,head);up=opp(n);cum=[]
    for i in range(n): cum.append(s.w[i]+(cum[up[i]] if up[i]>=0 else 0))
    T=sum(cum);w=[v/T for v in s.w];cum=[v/T for v in cum]
    return dataclasses.replace(s,w=w,ubar=[(3. if k=='mountain' else 2.)*c for k,c in zip(s.kind,cum)],eps=[.2/c for c in cum],nu=[.12*v for v in w])
FS.make_system=kask; FD.make_system=kask
import traingpu as TG
from traingpu import *
def ned(v,n):                         # verdi i magasinet nedenfor (0 for det nederste)
    o=torch.zeros_like(v);i=[j for j in range(n) if (j+1)%LEN and j+1<n];o[...,i]=v[...,[j+1 for j in i]];return o
def fra(v,n):                         # tilsig fra magasinet ovenfor
    o=torch.zeros_like(v);i=[j for j in range(n) if j%LEN];o[...,i]=v[...,[j-1 for j in i]];return o
def allok(y,P,W,H,q,a1,a2,sv=8,dm=.4):
    """a1: overskudd over fullt magasin per tid foer tilsig, a2: vann tilgjengelig per tid. Grensene avhenger av det som slippes ovenfor.
    Vann som kommer til et fullt (tomt) magasin blir ikke lagret, men gaar rett gjennom: ankomstverdien A er da gjennomstroemningsverdien, ikke W.
    Tilstander uten aktive vegger loeses eksakt i ett steg; resten loeses via prisen paa vann som gaar rett gjennom."""
    n=y.n;d=min(n,LEN);sh=W.shape;fl=lambda v:v.expand(sh).reshape(-1,n);P=P.expand(sh[:-1]).reshape(-1);W,H,q,a1,a2=map(fl,(W,H,q,a1,a2));ub=y.ub.expand_as(W)
    def topp(u,q,a1,a2,ub):               # ovenfra og ned: gjennomfoerbar u, tilsig og flom
        U=list(u.unbind(-1));Q=[];F=[]
        for i in range(n):
            qi=q[:,i]+(U[i-1]+F[i-1] if i%LEN else 0);U[i]=U[i].minimum(a2[:,i]+qi).maximum((a1[:,i]+qi).clamp_min(0)).minimum(ub[:,i]);Q.append(qi);F.append((a1[:,i]+qi-U[i]).clamp_min(0))
        return torch.stack(U,-1),torch.stack(Q,-1),torch.stack(F,-1)
    u0=alloc(P,W-ned(W,n),H,torch.zeros_like(W),ub,y.eps,y.g);u,qi,sp=topp(u0,q,a1,a2,ub)
    ix=((u-u0).abs().amax(-1)>1e-6).nonzero()[:,0]
    if len(ix):
        P_,W_,H_,q_,b1,b2,ub_=P[ix],W[ix],H[ix],q[ix],a1[ix],a2[ix],ub[ix]
        # Gauss-Seidel nedenfra: i veggtilstand er ankomstverdien verdien av aa sende tilsiget qi rett gjennom (min med W naar fullt, maks naar tomt)
        A=W_;v,Qi=u[ix],qi[ix]
        for k in range(sv):
            p=P_-y.g*(H_*v).sum(-1);ny=[None]*n
            for i in range(n-1,-1,-1):
                An=ny[i+1] if (i+1)%LEN and i+1<n else 0*p;Wi=W_[:,i];lo=b1[:,i]+Qi[:,i];hi=b2[:,i]+Qi[:,i];ps=lambda q_:H_[:,i]*p-y.eps[i]*q_+An
                Al=torch.where(lo>0,torch.minimum(Wi,torch.where(lo>ub_[:,i],An,ps(lo))),Wi);ny[i]=torch.where(hi<ub_[:,i],torch.maximum(Al,ps(hi)),Al)
            A=A+dm*(torch.stack(ny,-1)-A);v,Qi,F=topp(alloc(P_,W_-ned(A,n),H_,(b1+Qi).clamp_min(0).minimum(ub_),(b2+Qi).minimum(ub_),y.eps,y.g),q_,b1,b2,ub_)
        u[ix]=v;qi[ix]=Qi;sp[ix]=F
    return u.view(sh),qi.view(sh),sp.view(sh)
def heurK(S): n=S.shape[-1];return torch.tensor([.5*(min(LEN,n)-i%LEN) for i in range(n)],device=S.device,dtype=S.dtype)-(S-.5)
TG.heur=heurK
class GNK(GN):
    """Som GN, men fysikken (policy, drift, belonning) ligger i fys()."""
    dl=True;svt=8
    def fys(s,z,g):
        y=s.y;n=s.n;t,x,S=z[:,0],z[:,1],z[:,2:];q=y.q(t);P=y.mu(t)+x;H=y.h(S);w=g[:,1:]/y.C
        if s.Wx is not None and s.ka>0: w=(1-s.ka)*w+s.ka*s.Wx(z)
        a1=torch.where(S>=1,0.,-1e6).to(z.dtype);a2=torch.where(S<=0,0.,1e6).to(z.dtype);u,qi,_=allok(y,P,w,H,q,a1,a2,s.svt);U=(H*u).sum(1)
        r=P*U-.5*y.g*U*U-.5*(y.eps*u*u).sum(1);dr=qi-u;dr=torch.where(S>=1,dr.clamp_max(0),dr)/y.C
        return -y.a*x[:,None],dr,torch.cat([y.sig(t)[:,None]**2,(y.nu/y.C)**2*4*S*(1-S)],1),r
    def fwd(s,v,z,tape=False,ucoef=None):
        y=s.y;n=s.n;th=s.un(v);t,x,S=z[:,0],z[:,1],z[:,2:];N=len(z);T=TP*t[:,None];c1,s1,c2,s2=torch.cos(T),torch.sin(T),torch.cos(2*T),torch.sin(2*T);tp=torch.exp((S-1)/DL) if s.dl else 0*S;bo=torch.exp(-S/DL) if s.dl else 0*S
        h=torch.cat([c1,s1,c2,s2,x[:,None],2*S-1,tp,bo],1);G=torch.zeros(N,n+1,5+3*n,dtype=z.dtype,device=dev);G[:,0,4]=1;I=torch.arange(n,device=dev);G[:,I+1,5+I]=2;G[:,I+1,5+n+I]=tp/DL;G[:,I+1,5+2*n+I]=-bo/DL
        tp_=[]
        for W,b in th[:-1]: Y=G@W.T;h_=torch.tanh(h@W.T+b);d1=1-h_*h_;tp_.append((h,G,Y,h_,d1));h=h_;G=Y*d1[:,None]
        W,b=th[-1];V=(h@W.T+b)[:,0];g=(G@W.T)[...,0];bx,bS,a,r=s.fys(z,g);aS=a[:,1:]
        L=torch.cat([-TP*s1,TP*c1,-2*TP*s2,2*TP*c2,bx,2*bS,bS*tp/DL+.5*aS*tp/DL**2,-bS*bo/DL+.5*aS*bo/DL**2],1);tl=[]
        for (W,_),(hi,Gi,Y,h_,d1) in zip(th[:-1],tp_): M=L@W.T;Q=.5*(a[:,:,None]*Y*Y).sum(1);d2=-2*h_*d1;tl.append((L,M,Q,d2));L=d1*M+d2*Q
        s.gV=g;R=y.rho*V-(L@th[-1][0].T)[:,0]-r
        return (R,th,tp_,tl,h,L,a) if tape else (R,V)
class FlokkK(Flokk):
    def steg(s,Wf,k):
        y=s.y;dt=s.dt
        for _ in range(k):
            t,x,S=s.t,s.x,s.S;u,qi,sp=allok(y,y.mu(t)+x,Wf(t,x.clamp(-1.8,1.8),S),y.h(S),y.q(t),(S-1)*y.C/dt,S*y.C/dt,4)
            z=torch.randn(len(t),y.n+1,device=dev,generator=s.g);s.S=(S+(qi-u-sp)/y.C*dt+y.nu/y.C*(4*S*(1-S)*dt).clamp_min(0).sqrt()*z[:,1:]).clamp(0,1);s.x=x-y.a*x*dt+y.sig(t)*math.sqrt(dt)*z[:,0];s.t=(t+dt)%1
TG.GN=GNK; TG.Flokk=FlokkK
import sddpgpu as SG
class DomK(SG.Dom):
    """Samme oppsett som DommerT (dt=.01, felles tilfeldige tall, veggregel), med kaskade. Kontrollerer ogsaa vannbalansen."""
    dt=.01
    def run(s,ths,g,P=1024,years=40,seed=7,ekstra=None):
        assert seed not in(99,101);n=s.n;y=s.y;dt=s.dt;m=round(1/dt);st=torch.stack([t.float() for t in ths]);K=len(ths);th=[];i=0
        for a,b in g.sh: th.append((st[:,i:i+a*b].reshape(K,a,b),st[:,i+a*b:i+a*b+a]));i+=a*b+a
        gen=torch.Generator(dev).manual_seed(seed);Kt=K+(ekstra[0] if ekstra else 0);S=torch.full((Kt,P,n),.5,device=dev);x=torch.zeros(P,device=dev);D=torch.zeros(Kt,P,device=dev,dtype=torch.float64);s.flom=torch.zeros(Kt,n,device=dev)
        for j in range(years*m):
            tj=(j%m)*dt;q=y.q(torch.tensor(tj,device=dev));t=torch.tensor(tj,device=dev);xc=x.clamp(-1.8,1.8);W=netWk(th,y,t,xc,S[:K])
            if ekstra: W=torch.cat([W,ekstra[1](tj,xc,S[K:])])
            H=y.h(S);Pp=(y.mu(t)+x).expand(Kt,P);u,qi,sp=allok(y,Pp,W,H,q,(S-1)*y.C/dt,S*y.C/dt);U=(H*u).sum(-1);D+=math.exp(-y.rho*j*dt)*dt*(Pp*U-.5*y.g*U*U-.5*(y.eps*u*u).sum(-1));s.flom+=sp.mean(1)*dt/years
            z=torch.randn(P,n+1,device=dev,generator=gen);S=(S+(qi-u-sp)/y.C*dt+y.nu/y.C*(4*S*(1-S)*dt).clamp_min(0).sqrt()*z[:,1:]).clamp(0,1);x=x-y.a*x*dt+y.sig(t)*math.sqrt(dt)*z[:,0]
        return D
SG.Dom=DomK
