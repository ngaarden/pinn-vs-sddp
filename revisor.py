"""Uavhengig revisor for dommeren. Leser bare tilstandene (S, x) og utbetalt inntekt foer og etter hvert steg av simK, og regner alt paa nytt i float64 fra likningene i artikkelen:
  tappingen o_i foelger av vannbalansen, S' = S + (q_i + o_{i-1} - o_i) dt/C_i. Krav: o_i >= 0, 0 <= S' <= 1 (ingen kan lage vann)
  inntekten kan hoeyst vaere maks_u { P h'u + Z (h dp)'u - g/2 (h'u)^2 - eps/2 u^2 - eb/2 (o-u)^2 }, 0 <= u <= min(ub, o), loest her med egen halvering
  prisene foelger x' = x - a x dt + s(t) sqrt(dt) z med samme z for alle policyer
Ingen kode fra fp_sim.cu eller fp_vegg.h brukes her. Magasinstoeyen settes til null i kaskadene (da er vannbalansen entydig); Sira-Kvina har ingen slik stoey.
python revisor.py ev|16x3|16x4|4 "nett" kutt parfil"""
import sys
from ev import *
from hale import *
def tilsig(sy,t,x):
    f=lambda v:torch.tensor(np.array(v,float),device='cuda')
    if sy.vaer:
        H=f(sy.vaer['harm']);s=1+sum(H[:,2*k]*math.cos(2*math.pi*(k+1)*t)+H[:,2*k+1]*math.sin(2*math.pi*(k+1)*t) for k in range(4));return f(sy.w)*s*torch.exp(x[:,-1:]-sy.vaer['v']/2)
    return (f(sy.w)*(1+f(sy.amp)*torch.cos(2*math.pi*(t-f(sy.peak)))))[None].expand(len(x),-1)
def beste(o,h,P,dp,sy):
    f=lambda v:torch.tensor(np.array(v,float),device='cuda');ub,ep=f(sy.ubar),f(sy.eps);eb=.5*ep;hi=torch.minimum(ub.expand_as(o),o.clamp_min(0));u=lambda l:torch.minimum(((h*(l[:,None]+dp)+eb*o)/(ep+eb)).clamp_min(0),hi)
    a=P-sy.gamma*(h*ub).sum(1)-1;b=P.clone()+1
    for _ in range(60): m=.5*(a+b);g=m-P+sy.gamma*(h*u(m)).sum(1);b=torch.where(g>0,m,b);a=torch.where(g>0,a,m)
    v=u(.5*(a+b));U=(h*v).sum(1);return P*U+(h*dp*v).sum(1)-.5*sy.gamma*U*U-.5*(ep*v*v).sum(1)-.5*(eb*(o-v)**2).sum(1),U,(h*(o-v)).sum(1)
def revider(sy,pol,navn,P=256,years=10,my=100,seed=71,LA=1):
    n,d=sy.n,sy.d;D=Dommer(sy,True);gen=torch.Generator('cuda').manual_seed(seed);f8=torch.float64;f=lambda v:torch.tensor(np.array(v,float),device='cuda');C,hk=f(sy.C),f(sy.hk if len(sy.hk) else [1.]*n);be=f(sy.head);son=f(sy.sone);fc=np.array(sy.fac);dt=1/my;K=1 if pol[0]!='kutt' else len(pol[2]);assert K==1
    S=torch.full((P,n),.5,device='cuda');x=torch.zeros(P,d,device='cuda');A=torch.zeros(P,device='cuda',dtype=f8);F=A.clone();ind=A.clone();mv=mx=mr=mn=0.;prod=A.clone();spill=A.clone();inn=A.clone();sal=A.clone();kj=D.kjerne(**(pol[2] if pol[0] in('nett','nettk') and len(pol)>2 else {}));S0=S.double().clone();KH=f([sum((sy.hk[j] if len(sy.hk) else 1.) for j in range(i,(i//4+1)*4)) for i in range(n)])
    for j in range(years*my):
        Z=torch.randn(1,n+d,P,device='cuda',generator=gen)
        if not sy.vaer: Z[:,d:]=0
        So,xo,Ao=S.double(),x.double(),A.clone();t=(j%my)/my
        if pol[0]=='kutt': k=pol[1];a_,B,Jn,xs,sc=k.arr;kj('simK',P,LA,1,P,j,1,my,1,pol[2].shape[1],pol[2],a_,B,Jn,xs,sc,k.K,k.W,k.J,Z,S,x,A,F)
        else: kj('simK',P,LA,1,P,j,1,my,0 if pol[0]=='nett' else 3,pol[1].shape[1],pol[1],None,None,None,None,None,0,0,0,Z,S,x,A,F)
        Sn=S.double();q=tilsig(sy,t,xo);r=(So-Sn)*C/dt+q;o=torch.empty_like(r)
        for i in range(n): o[:,i]=r[:,i]+(o[:,i-1] if i%4 else 0)
        Pp=1+sy.mu_amp*math.cos(2*math.pi*t)+(xo*f(fc[:,3])).sum(1);dp=son*(xo*f(fc[:,4])).sum(1)[:,None];h=hk*(1+be*(So-.5));R,U,sp=beste(o,h,Pp,dp,sy);ut=(A-Ao)*my*math.exp(sy.rho*j/my);ind+=R*math.exp(-sy.rho*j/my)/my
        mn=min(mn,float(o.min()));mv=max(mv,float((Sn-1).max()),float((-Sn).max()));mr=max(mr,float((ut-R).max()));xr=xo-xo*f(fc[:,0])*dt+f([b*(1+c*math.cos(2*math.pi*t)) for _,b,c,*_ in fc])*math.sqrt(dt)*Z[0,:d].T.double();mx=max(mx,float((xr-x.double()).abs().max()));prod+=U*dt;spill+=sp*dt;inn+=(q*KH).sum(1)*dt;sal+=Pp*U*dt
    lag=((S.double()-S0)*C*KH).sum(1);m=lambda a:float(a.mean())
    print('%-26s inntekt GPU %.6f revisor %.6f (rel. avvik %+.1e, verste bane %+.1e) | stoerste overbetaling i ett steg %.1e | minste tapping %.1e | magasin utenfor [0,1] %.0e | prisavvik %.0e'%(navn,m(A),m(ind),m(A)/m(ind)-1,float((A/ind-1).abs().max()),mr,mn,mv,mx))
    print('%-26s energi per aar: solgt %.4f, forbi turbin %.4f, tilsig %.4f, lagret %+.4f, rest %+.1e | snittpris for solgt energi %.4f'%('',m(prod)/years,m(spill)/years,m(inn)/years,m(lag)/years,(m(inn)-m(prod)-m(spill)-m(lag))/years if not any(sy.head) else float('nan'),m(sal)/m(prod)),flush=True);return m(ind)
if __name__=='__main__':
    q=sys.argv[1];T=lambda m:torch.tensor(np.load(sorted(glob.glob(m))[0]),device='cuda').float()[None]
    if q=='ev':
        sy=ev_sy();my=365;Y=int(os.environ.get('AAR','6'));geo=dict(HW=28);j=json.load(open(sys.argv[4]));c=KuttZ(sys.argv[3],sy);par,la=j['sddp'],j['LA']
    else:
        n,d=(map(int,q.split('x')) if 'x' in q else (int(q),1));sy=fpsys(n,True,d);my=100;Y=int(os.environ.get('AAR','12'));geo=dict(HW=28);j=json.load(open(sys.argv[4]));c=KuttZ(sys.argv[3],sy) if sys.argv[3].endswith('npz') else KuttG(sys.argv[3],sy);par=j['par'] if 'par' in j else [v['par'] for k,v in j.items() if os.path.basename(sys.argv[3])[:-4] in k and isinstance(v,dict) and 'par' in v][0];la=int(os.environ.get('LS','1'))
    a=revider(sy,('kutt',c,c.par([par])),'SDDP (tunet)',years=Y,my=my,LA=la);b=revider(sy,('nett',T(sys.argv[2]),geo),'PINN',years=Y,my=my,LA=1);print('PINN mot SDDP etter revisor %+.4f %% (uten sluttverdi)'%(100*(b/a-1)))
