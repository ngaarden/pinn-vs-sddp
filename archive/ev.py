"""Sira-Kvina med felles log-normal vaerfaktor (data_ekte/vaer.json, laast 23.12.2026 kl. 03:00). FP_FRI=1 noedvendig.
python ev.py sddp niv W E sveip maks merke  |  python ev.py tren sek froe[,froe] [bredde] [merke]"""
from fp_gnk import *
assert os.environ.get('FP_FRI')=='1';MY=365
_u=json.load(open('data_ekte/sirakvina.json'));_v=json.load(open('data_ekte/vaer.json'))
def ev_sy(psd=1.,tils=1.,tf=0.,vcv=1.):
    """modellfeil: psd prisens standardavvik, tils tilsigsnivaa, tf forskyvning av sesongen (aar), vcv faktor paa vaerfaktorens doegn-CV. Policyen ser da y regnet om fra observert tilsig."""
    u=_u;n=4;v0=_v['v'];v=math.log(1+vcv**2*(math.exp(v0)-1));va=dict(harm=_v['harm'],v=v,tf=tf,yexp=float(os.environ.get('YEXP','0')));w=[tils*q for q in u['w']]
    if (tils,tf,vcv)!=(1.,0.,1.): va.update(w0=u['w'],v0=v0)
    s=SysF(n=n,w=w,r=[c/q for c,q in zip(u['C'],w)],amp=u['amp'],peak=u['peak'],ubar=u['ubar'],eps=u['eps'],nu=[0.]*n,gamma=u['gamma'],mu_amp=u['mu_amp'],kind=['mountain']*n,head=[0.]*n,fac=tuple([(a,b*psd,m,p,z) for a,b,m,p,z in u['fac']]+[(_v['a'],math.sqrt(2*_v['a']*v),0.,0.,0.)]),sone=(1.,)*n,hk=tuple(u['hk']));s.vaer=va
    if (psd,tils,tf,vcv)!=(1.,1.,0.,1.): va['sd0']=ev_sy().sd
    return s
def rouw(L,phi):
    import floquet.sddp as F
    return F.rouwenhorst(L,phi) if L>1 else (np.ones((1,1)),np.zeros(1))
def normal(t): h=np.array(_v['harm']);return 1+sum(h[:,2*k,None]*np.cos(2*np.pi*(k+1)*t)+h[:,2*k+1,None]*np.sin(2*np.pi*(k+1)*t) for k in range(4))
def modell(sy,niv,W=52,E=4):
    """tensorlattis (Rouwenhorst per faktor), siste faktor er vaer. W=365: verdier ved doegnets start, som i simulatoren. W<365: betinget middel over steget + E restscenarier med riktig betinget varians."""
    n,d=sy.n,sy.d;D=1/W;Pm=np.ones((1,1));xg=np.zeros((W,d,16))
    for j,(L,(a,sb,*_)) in enumerate(zip(niv,sy.fac)): T,xi=rouw(L,math.exp(-a*D));xg[:,j,:L]=sy.sd[j]*xi;Pm=np.kron(T,Pm)
    K=len(Pm);ix=np.array([[(m//int(np.prod(niv[:j])))%niv[j] for j in range(d)] for m in range(K)]);X=xg[0][np.arange(d),ix];w_,v_=np.linalg.eig(Pm.T);p0=np.abs(np.real(v_[:,np.argmin(abs(w_-1))]));p0/=p0.sum();a,v=sy.fac[-1][0],sy.vaer['v'];y=X[:,-1]
    if W==365: td=np.arange(W)/W;q=normal(td);qf=np.exp(y-v/2)[:,None];tp=td;fk=np.ones(d)
    else:
        R=200;s=(np.arange(R)+.5)/R*D;g=np.exp(y[:,None]*np.exp(-a*s)-v/2*np.exp(-2*a*s));mi=np.minimum.outer(s,s);cv=np.exp(v*np.exp(-a*abs(np.subtract.outer(s,s)))*(1-np.exp(-2*a*mi)))-1;m1=g.mean(1);v2=np.einsum('ks,st,kt->k',g,cv,g)/R**2/m1**2;sr=np.sqrt(np.log1p(v2))
        from scipy.stats import norm
        z=norm.ppf((np.arange(E)+.5)/E) if E>1 else np.zeros(1);z=z/np.sqrt((z*z).mean()) if E>1 else z;f=np.exp(sr[:,None]*z);qf=m1[:,None]*f/f.mean(1,keepdims=True);q=normal((np.arange(W*20)+.5)/W/20).reshape(n,W,20).mean(-1);tp=(np.arange(W)+.5)/W;fk=np.array([(1-math.exp(-f_[0]*D))/(f_[0]*D) for f_ in sy.fac]) if os.environ.get('UKEPRIS') else np.ones(d)
    qf=qf/(p0@qf.mean(1));pc=np.array([f_[3] for f_ in sy.fac])*fk;q=(np.array(sy.w)[:,None]*q).T;pr=1+sy.mu_amp*np.cos(2*np.pi*tp)[:,None]+(X@pc)[None]
    return dict(name='ev',n=n,K=K,E=qf.shape[1],weeks=W,D=D,delta=math.exp(-sy.rho*D),eta=1.,gamma=sy.gamma,C=list(sy.C),ubar=list(sy.ubar),eps=list(sy.eps),nu=[0.]*n,beta=[0.]*n,q=q,price=pr,dprice=np.zeros((W,K,n)),P=Pm,p0=p0,noise_scenarios=np.zeros((W,1,n)),niv=list(niv),xg=xg,epsb=[.5*e for e in sy.eps],up=[i if i%4 else 0 for i in range(n)],hk=list(sy.hk),qf=np.broadcast_to(qf,(W,)+qf.shape))
class KuttZ(KuttG):
    """npz-kutt (ev_sddp.py) paa GPU"""
    def __init__(s,fil,sy):
        z=np.load(fil);s.K=int(z['K']);s.W=int(z['W']);s.sek,s.it,s.bound=float(z['sek']),int(z['it']),float(z['bound']);n=sy.n;A,B,Jn=z['A'],z['B'],z['Jn'].astype('i4');s.J=A.shape[1];m=np.arange(s.J)<Jn[:,None];A=np.where(m,A,1e30);s.niva=A.min(1).tolist();A=np.where(m,A-A.min(1,keepdims=True),0);s.Kt=s.K;niv=[int(q) for q in z['niv']];s.K=sum(L<<(4*k) for k,L in enumerate(niv));T=lambda v,t='f4':torch.tensor(np.ascontiguousarray(v,t),device='cuda');s.arr=(T(A),T(B.transpose(0,2,1)),T(Jn,'i4'),T(z['xg']),T(1/(math.exp(-sy.rho/s.W)*np.array(sy.C))));s.n=n
OPPSKRIFT=dict(N0=8192,N1=12288,lslutt=1e-5,tau=.3,adv=8)
if __name__=='__main__' and sys.argv[1]=='sddp':
    import ev_sddp as SC;niv=tuple(map(int,sys.argv[2].split('x')));W,E,sv,mk=int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]);os.makedirs('kutt/ev',exist_ok=True);kw=eval('dict('+os.environ.get('SK','')+')');SC.lag(modell(ev_sy(),niv,W,E),sv,lagre='kutt/ev/'+sys.argv[7]+'_%s.npz',ved=(25,60,125,250,500,1000),maks=mk,**kw)
if __name__=='__main__' and sys.argv[1]=='tren':
    sy=ev_sy();Flokk.__init__.__defaults__=(1/365,);wid=int(sys.argv[4]) if len(sys.argv)>4 else 28;me=sys.argv[5] if len(sys.argv)>5 else '';kw=dict(OPPSKRIFT);kw.update(eval('dict('+os.environ.get('TK','')+')'));os.makedirs('nett/ev',exist_ok=True);tren(sy,True,0,sek=60,wid=wid,**dict(kw,maks=3))
    for sd in map(int,sys.argv[3].split(',')): o,i,g=tren(sy,True,sd,sek=float(sys.argv[2]),wid=wid,**kw);np.save('nett/ev/t%s_w%d%s_s%d.npy'%(sys.argv[2],wid,me,sd),o['slutt'].cpu().numpy());print('sd%d'%sd,i,flush=True)
