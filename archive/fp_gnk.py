"""Kaldstart Floquet-PINN (Gauss-Newton) for parallelle magasiner og kaskade med eksakte vegger og forbitapping. All tid teller i klokka.
Anker: w_brukt = (1-ka) w_nett + ka w_anker. ank=0: startregel. ank=1: forsinket kopi av eget nett (ingen skjevhet i fikspunktet)."""
from fp_gpuk import *
TP=2*math.pi;DL=.08;dev=os.environ.get('DEV','cuda');CPU=dev=='cpu';synk=(lambda:None) if CPU else torch.cuda.synchronize
if CPU: from fp_kpu import KjerneCPU as Kjerne;from scipy.linalg.blas import ssyrk;from ev_sddp import CBrems;Brems.les=classmethod(lambda c:CBrems.les());Brems.pust=classmethod(lambda c:CBrems.pust());Brems.naa=classmethod(lambda c:time.perf_counter()-CBrems.pause);torch.set_num_threads(cpu.NT)
def ata(J): A=torch.from_numpy(ssyrk(1.,J.numpy().T,trans=1,lower=0).T.copy());return A+A.T-torch.diag(A.diagonal())
class Nett:
    def __init__(s,sy,kask,wid=28,depth=3,geo=0,seed=0,dt=torch.float32,c0=15.6,hub=2.5):
        n=sy.n;s.n,s.sy,s.kask,s.dt,s.hub,s.geo,s.wid,s.depth=n,sy,kask,dt,hub,geo,wid,depth;s.LEN=4 if kask else 1;s.kj=varm(sy,kask,wid,depth,geo);s.d=sy.d;s.xs=torch.tensor(sy.xs,dtype=dt,device=dev);s.nf=4+s.d+(3+geo)*n;f=lambda v:torch.tensor(v,dtype=dt,device=dev)
        s.C,s.eps,s.nu,s.be,s.w_,s.amp,s.pk=map(f,(sy.C,sy.eps,sy.nu,sy.head,sy.w,sy.amp,sy.peak));s.eb=.5*s.eps*float(kask);g=torch.Generator().manual_seed(seed);sz=[s.nf]+[wid]*depth+[1];s.sh=[(sz[i+1],sz[i]) for i in range(depth+1)]
        s.th=torch.cat([torch.cat([torch.randn(a,b,generator=g,dtype=torch.float64).mul(math.sqrt(2/(a+b))).reshape(-1),torch.full((a,),c0 if i==depth else 0.,dtype=torch.float64)]) for i,(a,b) in enumerate(s.sh)]).to(dev)
        s.pt=0.;s.vl=None;s.VL=None;s.P=len(s.th);s.lmin=1e-7;s.lam=1e-2;s.ka=1.;s.ank=0;s.v0=None;s.nw=0;L=s.LEN;C=np.array(sy.C);s.YM=torch.zeros(n,n,dtype=dt,device=dev)      # dy_k/dS_i
        for k in range(n):
            y=C[k-k%L:k+1].sum()
            for i in range(k-k%L,k+1): s.YM[i,k]=2*C[i]/y
        s.H0=f([.5*(L-i%L) for i in range(n)])
    def un(s,v):
        v=v.to(s.dt);o=[];i=0
        for a,b in s.sh: o.append((v[i:i+a*b].view(a,b),v[i+a*b:i+a*b+a]));i+=a*b+a
        return o
    def trekk(s,t,x,S):
        T=TP*t[:,None];ye=s.sy.vaer and s.sy.vaer.get('yexp');xi=torch.cat([x[:,:-1]*s.xs[:-1],ye*torch.exp(x[:,-1:]-s.sy.vaer['v']/2)],1) if ye else x*s.xs;tp=torch.exp((S-1)/DL);bo=torch.exp(-S/DL);return torch.cat([torch.cos(T),torch.sin(T),torch.cos(2*T),torch.sin(2*T),xi,2*S-1,tp,bo]+([S@s.YM-1] if s.geo else []),1),tp,bo
    def V(s,v,z):
        v=v.to(s.dt);h=s.trekk(z[:,0],z[:,1:1+s.d],z[:,1+s.d:])[0];th=s.un(v)
        for W,b in th[:-1]: h=torch.tanh(h@W.T+b)
        return (h@th[-1][0].T+th[-1][1])[:,0]
    def res(s,v,z,JT=None,off=0,NT=0):
        """Som fwd/rj, men i en egen GPU-kjerne (float32)."""
        N=len(z);R=torch.empty(N,device=dev);v=v.float();s.kj('resK',N,N,float(s.sy.rho+s.pt),float(s.ka),s.ank,off,NT or N,v,(s.v0.float() if s.v0 is not None else v),z,R,JT)
        if s.pt: R-=s.VL
        return R
    def step(s,z,ch=0,tries=4):
        N=len(z)
        if getattr(s,'JT',None) is None or s.JT.shape!=(s.P,N): s.JT=None;s.JT=torch.empty(s.P,N,device=dev)
        if s.pt: vl=s.V(s.vl,z);s.VL=s.pt*(vl+(s.V(s.th,z)-vl).mean()).float()
        JT=s.JT;r=s.res(s.th,z,JT);med=1.4826*r.abs().median()*s.hub;ab=r.abs().clamp_min(1e-12);w=(med/ab).clamp_max(1)
        if s.nw: w[:s.nw]=(10*med/ab[:s.nw]).clamp_max(1)
        L=(w*r*r).mean();sw=w.sqrt();JT*=sw;g=JT@(r*sw)/N;A=JT@JT.T if not CPU else ata(JT);A/=N;d=(A.diagonal()+1e-6).sqrt();A/=d;A/=d[:,None];g=g/d;l0=s.lam;ok=False
        for _ in range(tries):
            M=A.clone();M.diagonal().add_(s.lam);c,info=torch.linalg.cholesky_ex(M);dl=torch.cholesky_solve(g[:,None],c)[:,0]/d;th=s.th-dl.double();L2=(w*s.res(th,z)**2).mean();o=torch.stack([L2,L]).tolist()
            if o[0]<o[1]: s.th=th;s.lam=max(s.lam/3,s.lmin);ok=True;break
            s.lam*=5
        if not ok: s.lam=min(2*l0,1e-1)
        return o[1],o[0]
class Flokk:
    def __init__(s,g,E,gen,dt=.01): s.g,s.E,s.gen,s.dt=g,E,gen,dt;s.t=torch.rand(E,device=dev,generator=gen);s.sd=torch.tensor(g.sy.sd,dtype=torch.float32,device=dev);s.x=s.sd*torch.randn(E,g.d,device=dev,generator=gen);s.S=torch.rand(E,g.n,device=dev,generator=gen)
    def steg(s,k,a=0,b=None):
        g=s.g;b=s.E if b is None else b;m=b-a;Z=torch.randn(k,g.n+g.d,m,device=dev,generator=s.gen);g.kj('flokkK',m,m,k,s.dt,float(g.ka),g.ank,g.th.float(),(g.v0 if g.v0 is not None else g.th).float(),Z,s.t[a:b],s.x[a:b],s.S[a:b])
def batch(fl,N,g,fr):
    n=fl.g.n;d=fl.g.d;R=lambda *a:torch.rand(*a,device=dev,generator=g);mw,mn,mb=int(N*fr[2]),int(N*fr[1]),int(N*fr[3]);m=N-mb;i=torch.randint(fl.E,(m,),device=dev,generator=g);a=torch.cat([fl.t[i,None],fl.x[i],fl.S[i]],1);r=torch.arange(mw,device=dev);a[r,1+d+torch.randint(n,(mw,),device=dev,generator=g)]=(R(mw)<.5).float()
    r=mw+torch.arange(mn,device=dev);u=.15*R(mn)**2;a[r,1+d+torch.randint(n,(mn,),device=dev,generator=g)]=torch.where(R(mn)<.6,1-u,u);b=torch.cat([R(mb,1),1.42*fl.sd*torch.randn(mb,d,device=dev,generator=g).clamp(-4,4),R(mb,n)],1);return torch.cat([a,b]),mw
_KJ={}
def varm(sy,kask,wid,depth,geo):
    """Kompilering/lasting av kjernene (en gang per oppsett, 5-15 s foerste gang, deretter fra ptx/): holdes utenfor treningsklokka og oppgis separat."""
    k=(str(sy),kask,wid,depth,geo)
    if k not in _KJ:
        j=Kjerne(sy,kask,wid,depth,geo);j.m={0:j.modul(0),1:j.modul(1)};_KJ[k]=j
    return _KJ[k]
def tren(sy,kask,seed,sek,wid=28,depth=3,geo=0,N0=6144,N1=12288,KA=.35,K1=0.,E=24576,adv=4,eget=0.,plan='tid',snaps=(),log=0,fr=(.55,.2,.15,.10),hub=2.5,maks=10**9,ch=8192,snitt=0.,lmin=1e-7,lslutt=None,hv=12,h0=.12,vakt=0.,flk=0.,flh=.25,tau=0.,hp=4,tslutt=2.):
    """snitt: glid over iteratene (parameter-gjennomsnitt) fra denne andelen av tiden; hvert GN-steg er nesten full tilpasning til sin egen batch, saa snittet demper batchstoeyen. plan='tid': ka 1->K1 lineaert i foerste KA av tiden. plan='res': ka reduseres naar tapet flater ut (residualstyrt). eget>0: etter ka<eget brukes egen forsinket kopi som anker med vekt eget."""
    varm(sy,kask,wid,depth,geo);synk();Brems.les();t0=Brems.naa();gen=torch.Generator(dev).manual_seed(1000+seed);g=Nett(sy,kask,wid,depth,geo,seed,hub=hub);fl=Flokk(g,E,gen);fl.steg(150);it=0;out={};sn=list(snaps);H=[];pf=0;VB=(1e9,None);nv=0;hop=0;fas=0;na=0;av=None
    while True:
        e=Brems.naa()-t0
        while sn and e>=sn[0]: out[sn.pop(0)]=g.th.clone()
        if e>=sek or it>=maks: break
        f=e/sek
        if plan=='tid' and not g.ank: g.ka=max(K1,min(1.,1.5-1.5*f/KA))
        if plan=='howard':                     # politikkiterasjon: evaluer startregelen, deretter eget forsinkede nett som politikk (fornyes hvert hv steg), til slutt ren HJB
            if f<h0: g.ka=1.
            elif f<KA:
                if not g.ank or it-fas>=hv: g.ank=1;g.ka=1.;g.v0=g.th.clone();fas=it
            else: g.ka=0.
        if eget and not g.ank and g.ka<=eget: g.ank=1;g.ka=eget;g.v0=g.th.clone();fas=it
        if plan!='howard' and g.ank and it-fas>=5: g.v0=g.th.clone();fas=it
        g.lmin=lmin if lslutt is None or f<KA+.05 else lslutt
        if tau and f>=KA*.5 and f<tslutt:          # proksimalt ledd (V-V_lag)/tau: kontraktivt som verdiiterasjon, ingen skjevhet i fikspunktet
            if not g.pt or it-pf>=hp: g.pt=1/tau;g.vl=g.th.clone();pf=it
        else: g.pt=0.
        N=N0+((N1-N0)//4)*int(4*min(f,.999))
        if it>3:                               # flk: flokken (bare treningstilstandene, ikke likningen) styres med minst denne andelen startregel
            if flk>0:                          # delt flokk: andel flh med startregel-innslag (dekning), resten foelger policyen
                q=g.ka;a0=g.ank;m=int(E*flh);fl.steg(adv,m,E);g.ka=max(flk,0. if a0 else q);g.ank=0;fl.steg(adv,0,m);g.ka=q;g.ank=a0
            else: fl.steg(adv)
        z,g.nw=batch(fl,N,gen,fr);L=g.step(z,ch);it+=1;H.append(L[1]);hop+=1;Brems.pust()
        if vakt and g.ka==(eget if g.ank and plan!='howard' else 0.) and it%5==0:       # vakt: rull tilbake til beste nett naar residualet (glidende median) stiger mer enn vakt ganger
            q=float(np.median(H[-7:]))
            if q<VB[0]: VB=(q,g.th.clone())
            elif q>vakt*VB[0]: g.th=VB[1].clone();g.lam=max(1e-3,g.lam);H+=[VB[0]]*7;nv+=1;VB=(VB[0]*1.3,VB[1])
        if snitt and f>=snitt: na+=1;av=g.th.clone() if na==1 else av+(g.th-av)/na
        if plan=='res' and not g.ank and g.ka>K1 and hop>=6 and (np.mean(H[-3:])>.7*np.mean(H[-6:-3]) or hop>=25): g.ka=max(K1,g.ka*.6 if g.ka>.05 else 0.);hop=0
        if log and it%log==0: print('  %.1fs it %d mse %.1e lam %.0e ka %.2f'%(e,it,L[1],g.lam,g.ka),flush=True)
    synk();out['slutt']=(av if na else g.th).clone();return out,dict(it=it,tid=round(Brems.naa()-t0,2),P=g.P,mse=H[-1] if H else 0.,lam=g.lam,ka=g.ka,vakt=nv),g
