from gnfast import *
from judge import netW
n=4;g=GN(n,28,3,feat=True);rng=np.random.default_rng(0);z=jnp.asarray(np.concatenate([rng.random((40,1)),rng.normal(0,.45,(40,1)),rng.random((40,n))],1));y=g.y
V=lambda v,q:g.Vb(v,q[None])[0]
def R(v,q):
    G=jax.grad(V,1)(v,q);H=jnp.diag(jax.hessian(V,1)(v,q));t,x,S=q[0],q[1],q[2:];Q=y.q(t);P=y.mu(t)+x;h=y.h(S);W=G[2:]/y.C;u=y.alloc(P[None],W[None],h[None],jnp.zeros((1,n)),y.ub[None],it=40)[0];U=(h*u).sum()
    return y.rho*V(v,q)-G[0]-(P*U-.5*y.g*U*U-.5*(y.eps*u*u).sum())+y.a*x*G[1]-.5*y.sig(t)**2*H[1]-((Q-u)/y.C*G[2:]).sum()-.5*((y.nu/y.C)**2*4*S*(1-S)*H[2:]).sum()
print('res-avvik %.1e'%abs(np.asarray(jax.vmap(R,(None,0))(g.th,z))-np.asarray(g.res(g.th,z))).max())
W=np.asarray(jax.vmap(jax.grad(V,1),(None,0))(g.th,z))[:,2:]/np.asarray(y.C)
W2=np.array([netW([(jnp.asarray(a),jnp.asarray(b)) for a,b in g.layers()],1/y.C,q[0],q[1:2],q[None,None,2:])[0,0] for q in z]);print('netW-avvik %.1e'%abs(W-W2).max())
