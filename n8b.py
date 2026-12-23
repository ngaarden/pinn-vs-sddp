from gnk import *
from kpu import KjerneCPU
for n in (4,8,16):
    sy=system(n,True);c=KjerneCPU(sy,True);o,i,g=tren(sy,True,0,4,N0=4096,N1=4096)
    gen=torch.Generator('cuda').manual_seed(5);z=torch.rand(4096,n+2,device=dev,generator=gen);z[:,1]=z[:,1]-.5
    th=g.th.float();t,x,S=z[:,0].contiguous(),z[:,1].contiguous(),z[:,2:].contiguous();W=g.W(g.th,t,x,S).float().contiguous();N=4096
    og,ug=torch.empty_like(S),torch.empty_like(S);g.kj('fordelK',N,N,t,x,S,W,og,ug);oc,uc=torch.empty(N,n),torch.empty(N,n);c('fordelK',N,N,t.cpu(),x.cpu(),S.cpu(),W.cpu(),oc,uc)
    g.ka=0.;Rg=g.res(g.th,z).cpu();Rc=torch.empty(N);c('resK',N,N,0.,0,0,N,th.cpu(),th.cpu(),z.cpu(),Rc,None);d=(Rg-Rc).abs();du=(ug.cpu()-uc).abs().max(1).values
    print(n,'fordelK gpu-cpu maks %.1e | resK gpu-cpu maks %.1e median %.1e andel>1e-3 %.3f'%(du.max(),d.max(),d.median(),(d>1e-3).float().mean()),flush=True)
