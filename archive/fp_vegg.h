// Eksakt fordeling av tapping u og forbitapping/flom b i en tilstand, for gitte vannverdier. Samme kode for GPU (NVRTC) og CPU (g++).
//  maks  P U - g/2 U^2 - sum e_i/2 u_i^2 - sum eb_i/2 b_i^2 + sum W_i (q_i + o_{i-1} - o_i),   U = sum h_i u_i,  o_i = u_i + b_i
//  naar  0<=u<=ub, b>=0,  l_i <= o_i - o_{i-1} <= m_i     (l_i = overskudd over fullt magasin, m_i = tilgjengelig vann, begge inkl. lokalt tilsig)
// Gitt marginalpris lam er hvert vassdrag en kjede: dynamisk programmering nedenfra med stykkevis lineaere marginalverdier (som "taut string"). lam finnes med sekant i skranke.
#ifndef FN
#define FN static inline
#endif
#define EV (4*LEN+4)
struct Pl { int m; R c,s; R o[EV],J[EV],K[EV]; };             // g'(x) = c + s x + sum_{o_k<x} (J_k + K_k (x-o_k)), sortert
FN R mn_(R a,R b){return a<b?a:b;}
FN R mx_(R a,R b){return a>b?a:b;}
FN void inn_(Pl&p,R o,R J,R K){int j=p.m++;while(j>0&&p.o[j-1]>o){p.o[j]=p.o[j-1];p.J[j]=p.J[j-1];p.K[j]=p.K[j-1];j--;}p.o[j]=o;p.J[j]=J;p.K[j]=K;}
FN void fkn_(R a,R e,R eb,R ub,R&o1,R&o2,R&k){k=e*eb/(e+eb);if(a>0){o1=a/e;if(o1<ub)o2=ub+(e*ub-a)/eb;else{o1=ub;o2=-1;}}else{o1=-a/eb;o2=ub+(e*ub-a)/eb;}}
FN R uav_(R o,R a,R e,R eb,R ub){R o1,o2,k;fkn_(a,e,eb,ub,o1,o2,k);if(a>0){if(o<=o1)return o;if(o2<0||o>=o2)return ub;return o1+(o-o1)*k/e;}if(o<=o1)return 0;if(o>=o2)return ub;return (o-o1)*k/e;}
// en kjede: gir o[], u[]
#ifdef __CUDACC__
#define FNI __device__ __noinline__ static            // NVRTC 12.0 feilkompilerer den innlimte kjeden i store kjerner naar NN>LEN (oppdaget med gpucpu.py): egen funksjon er riktig
#else
#define FNI FN
#endif
FNI R kjede_(const R*h,const R*dp,const R*W,const R*l,const R*m,const R*e,const R*eb,const R*ub,R lam,R*o,R*u){
  R st[LEN];Pl p;p.m=0;p.c=0;p.s=0;
  for(int i=LEN-1;i>=0;i--){
    R a=h[i]*(lam+dp[i]),om=W[i]-(i+1<LEN?W[i+1]:(R)0),o1,o2,k;fkn_(a,e[i],eb[i],ub[i],o1,o2,k);
    if(a>0){p.c+=a-om;p.s-=e[i];if(o2<0)inn_(p,o1,-(a-e[i]*ub[i]),e[i]-eb[i]);else{inn_(p,o1,0,e[i]-k);inn_(p,o2,0,k-eb[i]);}}
    else{p.c-=om;p.s-=eb[i];inn_(p,o1,0,eb[i]-k);inn_(p,o2,0,k-eb[i]);}
    R x=0,v=p.c,s=p.s,vl=0,sl=0;int j=0;R os=0;               // rot av g'; vl,sl: venstregrense i roten, v,s: hoeyregrense
    if(v<=0){os=0;while(j<p.m&&p.o[j]<=0)j++;vl=0;sl=0;}
    else for(;;){R nx=j<p.m?p.o[j]:(R)1e30;R r=s<0?x-v/s:(R)1e30;if(r<=nx||j>=p.m){os=r;vl=0;sl=s;v=0;break;}v+=s*(nx-x);x=nx;R v2=v+p.J[j],s2=s+p.K[j];if(v2<=0){os=x;vl=v;sl=s;v=v2;s=s2;j++;break;}v=v2;s=s2;j++;}
    st[i]=os; if(i==0)break;
    Pl w;w.m=0;w.c=0;w.s=0;R yl=os-m[i],yr=os-l[i];
    if(yl>0){R c=p.c,sg=p.s,xx=0;int q=0;while(q<p.m&&p.o[q]<=m[i]){c+=sg*(p.o[q]-xx)+p.J[q];sg+=p.K[q];xx=p.o[q];q++;}w.c=c+sg*(m[i]-xx);w.s=sg;for(;q<p.m&&p.o[q]<os;q++)inn_(w,p.o[q]-m[i],p.J[q],p.K[q]);inn_(w,yl,-vl,-sl);}
    if(l[i]>(R)-1e20){if(yr>0){inn_(w,yr,v,s);for(int q=j;q<p.m;q++)inn_(w,p.o[q]-l[i],p.J[q],p.K[q]);}
      else{R xx=os;int q=j;while(q<p.m&&p.o[q]<=l[i]){v+=s*(p.o[q]-xx)+p.J[q];s+=p.K[q];xx=p.o[q];q++;}w.c+=v+s*(l[i]-xx);w.s+=s;for(;q<p.m;q++)inn_(w,p.o[q]-l[i],p.J[q],p.K[q]);}}
    p=w;
  }
  R y=0,U=0;for(int i=0;i<LEN;i++){o[i]=mx_(mn_(st[i],y+m[i]),mx_(y+l[i],0));u[i]=uav_(o[i],h[i]*(lam+dp[i]),e[i],eb[i],ub[i]);U+=h[i]*u[i];y=o[i];}return U;
}
// parallelle magasiner (LEN==1, FRI==0): ingen frivillig forbitapping, bare flom
FN R enkel_(R h,R dp,R W,R l,R m,R e,R ub,R lam,R*o,R*u){R lo=mn_(mx_(l,0),ub),hi=mn_(m,ub),v=mx_(mn_((h*(lam+dp)-W)/e,hi),lo);*u=v;*o=mx_(v,l);return h*v;}
FN R ul_(const R*h,const R*dp,const R*W,const R*l,const R*m,const R*e,const R*eb,const R*ub,R lam,R*o,R*u){R U=0;for(int c=0;c<NN;c+=LEN){
#if FRI
  U+=kjede_(h+c,dp+c,W+c,l+c,m+c,e+c,eb+c,ub+c,lam,o+c,u+c);
#else
  U+=enkel_(h[c],dp[c],W[c],l[c],m[c],e[c],ub[c],lam,o+c,u+c);
#endif
  }return U;}
FN int fordel(const R*h,const R*dp,const R*W,const R*l,const R*m,const R*e,const R*eb,const R*ub,R P,R g,R*o,R*u){
  R tol=sizeof(R)==4?(R)3e-7:(R)1e-14,Um=0;for(int i=0;i<NN;i++)Um+=h[i]*ub[i];R a=P-g*Um,b=P;
  R U=ul_(h,dp,W,l,m,e,eb,ub,b,o,u),fb=g*U;if(fb<=tol)return 1;R x=b-fb/(1+g*(R).5*Um),fa=0;int ha=0,it=1;R xp=b,fp=fb;
  for(;it<60;it++){
    if(x<=a)x=a;U=ul_(h,dp,W,l,m,e,eb,ub,x,o,u);R f=x-P+g*U;if((f<0?-f:f)<=tol)break;
    if(f>0){b=x;fb=f;}else{a=x;fa=f;ha=1;}
    R d=f-fp,xn=(d!=0)?x-f*(x-xp)/d:(R).5*(a+b);xp=x;fp=f;R w=b-a;if(w<=tol*(R).5)break;
    if(!(xn>a&&xn<b)||it%6==5)xn=ha?(a+b)*(R).5:mx_(a,x-(R)2*f); if(!(xn>=a&&xn<=b))xn=(R).5*(a+b);x=xn;}
  return it;
}
