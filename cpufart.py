from traingpu import *
for n in(4,8):
    for N in(4096,6144):
        g=GN(n);z=torch.cat([torch.rand(N,1),.45*torch.randn(N,1),torch.rand(N,n)],1);J=g.rj(g.th,z)[1];e=float((gram(J,0.)-J.T@J).abs().max()/ (J.T@J).abs().max());g.step(z);g.sync=True;g.t={a:0. for a in g.t};t0=time.perf_counter();[g.step(z) for _ in range(5)];print(n,'CPU 1 kjerne N=%d %.0f ms/steg'%(N,(time.perf_counter()-t0)/5e-3),{a:round(v/5e-3) for a,v in g.t.items()},'Gram-avvik %.0e'%e,flush=True)
for n,b in((4,(15,25,40)),(8,(30,50))):
    G=GN(n);o={}
    for sek in b: a,i=tren(n,0,sek,N0=4096,N1=4096,E=8192);o[f'{sek}s_f0']=a['slutt'].numpy();print(n,sek,i,flush=True)
    np.savez(f'resultater/pareto_pinn_n{n}_cpu.npz',**o)
