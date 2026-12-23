"""fast_sddp paa en lineaer 52-ukers versjon (fast fallhoeyde, sikkert tilsig, tangenter for kvadratiske ledd). Hvor mange noder trenger et kvantisert gitter?
python fp_fast.py d noder traader tidsgrense"""
import json,math,sys,time,numpy as np,fast_sddp as f
from fast_sddp import rand
f.set_log_level('ERROR') if 0 else None
d,K,tr,tl=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);D=json.load(open('natt/fp/fs_data.json'));n=4;W=52;dt=D['D'];ub=np.array(D['ubar']);C=D['C'];eps=D['eps'];g=D['gamma'];fac=D['fac'][:d]
pr=[];sd=[]
for j,(a,sb,sa,pc,pz) in enumerate(fac):
    ph=math.exp(-a/W);v=sb*sb*(1+sa*sa/2)/(2*a);sd.append(math.sqrt(v));pr.append(f.AutoregressiveModel('x%d'%j,initial_state=0.,lag_coefficients=ph,error=f.NormalDist(mean=0.,std=math.sqrt(v*(1-ph*ph)))))
proc=pr[0] if d==1 else f.MarkovProcess.combine(*pr)
m=f.DecisionProblem('vann');S={}
for t in range(W):
    mu=1+.3*math.cos(2*math.pi*(t+.5)/W);ob=0;G=0
    for i in range(n):
        z=1 if i<2 else -1;u=m.add_variable(t,'u%d'%i,lb=0,ub=ub[i]);b=m.add_variable(t,'b%d'%i,lb=0);S[t,i]=m.add_variable(t,'S%d'%i,lb=0,ub=C[i]);c=m.add_variable(t,'c%d'%i,lb=0)
        m.add_constraint(S[t,i]==(S[t-1,i] if t else .5*C[i])+dt*(D['q'][t][i]-u-b))
        for k in range(1,6): uk=ub[i]*k/5;m.add_constraint(c>=eps[i]*uk*u-.5*eps[i]*uk*uk)
        p=mu
        for j,(a,sb,sa,pc,pz) in enumerate(fac):
            if pc+z*pz: p=p+(pc+z*pz)*rand('x%d'%j)
        ob=ob+dt*p*u-dt*c;G=G+u
        if t==W-1: ob=ob+.9*S[t,i]
    cg=m.add_variable(t,'cg',lb=0)
    for k in range(1,11): Gk=ub.sum()*k/10;m.add_constraint(cg>=g*Gk*G-.5*g*Gk*Gk)
    m.obj+=ob-dt*cg
t0=time.time();L=f.Lattice.from_process(proc,num_stages=W,nodes_per_stage=K,num_threads=tr,seed=1,placement_sample_size=30000,transition_sample_size=30000);tg=time.time()-t0
o=f.DynamicOptimizer(m,proc,lattice=L,seed=1,num_threads=tr,gap_tolerance=.002,time_limit=tl);t0=time.time();o.solve();ts=time.time()-t0
v=np.asarray(o.policy.simulate(sample_size=2000,process=proc,seed=7,num_threads=tr).total_objective).ravel();np.save(f'natt/fp/fast_d{d}_K{K}.npy',v)
print('d=%d noder %4d: gitter %.1f s, SDDP %.1f s, status %s, grense %.4f, kontinuerlige baner %.4f +- %.4f'%(d,K,tg,ts,o.status if not callable(o.status) else o.status(),o.optimistic_bound() if callable(o.optimistic_bound) else o.optimistic_bound,v.mean(),v.std()/2000**.5),flush=True)
