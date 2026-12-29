"""Samme modell loest to ganger: SDDP.jl sine kutt mot vaare, i vaar uavhengig skrevne ukesimulator (ev_gap) og med felles tilfeldige tall. Skriver SDDP.jl-kuttene om til npz."""
import json,sys,numpy as np
d=json.load(open('natt/ev/jl_kutt.json'));z=np.load(sys.argv[1]);K,W=int(z['K']),int(z['W']);n=4;J=max(len(o['a']) for o in d['nodes'])+1;A=np.full((W*K,J),1e30);B=np.zeros((W*K,n,J),'f4');Jn=np.zeros(W*K,np.int32)
for o in d['nodes']:
    i=o['w']*K+o['m'];m=len(o['a']);Jn[i]=m;A[i,:m]=o['a']
    if m: B[i,:,:m]=np.array(o['b']).T
print('kutt per node: SDDP.jl',Jn.mean(),'minst',Jn.min(),'vaar',z['Jn'].mean());np.savez('kutt/ev/jl_fra_julia.npz',A=A,B=B,Jn=Jn,W=W,K=K,niv=z['niv'],xg=z['xg'],E=4)
rng=np.random.default_rng(3);S=rng.random((400,n));a=[];
for w in (0,13,26,39):
    for k in range(K):
        i=w*K+k;f=lambda A,B,J:(A[i,:J]+S@B[i,:,:J]);v1=f(A,B,Jn[i]);v2=f(z['A'],z['B'],z['Jn'][i]);g1=B[i].T[v1.argmin(1)];g2=z['B'][i].T[v2.argmin(1)];a.append((v1.min(1).mean()-v2.min(1).mean(),np.abs(g1-g2).mean()/np.abs(g2).mean()))
a=np.array(a);print('verdinivaa SDDP.jl minus vaar: %.4f (spredning %.4f), vannverdi relativt avvik %.3f'%(a[:,0].mean(),a[:,0].std(),a[:,1].mean()))
