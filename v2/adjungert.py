"""Adjungert vannverditrening (v2).
Policyprisen i steg t er p_t = W_eff(z_t) (nettet med ett fremsynspass, som i simulatoren). Tildelingen gir handling a_t og skyggeprisen L_t = dQ/dv_t (vann ved stegets start).
KKT for det konkave stokastiske problemet: p_t = beta E[L_{t+1}|F_t]. Residual   d_t = beta E[L(z_{t+1})|F_t] - p_t   (forventning med M antitetiske trekk, forventningsrett).
Flerstegsresidual bakover langs banen: g_t = d_t + beta e_{t+1},  e_i = g_i der magasin i er fritt etter steget, e_i = e_{i+1} (nedstroems) der magasinet er fullt/tomt (prisen bestemmes da av marginalinntekt + vannet nedstroems).
Null betinget middel av g i alle tilstander <=> KKT. Oppdatering: vektet Gauss-Newton, min sum (g - J dth)' M (g - J dth), M = -d(netto utloep)/dp (sekant), dvs. lokalt inntektstap 1/2 g'Mg."""
from motor import *
class KildeA(Kilde):
    def read_text(s):
        q=super().read_text();nn='netk_(' if KORR else 'net_(';m='#else\n// HJB-residual';assert q.count(m)==1
        return q.replace(m,(r'''
#ifndef ETA_
#define ETA_ 1
#endif
// en policybeslutning som i simK med LA=1: endelig pris W, handling, S1 og skyggepris L, maske act over fulle/tomme magasiner
FN void besl_(const float*v,int jj,int my,const float*x,const float*S,float*W,float*o,float*u,float*S1,float*L,int*act,float*l,float*m){
  float h[NN],dp[NN],q[NN],xc[ND],x1[ND],W1[NN],dt=1.f/my,t=(float)jj/my,P=mu_(t)+pc_(x),pz=pz_(x);klem_(x,xc);net_(v,t,xc,S,W);dagq_(t,x,0,0,q);
  for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;h[i]=HK_[i];l[i]=(S[i]-1)*C_[i]/dt+q[i];m[i]=S[i]*C_[i]/dt+q[i];}
  for(int r=0;r<2;r++){fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);for(int i=0;i<NN;i++){float s1=S[i]+(q[i]+((i%LEN)?o[i-1]:0)-o[i])/C_[i]*dt;S1[i]=s1<0?0:(s1>1?1:s1);}
    if(r)break;for(int k=0;k<ND;k++)x1[k]=xc[k]*(1-AK_[k]*dt);klem_(x1,x1);int j1=(jj+1)%my;net_(v,(float)j1/my,x1,S1,W1);for(int i=0;i<NN;i++)W[i]=.5f*W[i]+.5f*W1[i];}
  float U=0;for(int i=0;i<NN;i++)U+=h[i]*u[i];*act=0;
  for(int i=NN-1;i>=0;i--){int a=S1[i]<=2e-6f||S1[i]>=1-2e-6f;float ned=(i+1<NN&&(i+1)%LEN)?L[i+1]:0,b=o[i]-u[i],mt=h[i]*(P-GAM*U)-eps_[i]*u[i];
    if(!a){L[i]=W[i];continue;}*act|=1<<i;
    if(u[i]>1e-6f&&u[i]<ub_[i]-1e-6f)L[i]=mt+ned;else if(b>1e-6f)L[i]=ned-eb_[i]*b;else if(o[i]<=1e-6f)L[i]=W[i];else{float a_=ned,b_=ned+mt;if(b_<a_)b_=a_;L[i]=W[i]<a_?a_:(W[i]>b_?b_:W[i]);}}
}
// bane: lagrer S foer hvert steg
extern "C" __global__ void baneK(int P,int j0,int jn,int my,const float*v,const float*Z,float*S_,float*x_,float*Su,float*xu){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=P)return;float S[NN],x[ND],W[NN],o[NN],u[NN],S1[NN],L[NN],l[NN],m[NN];int a;for(int i=0;i<NN;i++)S[i]=S_[k*NN+i];for(int i=0;i<ND;i++)x[i]=x_[k*ND+i];
  for(int j=0;j<jn;j++){for(int i=0;i<NN;i++)Su[((long long)j*P+k)*NN+i]=S[i];for(int i=0;i<ND;i++)xu[((long long)j*P+k)*ND+i]=x[i];int jj=(j0+j)%my;besl_(v,jj,my,x,S,W,o,u,S1,L,&a,l,m);for(int i=0;i<NN;i++)S[i]=S1[i];xfrem_(x,(float)jj/my,1.f/my,Z+(long long)j*ND*P+k,P);}
  for(int i=0;i<NN;i++)S_[k*NN+i]=S[i];for(int i=0;i<ND;i++)x_[k*ND+i]=x[i];}
// ett-stegs residual d (NN), maske og ettertilstand for P*jn punkter; M antitetiske par
extern "C" __global__ void residK(int N,int P,int j0,int my,int M,float beta,const float*v,const float*x_,const float*S_,const float*Z,float*d_,int*act_,float*S1_,float*F_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;int jj=(j0+k/P)%my,a,a2;float W[NN],o[NN],u[NN],S1[NN],L[NN],l[NN],m[NN],E[NN],W2[NN],S2[NN],x1[ND],z[ND];const float*x=x_+(long long)k*ND,*S=S_+(long long)k*NN;
  besl_(v,jj,my,x,S,W,o,u,S1,L,&a,l,m);for(int i=0;i<NN;i++)E[i]=0;
  for(int q=0;q<2*M;q++){float s=q&1?-1.f:1.f;for(int i=0;i<ND;i++){x1[i]=x[i];z[i]=s*Z[((long long)(q/2)*ND+i)*N+k];}xfrem_(x1,(float)jj/my,1.f/my,z,1);besl_(v,(jj+1)%my,my,x1,S1,W2,o,u,S2,L,&a2,l,m);for(int i=0;i<NN;i++)E[i]+=L[i];}
  for(int i=0;i<NN;i++){d_[(long long)k*NN+i]=beta*E[i]/(2*M)-W[i];S1_[(long long)k*NN+i]=S1[i];}act_[k]=a;
  if(F_){float Sp[NN],A1[NN],A2[NN];for(int i=0;i<NN;i++)Sp[i]=S[i];for(int j=0;j<NN;j++){float hi=S[j]+1e-3f,lo=S[j]-1e-3f;if(hi>1)hi=1;if(lo<0)lo=0;Sp[j]=hi;besl_(v,jj,my,x,Sp,W2,o,u,A1,L,&a2,l,m);Sp[j]=lo;besl_(v,jj,my,x,Sp,W2,o,u,A2,L,&a2,l,m);Sp[j]=S[j];for(int i=0;i<NN;i++)F_[((long long)k*NN+i)*NN+j]=(A1[i]-A2[i])/(hi-lo)*C_[i]/C_[j];}}}
// leser pris W, skyggepris L og handling
extern "C" __global__ void lesK(int N,int P,int j0,int my,const float*v,const float*x_,const float*S_,float*W_,float*L_,float*u_,float*o_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;float W[NN],o[NN],u[NN],S1[NN],L[NN],l[NN],m[NN];int a;besl_(v,(j0+k/P)%my,my,x_+(long long)k*ND,S_+(long long)k*NN,W,o,u,S1,L,&a,l,m);for(int i=0;i<NN;i++){W_[k*NN+i]=W[i];L_[k*NN+i]=L[i];u_[k*NN+i]=u[i];o_[k*NN+i]=o[i];}}
// sekant-metrikk M = -d(o_i-o_{i-1})/dW_j med halvbredde ee, for vilkaarlige punkter (dag i jd)
extern "C" __global__ void metK(int N,int my,float ee,const float*v,const int*jd,const float*x_,const float*S_,float*M_,float*K_,float*Sa_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;float W[NN],o[NN],u[NN],S1[NN],L[NN],l[NN],m[NN],h[NN],dp[NN];int a;const float*x=x_+(long long)k*ND,*S=S_+(long long)k*NN;float t=(float)jd[k]/my,P=mu_(t)+pc_(x);
  besl_(v,jd[k],my,x,S,W,o,u,S1,L,&a,l,m);for(int i=0;i<NN;i++){dp[i]=0;h[i]=HK_[i];}
  for(int j=0;j<NN;j++){float w0=W[j],f[NN];W[j]=w0+ee;fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);for(int i=0;i<NN;i++)f[i]=o[i]-((i%LEN)?o[i-1]:0);W[j]=w0-ee;fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);W[j]=w0;for(int i=0;i<NN;i++)M_[((long long)k*NN+i)*NN+j]=(o[i]-((i%LEN)?o[i-1]:0)-f[i])/(2*ee);}
  if(K_){float W0[NN],xc[ND],x1[ND],q[NN],P1[2][NN],Wq[NN];klem_(x,xc);net_(v,t,xc,S,W0);dagq_(t,x,0,0,q);for(int k_=0;k_<ND;k_++)x1[k_]=xc[k_]*(1-AK_[k_]/my);klem_(x1,x1);int j1=(jd[k]+1)%my;
    for(int j=-1;j<NN;j++)for(int r=0;r<(j<0?1:2);r++){for(int i=0;i<NN;i++)W[i]=W0[i]+(i==j?(r?-ee:ee):0);fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);for(int i=0;i<NN;i++){float s1=S[i]+(q[i]+((i%LEN)?o[i-1]:0)-o[i])/C_[i]/my;S1[i]=s1<0?0:(s1>1?1:s1);}
      if(j<0){for(int i=0;i<NN;i++)Sa_[(long long)k*NN+i]=S1[i];break;}
      net_(v,(float)j1/my,x1,S1,Wq);for(int i=0;i<NN;i++)P1[r][i]=.5f*W[i]+.5f*Wq[i];if(r)for(int i=0;i<NN;i++)K_[((long long)k*NN+i)*NN+j]=(P1[0][i]-P1[1][i])/(2*ee);}}}
''').replace('net_(',nn)+m)
gpu.HER=KildeA()
HW_=int(os.environ.get('HW','28'));NI=4+3+12;SZ=[NI,HW_,HW_,HW_,1];BETA=math.exp(-SY.rho/365)
XS=torch.tensor(SY.xs,device='cuda').float();XM=torch.tensor(SY.xm,device='cuda').float();AK=torch.tensor([f[0] for f in SY.fac],device='cuda').float();Cf=CC.float()
def delt(th):
    o=[];i=0
    for a,b in zip(SZ[1:],SZ[:-1]): o.append((th[i:i+a*b].view(a,b),th[i+a*b:i+a*b+a]));i+=a*b+a
    return o
def jac(th,jd,x,S):
    """dW/dth: (N,4,2213) for W=dV/dS/C (samme som net_ i kjernen)"""
    N=len(S);T=2*math.pi*(jd%365).float()[:,None]/365;tp=torch.exp((S-1)/.08);bo=torch.exp(-S/.08);a=[torch.cat([torch.cos(T),torch.sin(T),torch.cos(2*T),torch.sin(2*T),x.clamp(-XM,XM)*XS,2*S-1,tp,bo],1)]
    da=torch.zeros(N,4,NI,device='cuda');i=torch.arange(4,device='cuda');da[:,i,7+i]=2;da[:,i,11+i]=tp/.08;da[:,i,15+i]=-bo/.08;da=[da/Cf[:,None]];L=delt(th);ds=[]
    for W,b in L[:-1]: h=torch.tanh(a[-1]@W.T+b);s=da[-1]@W.T;ds.append(s);a.append(h);da.append(s*(1-h*h)[:,None])
    out=[None]*4;out[3]=torch.cat([da[-1],torch.zeros(N,4,1,device='cuda')],2);bd=L[-1][0].expand(N,4,-1);ba=torch.zeros_like(bd)
    for l in (2,1,0):
        h=a[l+1][:,None];D=1-h*h;bs=ba*D-2*h*D*ds[l]*bd;bd=bd*D;out[l]=torch.cat([(bd[...,None]*da[l][:,:,None]+bs[...,None]*a[l][:,None,None]).flatten(2),bs],2);W=L[l][0];ba=bs@W;bd=bd@W
    return torch.cat(out,2)
def baner(th,seed,P=1024,years=8,M=3,S0=None):
    """paa-policy-baner og flerstegsresidual. Returnerer dag, x, S, S1, d, g, maske: (T,P,..)"""
    assert seed>=1000;kj=kjerne(HW_);v=th.float().contiguous();gen=torch.Generator('cuda').manual_seed(seed);T=years*365;S=(torch.rand(P,4,device='cuda',generator=gen)*.6+.2) if S0 is None else S0.clone();x=torch.randn(P,3,device='cuda',generator=gen)*torch.tensor(SY.sd,device='cuda').float();x=x.contiguous()
    Xu=torch.empty(T,P,3,device='cuda');Su=torch.empty(T,P,4,device='cuda');S1=torch.empty_like(Su);d=torch.empty_like(Su);ac=torch.empty(T,P,device='cuda',dtype=torch.int32);F=torch.empty(T,P,4,4,device='cuda');gpu.Brems.les()
    for j0 in range(0,T,73):
        m=min(73,T-j0);kj('baneK',P,P,j0,m,365,v,torch.randn(m,3,P,device='cuda',generator=gen),S,x,Su[j0:j0+m],Xu[j0:j0+m])
    for j0 in range(0,T,73):
        m=min(73,T-j0);kj('residK',P*m,P*m,P,j0,365,M,BETA,v,Xu[j0:j0+m],Su[j0:j0+m],torch.randn(M,3,P*m,device='cuda',generator=gen),d[j0:j0+m],ac[j0:j0+m],S1[j0:j0+m],F[j0:j0+m])
        if gpu.Brems.b<1: gpu.Brems.pust()
    return dict(x=Xu,S=Su,S1=S1,d=d,ac=ac,F=F,T=T,P=P)
def flersteg(b,kap=1.):
    """eksakt: g_t = d_t + beta F_{t+1}' g_{t+1}, F = dv+/dv med policyens egen respons"""
    g=torch.empty_like(b['d']);e=torch.zeros(b['P'],4,device='cuda')
    for t in range(b['T']-1,-1,-1): g[t]=b['d'][t]+BETA*kap*e;e=torch.einsum('pij,pi->pj',b['F'][t].clamp(-1.5,1.5),g[t])
    return g
def flersteg_frosset(b,kap=1.):
    g=torch.empty_like(b['d']);e=torch.zeros(b['P'],4,device='cuda')
    for t in range(b['T']-1,-1,-1):
        g[t]=b['d'][t]+BETA*kap*e;f=[None]*5;f[4]=torch.zeros(b['P'],device='cuda')
        for i in (3,2,1,0): f[i]=torch.where((b['ac'][t]>>i)&1==1,f[i+1],g[t][:,i])
        e=torch.stack(f[:4],1)
    return g
def utvalg(b,g,N,gen,slutt=1):
    """tilfeldige punkter, uten siste aar(ene) der halen paa g er avkortet"""
    T=b['T']-365*slutt;i=torch.randint(T*b['P'],(N,),device='cuda',generator=gen);i=i.sort()[0];jd=(i//b['P'])%365
    return dict(jd=jd.int(),**{k:v.reshape(b['T']*b['P'],-1)[i].contiguous() for k,v in dict(x=b['x'],S=b['S'],S1=b['S1'],g=g).items()})
def metrikk(th,u,ee=.003):
    N=len(u['jd']);M=torch.empty(N,4,4,device='cuda');u['K']=torch.empty(N,4,4,device='cuda');u['Sa']=torch.empty(N,4,device='cuda');kjerne(HW_)('metK',N,N,365,ee,th.float().contiguous(),u['jd'],u['x'],u['S'],M,u['K'],u['Sa']);return .5*(M+M.transpose(1,2))
def normal_lik(th,u,M,ch=None):
    v=th.float();P=len(v);ch=ch or max(256,min(4096,int(1.1e8/(16*P))));A=torch.zeros(P,P,device='cuda',dtype=torch.double if P<5000 else torch.float32);r=torch.zeros(P,device='cuda',dtype=torch.double);N=len(M)
    for i in range(0,N,ch):
        s=slice(i,i+ch);x=u['x'][s];xc=x.clamp(-XM,XM);J=u['K'][s]@jac(v,u['jd'][s],x,u['S'][s])+.5*jac(v,u['jd'][s]+1,xc*(1-AK/365),u['Sa'][s]);MJ=(M[s]@J).reshape(-1,P);J=J.reshape(-1,P);A+=(J.T@MJ).double() if P<5000 else J.T@MJ;r+=(MJ.T@u['g'][s].reshape(-1)).double()
    return A/N,r/N
def loes_gn(A,r,lam):
    d=(A.diagonal()+1e-9*A.diagonal().max()).sqrt();B=A/d/d[:,None];B=.5*(B+B.T);B.diagonal().add_(lam);c,info=torch.linalg.cholesky_ex(B)
    return None if int(info) else torch.cholesky_solve((r/d)[:,None],c)[:,0]/d

KMSK=None
def jac_korr(jd,x,S):
    """d(grad phi/C)/dc: (N,4,176), samme rekkefoelge som i kjernen"""
    N=len(S);t=2*math.pi*(jd%365).float()/365;T=torch.cat([torch.stack([torch.ones_like(t),torch.cos(t),torch.sin(t),torch.cos(2*t),torch.sin(2*t)],1),x.clamp(-XM,XM)*XS],1);s=S-.5;B=torch.zeros(N,4,22,device='cuda');i=torch.arange(4,device='cuda')
    B[:,i,i]=1;B[:,i,4+i]=s;B[:,i,8+i]=s*s;B[:,0,12]=s[:,1];B[:,1,12]=s[:,0];B[:,2,13]=s[:,3];B[:,3,13]=s[:,2];B[:,i,14+i]=-torch.exp(-S/.03);B[:,i,18+i]=torch.exp((S-1)/.03)
    return (T[:,None,:,None]*(B/Cf[:,None])[:,:,None,:]).flatten(2)
def normal_korr(u,M,ch=16384):
    A=torch.zeros(176,176,device='cuda',dtype=torch.double);r=torch.zeros(176,device='cuda',dtype=torch.double)
    for i in range(0,len(M),ch):
        s=slice(i,i+ch);xc=u['x'][s].clamp(-XM,XM);J=u['K'][s]@jac_korr(u['jd'][s],u['x'][s],u['S'][s])+.5*jac_korr(u['jd'][s]+1,xc*(1-AK/365),u['Sa'][s]);MJ=(M[s]@J).reshape(-1,176);A+=(J.reshape(-1,176).T@MJ).double();r+=(MJ.T@u['g'][s].reshape(-1)).double()
    return A/len(M),r/len(M)
