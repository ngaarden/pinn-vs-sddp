"""n=1: eksakt loesning med monoton differansemetode (fasit V*), saa  J_pinn <= V* <= oevre  sjekkes. To gitter + Richardson."""
from dual_stram import *
def fd(sy,nx,ns,aar=6,D='cuda',V0=None,vis=0):
    T=torch.float64;c=lambda v:torch.tensor(v,dtype=T,device=D);sd=sy.sd[0];x=torch.linspace(-5*sd,5*sd,nx,dtype=T,device=D)[:,None];S=torch.linspace(0,1,ns,dtype=T,device=D)[None];dx=float(x[1,0]-x[0,0]);dS=1/(ns-1);C,ub,eps,nu,be=sy.C[0],sy.ubar[0],sy.eps[0],sy.nu[0],sy.head[0];eb=.5*eps;a,sb,sa=sy.fac[0][:3];h=1+be*(S-.5);w,am,pk=sy.w[0],sy.amp[0],sy.peak[0];g=sy.gamma
    lam=max((sb*(1+sa))**2/dx**2+a*5*sd/dx,0)+ (w*(1+am)+ub+.5)/C/dS+(nu/C)**2/dS**2;nt=int(math.ceil(lam*1.05/50)*50);dt=1/nt;V=torch.zeros(nx,ns,dtype=T,device=D)+15.6;V=V if V0 is None else torch.nn.functional.interpolate(V0[None,None],size=(nx,ns),mode='bilinear',align_corners=True)[0,0];ns_=(nu/C)**2*4*S*(1-S)/2/dS**2;m0=None
    for y in range(aar):
        Vg=V.clone()
        for j in range(nt-1,-1,-1):
            t=j*dt;q=w*(1+am*math.cos(2*math.pi*(t-pk)));P=1+sy.mu_amp*math.cos(2*math.pi*t)+x;dp=(V[:,1:]-V[:,:-1])/dS;Wf=torch.cat([dp,dp[:,-1:]],1)/C;Wb=torch.cat([dp[:,:1],dp],1)/C     # fram/bak
            def styr(W): u=((P*h-W)/(g*h*h+eps)).clamp(0,ub);b=(-W/eb).clamp_min(0);return u,b
            uf,bf=styr(Wf);ub_,bb=styr(Wb);of,ob=uf+bf,ub_+bb                       # opp: o<=q med Wf ; ned: o>=q med Wb
            f=lambda u,b:P*h*u-.5*g*(h*u)**2-.5*eps*u*u-.5*eb*b*b
            sf=(of-q).clamp_min(0);b1=(bf-sf).clamp_min(0);u1=(uf-(sf-(bf-b1))).clamp_min(0);H1=f(u1,b1)+Wf*(q-u1-b1)                       # begrens til o<=q
            sb_=(q-ob).clamp_min(0);u2=(ub_+sb_).clamp_max(ub);b2=bb+(ob+sb_-bb-u2).clamp_min(0);H2=f(u2,b2)+Wb*(q-u2-b2)
            H1[:,-1]=-1e9;H2[:,0]=-1e9;H=torch.maximum(H1,H2);s2=(sb*(1+sa*math.cos(2*math.pi*t)))**2/2/dx**2;Vx=torch.zeros_like(V);dd=(V[2:]-2*V[1:-1]+V[:-2])*s2;Vx[1:-1]=dd
            dr=-a*x;Vx[1:-1]+=dr[1:-1]*(V[2:]-V[:-2])/(2*dx);Vx[0]+=dr[0]*(V[1]-V[0])/dx;Vx[-1]+=dr[-1]*(V[-1]-V[-2])/dx;Vs=torch.zeros_like(V);Vs[:,1:-1]=ns_[:,1:-1]*(V[:,2:]-2*V[:,1:-1]+V[:,:-2]);V=V+dt*(H+Vx+Vs-sy.rho*V)
        dv=float((V-Vg)[nx//2,ns//2]);vis and print('   aar %d V %.5f dv %.1e'%(y,float(V[nx//2,ns//2]),dv),flush=True);V=V+dv*math.exp(-sy.rho)/(1-math.exp(-sy.rho))
    return float(V[nx//2,(ns-1)//2]),dv,nt,V
if __name__=='__main__':
    sy=fpsys(1,False,1);R=[]
    if sys.argv[1]=='fd':
        t0=time.time();v,dv,nt,V=fd(sy,31,41,aar=24,D='cpu',vis=1);print('grovt 31x41: %.5f (rest %.1e) %.0f s'%(v,dv,time.time()-t0),flush=True)
        for a in sys.argv[2:]: nx,ns=map(int,a.split('x'));t0=time.time();v,dv,nt,V=fd(sy,nx,ns,aar=9,D='cpu',V0=V);print('FD %dx%d nt %d: V* %.5f (rest %.1e) %.0f s'%(nx,ns,nt,v,dv,time.time()-t0),flush=True)
    else:
        w=dict(eval('dict('+json.load(open('natt/slutt/tren_par4_P_s0.json'))['kw']+')'));w['sek']=float(sys.argv[2]);o,i,g=tren(sy,False,0,**w);np.save('nett/dual_par1_pol.npy',g.th.cpu().numpy());g.pt=0.;g.ka=0.;print('trent',i);r=rapport(g,'n=1 pinn');it=stram(g,20);U,I,V0,M,A=ovre(g);print('n=1 strammet %d steg: OEVRE %.5f, J_pinn %.5f (se %.5f), gap %.4f %%'%(it,U,r['J'],r['se'],100*(U/r['J']-1)))
