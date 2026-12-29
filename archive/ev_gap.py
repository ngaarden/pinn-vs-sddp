"""Hvor naer er SDDP sitt eget optimum? Simulerer den UTUNEDE kuttpolicyen i SDDP sin egen modell (uke, lattis, E scenarier) og sammenligner med den oevre grensen V0.
Gjenstaaende vann verdsettes med kuttene (oevre grense for sann verdi), saa gapet er grensen minus sim over T aar: gap_T; ekstrapolert til uendelig horisont ved aa dele paa 1-e^{-rho T}.
python ev_gap.py ev|n,d kutt.npz [aar] [baner]"""
import cpu,sys,os,math,time,numpy as np
import ev_sddp as SC
q=sys.argv[1];z=np.load(sys.argv[2]);niv=tuple(int(a) for a in z['niv']);E=int(z['E']);W=int(z['W']);Y=int(sys.argv[3]) if len(sys.argv)>3 else 20;P=int(sys.argv[4]) if len(sys.argv)>4 else 1000
if q=='ev': from ev import modell,ev_sy;D=modell(ev_sy(),niv,W,E)
else:
    from ev_kas import kmod;D=kmod(int(q.split(',')[0]),niv,E,W)
m=SC.Mod(D);A,B,Jn=z['A'].astype(float),z['B'].astype(float),z['Jn'].astype(np.int32);r=np.random.default_rng(31);n=m.n;t0=time.time()
S=np.full((P,n),.5);k=r.choice(m.K,P,p=m.p0);R=np.zeros(P);ne=r.integers(E,size=P);V=lambda w,k,S:(np.where(np.arange(A.shape[1])<Jn[w*m.K+k][:,None],A[w*m.K+k]+np.einsum('pnj,pn->pj',B[w*m.K+k],S),1e30)).min(1)
S0=np.full((m.K*E,n),.5);k0=np.repeat(np.arange(m.K),E);e0=np.tile(np.arange(E),m.K);V0=float(m.p0@SC.loes(m,k0,S0,m.c0n(np.zeros(len(k0),int),k0,S0,e0),A,B,Jn)[0].reshape(m.K,E).mean(1))
f=1.;cv=np.zeros(P)      # kontrollvariat (martingaldifferanse, forventning null): kuttverdien i neste uke, realisert node minus betinget forventning over nodene, og tilsvarende for tilsigsscenariet
for j in range(Y*W):
    w=j%W;e=ne;ww=np.full(P,w);c0=m.c0n(ww,k,S,e);v,pi,u,sp,So=SC.loes(m,w*m.K+k,S,c0,A,B,Jn,1e-8);ok=~m.feil
    th=V(w,k,So);R+=f*np.where(ok,v-th,0);So=np.where(ok[:,None],So,S).clip(0,1);S=So;k0_=k;k=(r.random((P,1))>m.cP[k,:-1]).sum(1);f*=m.dl
    w1=(w+1)%W;i=slice(w1*m.K,(w1+1)*m.K);J=int(Jn[i].max());G=np.stack([(A[w1*m.K+q_,:Jn[w1*m.K+q_]]+S@B[w1*m.K+q_][:,:Jn[w1*m.K+q_]]).min(1) for q_ in range(m.K)],1);cv+=f*(G[np.arange(P),k]-(m.Pm[k0_]*G).sum(1))
    if j+1<Y*W:      # tilsigsscenariet i neste uke: stigningstall ganger avvik fra middelet
        ne=r.integers(E,size=P);alle=np.stack([m.c0n(np.full(P,w1),k,S,np.full(P,q_)) for q_ in range(E)]);h=1e-3;sl=np.stack([(V(w1,k,(S+h*np.eye(n)[i_]))-V(w1,k,(S-h*np.eye(n)[i_])))/(2*h) for i_ in range(n)],1);cv+=f*(sl*(alle[ne,np.arange(P)]-alle.mean(0))).sum(1)
if os.environ.get('HALE'):      # felles sluttverdi: samme kutt for alle som sammenlignes (gapet mot egen V0 er da ikke meningsfullt, bruk 'simulert')
    zh=np.load(os.environ['HALE']);A,B,Jn=zh['A'].astype(float),zh['B'].astype(float),zh['Jn'].astype(np.int32)
slutt=f/m.dl*V(w,k0_,S);rå=(R+slutt).std()/P**.5;tot=R+slutt-cv;g=V0-tot.mean();se=tot.std()/P**.5;y=1-m.dl**(Y*W)
print('%-30s V0 %.4f simulert %.4f (se %.4f, uten kontrollvariat %.4f) gap over %d aar %.3f %% (se %.3f), ekstrapolert %.3f %% | %d omloest, %.0f s'%(os.path.basename(sys.argv[2]),V0,tot.mean(),se,rå,Y,100*g/V0,100*se/V0,100*g/V0/y,m.omloest,time.time()-t0),flush=True)

if os.environ.get('UT'): np.save(os.environ['UT'],tot)
