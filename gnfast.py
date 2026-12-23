"""Rask Gauss-Newton for periodisk HJB med harde vegger.
Triks 1: for fast policy er residualet lineaert i V, saa hele generatoren L = b.grad + 1/2 sum a_j d_jj kan fores FORLENGS gjennom nettet
         i en stroem (forward-Laplacian). Da trengs bare en revers-derivasjon for Jacobi-matrisen.
Triks 2: halv Gram-matrise (BLAS syrk) + Cholesky."""
from sysj import *
from scipy.linalg import blas,lapack
DL=float(__import__('os').environ.get('DL','.08'))
def init(n,wid,seed,c0,depth=3,feat=False):
    k=jax.random.PRNGKey(seed);sz=[5+(3*n if feat else n)]+[wid]*depth+[1];th=[]
    for i in range(depth+1):
        k,q=jax.random.split(k);th.append((jax.random.normal(q,(sz[i+1],sz[i]),jnp.float64)*np.sqrt(2/(sz[i]+sz[i+1])),jnp.zeros(sz[i+1])))
    th[-1]=(th[-1][0],jnp.array([float(c0)]));return th
class GN:
    def __init__(s,n,wid,seed,c0=15.6,depth=3,f32=False,marq=False,feat=False):
        s.n=n;s.f32=f32;s.marq=marq;y=s.y=Sys(n,jnp.float64);y4=Sys(n,jnp.float32);th=init(n,wid,seed,c0,depth,feat);from jax.flatten_util import ravel_pytree
        s.th,s.un=ravel_pytree(th);s.P=len(s.th);un=s.un
        def fwd(th,z):      # verdi og gradientstroem (x,S)
            t=z[0];h=jnp.concatenate([jnp.array([jnp.cos(TP*t),jnp.sin(TP*t),jnp.cos(2*TP*t),jnp.sin(2*TP*t)]),z[1:2],2*z[2:]-1])
            G=jnp.concatenate([jnp.zeros((n+1,4)),jnp.diag(jnp.concatenate([jnp.ones(1),2*jnp.ones(n)]))],1);tape=[]
            if feat:
                S=z[2:];tp=jnp.exp((S-1)/DL);bo=jnp.exp(-S/DL);Z0=jnp.zeros((1,n));h=jnp.concatenate([h,tp,bo]);G=jnp.concatenate([G,jnp.concatenate([Z0,jnp.diag(tp/DL)]),jnp.concatenate([Z0,jnp.diag(-bo/DL)])],1)
            for W,b in th[:-1]:
                Y=G@W.T;h=jnp.tanh(W@h+b);d=1-h*h;tape.append((d,-2*h*d,Y));G=Y*d
            W,b=th[-1];return (W@h+b)[0],(G@W.T)[:,0],tape
        def coef(G,z,y,Wx,ka):
            t,x,S=z[0],z[1],z[2:];q=y.q(t);P=y.mu(t)+x;h=y.h(S);full=S>=1
            lo=jnp.where(full,jnp.minimum(q,y.ub),0.);hi=jnp.where(S<=0,jnp.minimum(q,y.ub),y.ub)
            u=y.alloc(P[None],((1-ka)*G[1:]/y.C+ka*Wx)[None],h[None],lo[None],hi[None],it=40)[0];U=(h*u).sum()
            r=P*U-.5*y.g*U*U-.5*(y.eps*u*u).sum();dr=jnp.where(full,jnp.minimum(q-u,0.),q-u)
            return r,jnp.concatenate([jnp.array([-y.a*x]),dr/y.C]),jnp.concatenate([jnp.array([y.sig(t)**2]),(y.nu/y.C)**2*4*S*(1-S)])
        def res(v,z,Wx,ka,y=y):
            th=un(v);V,G,tape=fwd(th,z);r,b,a=jax.lax.stop_gradient(coef(G,z,y,Wx,ka));t=z[0]
            L=jnp.concatenate([TP*jnp.array([-jnp.sin(TP*t),jnp.cos(TP*t),-2*jnp.sin(2*TP*t),2*jnp.cos(2*TP*t)]),b[:1],2*b[1:]])
            if feat: S=z[2:];tp=jnp.exp((S-1)/DL);bo=jnp.exp(-S/DL);L=jnp.concatenate([L,b[1:]*tp/DL+.5*a[1:]*tp/DL**2,-b[1:]*bo/DL+.5*a[1:]*bo/DL**2])
            for (W,_),(d1,d2,Y) in zip(th[:-1],tape): L=d1*(W@L)+.5*d2*(a@(Y*Y))
            return y.rho*V-(th[-1][0]@L)[0]-r
        s.Vb=jax.jit(lambda v,z:jax.vmap(lambda q:fwd(un(v),q)[0])(z));R=jax.jit(jax.vmap(res,(None,0,0,None)));s.Wx=None;s.ka=0.;s._z0=jnp.zeros((1,n))
        wx=lambda z:jnp.zeros((len(z),n)) if s.Wx is None else s.Wx(z)
        s.wx=wx;s.res=lambda v,z:R(v,z,wx(z),s.ka)
        rj=jax.jit(jax.vmap(jax.value_and_grad(res),(None,0,0,None)));s.rj=lambda v,z:rj(v,z,wx(z),s.ka)
        rj4=jax.jit(jax.vmap(jax.value_and_grad(lambda v,z,w,k:res(v,z,w,k,y4)),(None,0,0,None)));s.rj4=lambda v,z:rj4(v,z,wx(z).astype(jnp.float32),jnp.float32(s.ka))
        s.lam=1e-2;s.A=None;s.t=dict(J=0.,gram=0.,sol=0.,ls=0.)
    def rjb(s,z,ch=2048):
        if s.f32:
            th=s.th.astype(jnp.float32);z=z.astype(jnp.float32);o=[s.rj4(th,z[i:i+ch]) for i in range(0,len(z),ch)];return np.concatenate([np.asarray(a) for a,_ in o]),[np.asarray(b) for _,b in o]
        o=[s.rj(s.th,z[i:i+ch]) for i in range(0,len(z),ch)];return np.concatenate([np.asarray(a) for a,_ in o]),np.concatenate([np.asarray(b) for _,b in o])
    def step(s,z,beta=0.,zv=None):
        import time;T=time.time;t0=T();r,J=s.rjb(z);t1=T();N=len(r)
        hub=getattr(s,'hub',0)
        if hub:
            r=r.astype(float);w=np.sqrt(np.minimum(1,hub*1.4826*np.median(np.abs(r))/np.maximum(np.abs(r),1e-12)));nw=getattr(s,'nw',0);w[:nw]=np.sqrt(np.minimum(1,10*hub*1.4826*np.median(np.abs(r))/np.maximum(np.abs(r[:nw]),1e-12)));r=r*w;i=0
            for k,Jc in enumerate(J): J[k]=Jc*w[i:i+len(Jc),None].astype('f4');i+=len(Jc)
            wls=jnp.asarray(w)
        else: wls=1.
        if s.f32:
            A=None;g=0.;i=0;r=r.astype(float)
            for Jc in J: A=blas.ssyrk(1./N,Jc.T,lower=1) if A is None else blas.ssyrk(1./N,Jc.T,beta=1.,c=A,lower=1,overwrite_c=1);g=g+Jc.T@r[i:i+len(Jc)].astype('f4')/N;i+=len(Jc)
            A=A.astype(float);g=g.astype(float)
        else: A=blas.dsyrk(1./N,J.T,lower=1);g=J.T@r/N
        t2=T()              # J.T er Fortran-ordnet: ingen kopi
        if beta>0 and s.A is not None: A=beta*s.A+(1-beta)*A
        s.A=A;L=float(r@r)/N;L2=np.inf;ok=False
        if zv is not None: L=float((np.asarray(s.res(s.th,zv))**2).mean())
        zt=z if zv is None else zv
        lam0=s.lam
        for _ in range(5):
            M=A.copy(order='F');M[np.diag_indices(s.P)]+=s.lam*(np.diag(A)+1e-6 if s.marq else 1);c,info=lapack.dpotrf(M,lower=1,overwrite_a=1)
            if info==0:
                d,_=lapack.dpotrs(c,g,lower=1);th=s.th-d;t3=T();L2=float((np.asarray(s.res(th,zt)*wls)**2).mean());s.t['ls']+=T()-t3
                if L2<L: s.th=th;s.lam=max(s.lam/3,1e-11);ok=True;break
            s.lam*=5
        if not ok: s.lam=min(2*lam0,1e-1)
        t4=T();s.t['J']+=t1-t0;s.t['gram']+=t2-t1;s.t['sol']+=t4-t2;return L,L2
    def layers(s,th=None): return [(np.asarray(W,'f4'),np.asarray(b,'f4')) for W,b in s.un(s.th if th is None else th)]
