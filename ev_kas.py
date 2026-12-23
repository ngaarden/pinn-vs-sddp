"""Kaskade (vassdrag a 4 magasiner) med flere prisfaktorer mot sterk SDDP.
python ev_kas.py sddp n niv E sveip maks merke [varmstartfil]   python ev_kas.py tren n d sek froe,.. [bredde] [merke]
python ev_kas.py dom n d "nettmoenster" kutt.npz ..   (tuning paa froe 7; FROE kontroll)"""
from ev import *
from hale import *
import re
def kmod(n,niv,E=8,W=52):
    """W=52: samme modell som fp_eksport.lag (kontrollert). Andre W: D, tilsig, varians og pris ved stegets START for W=100 (= dommerens steg), ellers midt i steget"""
    import fp_eksport as X;d=len(niv);D=X.lag('kas',d,niv,n=n,W=52,E=E);sy=fpsys(n,True,d)
    if W!=52:
        Dt=1/W;Pm=np.ones((1,1));xg=np.zeros((W,d,16));N=W*50;tp=(np.arange(W)+(0. if W==100 else .5))/W
        for j,(L,(a,sb,sa,_,_)) in enumerate(zip(niv,sy.fac)):
            T,xi=rouw(L,math.exp(-a*Dt));v=sb*sb*(1+sa*sa/2)/(2*a);vs=np.empty(N)
            for _ in range(int(3+8/a)):
                for i in range(N): vs[i]=v;v+=((sb*(1+sa*math.cos(2*math.pi*i/N)))**2-2*a*v)/N
            xg[:,j,:L]=np.sqrt(vs[::50])[:,None]*xi;Pm=np.kron(T,Pm)
        K=len(Pm);ix=np.array([[(m//int(np.prod(niv[:j])))%niv[j] for j in range(d)] for m in range(K)]);XX=np.stack([xg[:,j,ix[:,j]] for j in range(d)],-1);f=np.array(sy.fac);rng=np.random.default_rng(2026);Z=[]
        for _ in range(W): z=rng.standard_normal((E//2,n));z=np.concatenate([z,-z]);Z.append((z/np.sqrt((z*z).mean(0,keepdims=True))).tolist())
        q=np.array(sy.w)*(1+np.array(sy.amp)*np.cos(2*np.pi*(tp[:,None]-np.array(sy.peak))));D.update(weeks=W,D=Dt,delta=math.exp(-sy.rho*Dt),q=q,price=1+sy.mu_amp*np.cos(2*np.pi*tp)[:,None]+XX@f[:,3],dprice=(XX@f[:,4])[:,:,None]*np.array(sy.sone),P=Pm,noise_scenarios=Z,xg=xg)
    D['hk']=[1.]*n;D['dprice']=np.array(D['dprice']);return D
if __name__=='__main__' and sys.argv[1]=='sddp':
    import ev_sddp as SC;n=int(sys.argv[2]);niv=tuple(map(int,sys.argv[3].split('x')));E,sv,mk=int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]);os.makedirs('kutt/evk',exist_ok=True);kw=eval('dict('+os.environ.get('SK','')+')')
    if len(sys.argv)>8: kw['varm']=sys.argv[8]
    SC.lag(kmod(n,niv,E,int(os.environ.get('WS','52'))),sv,lagre='kutt/evk/n%d_%s_%s.npz'%(n,sys.argv[3],sys.argv[7])+'' if 0 else 'kutt/evk/n%d_%s_%s_%%s.npz'%(n,sys.argv[3],sys.argv[7]),maks=mk,**kw)
if __name__=='__main__' and sys.argv[1]=='tren':
    n,d=int(sys.argv[2]),int(sys.argv[3]);sy=fpsys(n,True,d);wid=int(sys.argv[6]) if len(sys.argv)>6 else 28;me=sys.argv[7] if len(sys.argv)>7 else '';kw=dict(N0=4096 if n<16 else 6144,N1=6144 if n<16 else 12288,lslutt=1e-5,tau=.3);kw.update(eval('dict('+os.environ.get('TK','')+')'));os.makedirs('nett/evk',exist_ok=True);tren(sy,True,0,sek=60,wid=wid,**dict(kw,maks=3))
    for sd in map(int,sys.argv[5].split(',')): o,i,g=tren(sy,True,sd,sek=float(sys.argv[4]),wid=wid,**kw);np.save('nett/evk/n%d_d%d_t%s_w%d%s_s%d.npy'%(n,d,sys.argv[4],wid,me,sd),o['slutt'].cpu().numpy());print('n%d d%d sd%d'%(n,d,sd),i,flush=True)
if __name__=='__main__' and sys.argv[1]=='dom':
    exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *',''));assert os.environ.get('FP_EKS')=='3'
    n,d=int(sys.argv[2]),int(sys.argv[3]);sy=fpsys(n,True,d);D=Dommer(sy,True);t0=time.time();G,K,P,A=[int(os.environ.get(a,b)) for a,b in(('GEN','8'),('KT','32'),('PT','512'),('AAR','20'))];PD=int(os.environ.get('PD','2048'));MY_=int(os.environ.get('MY','100'));st=json.load(open('natt/tun_kas_n%d_K5_W52_250.json'%n))['par'];ut={}
    # verdien av sluttvannet er med i tuning og dom, samme V for alle: SDDP sin egen kuttverdi (foerste kuttfil). Kontroll: V fra PINN
    LS=int(os.environ.get('LS','-3'));c0=KuttZ(sys.argv[5],sy);VS=sddp_v(c0,sy)
    class DT:
        la=1
        @classmethod
        def run(c,pol,P=P,years=40,seed=7,LA=1): assert seed==7;return medhale(D,D.run(pol,P=P,years=A,seed=7,my=MY_,LA=c.la),A,VS)
    pol,nm=[],[]
    for f in sys.argv[5:]:
        c=KuttZ(f,sy) if f.endswith('npz') else KuttG(f,sy);DT.la=LS;r=tun(DT,c,True,gen=G,K=K,P=P,start=st);DT.la=1;st=r['par'];pol.append(('kutt',c,c.par([r['par'],RAA11])));nm.append('SDDP %s %d sv %.0f s'%(os.path.basename(f)[:-4],c.it,c.sek));ut[nm[-1]]=dict(tunet7=r['verdi'],raa7=r['raa'],par=r['par']);print('%-52s froe 7 raa %.4f tunet %.4f (%.0f s)'%(nm[-1],r['raa'],r['verdi'],time.time()-t0),flush=True)
    i0=max(range(len(pol)),key=lambda i:ut[nm[i]]['tunet7'])
    for m in [q for q in sys.argv[4].split(';') if q]:
        fs=sorted(glob.glob(m));th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in fs]);geo=dict(HW=int(re.search(r'_w(\d+)',fs[0])[1]) if '_w' in fs[0] else 28);kr=tun_nett(DT,th[:1],True,n,geo=geo,gen=G,K=K,P=P);ut[m]=dict(raa7=kr['raa'],korr7=kr['verdi'],par=kr['par']);pol+=[('nett',th,geo),('nettk',medkorr(th,kr['par'],n),geo)];nm+=[m,m+' +korr'];print('%-52s froe 7 raa %.4f korr %.4f (%.0f s)'%(m,kr['raa'],kr['verdi'],time.time()-t0),flush=True)
    for sd in map(int,os.environ.get('FROE','71,73').split(',')):
        o0=D.run(pol,P=PD,years=40,seed=sd,my=MY_,LA=[LS if a.startswith('SDDP') else 1 for a in nm]);o=medhale(D,o0,40,VS);ref=o[i0][0]
        nn=[i for i,a in enumerate(nm) if not a.startswith('SDDP')]
        if nn:
            m0=[q for q in sys.argv[4].split(';') if q][0];f0=sorted(glob.glob(m0))[-1];oP=medhale(D,o0,40,pinn_v(sy,True,f0,int(re.search(r'_w(\d+)',f0)[1]) if '_w' in f0 else 28));print('   kontroll froe %d, V fra PINN: '%sd,{nm[i][-22:]:round(pct(oP[i].mean(0),oP[i0][0])[0],4) for i in nn},'uten hale',{nm[i][-22:]:round(pct(o0[i].mean(0),o0[i0][0])[0],4) for i in nn},flush=True)
        for a,v in zip(nm,o):
            if a.startswith('SDDP'): t=['tunet %+.4f utunet %+.4f'%(pct(v[0],ref)[0],pct(v[1],ref)[0]),[pct(v[0],ref)[0],pct(v[1],ref)[0]]]
            else: al=[round(pct(x,ref)[0],4) for x in v];t=['snitt %+.4f (se %.4f) %s'%(*pct(v.mean(0),ref),al),al]
            ut.setdefault('froe%d'%sd,{})[a]=t[1];print('froe %d %-52s %s%s'%(sd,a,t[0],'  <- referanse %.4f'%ref.mean() if a==nm[i0] else ''),flush=True)
    json.dump(ut,open('natt/ev/kas_n%d_d%d%s.json'%(n,d,os.environ.get('MERKE','')),'w'),indent=1);print('%.0f s'%(time.time()-t0))
