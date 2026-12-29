"""Tid per GN-steg, en kjerne: gammel metode (en jvp per retning, float64, full J'J, solve) mot ny."""
from gnfast import *
import time,scipy.linalg as sl
for n in(4,8):
    g=GN(n,28,3,f32=True,marq=True);y=g.y;N=4096;rng=np.random.default_rng(0);z=jnp.asarray(np.concatenate([rng.random((N,1)),rng.normal(0,.45,(N,1)),rng.random((N,n))],1))
    V=lambda v,q:g.Vb(v,q[None])[0]
    def oldR(v,z):
        gr=jax.grad(V,1);e=jnp.eye(n+2);G=gr(v,z);H=jax.vmap(lambda w:jax.jvp(lambda q:gr(v,q),(z,),(w,))[1]@w)(e[1:]);t,x,S=z[0],z[1],z[2:];q=y.q(t);P=y.mu(t)+x;h=y.h(S);W=jax.lax.stop_gradient(G[2:]/y.C)
        u=jax.lax.stop_gradient(y.alloc(P[None],W[None],h[None],jnp.zeros((1,n)),y.ub[None],it=40)[0]);U=(h*u).sum();r=P*U-.5*y.g*U*U-.5*(y.eps*u*u).sum()
        return y.rho*V(v,z)-G[0]-r+y.a*x*G[1]-.5*y.sig(t)**2*H[0]-((q-u)/y.C*G[2:]).sum()-.5*((y.nu/y.C)**2*4*S*(1-S)*H[1:]).sum()
    oj=jax.jit(jax.vmap(jax.value_and_grad(oldR),(None,0)))
    def old():
        t=time.time();r,J=oj(g.th,z);r=np.asarray(r);J=np.asarray(J);a=time.time();A=J.T@J/N;b=J.T@r/N;c=time.time();np.linalg.solve(A+1e-4*np.eye(g.P),b);return a-t,c-a,time.time()-c
    def new():
        k=dict(g.t);g.lam=1e-3;g.step(z);return tuple(g.t[q]-k[q] for q in('J','gram','sol'))
    old();new();o=np.mean([old() for _ in range(3)],0);w=np.mean([new() for _ in range(3)],0)
    print('n=%d P=%d N=%d  gammel J/Gram/loes %s = %.2fs   ny %s = %.2fs   %.1fx'%(n,g.P,N,np.round(o,2),o.sum(),np.round(w,2),w.sum(),o.sum()/w.sum()),flush=True)
