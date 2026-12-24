"""Forsoek 3b: finpuss av HELE nettet direkte paa simulert inntekt (evolusjonsstrategi, antitetiske par, naturlige retninger fra Gauss-Newton-matrisen).
Treningsbaner: egne froe 7000+it (nye baner hvert steg, hindrer overtilpasning). Overvaakes paa froe 7. python direkte.py n "nett" runder merke"""
import os,sys
FD="x" in sys.argv[1]      # f.eks. 16x3: n=16, tre prisfaktorer
if sys.argv[1]=="ev" or FD: from ev import *
from dbell import *
from hale import *
EV=sys.argv[1]=='ev';RU=int(sys.argv[3]);me=sys.argv[4]      # 'ev' i stedet for n: Sira-Kvina, dagssteg
if EV: sy=ev_sy();n=4;H_=365;P=256;AA=8;PV=1024;D=Dommer(sy,True);VS=sddp_v(KuttZ('kutt/ev/V355_slutt.npz',sy),sy);navn='ev'
elif FD: n,d_=map(int,sys.argv[1].split('x'));sy=fpsys(n,True,d_);H_=100;P=256;AA=12;PV=1024;D=Dommer(sy,True);VS=sddp_v(KuttZ(os.environ['KUTT'],sy),sy);navn='kas%s'%sys.argv[1]
else: n=int(sys.argv[1]);sy=fpsys(n,True,1);H_=100;P=512;AA=12;PV=2048;D=Dommer(sy,True);VS=sddp_v(KuttG('kutt/kasL/kas_n4_d1_5_800.json' if n==4 else 'kutt/kasL/kas_n16_d1_5_slutt.json',sy),sy);navn='kas%d'%n
h=1/H_;K=int(os.environ.get('PAR','24'));sg=float(os.environ.get('SIG','.02'));lr=float(os.environ.get('LR','1'))
def verdi(ths,seed,P,A=AA): return medhale(D,D.run([('nett',ths)],P=P,years=A,seed=seed,my=H_,LA=[1]),A,VS)[0]
for f in sorted(glob.glob(sys.argv[2]))[:int(os.environ.get('ANT','2'))]:
    g=Nett(sy,True,28,3,0,0);g.th=torch.tensor(np.load(f),device='cuda').double();th0=g.th.clone();gen=torch.Generator('cuda').manual_seed(int(f[-5]));fl=Flokk(g,8192,gen,dt=h);g.ka=0.;Brems.les();fl.steg(150);t0=time.time()
    z,nw=batch(fl,8192,gen,(.7,.2,.05,.05));_,JT,_=steg(g,z,h,1);A=(JT@JT.T/8192).double();d=(A.diagonal()+1e-6).sqrt();A=A/d/d[:,None];A.diagonal().add_(1e-3);L=torch.linalg.cholesky(A);Pn=len(A);m=torch.zeros(Pn,device='cuda').double();mo=torch.zeros_like(m)
    til=lambda q:torch.linalg.solve_triangular(L.T,q[:,None] if q.ndim==1 else q.T,upper=True).T/d      # z-rom -> parametre
    res=float((steg(g,z,h,1,J=False)[0]).pow(2).mean().sqrt());v0=verdi(g.th.float()[None],7,PV)[0]
    beste=(float(v0.mean()),g.th.clone(),0)      # vakt: behold beste mellomstopp paa froe 7 (0 = uendret nett)
    if os.environ.get('SPR'):      # (ablasjon.py) steglengden settes av malt spredning i inntekt mellom parene i prosent, ikke av likningsresidualen: likt virkelig steg for nett som ikke er trent paa likningen
        sg=float(os.environ.get('SIG','.02'))
        for _ in range(4): e=torch.randn(K,Pn,device='cuda',generator=gen).double();q=til(e)*sg*res*5;v=verdi(torch.cat([g.th+q,g.th-q]).float(),6900+_,P);sp=float((v[:K]-v[K:]).mean(1).std()/v0.mean()*100);sg*=min(5.,max(.02,float(os.environ['SPR'])/sp))
        print('  kalibrert SIG %.1e (spredning sist %.1e)'%(sg,sp),flush=True)
    for it in range(RU):
        e=torch.randn(K,Pn,device='cuda',generator=gen).double();q=til(e)*sg*res*5;T=torch.cat([g.th+q,g.th-q]).float();v=verdi(T,7000+it,P);dv=(v[:K]-v[K:]).mean(1);sd_=(v[:K]-v[K:]).std(1).mean()/math.sqrt(P);G=(dv[:,None]/dv.std()*e).mean(0);mo=.8*mo+.2*G;g.th=g.th+lr*sg*res*5*til(mo)[0]*math.sqrt(K);Brems.pust()
        if it%10==9 or it==RU-1: vv=verdi(g.th.float()[None],7,PV)[0];beste=max(beste,(float(vv.mean()),g.th.clone(),it+1),key=lambda q:q[0]);print('  %s it %d froe 7 mot start %+.4f %% (se %.4f) | spredning i par %.1e, stoey %.1e, %.0f s'%(os.path.basename(f),it+1,*pct(vv,v0),float(dv.std()/v0.mean()*100),float(sd_/v0.mean()*100),time.time()-t0),flush=True)
    g.th=beste[1];print('  beholder it %d'%beste[2],flush=True);np.save('nett/direkte_%s_%s_%s'%(navn,me,os.path.basename(f)[-6:]),g.th.cpu().numpy())
