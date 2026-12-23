from gnk import *
sy=system(8,True)
print('ub',np.round(sy.ubar,3),'eps',np.round(sy.eps,2),'\nC',np.round(sy.C,4),'\nnu',np.round(sy.nu,4),'\nw',np.round(sy.w,4),sy.kind)
s4=system(4,True);print('n4 ub',np.round(s4.ubar,3),'eps',np.round(s4.eps,2),'C',np.round(s4.C,4),'nu',np.round(s4.nu,4),'w',np.round(s4.w,4))
o,i,g=tren(sy,True,0,8,N0=4096,N1=4096)
gen=torch.Generator('cuda').manual_seed(5);fl=Flokk(g,4096,gen);fl.steg(150);z,nw=batch(fl,4096,gen,(.55,.2,.15,.1));g.nw=0
JT=torch.empty(g.P,4096,device=dev);R=g.res(g.th,z,JT);g.dt=torch.float64
for nm in('C','eps','nu','be','w_','amp','pk','eb','YM','H0'): setattr(g,nm,getattr(g,nm).double())
kj=g.kj;g.kj=lambda navn,N,N2,t,x,S,W,o,u:(lambda oo,uu:(kj('fordelK',N,N,t.float(),x.float().contiguous(),S.float().contiguous(),W.float().contiguous(),oo,uu),o.copy_(oo),u.copy_(uu)))(torch.empty(N,8,device=dev),torch.empty(N,8,device=dev))
R2,J2=g.rj(g.th,z.double());print('avvik R maks %.1e median %.1e, |R| median %.1e; J rel %.1e'%((R-R2).abs().max(),(R-R2).abs().median(),R2.abs().median(),(JT.T-J2).norm()/J2.norm()))
w=g.W(g.th,z[:,0].double(),z[:,1].double(),z[:,2:].double());print('W kvantiler',np.round(torch.quantile(w,torch.tensor([.02,.5,.98],device=dev,dtype=w.dtype),0).cpu().numpy(),2))
b=R2.abs();m=z[:,2:];
for nm,a in(('t',z[:,0]),('x',z[:,1]),*[('S%d'%i,z[:,2+i]) for i in range(8)]):
    q=torch.quantile(a,torch.linspace(0,1,6,device=dev));print(nm,['%.0e'%(b[(a>=q[j])&(a<=q[j+1])]**2).mean() for j in range(5)])
D=Dommer(sy,True);v=D.run([('nett',g.th.float()[None]),('heur',)],P=256,LA=1);print('verdi nett %.3f heur %.3f'%(v[0].mean(),v[1].mean()))
