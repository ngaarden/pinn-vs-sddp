"""SDDP for Sira-Kvina med vaerfaktor og for kaskader med flere prisfaktorer. Samme metode som fp_sddpcpu.py/ekte_sddpcpu.py; nytt:
 1 tilsiget kan avhenge av noden (vaer) og av et felles, positivt restavvik: S + q*D*qf[w][k][e]/C. Ingen stoey i S, aldri gratis vann
 2 valgfri steglengde W (52 = uke, 365 = doegn: da er lattisen den eneste forskjellen fra simulatoren)
 3 kuttutvalget i C++ og npz-lagring; varm start fra grovere lattis (samme S-tilstander, kutt fra naermeste node)"""
import cpu,sys,json,math,time,os,ctypes as ct,numpy as np
from pathlib import Path
import ekte_sddpcpu as E0
lib=ct.CDLL(__import__('bygg').dll('ev_sddpkjerne.dll'),winmode=0);lib.kjor.restype=ct.c_long;E0.lib=lib;pd=E0.pd;loes=E0.loes
class CBrems:
    """Stille nattmodus: natt/cpu_brems.txt (0-1) er andelen av tiden de fire traadene faar regne. Pausene trekkes fra i SDDP-klokka, saa oppgitt tid er aktiv regnetid paa full klokke."""
    pause=0.;t=0.;b=1.;tt=0.
    @classmethod
    def les(c):
        try: c.b=float((Path(__file__).resolve().parent/'natt/cpu_brems.txt').read_text())
        except Exception: c.b=1.
        c.t=c.tt=time.perf_counter()
    @classmethod
    def pust(c):
        a=time.perf_counter()
        if c.b<1:
            j=a-c.t
            if j<.03: return
            if a-c.tt>5: c.les()
            time.sleep(min(5.,j*(1-c.b)/c.b))
        c.t=time.perf_counter();c.pause+=c.t-a
    @classmethod
    def naa(c): return time.perf_counter()-c.pause
class Mod(E0.Mod):
    def __init__(s,d):
        super().__init__(d);s.qf=np.array(d['qf'],float) if 'qf' in d else None;s.E=s.qf.shape[2] if s.qf is not None else d['E'];s.niv=d['niv']
    def c0n(s,w,k,S,e):
        """w,k,e: per problem"""
        if s.qf is not None: return S+s.q[w]*s.D*s.qf[w,k,e][:,None]/s.C
        return s.c0(w,S,s.Z[w,e])
class Rask(E0.Rask):
    def flokk(s,k):
        m=s.m;w=np.repeat(np.arange(m.W),s.M)
        for _ in range(k):
            S=s.S.reshape(-1,m.n);ki=s.k.reshape(-1);*_,So=loes(m,w*m.K+ki,S,m.c0n(w,ki,S,s.r.integers(m.E,size=len(w))),s.A,s.B,s.Jn,1e-6);So[m.feil]=S[m.feil];s.S=np.roll(So.reshape(m.W,s.M,m.n),1,0);s.k=np.roll((s.r.random((len(w),1))>m.cP[ki,:-1]).sum(1).reshape(m.W,s.M),1,0);CBrems.pust()
    def sett(s,w,a,b,ny):
        m=s.m;X=np.ascontiguousarray(np.concatenate([p[(w+1)%m.W] for p in s.pool[-s.gen:]]));i=w*m.K;a=np.ascontiguousarray(a);b=np.ascontiguousarray(b);J=s.Jn[i:i+m.K]
        lib.sett_c(m.n,m.K,s.Jm,a.shape[1],len(X),pd(X),ct.c_void_p(s.A[i:].ctypes.data),ct.c_void_p(s.B[i:].ctypes.data),ct.c_void_p(J.ctypes.data),pd(a),pd(b),int(ny),cpu.NT)
    def sveip(s,ny=False,nivaa=1.):
        m=s.m;K,E,M,n=m.K,m.E,s.M,m.n;s.pool=s.pool[-s.gen:]+[s.S.copy()];Xo=np.concatenate([p[1] for p in s.pool[-3:-1]]) if len(s.pool)>1 else s.S[1];g=s.th(0,Xo);ki=np.repeat(np.arange(K),M*E);ei=np.tile(np.arange(E),K*M)
        for w in range(m.W-1,-1,-1):
            w1=(w+1)%m.W;X=s.S[w1];S=np.tile(np.repeat(X,E,0),(K,1));v,pi,*_=loes(m,w1*K+ki,S,m.c0n(np.full(len(ki),w1),ki,S,ei),s.A,s.B,s.Jn)
            ok=~m.feil.reshape(K,M,E).any((0,2));v[m.feil]=0;pi[m.feil]=0;v=m.dl*m.Pm@v.reshape(K,M,E).mean(-1);b=m.dl*np.einsum('kj,jmn->kmn',m.Pm,pi.reshape(K,M,E,n).mean(2));s.sett(w,(v-(b*X).sum(-1))[:,ok],b[:,ok],ny);CBrems.pust()
        dv=float((s.th(0,Xo)-g).mean());y=m.dl**m.W;e0=nivaa*dv/(1-y);s.sv+=1
        for w in range(m.W): s.A[w*K:(w+1)*K]+=e0*(m.dl**(m.W-w) if w else y)
        return dv
    def V0(s): m=s.m;S=np.full((m.K*m.E,m.n),.5);k=np.repeat(np.arange(m.K),m.E);return float(m.p0@loes(m,k,S,m.c0n(np.zeros(len(k),int),k,S,np.tile(np.arange(m.E),m.K)),s.A,s.B,s.Jn)[0].reshape(m.K,m.E).mean(1))
    def lagre(s,f,sek):
        m=s.m;J=int(s.Jn.max());np.savez(f,A=s.A[:,:J].astype('f8'),B=s.B[:,:,:J].astype('f4'),Jn=s.Jn,S=s.S.astype('f4'),k=s.k,W=m.W,K=m.K,niv=np.array(m.niv),xg=np.array(m.d['xg']),sek=sek,it=s.sv,bound=s.V0(),M=s.M,E=m.E)
    def varm(s,f):
        """start fra grovere lattis: node -> naermeste node (per faktor, i x)"""
        z=np.load(f);m=s.m;assert int(z['W'])==m.W;nv=list(z['niv']);xg0,xg=z['xg'],np.array(m.d['xg']);K0=int(z['K']);J=z['A'].shape[1];mp=np.zeros(m.K,int)
        for k in range(m.K):
            q=k;st=1;o=0
            for j,L in enumerate(m.niv): l=q%L;q//=L;L0=nv[j];o+=st*int(np.abs(xg0[0,j,:L0]-xg[0,j,l]).argmin());st*=L0
            mp[k]=o
        for w in range(m.W):
            for k in range(m.K): i,i0=w*m.K+k,w*K0+mp[k];j=min(int(z['Jn'][i0]),s.Jm);s.Jn[i]=j;s.A[i,:j]=z['A'][i0,:j];s.B[i,:,:j]=z['B'][i0,:,:j]
        S=z['S'];s.S=S[:,np.arange(s.M)%S.shape[1]].astype(float)
def lag(D,sveip,M=48,seed=0,Jm=512,gen=20,f0=30,f1=6,friske=8,nstopp=8,lagre=None,ved=(),tider=(),log=10,maks=1e9,varm=None):
    m=Mod(D);CBrems.les();t0=CBrems.naa();s=Rask(m,M,seed,Jm,gen);tl=0;td=sorted(tider);sek0=0.
    if varm: s.varm(varm);sek0=float(np.load(varm)['sek'])      # friske>0 er noedvendig: kutt kopiert fra nabonoden kan ligge under sann verdi og ville ellers aldri forsvinne (oppdaget 23.12)
    if varm and friske==0:      # fortsettelse paa SAMME lattis: kuttene er allerede gyldige. Fyll foerst tilstandsutvalget, ellers kaster kuttutvalget kutt som bare er aktive i eldre tilstander
        z=np.load(varm);assert list(z['niv'])==list(m.niv);s.sv=int(z['it'])
        for _ in range(gen-1): s.flokk(2);s.pool.append(s.S.copy())
    for i in range(sveip):
        s.flokk(f0 if i in(0,2) else f1);t1=CBrems.naa();dv=s.sveip(ny=i<friske,nivaa=float(i<nstopp));t2=CBrems.naa();e=t2-t0-tl+sek0
        if log and ((i+1)%log==0 or i+1==sveip): print('  sveip %d %.1fs (bakover %.2fs) endring/aar %+.4f V0 %.4f kutt/node %.0f omloest %d forkastet %d'%(i+1,e,t2-t1,dv,s.V0(),s.Jn.mean(),m.omloest,m.forkastet),flush=True)
        if lagre and i+1 in ved: s.lagre(lagre%(i+1),e)
        while lagre and td and e>=td[0]: s.lagre(lagre%('t%d'%td.pop(0)),e)
        tl+=CBrems.naa()-t2
        if e>maks: break
    if lagre: s.lagre(lagre%'slutt',e)
    return s
