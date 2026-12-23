"""Tuner SDDP.jl (7 parametere) MED veggregelen, valideringsfroe 7, felles tilfeldige tall. python tuneR.py n generasjoner"""
from judge import *
import time
assert RULE
n=int(sys.argv[1]);J=Judge(n);coast=np.array([i%2 for i in range(n)],float)
def P(v):  # [tint, c, th_fjell, th_kyst, hi_fjell, hi_kyst, knekk]
    f=lambda a,b:a*(1-coast)+b*coast;return par(n,v[0],v[1],f(v[2],v[3]),f(v[4],v[5]),v[6])
if __name__=='__main__':
    rng=np.random.default_rng(0);m=np.array([1.,1.,.03,.03,.05,.05,.85]);sd=np.array([.3,.02,.03,.03,.1,.1,.04]);K=12;H=[]
    if os.environ.get('FORTSETT'): o=json.load(open(f'tunedR_{n}.json'));m=np.array(o['mean']);sd=np.array([.15,.02,.02,.02,.06,.06,.02]);rng=np.random.default_rng(1)
    t0=time.time();r00=float(J.run(WS,jnp.asarray(P([0,1,0,0,0,0,.85])[None]),1,256,30,7)[0].mean());t0=time.time()
    for g in range(int(sys.argv[2])):
        X=m+sd*rng.normal(size=(K,7));X[0]=m
        X[:,6]=np.clip(X[:,6],.5,.95);d,_,sp=J.run(WS,jnp.asarray(np.stack([P(v) for v in X])),K,256,30,7);v=d.mean(1);H+=[(float(a),b.tolist()) for a,b in zip(v,X)]
        r0=r00
        e=X[np.argsort(-v)[:4]];w=np.array([.4,.3,.2,.1]);m2=w@e;sd=.5*sd+.5*np.sqrt(w@(e-m)**2);m=m2
        print('gen',g,'%.0fs'%(time.time()-t0),'mot raa: best %+.3f%% snitt %+.3f%%'%(100*(v.max()/r0-1),100*(v[0]/r0-1)),np.round(m,3),flush=True)
        json.dump(dict(n=n,mean=m.tolist(),best=max(H)[1],gain_best=100*(max(H)[0]/float(r0)-1),evals=len(H)),open(f'tunedR_{n}.json','w'))
