"""Gevinst langs GN-steget: lineaer prediksjon mot simulering for mange steglengder. python .. n d nett"""
import sys;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];A=Adj(n,d);th=torch.tensor(np.load(fil),device='cuda').double();VP=pinn_v(A.sy,True,fil);t0=time.time();c=dict(device='cuda',generator=torch.Generator('cuda').manual_seed(5));gen=c['generator']
b=A.baner(th,30700,P=640,years=5,tak=float(os.environ.get("TAK",".3")));u=A.utvalg(b,40000,gen);Aa,r,_=A.normal_lik(th,u);nb=12000;ub=dict(jd=torch.randint(100,(nb,),dtype=torch.int32,**c),x=(1.4*torch.randn(nb,A.d,**c)*A.sd).contiguous(),S=torch.rand(nb,n,**c),g=torch.zeros(nb,n,device='cuda'));Ab=A.normal_lik(th,ub,eI=.05)[0]
AL=(.01,.1,.3,1.);PV=(1-math.exp(-A.sy.rho*10))/A.sy.rho;print('%.0f s til likninger'%(time.time()-t0))
for br,lam in ((.3,1e-2),(3.,1e-1)):
    q=loes_gn(Aa+br*Ab,r,lam);l,k=float(r@q),float(q@Aa@q);sl={a:v[:4000].contiguous() for a,v in u.items()};M,K,Sa=A.metrikk(th,sl);dW=torch.cat([(A.Jf(th.float(),{a:v[i:i+500] for a,v in sl.items()},K[i:i+500],Sa[i:i+500])@q.float()) for i in range(0,4000,500)])
    y=A.verdi(torch.stack([th]+[th+a*q for a in AL]),9700,512,10,VP);dv=y-y[0];bs=float(y[0].mean());print('BR %-5g lam %.0e |dW| 50/99/maks %.3f %.3f %.2f | '%(br,lam,*[float(torch.quantile(dW.abs().flatten(),z)) for z in (.5,.99,1.)])+' '.join('a %g: pred %+.4f sim %+.4f (%.4f);'%(a,100*PV*(a*l-.5*a*a*k)/bs,100*float(dv[i+1].mean())/bs,100*float(dv[i+1].std())/512**.5/bs) for i,a in enumerate(AL)),flush=True)
print('%.0f s'%(time.time()-t0))
