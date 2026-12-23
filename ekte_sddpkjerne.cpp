// Ukeproblemet i SDDP som eksakt konkav QP, loest med Mehrotras indrepunktsmetode. Ett lite problem om gangen, ingen tangentplan, ingen allokering.
//  max D(P h'u - g/2 (h'u)^2 - 1/2 sum eps u^2 - 1/2 sum eb s^2) + th,  th <= a_j + b_j'S',  S' = c0 + M(u+s),  0<=S'<=1, 0<=u<=ub, s>=0
// g++ -O3 -march=native -ffast-math -fopenmp -shared -static -o sddpkjerne.dll sddpkjerne.cpp
#include <cmath>
#include <algorithm>
#include <omp.h>
#include <cstring>
// bit-test: -ffast-math fjerner vanlige NaN-tester
static inline bool endelig(double x){unsigned long long b;std::memcpy(&b,&x,8);return ((b>>52)&2047)!=2047;}
#define JM 1024
static double HK[64];
extern "C" __declspec(dllexport) void sett_hk(int n,const double*h){for(int i=0;i<n;i++)HK[i]=h[i];}
template<int N> struct alignas(64) W_ { double bm[N][JM],kc[JM],tj[JM],zj[JM],dtj[JM],dzj[JM],rpj[JM],dj[JM],rcj[JM],Gj[JM]; };
template<int N> static int los(int J,const double*A,const double*B,const double*Mt,const double*ub,const double*eps,const double*eb,const double*be,double D,double gam,double P,const double*dp,const double*S,const double*c0,double tol,double*v,double*pi,double*So,double*uo,double*so,W_<N>&w){
  const int X=2*N; double h[N]; for(int i=0;i<N;i++) h[i]=HK[i]*(1+be[i]*(S[i]-.5));
  double mn=1e300; for(int j=0;j<J;j++) w.kc[j]=A[j]; for(int i=0;i<N;i++){const double*b=B+i*J;for(int j=0;j<J;j++) w.kc[j]+=b[j]*c0[i];} for(int j=0;j<J;j++) mn=std::min(mn,w.kc[j]);
  double u[N],s[N],th; for(int i=0;i<N;i++){u[i]=.4*ub[i];s[i]=.05*ub[i];} 
  // andre skranker: 5 grupper a N: S'>=0, S'<=1, u>=0, u<=ub, s>=0
  double t[5][N],z[5][N],dt[5][N],dz[5][N],rp[5][N],rc[5][N],G[5][N];
  auto My=[&](const double*a,const double*b,double*o){for(int i=0;i<N;i++){double q=0;for(int k=0;k<N;k++) q+=Mt[i*N+k]*(a[k]+b[k]);o[i]=q;}};
  auto Gx=[&](const double*a,const double*b,double th_,double*gj,double g[5][N]){double y[N],m[N];for(int i=0;i<N;i++) y[i]=a[i]+b[i];My(a,b,m);for(int j=0;j<J;j++) gj[j]=th_;for(int i=0;i<N;i++){double yi=y[i];const double*q=w.bm[i];for(int j=0;j<J;j++) gj[j]-=q[j]*yi;}
    for(int i=0;i<N;i++){g[0][i]=-m[i];g[1][i]=m[i];g[2][i]=-a[i];g[3][i]=a[i];g[4][i]=-b[i];}};
  double g0[5][N]; for(int i=0;i<N;i++){g0[0][i]=c0[i]+1e-9;g0[1][i]=1-c0[i]+1e-9;g0[2][i]=0;g0[3][i]=ub[i];g0[4][i]=0;}
  th=0;Gx(u,s,0,w.Gj,G);{double q=1e300;for(int j=0;j<J;j++) q=std::min(q,w.kc[j]-w.Gj[j]);th=q-.02;}
  for(int j=0;j<J;j++){w.tj[j]=w.kc[j]-w.Gj[j]-th;} {double q=0;for(int j=0;j<J;j++){w.zj[j]=1/w.tj[j];q+=w.zj[j];}for(int j=0;j<J;j++) w.zj[j]/=q;}
  for(int a=0;a<5;a++)for(int i=0;i<N;i++){t[a][i]=std::max(g0[a][i]-G[a][i],1e-2);z[a][i]=1e-3/t[a][i];}
  const int r=J+5*N; int it=0; double Hm[X][X],L[X][X];
  for(;it<40;it++){
    Gx(u,s,th,w.Gj,G); double mu=0,rm=0; for(int j=0;j<J;j++){w.rpj[j]=w.Gj[j]+w.tj[j]-w.kc[j];mu+=w.tj[j]*w.zj[j];rm=std::max(rm,std::fabs(w.rpj[j]));}
    for(int a=0;a<5;a++)for(int i=0;i<N;i++){rp[a][i]=G[a][i]+t[a][i]-g0[a][i];mu+=t[a][i]*z[a][i];rm=std::max(rm,std::fabs(rp[a][i]));}
    double hu=0;for(int i=0;i<N;i++) hu+=h[i]*u[i]; double gu[N],gs[N],gt=-1; 
    auto Gtz=[&](const double*zj,double z_[5][N],double*a,double*b,double&c){double q[N];for(int i=0;i<N;i++){q[i]=0;for(int k=0;k<N;k++) q[i]+=Mt[k*N+i]*(z_[1][k]-z_[0][k]);double e=0;const double*bb=w.bm[i];for(int j=0;j<J;j++) e+=bb[j]*zj[j];q[i]-=e;a[i]=q[i]-z_[2][i]+z_[3][i];b[i]=q[i]-z_[4][i];}c=0;for(int j=0;j<J;j++) c+=zj[j];};
    double ga[N],gb[N],gc; Gtz(w.zj,z,ga,gb,gc); double dm=std::fabs(gc-1);
    for(int i=0;i<N;i++){gu[i]=D*(gam*hu*h[i]+eps[i]*u[i]-(P+dp[i])*h[i])+ga[i];gs[i]=1e-8+(1e-7+D*eb[i])*s[i]+gb[i];dm=std::max(dm,std::max(std::fabs(gu[i]),std::fabs(gs[i])));} gt+=gc;
    if(mu<tol&&rm<tol&&dm<tol) break; mu/=r;
    double sg=0,vv[N]; for(int j=0;j<J;j++){w.dj[j]=w.zj[j]/w.tj[j];sg+=w.dj[j];} double d[5][N]; for(int a=0;a<5;a++)for(int i=0;i<N;i++) d[a][i]=z[a][i]/t[a][i];
    double R[N][N]; for(int i=0;i<N;i++){double q=0;const double*b=w.bm[i];for(int j=0;j<J;j++) q+=w.dj[j]*b[j];vv[i]=q/sg;}
    for(int i=0;i<N;i++)for(int k=0;k<=i;k++){double q=0;const double*b=w.bm[i],*e=w.bm[k];double vi=vv[i],vk=vv[k];for(int j=0;j<J;j++) q+=w.dj[j]*(b[j]-vi)*(e[j]-vk);for(int l=0;l<N;l++) q+=Mt[l*N+i]*Mt[l*N+k]*(d[0][l]+d[1][l]);R[i][k]=R[k][i]=q;}
    for(int i=0;i<N;i++)for(int k=0;k<N;k++){Hm[i][k]=R[i][k]+D*gam*h[i]*h[k];Hm[N+i][k]=R[i][k];Hm[N+i][N+k]=R[i][k];} for(int i=0;i<N;i++){Hm[i][i]+=D*eps[i]+d[2][i]+d[3][i];Hm[N+i][N+i]+=1e-7+D*eb[i]+d[4][i];}
    for(int i=0;i<X;i++){for(int k=0;k<i;k++){double q=Hm[i][k];for(int l=0;l<k;l++) q-=L[i][l]*L[k][l];L[i][k]=q*L[k][k];}double q=Hm[i][i],q0=q;for(int l=0;l<i;l++) q-=L[i][l]*L[i][l];L[i][i]=1/std::sqrt(std::max(q,1e-14*q0+1e-300));}
    double du[N],ds[N],dth;
    auto ret=[&](){double qj_[1];double e5[5][N];for(int j=0;j<J;j++) w.dtj[j]=(w.zj[j]*w.rpj[j]-w.rcj[j])/w.tj[j];for(int a=0;a<5;a++)for(int i=0;i<N;i++) e5[a][i]=(z[a][i]*rp[a][i]-rc[a][i])/t[a][i];
      double a_[N],b_[N],c_;Gtz(w.dtj,e5,a_,b_,c_);double rt=-gt-c_,y[X];for(int i=0;i<N;i++){y[i]=-gu[i]-a_[i]+vv[i]*rt;y[N+i]=-gs[i]-b_[i]+vv[i]*rt;}
      for(int i=0;i<X;i++){double q=y[i];for(int l=0;l<i;l++) q-=L[i][l]*y[l];y[i]=q*L[i][i];} for(int i=X-1;i>=0;i--){double q=y[i];for(int l=i+1;l<X;l++) q-=L[l][i]*y[l];y[i]=q*L[i][i];}
      double q=rt/sg;for(int i=0;i<N;i++){du[i]=y[i];ds[i]=y[N+i];q+=vv[i]*(y[i]+y[N+i]);}dth=q;
      Gx(du,ds,dth,w.Gj,G);for(int j=0;j<J;j++){w.dtj[j]=-w.rpj[j]-w.Gj[j];w.dzj[j]=-(w.rcj[j]+w.zj[j]*w.dtj[j])/w.tj[j];}
      for(int a=0;a<5;a++)for(int i=0;i<N;i++){dt[a][i]=-rp[a][i]-G[a][i];dz[a][i]=-(rc[a][i]+z[a][i]*dt[a][i])/t[a][i];}};
    auto steg=[&](double&ap,double&ad){double p=1e-300,q=1e-300;for(int j=0;j<J;j++){p=std::max(p,-w.dtj[j]/w.tj[j]);q=std::max(q,-w.dzj[j]/w.zj[j]);}for(int a=0;a<5;a++)for(int i=0;i<N;i++){p=std::max(p,-dt[a][i]/t[a][i]);q=std::max(q,-dz[a][i]/z[a][i]);}ap=1/p;ad=1/q;};
    for(int j=0;j<J;j++) w.rcj[j]=w.tj[j]*w.zj[j]; for(int a=0;a<5;a++)for(int i=0;i<N;i++) rc[a][i]=t[a][i]*z[a][i];
    ret(); double ap,ad; steg(ap,ad); ap=std::min(ap,1.);ad=std::min(ad,1.); double m2=0; for(int j=0;j<J;j++) m2+=(w.tj[j]+ap*w.dtj[j])*(w.zj[j]+ad*w.dzj[j]); for(int a=0;a<5;a++)for(int i=0;i<N;i++) m2+=(t[a][i]+ap*dt[a][i])*(z[a][i]+ad*dz[a][i]); m2/=r; double si=m2/mu;si=si*si*si*mu;
    for(int j=0;j<J;j++) w.rcj[j]+=w.dtj[j]*w.dzj[j]-si; for(int a=0;a<5;a++)for(int i=0;i<N;i++) rc[a][i]+=dt[a][i]*dz[a][i]-si;
    ret(); steg(ap,ad); double al=std::min(1.,.995*std::min(ap,ad));
    for(int j=0;j<J;j++){w.tj[j]+=al*w.dtj[j];w.zj[j]+=al*w.dzj[j];} for(int a=0;a<5;a++)for(int i=0;i<N;i++){t[a][i]+=al*dt[a][i];z[a][i]+=al*dz[a][i];} for(int i=0;i<N;i++){u[i]+=al*du[i];s[i]+=al*ds[i];} th+=al*dth;
  }
  double U=0,q=0,Xx=0,m[N];for(int i=0;i<N;i++){U+=h[i]*u[i];Xx+=dp[i]*h[i]*u[i];q+=eps[i]*u[i]*u[i]+eb[i]*s[i]*s[i];} *v=D*(P*U+Xx-.5*gam*U*U-.5*q)+th; My(u,s,m);
  for(int i=0;i<N;i++){double e=0;const double*b=B+i*J;for(int j=0;j<J;j++) e+=b[j]*w.zj[j];pi[i]=e+z[0][i]-z[1][i]+D*(P+dp[i]-gam*U)*HK[i]*be[i]*u[i];So[i]=std::min(1.,std::max(0.,c0[i]+m[i]));uo[i]=u[i];so[i]=s[i];}
  return it;
}
template<int N> static long kj(int np,const int*node,int Jx,const int*Jn,const double*A,const double*B,const double*Mt,const double*ub,const double*eps,const double*eb,const double*be,double D,double gam,const double*P,const double*dP,const double*S,const double*c0,double tol,int nt,double*v,double*pi,double*So,double*uo,double*so,int*its){
  long tot=0;
  #pragma omp parallel num_threads(nt) reduction(+:tot)
  { static thread_local W_<N> w; int sist=-1;
    #pragma omp for schedule(dynamic,32)
    for(int p=0;p<np;p++){int o=node[p],J=Jn[o];const double*a=A+(long)o*Jx,*b=B+(long)o*N*Jx;static thread_local double Bk[N*JM];
      if(o!=sist){for(int i=0;i<N;i++)for(int j=0;j<J;j++) Bk[i*J+j]=b[i*Jx+j];for(int i=0;i<N;i++)for(int j=0;j<J;j++){double q=0;for(int k=0;k<N;k++) q+=Bk[k*J+j]*Mt[k*N+i];w.bm[i][j]=q;}sist=o;}
      double tl=tol;for(int f=0;f<4;f++,tl*=30){its[p]=los<N>(J,a,Bk,Mt,ub,eps,eb,be,D,gam,P[o],dP+(long)o*N,S+(long)p*N,c0+(long)p*N,tl,v+p,pi+(long)p*N,So+(long)p*N,uo+(long)p*N,so+(long)p*N,w);bool ok=its[p]<40&&endelig(v[p]);for(int i=0;i<N;i++)ok=ok&&endelig(pi[(long)p*N+i])&&endelig(So[(long)p*N+i]);if(ok){its[p]+=f*1000;break;}if(f==3)its[p]=9999;}   // sjelden: loes paa nytt med 30x loesere toleranse; 9999 = forkast
      tot+=its[p]%1000;}
  }
  return tot;
}
extern "C" __declspec(dllexport) long kjor(int n,int np,const int*node,int Jx,const int*Jn,const double*A,const double*B,const double*Mt,const double*ub,const double*eps,const double*eb,const double*be,double D,double gam,const double*P,const double*dP,const double*S,const double*c0,double tol,int nt,double*v,double*pi,double*So,double*uo,double*so,int*its){
#define X(N) if(n==N) return kj<N>(np,node,Jx,Jn,A,B,Mt,ub,eps,eb,be,D,gam,P,dP,S,c0,tol,nt,v,pi,So,uo,so,its);
  X(4)X(8)X(16)X(32) return -1; }
