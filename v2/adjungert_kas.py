"""Adjungert vannverditrening for kaskade (v2-skalering). Samme metode som adjungert.py (Sira-Kvina), utvidet med det kaskadene har i tillegg:
 1 fallhoeyde h_i = 1 + be_i (S_i - 1/2): skyggeprisen paa vann ved stegets start faar leddet be_i u_i (P + dp_i - g U) dt / C_i
 2 soneledd dp_i i prisen
 3 stoey i magasinene, S' = klipp(S + netto dt/C + sg(S) z): vann som klippes bort har ingen verdi (maske I), og sg'(S) z gir et eget ledd
Notasjon: p_t = W_eff (prisen policyen bruker, ett fremsynspass), Lam_t = skyggepris ved stegets start naar prisen er p_t, F_t = d v'_forventet / d v med policyens egen respons.
   g_t = beta E[I lam_{t+1}] - p_t     (feil i prisen; null for optimal policy)
   lam_t = Lam_t + e_t,   e_t = n_t + F_t' g_t + beta I sg' z e_{t+1},   n_t = beta E[I sg' z Lam_{t+1}]
   d_t = beta E[I Lam_{t+1}] - p_t,    g_t = d_t + beta I e_{t+1}
Forventningene i d og n tas med M antitetiske par, resten langs banen. dJ/dth = sum_t beta^t dt (dW/dth)' M_t g_t med M = -d(netto utloep)/dW. Oppdateringen er vektet Gauss-Newton med M som vekt.
Simuleringer av verdi gaar alltid gjennom v1 sin Dommer og uendrede simK."""
import plattform
from ev import *
from hale import *
import fp_gpuk as gpu
ROT,V2=plattform.ROT,plattform.V2;V1=ROT.parent/'pinn_vs_sddp';LAAST=(99,101,103)
KJ=r'''
#define HD .005f
FN float kl_(float a){return a<0?0:(a>1?1:a);}
FN float sg_i(int i,float s,float dt){float v=s*(1-s);return v<=0?0:2*nu_[i]/C_[i]*sqrtf(dt*v);}
// d klipp(S1+sg z)/dS1 og d klipp(S1+sg(s) z)/ds som endelige differanser over HD. sg gaar som roten av avstanden til kanten, saa den deriverte er uendelig der, og smaa magasiner staar nesten alltid ved kanten
FN void dn_(int i,float s1,float s,float z,float dt,float*I,float*G){float sg=sg_i(i,s,dt),a=s1+HD,c=s1-HD;if(a>1)a=1;if(c<0)c=0;*I=(kl_(a+sg*z)-kl_(c+sg*z))/(a-c);a=s+HD;c=s-HD;if(a>1)a=1;if(c<0)c=0;*G=(kl_(s1+sg_i(i,a,dt)*z)-kl_(s1+sg_i(i,c,dt)*z))/(a-c);}
// en beslutning som i simK med LA=1: endelig pris W, handling, forventet S1, skyggepris L (med fallhoeydeleddet)
FN void besl_(const float*v,int jj,int my,const float*x,const float*S,float*W,float*o,float*u,float*S1,float*L){
  float h[NN],dp[NN],q[NN],l[NN],m[NN],xc[ND],x1[ND],W1[NN],dt=1.f/my,t=(float)jj/my,P=mu_(t)+pc_(x),pz=pz_(x);klem_(x,xc);net_(v,t,xc,S,W);dagq_(t,x,0,0,q);
  for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;h[i]=1+be_[i]*(S[i]-.5f);l[i]=(S[i]-1)*C_[i]/dt+q[i];m[i]=S[i]*C_[i]/dt+q[i];}
  for(int r=0;r<2;r++){fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);for(int i=0;i<NN;i++){float s1=S[i]+(q[i]+((i%LEN)?o[i-1]:0)-o[i])/C_[i]*dt;S1[i]=s1<0?0:(s1>1?1:s1);}
    if(r)break;for(int k=0;k<ND;k++)x1[k]=xc[k]*(1-AK_[k]*dt);klem_(x1,x1);int j1=(jj+1)%my;net_(v,(float)j1/my,x1,S1,W1);for(int i=0;i<NN;i++)W[i]=.5f*W[i]+.5f*W1[i];}
  if(!L)return;float U=0;for(int i=0;i<NN;i++)U+=h[i]*u[i];
  for(int i=NN-1;i>=0;i--){int a=S1[i]<=2e-6f||S1[i]>=1-2e-6f;float ned=(i+1)%LEN?L[i+1]:0,b=o[i]-u[i],mt=h[i]*(P+dp[i]-GAM*U)-eps_[i]*u[i];
    if(!a){L[i]=W[i];continue;}
    if(u[i]>1e-6f&&u[i]<ub_[i]-1e-6f)L[i]=mt+ned;else if(b>1e-6f)L[i]=ned-eb_[i]*b;else if(o[i]<=1e-6f)L[i]=W[i];else{float a_=ned,b_=ned+mt;if(b_<a_)b_=a_;L[i]=W[i]<a_?a_:(W[i]>b_?b_:W[i]);}}
  for(int i=0;i<NN;i++)L[i]+=be_[i]*u[i]*(P+dp[i]-GAM*U)*dt/C_[i];
}
// bane: lagrer S og x foer hvert steg, maske I og I*sg'*z for stoeyen som faktisk ble trukket. Samme stoeyrekkefoelge som simK
extern "C" __global__ void baneK(int P,int j0,int jn,int my,const float*v,const float*Z,float*S_,float*x_,float*Su,float*xu,float*I_,float*G_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=P)return;float S[NN],x[ND],W[NN],o[NN],u[NN],S1[NN],dt=1.f/my;for(int i=0;i<NN;i++)S[i]=S_[k*NN+i];for(int i=0;i<ND;i++)x[i]=x_[k*ND+i];
  for(int j=0;j<jn;j++){long long a=((long long)j*P+k);for(int i=0;i<NN;i++)Su[a*NN+i]=S[i];for(int i=0;i<ND;i++)xu[a*ND+i]=x[i];int jj=(j0+j)%my;besl_(v,jj,my,x,S,W,o,u,S1,(float*)0);const float*z=Z+(long long)j*CH*P+k;
    for(int i=0;i<NN;i++){float zz=z[(ND+i)*P];dn_(i,S1[i],S[i],zz,dt,I_+a*NN+i,G_+a*NN+i);S[i]=kl_(S1[i]+sg_i(i,S[i],dt)*zz);}
    xfrem_(x,(float)jj/my,dt,z,P);}
  for(int i=0;i<NN;i++)S_[k*NN+i]=S[i];for(int i=0;i<ND;i++)x_[k*ND+i]=x[i];}
// d, n (se over) og F for N=P*jn punkter; M antitetiske par
extern "C" __global__ void residK(int N,int P,int j0,int my,int M,float beta,const float*v,const float*x_,const float*S_,const float*Z,float*d_,float*n_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;int jj=(j0+k/P)%my;float W[NN],o[NN],u[NN],S1[NN],L[NN],E[NN],G[NN],W2[NN],Sn[NN],S2[NN],x1[ND],z[ND],sg[NN],gn[NN],in[NN],dt=1.f/my;const float*x=x_+(long long)k*ND,*S=S_+(long long)k*NN;
  besl_(v,jj,my,x,S,W,o,u,S1,(float*)0);for(int i=0;i<NN;i++){E[i]=G[i]=0;sg[i]=sg_i(i,S[i],dt);}
  for(int q=0;q<2*M;q++){float s=q&1?-1.f:1.f;const float*zz=Z+(long long)(q/2)*CH*N+k;for(int i=0;i<ND;i++){x1[i]=x[i];z[i]=s*zz[(long long)i*N];}xfrem_(x1,(float)jj/my,dt,z,1);
    for(int i=0;i<NN;i++){float zi=s*zz[(long long)(ND+i)*N];dn_(i,S1[i],S[i],zi,dt,in+i,gn+i);Sn[i]=kl_(S1[i]+sg[i]*zi);}besl_(v,(jj+1)%my,my,x1,Sn,W2,o,u,S2,L);for(int i=0;i<NN;i++){E[i]+=in[i]*L[i];G[i]+=gn[i]*L[i];}}
  for(int i=0;i<NN;i++){d_[(long long)k*NN+i]=beta*E[i]/(2*M)-W[i];n_[(long long)k*NN+i]=beta*G[i]/(2*M);}}
// skyggepris Lam ved stegets start og nettets egen pris W0 (samme punkt)
extern "C" __global__ void lesK(int N,int jj,int my,const float*v,const float*x_,const float*S_,float*L_,float*W_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;float W[NN],o[NN],u[NN],S1[NN],xc[ND];besl_(v,jj,my,x_+k*ND,S_+k*NN,W,o,u,S1,L_+k*NN);klem_(x_+k*ND,xc);net_(v,(float)jj/my,xc,S_+k*NN,W_+k*NN);}
extern "C" __global__ void FK(int N,int P,int j0,int my,const float*v,const float*x_,const float*S_,float*F_){
  int k0=blockIdx.x*blockDim.x+threadIdx.x;if(k0>=N*NN)return;int k=k0/NN,j=k0%NN,jj=(j0+k/P)%my;float Sp[NN],A1[NN],A2[NN],W[NN],o[NN],u[NN];const float*x=x_+(long long)k*ND,*S=S_+(long long)k*NN;for(int i=0;i<NN;i++)Sp[i]=S[i];
  float hi=S[j]+1e-3f,lo=S[j]-1e-3f;if(hi>1)hi=1;if(lo<0)lo=0;Sp[j]=hi;besl_(v,jj,my,x,Sp,W,o,u,A1,(float*)0);Sp[j]=lo;besl_(v,jj,my,x,Sp,W,o,u,A2,(float*)0);for(int i=0;i<NN;i++)F_[((long long)k*NN+i)*NN+j]=(A1[i]-A2[i])/(hi-lo)*C_[i]/C_[j];}
// M_ij = -d(netto utloep_i)/dW_j (sekant, halvbredde ee), K = dW_eff/dW0, Sa = ettertilstand for foerste pass
extern "C" __global__ void metK(int N,int my,float ee,const float*v,const int*jd,const float*x_,const float*S_,float*M_,float*K_,float*Sa_){
  int k0=blockIdx.x*blockDim.x+threadIdx.x;if(k0>=N*NN)return;int k=k0/NN,j=k0%NN;float W[NN],W0[NN],o[NN],u[NN],S1[NN],l[NN],m[NN],h[NN],dp[NN],q[NN],xc[ND],x1[ND],Wq[NN],f[NN],P1[NN],dt=1.f/my;const float*x=x_+(long long)k*ND,*S=S_+(long long)k*NN;float t=(float)jd[k]/my,P=mu_(t)+pc_(x),pz=pz_(x);
  klem_(x,xc);dagq_(t,x,0,0,q);for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;h[i]=1+be_[i]*(S[i]-.5f);l[i]=(S[i]-1)*C_[i]/dt+q[i];m[i]=S[i]*C_[i]/dt+q[i];}for(int i=0;i<ND;i++)x1[i]=xc[i]*(1-AK_[i]*dt);klem_(x1,x1);int j1=(jd[k]+1)%my;net_(v,t,xc,S,W0);
  #define ST_ fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);for(int i=0;i<NN;i++){float s1=S[i]+(q[i]+((i%LEN)?o[i-1]:0)-o[i])/C_[i]*dt;S1[i]=s1<0?0:(s1>1?1:s1);}
  for(int r=0;r<2;r++){for(int i=0;i<NN;i++)W[i]=W0[i];W[j]+=r?-ee:ee;ST_ net_(v,(float)j1/my,x1,S1,Wq);for(int i=0;i<NN;i++){float p=.5f*W[i]+.5f*Wq[i];if(r)K_[((long long)k*NN+i)*NN+j]=(P1[i]-p)/(2*ee);else P1[i]=p;}}
  for(int i=0;i<NN;i++)W[i]=W0[i];ST_ if(j==0)for(int i=0;i<NN;i++)Sa_[(long long)k*NN+i]=S1[i];net_(v,(float)j1/my,x1,S1,Wq);for(int i=0;i<NN;i++)W0[i]=.5f*W0[i]+.5f*Wq[i];
  for(int r=0;r<2;r++){for(int i=0;i<NN;i++)W[i]=W0[i];W[j]+=r?-ee:ee;fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);for(int i=0;i<NN;i++){float nt=o[i]-((i%LEN)?o[i-1]:0);if(r)M_[((long long)k*NN+i)*NN+j]=(nt-f[i])/(2*ee);else f[i]=nt;}}}
'''
class KildeK:
    def __truediv__(s,n): return s if n=='fp_sim.cu' else ROT/n
    def read_text(s): q=(ROT/'fp_sim.cu').read_text();m='#else\n// HJB-residual';assert q.count(m)==1;return q.replace(m,(KJ.replace('FN void besl_','__device__ __noinline__ static void besl_') if os.environ.get('SEP','0')=='1' else KJ)+m)
TPI=2*math.pi
class Adj:
    """alt som trengs for ett kaskadesystem. my=100 steg/aar som dommeren"""
    def __init__(s,n,d,HW=28,my=100):
        s.sy=sy=fpsys(n,True,d);s.n,s.d,s.HW,s.my=n,sy.d,HW,my;s.D=Dommer(sy,True);alt=gpu.HER;gpu.HER=KildeK();s.kj=gpu.Kjerne(sy,True,HW,3,0);s.kj.m[0]=s.kj.modul(0);gpu.HER=alt;f=lambda v:torch.tensor(v,device='cuda').float()
        s.NI=4+s.d+3*n;s.SZ=[s.NI,HW,HW,HW,1];s.P=sum((a+1)*b for a,b in zip(s.SZ[:-1],s.SZ[1:]));s.beta=math.exp(-sy.rho/my);s.XS,s.XM,s.AK,s.C,s.sd=f(sy.xs),f(sy.xm),f([q[0] for q in sy.fac]),f(sy.C),f(sy.sd)
    def delt(s,th):
        o=[];i=0
        for a,b in zip(s.SZ[1:],s.SZ[:-1]): o.append((th[i:i+a*b].view(a,b),th[i+a*b:i+a*b+a]));i+=a*b+a
        return o
    def jac(s,th,jd,x,S):
        """dW/dth (N,n,P), W = dV/dS/C som net_ i kjernen"""
        N,n,c=len(S),s.n,4+s.d;T=TPI*(jd%s.my).float()[:,None]/s.my;tp=torch.exp((S-1)/.08);bo=torch.exp(-S/.08);a=[torch.cat([torch.cos(T),torch.sin(T),torch.cos(2*T),torch.sin(2*T),x.clamp(-s.XM,s.XM)*s.XS,2*S-1,tp,bo],1)]
        da=torch.zeros(N,n,s.NI,device='cuda');i=torch.arange(n,device='cuda');da[:,i,c+i]=2;da[:,i,c+n+i]=tp/.08;da[:,i,c+2*n+i]=-bo/.08;da=[da/s.C[:,None]];L=s.delt(th);ds=[]
        for W,b in L[:-1]: h=torch.tanh(a[-1]@W.T+b);q=da[-1]@W.T;ds.append(q);a.append(h);da.append(q*(1-h*h)[:,None])
        out=[None]*4;out[3]=torch.cat([da[-1],torch.zeros(N,n,1,device='cuda')],2);bd=L[-1][0].expand(N,n,-1);ba=torch.zeros_like(bd)
        for l in (2,1,0): h=a[l+1][:,None];D=1-h*h;bs=ba*D-2*h*D*ds[l]*bd;bd=bd*D;out[l]=torch.cat([(bd[...,None]*da[l][:,:,None]+bs[...,None]*a[l][:,None,None]).flatten(2),bs],2);W=L[l][0];ba=bs@W;bd=bd@W
        return torch.cat(out,2)
    def verdi(s,ths,seed,P,years,VT,LA=1):
        """verdi per bane (K,P) gjennom v1 sin dommer, med restvannverdi VT"""
        assert seed not in LAAST;return medhale(s.D,s.D.run([('nett',ths.float().contiguous(),dict(HW=s.HW))],P=P,years=years,seed=seed,my=s.my,LA=[LA]),years,VT)[0]
    def baner(s,th,seed,P=512,years=8,M=2,kap=1.,start=None,ch=20,hale=False,T=None,tak=.3):
        """baner med policyens egen styring og flerstegsfeilen g. (T,P,..)"""
        assert seed>=1000;n,d,my=s.n,s.d,s.my;v=th.float().contiguous();gen=torch.Generator('cuda').manual_seed(seed);T=T or years*my;c=dict(device='cuda',generator=gen);e=lambda *q:torch.empty(*q,device='cuda')
        S,x=(torch.rand(P,n,**c)*.6+.2,(torch.randn(P,d,**c)*s.sd).contiguous()) if start is None else (start[0].clone(),start[1].clone()) if isinstance(start,tuple) else (torch.full((P,n),.5,device='cuda'),torch.zeros(P,d,device='cuda'));X,Su,I,G,g=e(T,P,d),e(T,P,n),e(T,P,n),e(T,P,n),e(T,P,n)
        for j0 in range(0,T,ch): m=min(ch,T-j0);s.kj('baneK',P,P,j0,m,my,v,torch.randn(m,n+d,P,**c),S,x,Su[j0:j0+m],X[j0:j0+m],I[j0:j0+m],G[j0:j0+m]);torch.cuda.synchronize()
        ex=torch.zeros(P,n,device='cuda');dm=0.
        if hale: L,W=e(P,n),e(P,n);s.kj('lesK',P,P,T%my,my,v,x,S,L,W);ex=W-L       # simuleringen avsluttes med nettets V: lam_T = W0, ikke Lam_T
        for j0 in range((T-1)//ch*ch,-1,-ch):
            m=min(ch,T-j0);N=P*m;a,b=X[j0:j0+m],Su[j0:j0+m];dd,nn,F=e(m,P,n),e(m,P,n),e(m,P,n,n);s.kj('residK',N,N,P,j0,my,M,s.beta,v,a,b,torch.randn(M,n+d,N,**c),dd,nn);s.kj('FK',N*n,N,P,j0,my,v,a,b,F);F=F.clamp(-1.5,1.5);dm+=float(dd.square().mean())*m/T
            for q in range(m-1,-1,-1): i=I[j0+q]*ex;g[j0+q]=dd[q]+s.beta*kap*i;ex=nn[q].clamp(-3,3)+(torch.einsum('pij,pi->pj',F[q],g[j0+q])+s.beta*kap*G[j0+q].clamp(-3,3)*ex).clamp(-tak,tak)      # tak paa det som bæres videre (prisforskjell); uten tak eksploderer produktet av F paa sjeldne baner naar n er stor
        return dict(x=X,S=Su,g=g,T=T,P=P,drms=dm**.5,e0=ex)
    def utvalg(s,b,N,gen,a=slice(None),forst=1,slutt=1):
        """tilfeldige punkter uten foerste og siste aar (innsvinging og avkortet hale)"""
        T0,T1=forst*s.my,b['T']-slutt*s.my;Q={k:b[k][T0:T1,a] for k in ('x','S','g')};P=Q['g'].shape[1];i=torch.randint((T1-T0)*P,(N,),device='cuda',generator=gen).sort()[0];t,p=i//P,i%P;return dict(jd=((t+T0)%s.my).int(),**{k:v[t,p].contiguous() for k,v in Q.items()})
    def metrikk(s,th,u,ee=.003):
        N,n=len(u['jd']),s.n;e=lambda *q:torch.empty(*q,device='cuda');M,K,Sa=e(N,n,n),e(N,n,n),e(N,n);s.kj('metK',N*n,N,s.my,ee,th.float().contiguous(),u['jd'],u['x'],u['S'],M,K,Sa);return .5*(M+M.transpose(1,2)),K,Sa
    def Jf(s,v,u,K,Sa): xc=u['x'].clamp(-s.XM,s.XM);return K@s.jac(v,u['jd'],u['x'],u['S'])+.5*s.jac(v,u['jd']+1,xc*(1-s.AK/s.my),Sa)
    def normal_lik(s,th,u,ch=None,eI=0.):
        v=th.float();P=s.P;ch=ch or max(128,min(4096,int(8e7/(s.n*P))));A=torch.zeros(P,P,device='cuda');r=torch.zeros(P,device='cuda',dtype=torch.double);N=len(u['jd']);gg=0.
        for i in range(0,N,ch):
            q={k:w[i:i+ch] for k,w in u.items()};M,K,Sa=s.metrikk(th,q);K=K*(3/K.abs().sum(2,keepdim=True).clamp_min(3.));J=s.Jf(v,q,K,Sa);M=M+eI*torch.eye(s.n,device='cuda') if eI else M;MJ=(M@J).reshape(-1,P);J=J.reshape(-1,P);A.addmm_(J.T,MJ,alpha=1/N);r+=(MJ.T@q['g'].reshape(-1)).double();gg+=float(torch.einsum('ni,nij,nj->',q['g'],M,q['g']))
        return A.double(),r/N,gg/N
def loes_gn(A,r,lam):
    d=(A.diagonal()+1e-9*A.diagonal().max()).sqrt();B=A/d/d[:,None];B=.5*(B+B.T);B.diagonal().add_(lam);c,info=torch.linalg.cholesky_ex(B);return None if int(info) else torch.cholesky_solve((r/d)[:,None],c)[:,0]/d
