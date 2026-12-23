"""Lager flerfaktorversjonen (fp_vegg.h, fp_sim.cu, fp_gpuk.py, fp_gnk.py, fp_sddpkjerne.cpp, fp_sddpcpu.py) fra de laaste filene med etterproevde erstatninger. Originalene roeres ikke."""
import re
def bytt(inn,ut,R):
    s=open(inn,encoding='utf8').read()
    for a,b,n in R:
        k=s.count(a);assert k==n,(inn,k,n,a[:90]);s=s.replace(a,b)
    open(ut,'w',encoding='utf8',newline='\n').write(s);return s
bytt('vegg.h','fp_vegg.h',[
 ('kjede_(const R*h,','kjede_(const R*h,const R*dp,',1),('R a=h[i]*lam,om','R a=h[i]*(lam+dp[i]),om',1),('uav_(o[i],h[i]*lam,','uav_(o[i],h[i]*(lam+dp[i]),',1),
 ('enkel_(R h,R W','enkel_(R h,R dp,R W',1),('(h*lam-W)/e','(h*(lam+dp)-W)/e',1),('ul_(const R*h,','ul_(const R*h,const R*dp,',1),('kjede_(h+c,','kjede_(h+c,dp+c,',1),('enkel_(h[c],','enkel_(h[c],dp[c],',1),
 ('fordel(const R*h,','fordel(const R*h,const R*dp,',1),('ul_(h,W','ul_(h,dp,W',2)])
L='for(int k_=0;k_<ND;k_++)'
s=open('sim.cu',encoding='utf8').read();s=re.sub(r'(?<![\w.])5\+','OF+',s);s=s.replace('i=5;i<NI','i=OF;i<NI')
i=s.index('FN void kutt_(');j=s.index('FN float q_(');s=s[:i]+'''// prisnoder: tensorgitter. Kp koder antall nivaaer per faktor (16^k); xs: [uke][faktor][16]. Multilineaer interpolasjon.
FN void kutt_(const float*A,const float*B,const int*Jn,const float*xs,const float*sc,int Kp,int Jx,int w,const float*x,const float*S,float*W){
  int lo[ND],st[ND],Kt=1;float f[ND];for(int k=0;k<ND;k++){int L=(Kp>>(4*k))&15;const float*X=xs+(w*ND+k)*16;st[k]=Kt;Kt*=L;int l=0;if(L>1){while(l<L-2&&X[l+1]<x[k])l++;float g=(x[k]-X[l])/(X[l+1]-X[l]);f[k]=g<0?0:(g>1?1:g);}else f[k]=0;lo[k]=l;}
  for(int i=0;i<NN;i++)W[i]=0;
  for(int e=0;e<(1<<ND);e++){float g=1;int o=0;for(int k=0;k<ND;k++){int b=(e>>k)&1;g*=b?f[k]:1-f[k];o+=(lo[k]+b)*st[k];}if(g==0)continue;o+=w*Kt;int J=Jn[o],jb=0;const float*a=A+(long long)o*Jx,*b=B+(long long)o*Jx*NN;float mn=1e30f;for(int j=0;j<J;j++){float s=a[j];const float*bb=b+j*NN;for(int i=0;i<NN;i++)s+=bb[i]*S[i];if(s<mn){mn=s;jb=j;}}for(int i=0;i<NN;i++)W[i]+=g*b[jb*NN+i]*sc[i];}
}
FN float pc_(const float*x){float p=0;for(int k=0;k<ND;k++)p+=PC_[k]*x[k];return p;}
FN float pz_(const float*x){float p=0;for(int k=0;k<ND;k++)p+=PZ_[k]*x[k];return p;}
FN void klem_(const float*x,float*y){for(int k=0;k<ND;k++)y[k]=x[k]<-XM_[k]?-XM_[k]:(x[k]>XM_[k]?XM_[k]:x[k]);}
'''+s[j:]
open('fp_tmp.cu','w',encoding='utf8',newline='\n').write(s)
s=bytt('fp_tmp.cu','fp_sim.cu',[
 ('#include "vegg.h"','#include "fp_vegg.h"',1),('#define NI (OF+(3+GEO)*NN)','#define OF (4+ND)\n#define NI (OF+(3+GEO)*NN)\n#define CH (ND+NN)',1),
 ('float t,float x,const float*S,float*W){      //','float t,const float*x,const float*S,float*W){      //',1),('a[4]=x;',L+'a[4+k_]=XSK_[k_]*x[k_];',1),
 ('FN float sg_(float t){return SGB*(1+SGA*cosf(TPI*t));}','FN float sg_(int k,float t){return SB_[k]*(1+SA_[k]*cosf(TPI*t));}\nFN void xfrem_(float*x,float t,float dt,const float*z,int zs){for(int k=0;k<ND;k++)x[k]+=-AK_[k]*x[k]*dt+sg_(k,t)*sqrtf(dt)*z[k*zs];}',1),
 # fordelK / fordelD
 ('float h[NN],w[NN],l[NN],m[NN],oo[NN],uu[NN];','float h[NN],w[NN],l[NN],m[NN],oo[NN],uu[NN],dp[NN];const float*xk=x+(long long)k*ND;float pz=pz_(xk);for(int i=0;i<NN;i++)dp[i]=ZN_[i]*pz;',2),
 ('fordel(h,w,l,m,eps_,eb_,ub_,mu_(t[k])+x[k],','fordel(h,dp,w,l,m,eps_,eb_,ub_,mu_(t[k])+pc_(xk),',2),
 # frem_
 ('frem_(float t,float dt,float x,','frem_(float t,float dt,const float*x,',1),('q[NN],P=mu_(t)+x;for(int i=0;i<NN;i++){q[i]=q_(i,t);h[i]=1+be_[i]*(S[i]-.5f);l[i]=(S[i]-1)*C_[i]/dt+q[i];m[i]=S[i]*C_[i]/dt+q[i];}\n  fordel(h,W,','q[NN],dp[NN],P=mu_(t)+pc_(x),pz=pz_(x),X_=0;for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;q[i]=q_(i,t);h[i]=1+be_[i]*(S[i]-.5f);l[i]=(S[i]-1)*C_[i]/dt+q[i];m[i]=S[i]*C_[i]/dt+q[i];}\n  fordel(h,dp,W,',1),
 ('U+=h[i]*u[i];float b','U+=h[i]*u[i];X_+=h[i]*dp[i]*u[i];float b',1),('r=P*U-.5f','r=P*U+X_-.5f',1),('Z[(1+i)*zs]','Z[(ND+i)*zs]',1),
 # verdi_, simK
 ('float t,float xc,const float*S,float*W){','float t,const float*xc,const float*S,float*W){',1),
 ('S[i]=S_[k*NN+i];float x=x_[k];double','S[i]=S_[k*NN+i];float x[ND],xc[ND],x1[ND];'+L+'x[k_]=x_[k*ND+k_];double',1),
 ('float t=(float)jj/my,xc=x<-1.8f?-1.8f:(x>1.8f?1.8f:x);','float t=(float)jj/my;klem_(x,xc);',1),
 ('S1[NN],W1[NN],q[NN];for(int i=0;i<NN;i++){q[i]','S1[NN],W1[NN],q[NN],dp[NN],pz=pz_(x);for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;q[i]',1),('fordel(h,W,l,m,eps_,eb_,ub_,mu_(t)+x,','fordel(h,dp,W,l,m,eps_,eb_,ub_,mu_(t)+pc_(x),',1),
 ('float x1=x*(1-AA*dt);x1=x1<-1.8f?-1.8f:(x1>1.8f?1.8f:x1);',L+'x1[k_]=x[k_]*(1-AK_[k_]*dt);klem_(x1,x1);',1),
 ('(j-j0)*(NN+1)*P+p','(j-j0)*CH*P+p',1),('x+=-AA*x*dt+sg_(t)*sqrtf(dt)*z[0];}\n  for(int i=0;i<NN;i++)S_[k*NN+i]=S[i];x_[k]=x;D_','xfrem_(x,t,dt,z,P);}\n  for(int i=0;i<NN;i++)S_[k*NN+i]=S[i];'+L+'x_[k*ND+k_]=x[k_];D_',1),
 # flokkK
 ('float x=x_[k],t=t_[k];','float x[ND],xc[ND],t=t_[k];'+L+'x[k_]=x_[k*ND+k_];',1),('{float xc=x<-1.8f?-1.8f:(x>1.8f?1.8f:x);','{klem_(x,xc);',1),('j*(NN+1)*N+k','j*CH*N+k',1),('x+=-AA*x*dt+sg_(t)*sqrtf(dt)*z[0];t+=dt','xfrem_(x,t,dt,z,N);t+=dt',1),('x_[k]=x;t_[k]=t;','t_[k]=t;'+L+'x_[k*ND+k_]=x[k_];',1),
 # resK
 ('k*(NN+2);float t=zz[0],x=zz[1],S[NN];','k*(1+CH);float t=zz[0],S[NN];const float*x=zz+1;',1),('S[i]=zz[2+i]','S[i]=zz[1+ND+i]',1),('a0[4]=x;',L+'a0[4+k_]=XSK_[k_]*x[k_];',1),
 ('Y[DEP][NN+1][HW],G[DEP][NN+1][HW]','Y[DEP][CH][HW],G[DEP][CH][HW]',1),('Y[0][0][r]=w[4];',L+'Y[0][k_][r]=XSK_[k_]*w[4+k_];',1),('Y[0][1+i][r]','Y[0][ND+i][r]',2),('d<=NN','d<CH',6),('Y[DEP-1][1+i][r]','Y[DEP-1][ND+i][r]',1),
 ('q[NN],P=mu_(t)+x;_Pragma("nounroll") for(int i=0;i<NN;i++){q[i]','q[NN],dp[NN],P=mu_(t)+pc_(x),pz=pz_(x),X_=0;_Pragma("nounroll") for(int i=0;i<NN;i++){dp[i]=ZN_[i]*pz;q[i]',1),('fordel(hh,g,','fordel(hh,dp,g,',1),
 ('a[NN+1],dr[NN];float sg=sg_(t);a[0]=sg*sg;','a[CH],dr[NN];'+L+'{float sg=sg_(k_,t);a[k_]=sg*sg;}',1),('U+=hh[i]*u[i];','U+=hh[i]*u[i];X_+=hh[i]*dp[i]*u[i];',1),('a[1+i]','a[ND+i]',3),('rw=P*U-','rw=P*U+X_-',1),
 ('L0[4]=-AA*x;',L+'L0[4+k_]=-AK_[k_]*x[k_]*XSK_[k_];',1),('Gb[NN+1][HW],sb[HW],Yb[NN+1][HW]','Gb[CH][HW],sb[HW],Yb[CH][HW]',1),('UT(r*NI+4,sb[r]*x+Mb[r]*L0[4]+Yb[0][r]);',L+'UT(r*NI+4+k_,XSK_[k_]*(sb[r]*x[k_]+Yb[k_][r])+Mb[r]*L0[4+k_]);',1),('Yb[1+i][r]','Yb[ND+i][r]',2)])
import os;os.remove('fp_tmp.cu');assert 'AA' not in s.replace('_AA','') and 'NN+1' not in s and 'NN+2' not in s
bytt('gpuk.py','fp_gpuk.py',[
 ("def _err(r,h):","""import typing
@dataclasses.dataclass
class SysF(FS.System):
    fac: typing.Any=()          # per faktor: (a, sigma, sesongamplitude, felles vekt, sonevekt)
    sone: typing.Any=()
    @property
    def d(s): return len(s.fac)
    @property
    def sd(s): return [b*math.sqrt((1+c*c/2)/(2*a)) for a,b,c,_,_ in s.fac]
FAK=[(12.,1.5,.4,1.,0.),(1.,.2*math.sqrt(2),0.,1.,0.),(6.,.15*math.sqrt(12),0.,0.,1.),(3.,.15*math.sqrt(6),0.,1.,0.)]
def fpsys(n,kask,d=1,fac=None):
    \"\"\"kort pris, langt nivaa, omraadeforskjell, brensel/CO2. Paa kaskade n=4 er det bare en sone: x3 virker da som en felles faktor.\"\"\"
    s=system(n,kask);z=[(1. if (i//4)%2==0 else -1.) if kask else (1. if i<n//2 else -1.) for i in range(n)];return SysF(**{f.name:getattr(s,f.name) for f in dataclasses.fields(s)},fac=tuple(fac or FAK[:d]),sone=tuple(z))
def _err(r,h):""",1),
 ("f('YK_',yk)]","f('YK_',yk),f('ZN_',sys_.sone)]+[f(nm,v) for nm,v in zip(('AK_','SB_','SA_','PC_','PZ_'),zip(*sys_.fac))]+[f('XSK_',[1.]+[sys_.sd[0]/q for q in sys_.sd[1:]]),f('XM_',[1.8]+[6*q for q in sys_.sd[1:]])]",1),
 ("%(nm,n,','.join(","%(nm,len(v),','.join(",1),("dict(NN=n,","dict(NN=n,ND=sys_.d,",1),("(HER/'sim.cu').read_text().replace('#include \"vegg.h\"',(HER/'vegg.h').read_text())","(HER/'fp_sim.cu').read_text().replace('#include \"fp_vegg.h\"',(HER/'fp_vegg.h').read_text())",1),
 ("s.K=max(o['m'] for o in d['nodes'])+1","s.K=max(o['m'] for o in d['nodes'])+1;niv=d['niv']",1),
 ("g=F.WEEKS;F.WEEKS=s.W;sd=F.SDDP(sy,K=s.K);F.WEEKS=g;","s.Kt=s.K;s.K=sum(L<<(4*k) for k,L in enumerate(niv));xg=np.array(d['xg'],'f4');",1),("T(sd.xs),T(1/(sd.delta*np.array(sy.C)))","T(xg),T(1/(math.exp(-sy.rho/s.W)*np.array(sy.C)))",1),
 ("torch.zeros(K*P,device='cuda'),torch.zeros","torch.zeros(K*P,s.sy.d,device='cuda'),torch.zeros",1),("torch.randn(jn,n+1,P","torch.randn(jn,n+s.sy.d,P",1)])
g=bytt('gnk.py','fp_gnk.py',[('from gpuk import *','from fp_gpuk import *',1),("from kpu import KjerneCPU as Kjerne;","raise SystemExit('CPU ikke laget for flere faktorer');",1),
 ("s.nf=5+(3+geo)*n","s.d=sy.d;s.xs=torch.tensor([1.]+[sy.sd[0]/q for q in sy.sd[1:]],dtype=dt,device=dev);s.nf=4+s.d+(3+geo)*n",1),("torch.sin(2*T),x[:,None],2*S-1","torch.sin(2*T),x*s.xs,2*S-1",1),
 ("s.trekk(z[:,0],z[:,1],z[:,2:])[0]","s.trekk(z[:,0],z[:,1:1+s.d],z[:,1+s.d:])[0]",1),
 ("s.x=.3*torch.randn(E,device=dev,generator=gen)","s.sd=torch.tensor(g.sy.sd,dtype=torch.float32,device=dev);s.x=s.sd*torch.randn(E,g.d,device=dev,generator=gen)",1),("torch.randn(k,g.n+1,m","torch.randn(k,g.n+g.d,m",1),
 ("n=fl.g.n;","n=fl.g.n;d=fl.g.d;",1),("fl.x[i,None]","fl.x[i]",1),("a[r,2+torch","a[r,1+d+torch",2),("(.45*torch.randn(mb,1,device=dev,generator=g)).clamp(-1.8,1.8)","1.42*fl.sd*torch.randn(mb,d,device=dev,generator=g).clamp(-4,4)",1)])
i=g.index('    def fwd(s,v,z,tape');j=g.index('    def res(s,v,z,JT');k=g.index('    def W(s,v,t,x,S)');l=g.index('    def V(s,v,z)');g=g[:k]+g[l:i]+g[j:]                # fwd/rj/W gjelder en faktor: fjernet, erstattet av uavhengig autograd i fp_test.py
g=re.sub(r'    def anker\(s,z\).*\n','',g);open('fp_gnk.py','w',encoding='utf8',newline='\n').write(g)
bytt('sddpkjerne.cpp','fp_sddpkjerne.cpp',[('double P,const double*S,const double*c0,double tol,double*v','double P,const double*dp,const double*S,const double*c0,double tol,double*v',1),('-P*h[i])+ga[i]','-(P+dp[i])*h[i])+ga[i]',1),
 ('double U=0,q=0,m[N];for(int i=0;i<N;i++){U+=h[i]*u[i];','double U=0,q=0,Xx=0,m[N];for(int i=0;i<N;i++){U+=h[i]*u[i];Xx+=dp[i]*h[i]*u[i];',1),('D*(P*U-.5*gam','D*(P*U+Xx-.5*gam',1),('D*(P-gam*U)*be[i]','D*(P+dp[i]-gam*U)*be[i]',1),
 ('const double*P,const double*S','const double*P,const double*dP,const double*S',2),('gam,P[o],S+','gam,P[o],dP+(long)o*N,S+',1),('D,gam,P,S,c0','D,gam,P,dP,S,c0',1)])
bytt('sddpcpu.py','fp_sddpcpu.py',[("sddpkjerne2.dll","fp_sddpkjerne.dll",1),("d=json.load(open(fil))","d=json.load(open(fil)) if not isinstance(fil,dict) else fil;s.d=d",1),("s.cP=s.Pm.cumsum(1)","s.cP=s.Pm.cumsum(1);s.dP=T(d['dprice']).reshape(-1,n).copy()",1),
 ("pd(P),pd(S),pd(c0)","pd(P),pd(m.dP),pd(S),pd(c0)",1),("cuts_per_node=float(s.Jn.mean())","cuts_per_node=float(s.Jn.mean()),niv=m.d['niv'],xg=m.d['xg']",1),
 ("m=Mod(HER/'julia/models'/(fil+'.json'))","m=Mod(fil)",1)])
print('ok')
