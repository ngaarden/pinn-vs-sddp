"""SDDP.jl-kutt (vilkaarlig antall pristilstander og steg per aar) paa GPU, med samme 7-parameter korreksjon som tuneR.py, og tuning paa froe 7."""
from traingpu import *
import json,floquet.sddp as F
class Kutt:
    def __init__(s,fil,n):
        d=json.load(open(fil));s.n=n;s.tau=0.;K=max(o['m'] for o in d['nodes'])+1;W=max(o['w'] for o in d['nodes'])+1;s.K,s.W=K,W;s.it,s.sek,s.bound,s.cpn=d['iterations'],d['seconds'],d['bound'],d['cuts_per_node']
        g=F.WEEKS;F.WEEKS=W;sd=F.SDDP(F.make_system(n,head=True),K=K);F.WEEKS=g;J=max(1,max(len(o['a']) for o in d['nodes']));A=np.full((W,K,J),1e9,'f4');B=np.zeros((W,K,J,n),'f4')
        for o in d['nodes']:
            if o['a']: A[o['w'],o['m'],:len(o['a'])]=o['a'];B[o['w'],o['m'],:len(o['a'])]=np.array(o['b'])
        s.A=torch.tensor(A,device=dev);s.B=torch.tensor(B,device=dev);s.xs=torch.tensor(sd.xs,dtype=torch.float32,device=dev);s.sc=1/(sd.delta*torch.tensor(sd.C,dtype=torch.float32,device=dev));s.co=torch.tensor([i%2 for i in range(n)],device=dev).float()
    def raa(s,w,x,S):                                         # S (K,P,n) -> vannverdi ved slutten av steg w, lineaert i pris
        K,P,n=S.shape;xs=s.xs[w];lo=(torch.searchsorted(xs,x.contiguous())-1).clamp(0,s.K-2);f=((x-xs[lo])/(xs[lo+1]-xs[lo])).clamp(0,1)[None,:,None];o=0
        for m,v in((lo,1-f),(lo+1,f)):
            A=s.A[w][m];B=s.B[w][m];c=A[None]+torch.einsum('kpn,pjn->kpj',S,B)
            if s.tau>0: o=o+v*torch.einsum('kpj,pjn->kpn',torch.softmax(-(c-c.amin(-1,keepdim=True))/s.tau,-1),B)      # glattet: myk minimum over kutt
            else: o=o+v*B[torch.arange(P,device=dev)[None],c.argmin(-1)]
        return o*s.sc
    def pol(s,par):                                           # par (K,7): tint,c,th_fjell,th_kyst,hi_fjell,hi_kyst,knekk
        p=par.float()[:,None,:,None].to(dev);co=s.co
        def Wf(t,x,S):
            w=int(math.floor(t*s.W+1e-4))%s.W;f=t*s.W-math.floor(t*s.W+1e-4);b=s.raa(w,x,S);a=s.raa((w-1)%s.W,x,S);W=b*(1-p[:,:,0])+p[:,:,0]*((1-f)*a+f*b)
            return p[:,:,1]*W-(p[:,:,2]*(1-co)+p[:,:,3]*co)*(S-.5)-(p[:,:,4]*(1-co)+p[:,:,5]*co)*(S-p[:,:,6]).clamp_min(0)
        return (len(par),Wf)
RAA=[0,1,0,0,0,0,.85]
class Dom(DommerT):
    def flere(s,pols,ths=(),g=None,**k):                      # pols: liste av (antall,Wf); samme baner for alle
        nk=[p[0] for p in pols]
        def Wf(t,x,S): return torch.cat([p[1](t,x,s_) for p,s_ in zip(pols,S.split(nk))])
        g=g or GN(s.n);tm=list(ths) or [g.th];D=s.run(tm,g,ekstra=(sum(nk),Wf),**k);return D[len(tm):],D[:len(tm)] if ths else None
def tun(ku,gen=8,K=32,P=384,years=30,start=None,sd=None,log=False):
    rng=np.random.default_rng(0);m=np.array(start if start is not None else [.6,.95,.08,-.01,.05,-.08,.85]);sd=np.array(sd or [.3,.03,.04,.03,.1,.1,.03]);J=Dom(ku.n);H=[]
    for q in range(gen):
        X=m+sd*rng.normal(size=(K,7));X[0]=m;X[1]=RAA;X[:,6]=X[:,6].clip(.5,.95);d,_=J.flere([ku.pol(torch.tensor(X))],P=P,years=years,seed=7);v=d.mean(1).cpu().numpy();H+=list(zip(v.tolist(),X.tolist()));r=v[1]
        i=np.argsort(-v)[:8];w=np.arange(8,0,-1.);w/=w.sum();m2=w@X[i];sd=.3*sd+.7*np.sqrt(w@(X[i]-m)**2);m=m2
        if log: print('   gen',q,'best %+.3f snitt %+.3f'%(100*(v.max()/r-1),100*(v[0]/r-1)),np.round(m,3),flush=True)
    b=max(H);return dict(mean=m.tolist(),best=b[1],gevinst_val=100*(b[0]/r-1))
