from kaskade import *
n=4;gen=torch.Generator(dev).manual_seed(1000);g=GNK(n,28,0);y=g.y;fl=FlokkK(y,8192,gen,dt=.01);t0=time.time();fl.steg(lambda t,x,S:heurK(S),150);print('varm %.1fs'%(time.time()-t0))
print('S median',[round(float(v),2) for v in fl.S.median(0)[0]],'andel full/tom',[(round(float((fl.S[:,i]>=1).float().mean()),2),round(float((fl.S[:,i]<=0).float().mean()),2)) for i in range(n)])
g.Wx=lambda z:heurK(z[:,2:])
def rapp(lab,z,m):
    R,J=g.rj(g.th,z);out=[]
    for a,b in((0,m),(m,len(z))):
        zz=z[a:b];d=torch.randn(g.P,device=dev,generator=gen).double();d*=1e-3/d.norm()*g.th.norm();num=(g.res(g.th+d,zz)-g.res(g.th-d,zz))/2;out.append('rms %.1e derivfeil %.3f'%(float(R[a:b].pow(2).mean()**.5),float((num-J[a:b]@d.float()).norm()/num.norm())))
    W=g.gV[:,1:]/y.C;print(lab,'vegg',out[0],'| fri',out[1],'| lam %.0e'%g.lam,'| W-snitt',[round(float(v),2) for v in W[m:].mean(0)],'%.1fs'%(time.time()-t0),flush=True)
for ka,k in((1.,40),(.7,20),(.4,20),(.2,20),(.1,20),(0.,40)):
    g.ka=ka
    for _ in range(k):
        fl.steg(lambda t,x,S:(1-g.ka)*tanh_net_W(g.un(g.th),y,t,x,S)+g.ka*heurK(S),1);z,g.nw=batch(fl,4096,gen,(.55,.2,.15,.1));g.step(z)
    rapp('ka %.1f'%ka,z,g.nw)
