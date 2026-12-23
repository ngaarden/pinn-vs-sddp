"""Oevre grense for optimal verdi fra en vilkaarlig glatt V (her PINN-en), kontinuerlig tid, uendelig horisont.
Ito + HJB: for enhver tillatt styring u er  J(u) = V(z0) + E int e^{-rho t} r^u(t,x,S) dt,  r^u = f(u) + V_t + L^u V - rho V <= R(t,x,S) := max_u r^u,  og derfor
    J* <= V(z0) + E int e^{-rho t} M(t,x_t) dt,   M(t,x) = sup_{S i [0,1]^n} R(t,x,S)         (martingalstraff fra V, indre problem relaksert punktvis i tid)
x er eksogen, saa forventningen er et integral mot en kjent normalfordeling (d=1) - ingen Monte Carlo. PINN-ens egen verdi: J = V(z0) + E int e^{-rho t} R(t,x_t,S_t) dt langs egne baner.
Garantert gap = (oevre - J)/J. Usikkerhet: sup finnes numerisk (tilfeldig soek + lokal forbedring), ikke ved intervallregning."""
from fp_gnk import *
def Rf(g,z):
    """R uten veggskranker (>= R med). resK gir rho V - LV - r = -R"""
    z=z.clone();a=1+g.d;z[:,a:]=z[:,a:].clamp(1e-6,1-1e-6);return -g.res(g.th,z)
def supS(g,t,x,N0=4096,run=8,top=16,ch=2_000_000,seed=0):
    """M(t,x) for punkter t (B,), x (B,d). Start: hjoerner + Sobol, deretter krympende lokalt soek rundt de beste."""
    B,n,d=len(t),g.n,g.d;gen=torch.Generator('cuda').manual_seed(seed);Sb=torch.quasirandom.SobolEngine(n,scramble=True,seed=seed).draw(N0).cuda();hj=torch.tensor([[(i>>k)&1 for k in range(n)] for i in range(2**min(n,8))],device='cuda').float()
    if n>8: hj=hj.repeat(1,(n+7)//8)[:,:n]
    kant=Sb.clone();m=torch.rand(N0,n,device='cuda',generator=gen);kant=torch.where(m<.25,torch.zeros_like(kant),torch.where(m>.75,torch.ones_like(kant),kant));C=torch.cat([Sb,hj,kant]);M=torch.empty(B,device='cuda');A=torch.empty(B,n,device='cuda');bb=max(1,ch//len(C));sd=torch.tensor([.15*.5**q for q in range(run)])
    for a in range(0,B,bb):
        tb,xb=t[a:a+bb],x[a:a+bb];b=len(tb);f=lambda S:Rf(g,torch.cat([torch.cat([tb[:,None],xb],1)[:,None].expand(b,S.shape[1],1+d),S],2).reshape(-1,1+d+n).contiguous()).view(b,-1);S=C[None].expand(b,-1,-1);v=f(S)
        for q in range(run):
            w,i=v.topk(top,1);P=torch.gather(S,1,i[...,None].expand(-1,-1,n));K=max(16,min(64,N0//top//4));Z=torch.randn(b,top,K,n,device='cuda',generator=gen)*float(sd[q]);Z=Z*(torch.rand(b,top,K,n,device='cuda',generator=gen)<.6);S=torch.cat([P,(P[:,:,None]+Z).clamp(0,1).view(b,-1,n)],1);v=f(S)
        w,i=v.max(1);M[a:a+b]=w;A[a:a+b]=S[torch.arange(b),i]
    return M,A
def xvar(sy,T,nt):
    """varians for hver faktor paa tidsgitteret (start x=0) og periodisk grense"""
    dt=1/5200;o=[]
    for a,b,c,_,_ in sy.fac:
        v=0.;u=[]
        for i in range(int(round(T*5200))):
            if i%(5200//nt)==0: u.append(v)
            v+=((b*(1+c*math.cos(2*math.pi*i*dt)))**2-2*a*v)*dt
        o.append(u)
    return np.array(o).T
def ovre(g,nt=52,nx=33,aar=8,**kw):
    """d=1: gitter i (t,x) og trapesintegral mot N(0,v(t)); aar: foer periodisk hale. Returnerer grense, tillegg og verste M"""
    sy=g.sy;assert sy.d==1;X=torch.linspace(-5,5,nx,device='cuda')*sy.sd[0]*1.15;tt=torch.arange(nt,device='cuda')/nt;t=tt.repeat_interleave(nx);x=X.repeat(nt)[:,None];M,A=supS(g,t.float(),x.float(),**kw);M=M.view(nt,nx).double().cpu().numpy();Xn=X.double().cpu().numpy();v=xvar(sy,aar,nt);I=0.;ar=0.
    for j in range(aar*nt):
        s=math.sqrt(max(v[j,0],0));k=j%nt
        if s<1e-9: m=np.interp(0,Xn,M[k])
        else: y=np.linspace(-6,6,1201);p=np.exp(-y*y/2);m=(p*np.interp(y*s,Xn,M[k])).sum()/p.sum()
        q=math.exp(-sy.rho*j/nt)*m*(1-math.exp(-sy.rho/nt))/sy.rho;I+=q;ar+=q*(j>=(aar-1)*nt)
    I+=ar*math.exp(-sy.rho)/(1-math.exp(-sy.rho));z0=torch.zeros(1,1+sy.d+sy.n,device='cuda');z0[:,1+sy.d:]=.5;V0=float(g.V(g.th,z0.double() if g.dt==torch.float64 else z0));return V0+I,I,V0,M,A
def egen(g,P=4096,aar=12,my=400,seed=71,hver=4):
    """J_pinn - V(z0) = E int e^{-rho t} R(z_t) dt langs egne baner (kontrollvariat). seed: nytt kontrollfroe"""
    assert seed not in(99,101,103);sy=g.sy;n,d=sy.n,sy.d;gen=torch.Generator('cuda').manual_seed(seed);t=torch.zeros(P,device='cuda');x=torch.zeros(P,d,device='cuda');S=torch.full((P,n),.5,device='cuda');I=torch.zeros(P,device='cuda',dtype=torch.float64);ar=I.clone();h=hver/my;ka=g.ka;g.ka=0.
    for j in range(aar*my//hver):
        R=-g.res(g.th,torch.cat([t[:,None],x,S],1));q=math.exp(-sy.rho*j*h)*(1-math.exp(-sy.rho*h))/sy.rho*R.double();I+=q;ar+=q*(j*h>=aar-1)
        Z=torch.randn(hver,n+d,P,device='cuda',generator=gen);g.kj('flokkK',P,P,hver,1/my,0.,0,g.th.float(),g.th.float(),Z,t,x,S);t.fill_(((j+1)*h)%1)
    I+=ar*math.exp(-sy.rho)/(1-math.exp(-sy.rho));g.ka=ka;return float(I.mean()),float(I.std()/P**.5)
def last(sy,kask,f): g=Nett(sy,kask,28,3,0,0);g.th=torch.tensor(np.load(f) if isinstance(f,str) else f,device='cuda').double();g.ka=0.;g.pt=0.;return g
def rapport(g,navn,**kw):
    t0=time.time();U,I,V0,M,A=ovre(g,**kw);e,se=egen(g);J=V0+e;print('%-34s V0 %.4f  J_pinn %.4f (se %.5f)  oevre %.4f  GAP %.3f %%  (sup-tillegg %.4f, M snitt %.4f maks %.4f) %.0f s'%(navn,V0,J,se,U,100*(U-J)/J,I,M.mean(),M.max(),time.time()-t0),flush=True);return dict(navn=navn,V0=V0,J=J,se=se,U=U,gap=100*(U-J)/J)
if __name__=='__main__':
    kn=sys.argv[1];n=int(sys.argv[2]);k=kn=='kas';sy=fpsys(n,k,1)
    for f in sys.argv[3:]: rapport(last(sy,k,f),os.path.basename(f))
