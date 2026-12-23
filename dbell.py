"""Diskret Bellman-trening: V(t,x,S) = maks_u r(u) h + e^{-rho h} E V(t+h, x', S'), h = simulatorens steg. PINN-en ser da samme steg, vegger og vannbalanse som dommeren.
Starter fra et ferdig nett (kontinuerlig HJB) og kjoerer Gauss-Newton paa residualen delt paa h. Forventningen over x' tas eksakt til orden h med 2d kubaturpunkter. Stoey i S (nu>0) tas med 2 punkter per magasin naar nu>0.
Styringen er frosset i Jacobi-matrisen (Danskin), og finnes med de samme fremsynspassene som simulatoren bruker."""
from fp_gnk import *
def vj(g,z,J=True):
    """V uten konstantleddet (float32-kansellering) og per-punkt-Jacobi (N,P) i samme rekkefoelge som g.th"""
    v=g.th.float();h=g.trekk(z[:,0],z[:,1:1+g.d],z[:,1+g.d:])[0];th=g.un(v);a=[h]
    for W,b in th[:-1]: a.append(torch.tanh(a[-1]@W.T+b))
    V=(a[-1]@th[-1][0].T)[:,0]
    if not J: return V,None
    N=len(z);out=[None]*len(th);out[-1]=torch.cat([a[-1],torch.ones(N,1,device=z.device)],1);d=th[-1][0].expand(N,-1)
    for l in range(len(th)-2,-1,-1): d=d*(1-a[l+1]**2);out[l]=torch.cat([(d[:,:,None]*a[l][:,None,:]).reshape(N,-1),d],1);d=d@th[l][0]
    return V,torch.cat(out,1)
def steg(g,z,h,LA,J=True,G=None):
    """residual/h: rho_h V - ... = [V(z) - r h - b E V(z')]/h. Returnerer R (N,) og JT (P,N). G=(S1,r): frossen styring"""
    sy=g.sy;N,n,d=len(z),g.n,g.d;b=math.exp(-sy.rho*h);z=z.contiguous()
    if G is None: S1=torch.empty(N,n,device='cuda');r=torch.empty(N,device='cuda');g.kj('stegK',N,N,LA,h,g.th.float(),z,S1,r)
    else: S1,r=G
    V,A=vj(g,z,J);c=float(g.th[-1]);t1=(z[:,:1]+h)%1;a=torch.tensor([f[0] for f in sy.fac],device='cuda').float();x1=z[:,1:1+d]*(1-a*h);t=z[:,0];sg=torch.stack([f[1]*(1+f[2]*torch.cos(TP*t)) for f in sy.fac],1);R=V-r*h;st=max(sy.nu)>0;sam=st and n>=8;xi=(torch.randint(0,2,(N,n),device='cuda').float()*2-1) if sam and g.__dict__.get('_xi') is None else g.__dict__.get('_xi');nc=torch.tensor([a_/c_ for a_,c_ in zip(sy.nu,sy.C)],device='cuda').float()
    def punkt(M,sam,J,nv=n):      # E V(z') over 2M punkter: d prisretninger, saa magasinstoey (ett par per magasin, eller ett felles par med tilfeldige fortegn)
        vk=math.sqrt(M*h);E=torch.zeros_like(V);AE=torch.zeros_like(A) if J else None;q=vk*nc*torch.sqrt((4*z[:,1+d:]*(1-z[:,1+d:])).clamp_min(0))
        for k in range(M):
            for s in(-1.,1.):
                x=x1;S=S1
                if k<d: x=x1.clone();x[:,k]+=s*vk*sg[:,k]
                elif sam: S=(S1+s*q*xi).clamp(0,1)
                else: i=k-d;S=S1.clone();S[:,i]=(S[:,i]+s*q[:,i]).clamp(0,1)
                V1,A1=vj(g,torch.cat([t1,x,S],1),J);E+=V1/(2*M)
                if J: AE+=A1/(2*M)
        return E,AE
    # n>=8: residualen med alle 2(d+n) punkter (ingen stoey i maalet), Jacobien med felles par og tilfeldige fortegn (forventningsrett, billigere)
    if sam:
        E,_=punkt(d+n,False,False)
        if J: AE=punkt(d+1,True,True)[1]
    else: E,AE=punkt(d+(n if st else 0),False,J)
    R=(R-b*E)/h+c*(1-b)/h
    if J: A=((A-b*AE)/h).T.contiguous()
    return R,A,(S1,r)
def finpuss(g,sek,h,LA=1,N=8192,seed=0,E=24576,fr=(.55,.2,.15,.10),hub=2.5,log=0,lmin=1e-7,tau=.3,vakt=4.):
    """vakt: rull tilbake til beste nett og halver tau naar glidende residual er mer enn vakt ganger det beste. Antall tilbakerullinger staar i g.rull."""
    gen=torch.Generator('cuda').manual_seed(3000+seed);fl=Flokk(g,E,gen,dt=h);g.ka=0.;fl.steg(round(1.5/h) if h>.005 else 300);Brems.les();t0=Brems.naa();it=0;g.lam=1e-3;H=[];vl=None;VB=(1e9,g.th.clone());g.rull=0;n0=0
    while Brems.naa()-t0<sek:
        fl.steg(max(1,round(.02/h)));z,nw=batch(fl,N,gen,fr);z[:,1:1+g.d]=z[:,1:1+g.d].clamp(-4*fl.sd,4*fl.sd);g._xi=(torch.randint(0,2,(len(z),g.n),device='cuda',generator=gen).float()*2-1);R,JT,G=steg(g,z,h,LA)
        if tau:
            if it%8==0 or vl is None: vl=g.th.clone()
            th=g.th;g.th=vl;VL=vj(g,z,False)[0];g.th=th;V,A=vj(g,z);dv=(V-VL);R=R+(dv-dv.mean())/tau;JT=JT+A.T/tau
        med=1.4826*R.abs().median()*hub;w=(med/R.abs().clamp_min(1e-12)).clamp_max(1);w[:nw]=(10*med/R[:nw].abs().clamp_min(1e-12)).clamp_max(1);L=(w*R*R).mean();JT*=w.sqrt();gr=JT@(R*w.sqrt())/N;A=JT@JT.T/N;D=(A.diagonal()+1e-6).sqrt();A/=D;A/=D[:,None];gr=gr/D;ok=False;l0=g.lam
        for _ in range(4):
            Mx=A.clone();Mx.diagonal().add_(g.lam);c,_i=torch.linalg.cholesky_ex(Mx);dl=torch.cholesky_solve(gr[:,None],c)[:,0]/D;old=g.th;g.th=old-dl.double();R2,_,_=steg(g,z,h,LA,J=False,G=G)
            if tau: V2=vj(g,z,False)[0]-VL;R2=R2+(V2-V2.mean())/tau
            L2=(w*R2*R2).mean()
            if float(L2)<float(L): g.lam=max(g.lam/3,lmin);ok=True;break
            g.th=old;g.lam*=5
        if not ok: g.lam=min(2*l0,1e-1)
        it+=1;H.append(float(L));Brems.pust()
        if vakt and it-n0>=7 and it%3==0:
            q=float(np.median(H[-7:]))
            if q<VB[0]: VB=(q,g.th.clone())
            elif q>vakt*VB[0] or not math.isfinite(q): g.th=VB[1].clone();g.lam=1e-2;tau=tau/2 if tau else .1;vl=None;n0=it;g.rull+=1;fl=Flokk(g,E,gen,dt=h);fl.steg(150)
        if log and it%log==0: print('   %4.0fs it %d mse %.2e lam %.0e'%(Brems.naa()-t0,it,np.mean(H[-log:]),g.lam),flush=True)
    g._xi=None
    if vakt and float(np.median(H[-7:]))>2*VB[0]: g.th=VB[1].clone()
    return it,H
