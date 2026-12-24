"""H, del 2 (CPU): oevre grense ved informasjonsrelaksasjon med martingalstraff.
J* <= E[ maks over hele banen (fremsynt) av sum beta^t h R_t(a_t) - sum beta^{t+1} w_{t+1}'v_{t+1} + beta^T p_T'v_T ], w: betinget middel null.
Differansen til policyen paa samme bane og samme straff er gapet. Loeses som glisset QP (clarabel, dualitetsgap ~1e-9). python h_indre.py fil baner arbeidere"""
import sys,json,time,numpy as np,scipy.sparse as sp,clarabel
from multiprocessing import Pool
f,NB,AR=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);z=dict(np.load(f));u_=json.load(open('data_ekte/sirakvina.json'));v_=json.load(open('data_ekte/vaer.json'));C,w0,ub,eps,hk=(np.array(u_[k]) for k in ('C','w','ubar','eps','hk'));gam=u_['gamma'];h=1/365;rho=float(sys.argv[4]) if len(sys.argv)>4 else .05;be=np.exp(-rho*h);T=z['x'].shape[0];H=np.array(v_['harm'])
B=np.eye(4)-np.eye(4,k=-1)
def sesong(t): return 1+sum(H[:,2*k]*np.cos(2*np.pi*(k+1)*t)+H[:,2*k+1]*np.sin(2*np.pi*(k+1)*t) for k in range(4))
def bane(p):
    x=z['x'][:,p].astype(float);t=(np.arange(T)%365)/365;pr=1+u_['mu_amp']*np.cos(2*np.pi*t)+x[:,0]*u_['fac'][0][3]+x[:,1]*u_['fac'][1][3];q=np.stack([w0*sesong(s) for s in t])*np.exp(x[:,2]-v_['v']/2)[:,None];dis=be**np.arange(T);v0=z['S'][0,p]*C
    # variabler per steg: u4 b4 v4 (v etter steget), E=k'u ; skalert med 1 i maal
    n=13;N=n*T;c=np.zeros((T,n));w=z['w'][:,p].astype(float);pT=z['EL'][T-1,p].astype(float)
    c[:,:4]=h*dis[:,None]*pr[:,None]*hk;c[:-1,8:12]=-(dis[1:,None]*w);c[-1,8:12]=be**T*pT
    Pd=np.zeros((T,n));Pd[:,:4]=h*dis[:,None]*eps;Pd[:,4:8]=h*dis[:,None]*eps/2;Pd[:,12]=h*dis*gam;sk=1e3
    I=sp.identity(T,format='csc');D=sp.diags(np.ones(T-1),-1,shape=(T,T));e=lambda M:sp.csc_matrix(M)
    Aeq=sp.kron(I,e(np.hstack([h*B,h*B,np.eye(4),np.zeros((4,1))])))-sp.kron(D,e(np.hstack([np.zeros((4,8)),np.eye(4),np.zeros((4,1))])));beq=(h*q).copy();beq[0]+=v0
    Ae=sp.kron(I,e(np.r_[hk,np.zeros(8),-1.][None]));G=np.vstack([-np.eye(12,13),np.hstack([np.eye(4),np.zeros((4,9))]),np.hstack([np.zeros((4,8)),np.eye(4),np.zeros((4,1))])]);Ai=sp.kron(I,e(G));bi=np.tile(np.r_[np.zeros(12),ub,C],T)
    st=clarabel.DefaultSettings();st.verbose=False;st.tol_gap_abs=1e-9;st.tol_gap_rel=1e-10;st.tol_feas=1e-9
    s=clarabel.DefaultSolver(sp.diags(sk*Pd.ravel(),format='csc'),-sk*c.ravel(),sp.vstack([Aeq,Ae,Ai],format='csc'),np.r_[beq.ravel(),np.zeros(T),bi],[clarabel.ZeroConeT(5*T),clarabel.NonnegativeConeT(20*T)],st).solve()
    def maal(y): y=y.reshape(T,n);return (c*y).sum()-.5*(Pd*y*y).sum()
    ov=-min(s.obj_val_dual,s.obj_val)/sk           # dualverdien: gyldig oevre grense for det indre problemet
    u=z['u'][:,p].astype(float);b=z['o'][:,p]-u;v=v0+np.cumsum(h*(q-(u+b)@B.T),0);po=np.hstack([u,b,v,(u@hk)[:,None]]);r=np.hstack([u,b,0*v,(u@hk)[:,None]]);cr=c.copy();cr[:,8:12]=0;ri=(cr*r).sum()-.5*(Pd*r*r).sum();br=max(0,(-v).max(),(v-C).max())
    return ov-maal(po),ri,br,str(s.status)
if __name__=='__main__':
    t0=time.time()
    with Pool(AR) as P: R=P.map(bane,range(NB),1)
    g=np.array([r[0] for r in R]);d=np.array([r[1] for r in R]);print('status',{r[3] for r in R},'policyens vannbalansebrudd maks %.1e'%max(r[2] for r in R));print('%d baner a %d dager, %.0f s: gap <= %.4f %% av driftsinntekt (se %.4f), min %.5f maks %.5f'%(NB,T,time.time()-t0,100*g.mean()/d.mean(),100*g.std()/NB**.5/d.mean(),100*g.min()/d.mean(),100*g.max()/d.mean()))
