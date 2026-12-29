"""Rask SDDP paa CPU (sddpkjerne.cpp). Samme ukemodell og samme kutt som SDDP.jl-skriptet; forskjellene er
 1 eksakt QP med egen loeser i stedet for LP med 125-209 tangentplan i HiGHS via JuMP
 2 bakoverfeiing over aaret med M tilstander per uke; tilstandene er en flokk som foelger gjeldende policy (alle uker flyttes samtidig)
 3 nivaaet (diskontering 0,95/aar) hoppes til fikspunktet hvert aar, saa bare formen maa laeres
python sddpcpu.py modell sveip M [navn=verdi]   (CORES = kjernemaske)"""
import cpu,sys,json,math,time,ctypes as ct,numpy as np
from pathlib import Path
HER=Path(__file__).resolve().parent;lib=ct.CDLL(__import__('bygg').dll('ekte_sddpkjerne.dll'),winmode=0);lib.kjor.restype=ct.c_long;pd=lambda a:a.ctypes.data_as(ct.c_void_p)
class Mod:
    def __init__(s,fil):
        d=json.load(open(fil)) if not isinstance(fil,dict) else fil;s.d=d;lib.sett_hk(d['n'],pd(np.array(d['hk'],float)));T=lambda v:np.array(v,float);s.navn=d['name'];s.n,s.K,s.W,s.E=d['n'],d['K'],d['weeks'],d['E'];s.D,s.dl,s.gam=d['D'],d['delta'],float(d['gamma']);assert d['eta']==1
        s.C,s.ub,s.eps,s.nu,s.be,s.q,s.pris,s.Pm,s.Z,s.p0,s.eb=map(T,(d['C'],d['ubar'],d['eps'],d['nu'],d['beta'],d['q'],d['price'],d['P'],d['noise_scenarios'],d['p0'],d.get('epsb',[0.]*d['n'])));n=s.n;up=d.get('up',[0]*n);s.Mt=np.zeros((n,n));s.cP=s.Pm.cumsum(1);s.dP=T(d['dprice']).reshape(-1,n).copy()
        for i in range(n):
            s.Mt[i,i]-=s.D/s.C[i]
            if up[i]>0: s.Mt[i,up[i]-1]+=s.D/s.C[i]
    def c0(s,w,S,Z): inf=s.q[w]*s.D+s.nu*math.sqrt(s.D)*Z*np.sqrt(np.maximum(4*S*(1-S),0));return S+np.maximum(inf/s.C,-S)
def loes(m,node,S,c0,A,B,Jn,tol=1e-9,nt=cpu.NT):
    """node: (p,) indeks w*K+k; A (W*K,Jx), B (W*K,n,Jx), Jn (W*K,)"""
    p,n=S.shape;v=np.empty(p);pi,So,u,sp=(np.empty((p,n)) for _ in range(4));it=np.empty(p,np.int32);f=lambda a:np.ascontiguousarray(a,dtype=float);node=np.ascontiguousarray(node,np.int32);S,c0,A,B,P=map(f,(S,c0,A,B,m.pris.reshape(-1)))
    m.sum=lib.kjor(n,p,pd(node),A.shape[1],pd(Jn),pd(A),pd(B),pd(m.Mt),pd(m.ub),pd(m.eps),pd(m.eb),pd(m.be),ct.c_double(m.D),ct.c_double(m.gam),pd(P),pd(m.dP),pd(S),pd(c0),ct.c_double(tol),nt,pd(v),pd(pi),pd(So),pd(u),pd(sp),pd(it));m.omloest=getattr(m,'omloest',0)+int((it>=1000).sum());m.feil=it>=9999;m.forkastet=getattr(m,'forkastet',0)+int(m.feil.sum());m.it=it%1000;m.ant=getattr(m,'ant',0)+p
    return v,pi,u,sp,So
class Rask:
    def __init__(s,m,M=16,seed=0,Jm=512,gen=20):
        s.m=m;s.M,s.Jm,s.gen=M,Jm,gen;s.r=np.random.default_rng(seed);n,K,W=m.n,m.K,m.W;s.A=np.zeros((W*K,Jm));s.B=np.zeros((W*K,n,Jm));s.B[:,:,0]=.5*m.C;s.Jn=np.ones(W*K,np.int32)
        s.S=s.r.random((W,M,n));s.k=s.r.choice(K,(W,M),p=m.p0);s.pool=[];s.sv=0
    def flokk(s,k):
        m=s.m;w=np.repeat(np.arange(m.W),s.M)
        for _ in range(k):
            S=s.S.reshape(-1,m.n);ki=s.k.reshape(-1);Z=m.Z[w,s.r.integers(m.E,size=len(w))];*_,So=loes(m,w*m.K+ki,S,m.c0(w,S,Z),s.A,s.B,s.Jn,1e-6)
            So[m.feil]=S[m.feil];s.S=np.roll(So.reshape(m.W,s.M,m.n),1,0);s.k=np.roll((s.r.random((len(w),1))>m.cP[ki,:-1]).sum(1).reshape(m.W,s.M),1,0)
    def sett(s,w,a,b,ny):
        """Slaa sammen gjeldende og nye kutt i uke w; behold dem som er aktive i minst en av de sist besoekte tilstandene."""
        m=s.m;X=np.concatenate([p[(w+1)%m.W] for p in s.pool[-s.gen:]])
        for k in range(m.K):
            i=w*m.K+k;J=0 if ny else s.Jn[i];A=np.concatenate([s.A[i,:J],a[k]]);B=np.concatenate([s.B[i,:,:J],b[k].T],1);c=np.bincount((A+X@B).argmin(1),minlength=len(A));o=np.flatnonzero(c);o=o[np.argsort(-c[o],kind='stable')[:s.Jm]];s.Jn[i]=len(o);s.A[i,:len(o)]=A[o];s.B[i,:,:len(o)]=B[:,o]
    def th(s,w,X): m=s.m;return np.stack([(s.A[w*m.K+k,:s.Jn[w*m.K+k]]+X@s.B[w*m.K+k,:,:s.Jn[w*m.K+k]]).min(1) for k in range(m.K)])
    def sveip(s,ny=False,nivaa=1.):
        m=s.m;K,E,M,n=m.K,m.E,s.M,m.n;s.pool=s.pool[-s.gen:]+[s.S.copy()];Xo=np.concatenate([p[1] for p in s.pool[-3:-1]]) if len(s.pool)>1 else s.S[1];g=s.th(0,Xo)
        for w in range(m.W-1,-1,-1):
            w1=(w+1)%m.W;X=s.S[w1];S=np.repeat(X,E,0);c0=m.c0(w1,S,np.tile(m.Z[w1],(M,1)));v,pi,*_=loes(m,w1*K+np.repeat(np.arange(K),M*E),np.tile(S,(K,1)),np.tile(c0,(K,1)),s.A,s.B,s.Jn)
            ok=~m.feil.reshape(K,M,E).any((0,2));v[m.feil]=0;pi[m.feil]=0;v=m.dl*m.Pm@v.reshape(K,M,E).mean(-1);b=m.dl*np.einsum('kj,jmn->kmn',m.Pm,pi.reshape(K,M,E,n).mean(2));s.sett(w,(v-(b*X).sum(-1))[:,ok],b[:,ok],ny)
        dv=float((s.th(0,Xo)-g).mean());y=m.dl**m.W;e0=nivaa*dv/(1-y);s.sv+=1
        for w in range(m.W): sk=e0*(m.dl**(m.W-w) if w else y);s.A[w*K:(w+1)*K]+=sk
        return dv
    def V0(s): m=s.m;S=np.full((m.K*m.E,m.n),.5);return float(m.p0@loes(m,np.repeat(np.arange(m.K),m.E),S,m.c0(0,S,np.tile(m.Z[0],(m.K,1))),s.A,s.B,s.Jn)[0].reshape(m.K,m.E).mean(1))
    def lagre(s,f,sek):
        m=s.m;N=[dict(w=w,m=k,a=s.A[w*m.K+k,:s.Jn[w*m.K+k]].tolist(),b=s.B[w*m.K+k,:,:s.Jn[w*m.K+k]].T.tolist()) for w in range(m.W) for k in range(m.K)];json.dump(dict(model=m.navn,iterations=s.sv,seconds=sek,bound=s.V0(),cuts_per_node=float(s.Jn.mean()),niv=m.d['niv'],xg=m.d['xg'],nodes=N),open(f,'w'))
def lag(fil,sveip=12,M=48,seed=0,Jm=512,gen=20,f0=30,f1=6,friske=8,nstopp=8,lagre=None,ved=(),log=1,maks=1e9):
    m=Mod(fil);t0=time.perf_counter();s=Rask(m,M,seed,Jm,gen);tl=0
    for i in range(sveip):
        s.flokk(f0 if i in(0,2) else f1);t1=time.perf_counter();dv=s.sveip(ny=i<friske,nivaa=float(i<nstopp));t2=time.perf_counter()
        if log and ((i+1)%log==0 or i+1==sveip): print('  sveip %d %.2fs (bakover %.2fs, %.1f us per ukeproblem, %.1f IPM-steg, maks %d) endring/aar %+.4f V0 %.4f kutt/node %.0f omloest %d forkastet %d'%(i+1,t2-t0-tl,t2-t1,1e6*(t2-t1)/(m.W*M*m.K*m.E),m.it.mean(),m.it.max(),dv,s.V0(),s.Jn.mean(),m.omloest,m.forkastet),flush=True)
        if lagre and i+1 in ved: s.lagre(lagre%(i+1),t2-t0-tl)
        tl+=time.perf_counter()-t2
        if t2-t0-tl>maks: print('tidsgrense');s.lagre(lagre%'slutt',t2-t0-tl);break
    return s
if __name__=='__main__':
    f,sv,M=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);kw={a.split('=')[0]:eval(a.split('=')[1]) for a in sys.argv[4:]};lag(f,sv,M,**kw)
