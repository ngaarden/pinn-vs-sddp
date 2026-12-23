typedef float R;
#define FN __device__ static inline
#include "fp_vegg.h"
#define TPI 6.283185307179586f
#define DLL .08f
#define OF (4+ND)
#define NI (OF+(3+GEO)*NN)
#define CH (ND+NN)
// inn i nettet: XSK*x per faktor. YEXP: vaerfaktoren gaar inn som YEXP*exp(y-VK) (verdien vokser omtrent slik i flom). d1, d2: derivert og andrederivert av innverdien
FN float xi_(int k,float x,float*d1,float*d2){
#ifdef YEXP
#ifdef YPOL
  const float vk=VK0_;      // modellfeil: nettet bruker normalen det ble laert med
#else
  const float vk=VK_;
#endif
  if(k==ND-1){float e=YEXP*expf(x-vk);*d1=e;*d2=e;return e;}
#endif
  *d1=XSK_[k];*d2=0;return XSK_[k]*x;}
FN void net_(const float*__restrict__ v,float t,const float*x,const float*S,float*W){      // v: [W0 b0 W1 b1 ... Wd bd]; vannverdi = dV/dS/C
  float a[NI],h[DEP][HW];a[0]=cosf(TPI*t);a[1]=sinf(TPI*t);a[2]=cosf(2*TPI*t);a[3]=sinf(2*TPI*t);for(int k_=0;k_<ND;k_++){float e1,e2;a[4+k_]=xi_(k_,x[k_],&e1,&e2);}float tp[NN],bo[NN];
  for(int i=0;i<NN;i++){tp[i]=expf((S[i]-1)/DLL);bo[i]=expf(-S[i]/DLL);a[OF+i]=2*S[i]-1;a[OF+NN+i]=tp[i];a[OF+2*NN+i]=bo[i];}
#if GEO
  for(int c=0;c<NN;c+=LEN){float y=0;for(int i=c;i<c+LEN;i++){y+=C_[i]*S[i];a[OF+3*NN+i]=2*y/YK_[i]-1;}}
#endif
  const float*p[DEP+1];p[0]=v;const float*q=v+NI*HW+HW;for(int d=1;d<=DEP;d++){p[d]=q;q+=HW*HW+HW;}
  for(int r=0;r<HW;r++){float s=v[NI*HW+r];const float*w=v+r*NI;for(int i=0;i<NI;i++)s+=w[i]*a[i];h[0][r]=tanhf(s);}
  for(int d=1;d<DEP;d++)for(int r=0;r<HW;r++){float s=p[d][HW*HW+r];const float*w=p[d]+r*HW;for(int i=0;i<HW;i++)s+=w[i]*h[d-1][i];h[d][r]=tanhf(s);}
  float g[HW],g2[HW];for(int r=0;r<HW;r++)g[r]=p[DEP][r];
  for(int d=DEP-1;d>=1;d--){for(int r=0;r<HW;r++){g[r]*=1-h[d][r]*h[d][r];g2[r]=0;}for(int r=0;r<HW;r++){const float*w=p[d]+r*HW;for(int i=0;i<HW;i++)g2[i]+=g[r]*w[i];}for(int r=0;r<HW;r++)g[r]=g2[r];}
  for(int r=0;r<HW;r++)g[r]*=1-h[0][r]*h[0][r];
  float G[NI];for(int i=OF;i<NI;i++)G[i]=0;for(int r=0;r<HW;r++){const float*w=v+r*NI;for(int i=OF;i<NI;i++)G[i]+=g[r]*w[i];}
  for(int i=0;i<NN;i++)W[i]=(2*G[OF+i]+G[OF+NN+i]*tp[i]/DLL-G[OF+2*NN+i]*bo[i]/DLL)/C_[i];
#if GEO
  for(int c=0;c<NN;c+=LEN){float s=0;for(int i=c+LEN-1;i>=c;i--){s+=2*G[OF+3*NN+i]/YK_[i];W[i]+=s;}}
#endif
}
FN void heur_(const float*S,float*W){for(int i=0;i<NN;i++)W[i]=.5f*(LEN-i%LEN)-(S[i]-.5f);}
// prisnoder: tensorgitter. Kp koder antall nivaaer per faktor (16^k); xs: [uke][faktor][16]. Multilineaer interpolasjon.
FN void kutt_(const float*A,const float*B,const int*Jn,const float*xs,const float*sc,int Kp,int Jx,int w,const float*x,const float*S,float*W){
  int lo[ND],st[ND],Kt=1;float f[ND];for(int k=0;k<ND;k++){int L=(Kp>>(4*k))&15;const float*X=xs+(w*ND+k)*16;st[k]=Kt;Kt*=L;int l=0;if(L>1){while(l<L-2&&X[l+1]<x[k])l++;float g=(x[k]-X[l])/(X[l+1]-X[l]);{
#ifdef EKSTRA
float E=XE_[k]>X[L-1]?XE_[k]:X[L-1],dx=X[l+1]-X[l],lo_=(-E-X[l])/dx,hi_=(E-X[l])/dx;f[k]=g<lo_?lo_:(g>hi_?hi_:g);
#else
f[k]=g<0?0:(g>1?1:g);
#endif
}}else f[k]=0;lo[k]=l;}
  for(int i=0;i<NN;i++)W[i]=0;
  for(int e=0;e<(1<<ND);e++){float g=1;int o=0;for(int k=0;k<ND;k++){int b=(e>>k)&1;g*=b?f[k]:1-f[k];o+=(lo[k]+b)*st[k];}if(g==0)continue;o+=w*Kt;int J=Jn[o],jb=0;const float*a=A+(long long)o*Jx,*b=B+(long long)o*Jx*NN;float mn=1e30f;for(int j=0;j<J;j++){float s=a[j];const float*bb=b+j*NN;for(int i=0;i<NN;i++)s+=bb[i]*S[i];if(s<mn){mn=s;jb=j;}}for(int i=0;i<NN;i++)W[i]+=g*b[jb*NN+i]*sc[i];}
}
FN float pc_(const float*x){float p=0;for(int k=0;k<ND;k++)p+=PC_[k]*x[k];return p;}
FN float pz_(const float*x){float p=0;for(int k=0;k<ND;k++)p+=PZ_[k]*x[k];return p;}
FN void klem_(const float*x,float*y){for(int k=0;k<ND;k++)y[k]=x[k]<-XM_[k]?-XM_[k]:(x[k]>XM_[k]?XM_[k]:x[k]);}
#ifdef VAER      // siste faktor y er vaer: tilsig = w * sesongnormal(t) * exp(y - VK), VK = v/2. Aldri negativt, ingen stoey i S, ingen klipping
FN float sn_(const float*H,int i,float t){float s=1;for(int k=0;k<4;k++)s+=H[8*i+2*k]*cosf((k+1)*TPI*t)+H[8*i+2*k+1]*sinf((k+1)*TPI*t);return s;}
FN float q_(int i,float t,const float*x){return w_[i]*sn_(SN_,i,t-TF_)*expf(x[ND-1]-VK_);}
#else
FN float q_(int i,float t,const float*x){return w_[i]*(1+amp_[i]*cosf(TPI*(t-pk_[i])));}
#endif
// dagens tilsig, likt for simulator og fremsyn. HIST: Z[ND+i] = (observert - modell)/w
FN void dagq_(float t,const float*x,const float*z,int zs,float*q){for(int i=0;i<NN;i++){q[i]=q_(i,t,x);
#ifdef HIST
  q[i]+=w_[i]*z[(ND+i)*zs];if(q[i]<0)q[i]=0;
#endif
}}
// det policyen ser: klemt x. Ved modellfeil (YPOL) regnes y om fra observert samlet tilsig delt paa DEN LAERTE normalen
FN void ser_(const float*x,float t,float*y){klem_(x,y);
#ifdef YPOL
  float a=0,b=0;for(int i=0;i<NN;i++){a+=q_(i,t,x);b+=W0_[i]*sn_(SN0_,i,t);}float v=logf(a/b)+VK0_;y[ND-1]=v<-XM0_?-XM0_:(v>XM0_?XM0_:v);
#endif
}
FN float mu_(float t){return 1+MUA*cosf(TPI*t);}
FN float sg_(int k,float t){return SB_[k]*(1+SA_[k]*cosf(TPI*t));}
FN void xfrem_(float*x,float t,float dt,const float*z,int zs){for(int k=0;k<ND;k++)x[k]+=-AK_[k]*x[k]*dt+sg_(k,t)*sqrtf(dt)*z[k*zs];}
#if MODUL==0
extern "C" __global__ void fordelK(int N,const float*t,const float*x,const float*S,const float*W,float*o,float*u){       // kontinuerlig tid (HJB): S>=1 fullt, S<=0 tomt
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;float h[NN],w[NN],l[NN],m[NN],oo[NN],uu[NN],dp[NN];const float*xk=x+(long long)k*ND;float pz=pz_(xk);for(int i=0;i<NN;i++)dp[i]=ZN_[i]*pz;
  for(int i=0;i<NN;i++){float s=S[k*NN+i],q=q_(i,t[k],xk);h[i]=1+be_[i]*(s-.5f);w[i]=W[k*NN+i];l[i]=(s>=1?0:-1e30f)+q;m[i]=(s<=0?0:1e30f)+q;}
  fordel(h,dp,w,l,m,eps_,eb_,ub_,mu_(t[k])+pc_(xk),GAM,oo,uu);for(int i=0;i<NN;i++){o[k*NN+i]=oo[i];u[k*NN+i]=uu[i];}}
extern "C" __global__ void fordelD(int N,float dt,const float*t,const float*x,const float*S,const float*W,float*o,float*u){       // diskret steg dt (simulator)
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;float h[NN],w[NN],l[NN],m[NN],oo[NN],uu[NN],dp[NN];const float*xk=x+(long long)k*ND;float pz=pz_(xk);for(int i=0;i<NN;i++)dp[i]=ZN_[i]*pz;
  for(int i=0;i<NN;i++){float s=S[k*NN+i],q=q_(i,t[k],xk);h[i]=1+be_[i]*(s-.5f);w[i]=W[k*NN+i];l[i]=(s-1)*C_[i]/dt+q;m[i]=s*C_[i]/dt+q;}
  fordel(h,dp,w,l,m,eps_,eb_,ub_,mu_(t[k])+pc_(xk),GAM,oo,uu);for(int i=0;i<NN;i++){o[k*NN+i]=oo[i];u[k*NN+i]=uu[i];}}
FN void frem_(float t,float dt,const float*x,float*S,const float*W,const float*Z,int zs,float&r,float&fl,float&ub_t){
  float h[NN],l[NN],m[NN],o[NN],u[NN],q[NN],dp[NN],P=mu_(t)+pc_(x),pz=pz_(x),X_=0;dagq_(t,x,Z,zs,q);for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;h[i]=1+be_[i]*(S[i]-.5f);l[i]=(S[i]-1)*C_[i]/dt+q[i];m[i]=S[i]*C_[i]/dt+q[i];}
  fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);float U=0,c=0;fl=0;for(int i=0;i<NN;i++){U+=h[i]*u[i];X_+=h[i]*dp[i]*u[i];float b=o[i]-u[i];c+=eps_[i]*u[i]*u[i]+(FRI?eb_[i]*b*b:0);fl+=b;}r=P*U+X_-.5f*GAM*U*U-.5f*c;ub_t=U;
  for(int i=0;i<NN;i++){float in=(i%LEN)?o[i-1]:0,s=S[i],v=4*s*(1-s);s+=(q[i]+in-o[i])/C_[i]*dt
#ifndef HIST
    +nu_[i]/C_[i]*sqrtf((v>0?v:0)*dt)*Z[(ND+i)*zs]
#endif
    ;S[i]=s<0?0:(s>1?1:s);}
}
FN void verdi_(int ty,const float*v,const float*A,const float*B,const int*Jn,const float*xs,const float*sc,int Kp,int Wk,int Jx,int jj,int my,float t,const float*xc,const float*S,float*W){
    if(ty==0)net_(v,t,xc,S,W);else if(ty==2)heur_(S,W);
    else if(ty==3){const float*c=v+NI*HW+HW+(DEP-1)*(HW*HW+HW)+HW+1;float ts=t+c[0];ts-=floorf(ts);net_(v,ts,xc,S,W);      // nett + SAMME korreksjon som SDDP faar (tidsforskyvning i stedet for tint)
      for(int i=0;i<NN;i++){float e=S[i]-c[1];W[i]=c[2+i]*W[i]-c[2+NN+i]*(S[i]-.5f)-c[2+2*NN+i]*(e>0?e:0);}}
    else{int w=(int)floorf((float)((double)jj*Wk/my+1e-4))%Wk;float f=(float)((double)jj*Wk/my-floor((double)jj*Wk/my+1e-4)),a[NN],b[NN],ti=v[0];kutt_(A,B,Jn,xs,sc,Kp,Jx,w,xc,S,b);float g=ti*(1-f);if(g!=0)kutt_(A,B,Jn,xs,sc,Kp,Jx,(w+Wk-1)%Wk,xc,S,a);
      for(int i=0;i<NN;i++){float q=g!=0?b[i]+g*(a[i]-b[i]):b[i],e=S[i]-v[1];W[i]=v[2+i]*q-v[2+NN+i]*(S[i]-.5f)-v[2+2*NN+i]*(e>0?e:0);}}
}
// type 0: nett (th), 3: nett med korreksjon [th,tskift,knekk,c[n],th[n],hi[n]], 1: kutt med korreksjon (par: tint,knekk,c[n],th[n],hi[n]), 2: heuristikk. Felles tilfeldige tall Z[steg][n+1][bane]
extern "C" __global__ void simK(int LA,int npol,int P,int j0,int jn,int my,int ty,int npar,const float*par,const float*A,const float*B,const int*Jn,const float*xs,const float*sc,int Kp,int Wk,int Jx,const float*Z,float*S_,float*x_,double*D_,double*F_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=P*npol)return;int p=k%P,pol=k/P;const float*v=par+(long long)pol*npar;float S[NN],W[NN],dt=1.f/my;for(int i=0;i<NN;i++)S[i]=S_[k*NN+i];float x[ND],xc[ND],x1[ND];for(int k_=0;k_<ND;k_++)x[k_]=x_[k*ND+k_];double D=0,F=0,H=0;
  for(int j=j0;j<j0+jn;j++){int jj=j%my;float t=(float)jj/my;ser_(x,t,xc);const float*z=Z+(long long)(j-j0)*CH*P+p;
    verdi_(ty,v,A,B,Jn,xs,sc,Kp,Wk,Jx,jj,my,t,xc,S,W);
    int imp=LA<0,nla=LA<0?-LA:LA;   // LA<0 (bare kutt): implisitt steg - samme ukes kutt og samme x, men i tilstanden etter steget. Eksakt KKT for SDDP-steget naar steget er like langt som i SDDP
    for(int it=0;it<nla;it++){                                     // ett-stegs fremsyn: vannverdien i tilstanden ETTER steget (forventet), dempet fikspunkt
      float h[NN],l[NN],m[NN],o[NN],u[NN],S1[NN],W1[NN],q[NN],dp[NN],pz=pz_(x);dagq_(t,x,z,P,q);for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;h[i]=1+be_[i]*(S[i]-.5f);l[i]=(S[i]-1)*C_[i]/dt+q[i];m[i]=S[i]*C_[i]/dt+q[i];}
      fordel(h,dp,W,l,m,eps_,eb_,ub_,mu_(t)+pc_(x),GAM,o,u);for(int i=0;i<NN;i++){float s1=S[i]+(q[i]+((i%LEN)?o[i-1]:0)-o[i])/C_[i]*dt;S1[i]=s1<0?0:(s1>1?1:s1);}
      for(int k_=0;k_<ND;k_++)x1[k_]=imp?xc[k_]:xc[k_]*(1-AK_[k_]*dt);if(!imp)klem_(x1,x1);int j1=imp?jj:(jj+1)%my;verdi_(ty,v,A,B,Jn,xs,sc,Kp,Wk,Jx,j1,my,(float)j1/my,x1,S1,W1);for(int i=0;i<NN;i++)W[i]=.5f*W[i]+.5f*W1[i];}
    float r,fl,U;frem_(t,dt,x,S,W,z,P,r,fl,U);D+=exp(-RHO*(double)j/my)*r/my;F+=fl/my;xfrem_(x,t,dt,z,P);}
  for(int i=0;i<NN;i++)S_[k*NN+i]=S[i];for(int k_=0;k_<ND;k_++)x_[k*ND+k_]=x[k_];D_[k]+=D;F_[k]+=F;}
// ett diskret steg h for N punkter z=(t,x,S) med nettets egen styring (LA damped fremsynspass, som simulatoren): gir S etter steget (forventet) og belopningen r. Brukes av den diskrete Bellman-treningen (dbell.py)
extern "C" __global__ void stegK(int N,int LA,float h_,const float*v,const float*z,float*S1_,float*r_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;const float*zz=z+(long long)k*(1+CH);float t=zz[0],S[NN],W[NN],xc[ND],x1[ND];const float*x=zz+1;for(int i=0;i<NN;i++)S[i]=zz[1+ND+i];klem_(x,xc);net_(v,t,xc,S,W);
  float h[NN],l[NN],m[NN],o[NN],u[NN],S1[NN],W1[NN],q[NN],dp[NN],pz=pz_(x),P=mu_(t)+pc_(x);for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;q[i]=q_(i,t,x);h[i]=1+be_[i]*(S[i]-.5f);l[i]=(S[i]-1)*C_[i]/h_+q[i];m[i]=S[i]*C_[i]/h_+q[i];}
  float t1=t+h_;if(t1>=1)t1-=1;for(int k_=0;k_<ND;k_++)x1[k_]=xc[k_]*(1-AK_[k_]*h_);
  for(int it=0;it<=LA;it++){fordel(h,dp,W,l,m,eps_,eb_,ub_,P,GAM,o,u);for(int i=0;i<NN;i++){float s1=S[i]+(q[i]+((i%LEN)?o[i-1]:0)-o[i])/C_[i]*h_;S1[i]=s1<0?0:(s1>1?1:s1);}if(it==LA)break;net_(v,t1,x1,S1,W1);for(int i=0;i<NN;i++)W[i]=.5f*(W[i]+W1[i]);}
  float U=0,X_=0,c=0;for(int i=0;i<NN;i++){U+=h[i]*u[i];X_+=h[i]*dp[i]*u[i];float b=o[i]-u[i];c+=eps_[i]*u[i]*u[i]+(FRI?eb_[i]*b*b:0);S1_[k*NN+i]=S1[i];}r_[k]=P*U+X_-.5f*GAM*U*U-.5f*c;}
// flokk: egne tider, ett nett (v) blandet med anker (0: heuristikk, 1: eget eldre nett v0) med vekt ka
extern "C" __global__ void flokkK(int N,int ns,float dt,float ka,int ank,const float*v,const float*v0,const float*Z,float*t_,float*x_,float*S_){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;float S[NN],W[NN],W0[NN];for(int i=0;i<NN;i++)S[i]=S_[k*NN+i];float x[ND],xc[ND],t=t_[k];for(int k_=0;k_<ND;k_++)x[k_]=x_[k*ND+k_];
  for(int j=0;j<ns;j++){klem_(x,xc);if(ka<1)net_(v,t,xc,S,W);else for(int i=0;i<NN;i++)W[i]=0;if(ka>0){if(ank)net_(v0,t,xc,S,W0);else heur_(S,W0);for(int i=0;i<NN;i++)W[i]=(1-ka)*W[i]+ka*W0[i];}
    const float*z=Z+(long long)j*CH*N+k;float r,fl,U;frem_(t,dt,x,S,W,z,N,r,fl,U);xfrem_(x,t,dt,z,N);t+=dt;if(t>=1)t-=1;}
  for(int i=0;i<NN;i++)S_[k*NN+i]=S[i];t_[k]=t;for(int k_=0;k_<ND;k_++)x_[k*ND+k_]=x[k_];}
#else
// HJB-residual (og Jacobi JT[p][k]) for N punkter z=(t,x,S): forward-Laplacian + revers, kontroll frosset (Danskin)
extern "C" __global__ void resK(int N,float rh,float ka,int ank,int off,int NT,const float*__restrict__ v,const float*v0,const float*__restrict__ z,float*R_,float*JT){
  int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=N)return;const float*zz=z+(long long)k*(1+CH);float t=zz[0],S[NN];const float*x=zz+1;_Pragma("nounroll") for(int i=0;i<NN;i++)S[i]=zz[1+ND+i];
  float a0[NI],tp[NN],bo[NN];float c1=cosf(TPI*t),s1=sinf(TPI*t),c2=cosf(2*TPI*t),s2=sinf(2*TPI*t);a0[0]=c1;a0[1]=s1;a0[2]=c2;a0[3]=s2;float xd1[ND],xd2[ND];for(int k_=0;k_<ND;k_++)a0[4+k_]=xi_(k_,x[k_],xd1+k_,xd2+k_);
  _Pragma("nounroll") for(int i=0;i<NN;i++){tp[i]=expf((S[i]-1)/DLL);bo[i]=expf(-S[i]/DLL);a0[OF+i]=2*S[i]-1;a0[OF+NN+i]=tp[i];a0[OF+2*NN+i]=bo[i];}
#if GEO
  _Pragma("nounroll") for(int c=0;c<NN;c+=LEN){float y=0;_Pragma("nounroll") for(int i=c;i<c+LEN;i++){y+=C_[i]*S[i];a0[OF+3*NN+i]=2*y/YK_[i]-1;}}
#endif
  const float*p[DEP+1];int po[DEP+1];po[0]=0;po[1]=NI*HW+HW;_Pragma("nounroll") for(int d=2;d<=DEP;d++)po[d]=po[d-1]+HW*HW+HW;_Pragma("nounroll") for(int d=0;d<=DEP;d++)p[d]=v+po[d];
  float h[DEP][HW],d1[DEP][HW],Y[DEP][CH][HW],G[DEP][CH][HW],L[DEP+1][NI>HW?NI:HW],M[DEP][HW],Q[DEP][HW];
  _Pragma("nounroll") for(int r=0;r<HW;r++){const float*w=v+r*NI;float s=v[NI*HW+r];_Pragma("nounroll") for(int i=0;i<NI;i++)s+=w[i]*a0[i];h[0][r]=tanhf(s);d1[0][r]=1-h[0][r]*h[0][r];for(int k_=0;k_<ND;k_++)Y[0][k_][r]=xd1[k_]*w[4+k_];
    _Pragma("nounroll") for(int i=0;i<NN;i++)Y[0][ND+i][r]=2*w[OF+i]+w[OF+NN+i]*tp[i]/DLL-w[OF+2*NN+i]*bo[i]/DLL;
#if GEO
    _Pragma("nounroll") for(int c=0;c<NN;c+=LEN){float s_=0;_Pragma("nounroll") for(int i=c+LEN-1;i>=c;i--){s_+=2*w[OF+3*NN+i]/YK_[i];Y[0][ND+i][r]+=C_[i]*s_;}}
#endif
  }
  _Pragma("nounroll") for(int l=1;l<DEP;l++){_Pragma("nounroll") for(int d=0;d<CH;d++)_Pragma("nounroll") for(int r=0;r<HW;r++)G[l-1][d][r]=Y[l-1][d][r]*d1[l-1][r];
    _Pragma("nounroll") for(int r=0;r<HW;r++){const float*w=p[l]+r*HW;float s=p[l][HW*HW+r];_Pragma("nounroll") for(int i=0;i<HW;i++)s+=w[i]*h[l-1][i];h[l][r]=tanhf(s);d1[l][r]=1-h[l][r]*h[l][r];_Pragma("nounroll") for(int d=0;d<CH;d++){float q=0;_Pragma("nounroll") for(int i=0;i<HW;i++)q+=w[i]*G[l-1][d][i];Y[l][d][r]=q;}}}
  const float*wl=p[DEP];float V=wl[HW],g[NN];_Pragma("nounroll") for(int r=0;r<HW;r++)V+=wl[r]*h[DEP-1][r];_Pragma("nounroll") for(int i=0;i<NN;i++){float q=0;_Pragma("nounroll") for(int r=0;r<HW;r++)q+=wl[r]*Y[DEP-1][ND+i][r]*d1[DEP-1][r];g[i]=q/C_[i];}
  if(ka>0){float w0[NN];if(ank)net_(v0,t,x,S,w0);else heur_(S,w0);_Pragma("nounroll") for(int i=0;i<NN;i++)g[i]=(1-ka)*g[i]+ka*w0[i];}
  float hh[NN],l_[NN],m_[NN],o[NN],u[NN],q[NN],dp[NN],P=mu_(t)+pc_(x),pz=pz_(x),X_=0;_Pragma("nounroll") for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;q[i]=q_(i,t,x);hh[i]=1+be_[i]*(S[i]-.5f);l_[i]=(S[i]>=1?0:-1e30f)+q[i];m_[i]=(S[i]<=0?0:1e30f)+q[i];}
  fordel(hh,dp,g,l_,m_,eps_,eb_,ub_,P,GAM,o,u);float U=0,cst=0,a[CH],dr[NN];for(int k_=0;k_<ND;k_++){float sg=sg_(k_,t);a[k_]=sg*sg;}_Pragma("nounroll") for(int i=0;i<NN;i++){U+=hh[i]*u[i];X_+=hh[i]*dp[i]*u[i];float b=o[i]-u[i];cst+=eps_[i]*u[i]*u[i]+(FRI?eb_[i]*b*b:0);dr[i]=(q[i]-o[i]+(i%LEN?o[i-1]:0))/C_[i];float nc=nu_[i]/C_[i];a[ND+i]=nc*nc*4*S[i]*(1-S[i]);}
  float rw=P*U+X_-.5f*GAM*U*U-.5f*cst;
  float*L0=L[0];L0[0]=-TPI*s1;L0[1]=TPI*c1;L0[2]=-2*TPI*s2;L0[3]=2*TPI*c2;for(int k_=0;k_<ND;k_++)L0[4+k_]=-AK_[k_]*x[k_]*xd1[k_]+.5f*a[k_]*xd2[k_];_Pragma("nounroll") for(int i=0;i<NN;i++){L0[OF+i]=2*dr[i];L0[OF+NN+i]=(dr[i]/DLL+.5f*a[ND+i]/(DLL*DLL))*tp[i];L0[OF+2*NN+i]=(-dr[i]/DLL+.5f*a[ND+i]/(DLL*DLL))*bo[i];}
#if GEO
  _Pragma("nounroll") for(int c=0;c<NN;c+=LEN){float y=0;_Pragma("nounroll") for(int i=c;i<c+LEN;i++){y+=C_[i]*dr[i];L0[OF+3*NN+i]=2*y/YK_[i];}}
#endif
  _Pragma("nounroll") for(int l=0;l<DEP;l++){int ni=l?HW:NI;_Pragma("nounroll") for(int r=0;r<HW;r++){const float*w=p[l]+r*ni;float m=0;_Pragma("nounroll") for(int i=0;i<ni;i++)m+=w[i]*L[l][i];float qq=0;_Pragma("nounroll") for(int d=0;d<CH;d++)qq+=a[d]*Y[l][d][r]*Y[l][d][r];M[l][r]=m;Q[l][r]=.5f*qq;L[l+1][r]=d1[l][r]*(m-2*h[l][r]*.5f*qq);}}
  float LV=0;_Pragma("nounroll") for(int r=0;r<HW;r++)LV+=wl[r]*L[DEP][r];R_[k]=rh*V-LV-rw;if(!JT)return;
  #define UT(pp,val) JT[(long long)(pp)*NT+off+k]=(val)
  _Pragma("nounroll") for(int r=0;r<HW;r++)UT(po[DEP]+r,rh*h[DEP-1][r]-L[DEP][r]);UT(po[DEP]+HW,rh);
  float hb[HW],Lb[HW],Gb[CH][HW],sb[HW],Yb[CH][HW],Mb[HW];_Pragma("nounroll") for(int r=0;r<HW;r++){hb[r]=rh*wl[r];Lb[r]=-wl[r];}
  _Pragma("nounroll") for(int l=DEP-1;l>=0;l--){
    _Pragma("nounroll") for(int r=0;r<HW;r++){float H=h[l][r],D1=d1[l][r],D2=-2*H*D1,D3=(6*H*H-2)*D1,s=hb[r]*D1+Lb[r]*(D2*M[l][r]+D3*Q[l][r]);_Pragma("nounroll") for(int d=0;d<CH;d++){float yb=Lb[r]*D2*a[d]*Y[l][d][r];if(l<DEP-1){s+=Gb[d][r]*Y[l][d][r]*D2;yb+=Gb[d][r]*D1;}Yb[d][r]=yb;}sb[r]=s;Mb[r]=Lb[r]*D1;}
    if(l){_Pragma("nounroll") for(int r=0;r<HW;r++){_Pragma("nounroll") for(int i=0;i<HW;i++){float s=sb[r]*h[l-1][i]+Mb[r]*L[l][i];_Pragma("nounroll") for(int d=0;d<CH;d++)s+=Yb[d][r]*G[l-1][d][i];UT(po[l]+r*HW+i,s);}UT(po[l]+HW*HW+r,sb[r]);}
      const float*W=p[l];_Pragma("nounroll") for(int i=0;i<HW;i++){float s=0,m=0;_Pragma("nounroll") for(int r=0;r<HW;r++){s+=W[r*HW+i]*sb[r];m+=W[r*HW+i]*Mb[r];}hb[i]=s;Lb[i]=m;}_Pragma("nounroll") for(int d=0;d<CH;d++)_Pragma("nounroll") for(int i=0;i<HW;i++){float s=0;_Pragma("nounroll") for(int r=0;r<HW;r++)s+=W[r*HW+i]*Yb[d][r];Gb[d][i]=s;}}
    else _Pragma("nounroll") for(int r=0;r<HW;r++){_Pragma("nounroll") for(int i=0;i<4;i++)UT(r*NI+i,sb[r]*a0[i]+Mb[r]*L0[i]);for(int k_=0;k_<ND;k_++)UT(r*NI+4+k_,sb[r]*a0[4+k_]+xd1[k_]*Yb[k_][r]+Mb[r]*L0[4+k_]);
      _Pragma("nounroll") for(int i=0;i<NN;i++){float y=Yb[ND+i][r];UT(r*NI+OF+i,sb[r]*a0[OF+i]+Mb[r]*L0[OF+i]+2*y);UT(r*NI+OF+NN+i,sb[r]*tp[i]+Mb[r]*L0[OF+NN+i]+y*tp[i]/DLL);UT(r*NI+OF+2*NN+i,sb[r]*bo[i]+Mb[r]*L0[OF+2*NN+i]-y*bo[i]/DLL);}
#if GEO
      _Pragma("nounroll") for(int c=0;c<NN;c+=LEN){float s=0;_Pragma("nounroll") for(int i=c;i<c+LEN;i++){s+=C_[i]*Yb[ND+i][r];UT(r*NI+OF+3*NN+i,sb[r]*a0[OF+3*NN+i]+Mb[r]*L0[OF+3*NN+i]+2*s/YK_[i]);}}
#endif
      UT(NI*HW+r,sb[r]);}
  }}
#endif
