"""Hvorfor er utunet doegn-SDDP bak? Sammenlikner vannverdier W_i(t,x,S) for SDDP-kutt og PINN paa PINN-ens egne tilstander.  python ev_diag.py nett kutt"""
from ev import *
sy=ev_sy();g=Nett(sy,True,28,3,0,0);g.th=torch.tensor(np.load(sys.argv[1]),device='cuda').double();g.ka=0.;gen=torch.Generator('cuda').manual_seed(7);Flokk.__init__.__defaults__=(1/365,);fl=Flokk(g,20000,gen);fl.steg(400);z=torch.cat([fl.t[:,None],fl.x,fl.S],1)
torch.set_grad_enabled(True);y=z.clone().requires_grad_(True);W=torch.autograd.grad(g.V(g.th.float(),y).sum(),y)[0][:,4:]/torch.tensor(sy.C,device='cuda').float();torch.set_grad_enabled(False);W=W.cpu().numpy();Z=z.cpu().numpy()
q=np.load(sys.argv[2]);WW,K=int(q['W']),int(q['K']);niv=q['niv'];A,B,Jn,xg=q['A'],q['B'],q['Jn'],q['xg'];C=np.array(sy.C);U=np.zeros((4000,4));w=np.minimum((Z[:4000,0]*WW).astype(int),WW-1)
for i in range(4000):
    lo=[];f=[]
    for k,L in enumerate(niv): X=xg[w[i],k,:L];l=min(max(int((X<Z[i,1+k]).sum())-1,0),L-2);lo.append(l);f.append(np.clip((Z[i,1+k]-X[l])/(X[l+1]-X[l]),-1.5,2.5))
    for e in range(8):
        c=1.;o=0;st=1
        for k,L in enumerate(niv): b=(e>>k)&1;c*=f[k] if b else 1-f[k];o+=(lo[k]+b)*st;st*=L
        n=w[i]*K+o;J=Jn[n];U[i]+=c*B[n][:,(A[n,:J]+Z[i,4:]@B[n][:,:J]).argmin()]/C
D=U-W[:4000];print('snitt W PINN',W[:4000].mean(0).round(3),'SDDP',U.mean(0).round(3),'| avvik snitt',D.mean(0).round(3),'sd',D.std(0).round(3))
for k,nm in enumerate(('x_rask','x_langsom','y')):
    s=Z[:4000,1+k]/sy.sd[k]
    print(nm,[(round(a,1),D[(s>=a)&(s<b)].mean(0).round(3).tolist(),D[(s>=a)&(s<b)].std(0).round(3).tolist()) for a,b in((-4,-1.5),(-1.5,-.5),(-.5,.5),(.5,1.5),(1.5,4))])
z0=torch.zeros(1,8,device='cuda');z0[:,4:]=.5;print('V0 PINN',float(g.V(g.th,z0)),'SDDP-bound',float(q['bound']),'S-snitt',Z[:,4:].mean(0).round(2))
