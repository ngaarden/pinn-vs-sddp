"""Steg 2: PINN paa kaskade med harde grenser, turbingrenser og fallhoeyde. Trening: python kask_pinn.py n froe sek [navn=verdi]   (nett/kask_*.npy)"""
from kaskade import *
def tren(n,seed,sek,N=12288,E=24576,KA=.6,K1=0.,wid=28,fr=(.55,.2,.15,.10),log=60,svt=4,ref=None):
    synk();t0=time.perf_counter();gen=torch.Generator(dev).manual_seed(1000+seed);g=GNK(n,wid,seed);y=g.y;g.svt=svt;fl=FlokkK(y,E,gen,dt=.01);fl.steg(lambda t,x,S:heurK(S),100);g.Wx=lambda z:heurK(z[:,2:]);it=0
    Wp=lambda t,x,S:(1-g.ka)*tanh_net_W(g.un(g.th),y,t,x,S)+g.ka*heurK(S)
    while (e:=time.perf_counter()-t0)<sek:
        g.ka=max(K1,min(1.,1.2-1.2*e/sek/KA))
        if it>3: fl.steg(Wp,1)
        z,g.nw=batch(fl,N,gen,fr);L=g.step(z,ch=16384);it+=1
        if log and it%log==0:
            g.fwd(g.th,z[g.nw:]);W=g.gV[:,1:]/y.C;s=''
            if ref: Wr=ref(z[g.nw:]);s=' avvik fra SDDP-W %.2f'%float((W-Wr).pow(2).mean().sqrt()/Wr.pow(2).mean().sqrt())
            print('  %.0fs it %d ka %.2f mse %.1e lam %.0e W %s%s'%(e,it,g.ka,L[1],g.lam,[round(float(v),2) for v in W.mean(0)],s),flush=True)
    synk();return g,dict(it=it,mse=L[1],tid=time.perf_counter()-t0)
def sddpref(f,n):
    k=SG.Kutt(f,n);nxt=k.pol(torch.tensor([SG.RAA]))[1]
    def W(z):
        o=torch.zeros_like(z[:,2:]);w=(z[:,0]*52).long().clamp(0,51)
        for j in range(52): i=(w==j).nonzero()[:,0];o[i]=nxt(j/52,z[i,1],z[None,i,2:])[0] if len(i) else o[i]
        return o
    return k,W
if __name__=='__main__':
    n,sd,sek=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]);kw={a.split('=')[0]:eval(a.split('=')[1]) for a in sys.argv[4:]};tag=kw.pop('tag','');f=kw.pop('sddp',None)
    if f: _,kw['ref']=sddpref(f,n)
    g,i=tren(n,sd,sek,**kw);print(i);np.save(f'nett/kask_{n}_s{sd}{tag}.npy',g.th.cpu().numpy())
