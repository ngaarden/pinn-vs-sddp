"""Verdien av vannet som er igjen naar simuleringen stopper. Uten den loenner det seg aa toemme store magasiner mot slutten, og det favoriserer policyer (og tuning) med lavere vannstand.
medhale(D, o, years, Vf): legger e^{-rho T} V(0,x_T,S_T) til hver bane, med SAMME V for alle policyer. Vf: pinn_v(nett) eller sddp_v(KuttZ/KuttG)."""
from fp_gnk import *
def pinn_v(sy,kask,fil,HW=28):
    g=Nett(sy,kask,HW,3,0,0);g.th=torch.tensor(np.load(fil),device='cuda').double();xm=torch.tensor(sy.xm,device='cuda').float();return lambda x,S:torch.cat([g.V(g.th,torch.cat([torch.zeros(len(a),1,device='cuda'),a.clamp(-xm,xm),b],1)) for a,b in zip(x.split(400000),S.split(400000))])
def sddp_v(c,sy):
    """kuttverdien ved aarsskiftet (siste steg i aaret), multilineaer i x med samme kant som simulatoren. Konstantleddet per node er med i KuttG.arr bare opp til a.min(); derfor leses nivaaene separat (c.niva)"""
    A,B,Jn,xg,sc=c.arr;W=c.W;kp=c.K;niv=[]
    while kp: niv.append(kp&15);kp>>=4
    d=len(niv);K=int(np.prod(niv));o0=(W-1)*K
    def f(x,S):
        lo,fr=[],[];
        for k,L in enumerate(niv):
            X=xg[W-1,k,:L]
            if L==1: lo.append(torch.zeros(len(x),dtype=torch.long,device='cuda'));fr.append(torch.zeros(len(x),device='cuda'));continue
            l=(torch.searchsorted(X.contiguous(),x[:,k].contiguous())-1).clamp(0,L-2);E=max(3*sy.sdl[k],float(X[L-1]));q=x[:,k].clamp(-E,E);lo.append(l);fr.append((q-X[l])/(X[l+1]-X[l]))
        V=torch.zeros(len(x),device='cuda',dtype=torch.float64)
        for e in range(2**d):
            g=torch.ones(len(x),device='cuda');o=torch.zeros(len(x),dtype=torch.long,device='cuda');st=1
            for k,L in enumerate(niv): b=(e>>k)&1;g=g*(fr[k] if b else 1-fr[k]);o+=(lo[k]+min(b,L-1))*st;st*=L
            for n in range(K):
                m=(o==n).nonzero()[:,0]
                if len(m): J=int(Jn[o0+n]);V[m]+=(g[m].double()*((A[o0+n,:J]+S[m]@B[o0+n,:J].T).min(1)[0].double()+c.niva[o0+n]))
        return V
    return f
def medhale(D,o,years,Vf): r=math.exp(-D.sy.rho*years);return [q+r*Vf(x,S).double().view(q.shape) for q,(S,x,K) in zip(o,D.slutt)]
