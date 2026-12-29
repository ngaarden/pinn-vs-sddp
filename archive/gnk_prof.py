from gnk import *
sy=system(4,True);g=Nett(sy,True);gen=torch.Generator(dev).manual_seed(0);fl=Flokk(g,24576,gen);fl.steg(50);g.ka=.0
for N in(4096,8192):
    z,g.nw=batch(fl,N,gen,(.55,.2,.15,.1));[g.step(z) for _ in range(3)]
    def tid(nm,f,k=10): f();synk();t=time.perf_counter();[f() for _ in range(k)];a=(time.perf_counter()-t)/k*1e3;synk();print('  N=%d %-10s %.1f ms (utsendelse %.1f)'%(N,nm,(time.perf_counter()-t)/k*1e3,a))
    R,J=g.rj(g.th,z);A=J.T@J;d=A.diagonal().add(1e-9).sqrt();A=A/d/d[:,None];A.diagonal().add_(1e-3)
    tid('flokk4',lambda:fl.steg(4));tid('batch',lambda:batch(fl,N,gen,(.55,.2,.15,.1)));tid('fwd',lambda:g.fwd(g.th,z));tid('rj',lambda:g.rj(g.th,z));tid('gram',lambda:J.T@J);tid('chol',lambda:torch.linalg.cholesky_ex(A));tid('step',lambda:g.step(z))
