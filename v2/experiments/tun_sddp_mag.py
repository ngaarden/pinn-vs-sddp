"""SDDP-korreksjon per magasin (tint, knekk, c[n], th[n], hi[n]) tunet med gradient og diagonal Newton paa parede baner. Samme regel som v2-treningen: gradient paa treningsfroe 5000+, steglengde valgt paa 9000+.
python v2/experiments/tun_sddp_mag.py n d kutt.npz halekutt.npz startpar.json ut.json [maks iterasjoner] [LA]"""
import sys;sys.path.insert(0,'v2')
import plattform
from ev import *
from hale import *
import fp_gpuk
SK=sys.argv[1]=='sk';n,d,f,hf,sp,ut=4 if SK else int(sys.argv[1]),int(sys.argv[2]),*sys.argv[3:7];IT=int(sys.argv[7]) if len(sys.argv)>7 else 12;la=int(sys.argv[8]) if len(sys.argv)>8 else 1;PG,PV,AAR,MK=[int(os.environ.get(a,b)) for a,b in(('PG','384'),('PV','768'),('AAR','20'),('MAKSS','3600'))]
t0=time.time();sy=ev_sy() if SK else fpsys(n,True,d);MY=365 if SK else 100;D=Dommer(sy,True);KT=lambda a:KuttZ(a,sy) if a.endswith('npz') else KuttG(a,sy);c=KT(f);VS=sddp_v(KT(hf) if hf!=f else c,sy);q=json.load(open(sp))['sddp'];q=dict(par=q) if SK else max(q,key=lambda a:a['tunet7']);x=fp_gpuk.utvid([q['par']],n)[0].cpu().numpy().astype(float);m=len(x);x0=x.copy()
def ev(X,seed,P,AAR=AAR):
    assert seed not in(99,101,103,131,137);X=torch.tensor(np.asarray(X),dtype=torch.float32,device='cuda');u=[]
    for i in range(0,len(X),64): u.append(medhale(D,D.run([('kutt',c,X[i:i+64])],P=P,years=AAR,seed=seed,my=MY,LA=la),AAR,VS)[0])
    return torch.cat(u).double()
h=np.r_[.1,.03,np.full(n,.01),np.full(2*n,.05)];gr=np.r_[0,1,np.full(n,2),np.full(n,3),np.full(n,4)]
def klem(X): X=np.array(X);X[...,0]=X[...,0].clip(-.3,1.5);X[...,1]=X[...,1].clip(.05,.97);return X
tot=0.;daarlig=0;forrige=np.zeros(m);logg=[]
for it in range(IT):
    E=np.diag(h);X=np.r_[x[None],klem(x+E),klem(x-E)];v=ev(X,5000+it,PG);b=v[0].mean();dp=(v[1:m+1]-v[0]);dm=(v[m+1:]-v[0]);g=((dp-dm)/2).cpu().numpy();H=-(dp+dm).mean(1).cpu().numpy();G=g.mean(1);se=g.std(1)/PG**.5   # i enheter av h
    fl=np.array([max(1e-9,np.median(np.abs(H[gr==k]))) for k in range(5)])[gr];kand=[]
    for mu in(.1,1.,5.):
        s=G/(np.maximum(H,.1*fl)+mu*fl)*np.clip(1-(se/np.maximum(abs(G),1e-12))**2,0,1);s=np.clip(s,-4,4)*h
        for a in(.5,1.,2.): kand+=[a*s,a*s+.5*forrige]
    V=ev(klem(np.r_[x[None],x+np.array(kand)]),9000+it,PV);dv=(V[1:]-V[0]);i=int(dv.mean(1).argmax());gv=float(100*dv[i].mean()/V[0].mean());sg=float(100*dv[i].std()/PV**.5/V[0].mean())
    if gv>0: ny=klem(x+kand[i]);forrige=ny-x;x=ny;tot+=gv
    daarlig=daarlig+1 if gv<5e-4 else 0;logg.append(gv);print('  it %d %.0f s: %+.4f %% (se %.4f), sum %+.4f, tint %.2f knekk %.2f'%(it,time.time()-t0,gv,sg,tot,x[0],x[1]),flush=True)
    if daarlig>=2 or time.time()-t0>MK: break
S=ev(np.array([fp_gpuk.utvid([[0,.85,1]+[0]*8],n)[0].cpu().numpy(),x0,x]),7,512).mean(1).tolist();P=json.load(open(ut)) if os.path.exists(ut) else dict(sddp=[],nett={})
P['sddp'].append(dict(fil=f,LA=la,par=x.tolist(),raa7=S[0],start7=S[1],tunet7=S[2],sek=c.sek,sveip=c.it,steg=logg));json.dump(P,open(ut,'w'),indent=1)
print('FERDIG %s: froe 7 (ikke brukt i tuningen) raa %.4f, start %.4f, ny %.4f = %+.4f %% (%.0f s)'%(os.path.basename(f),*S,100*(S[2]/S[1]-1),time.time()-t0),flush=True)
