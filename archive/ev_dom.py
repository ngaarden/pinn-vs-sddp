"""Sira-Kvina med vaerfaktor: PINN mot tunet SDDP. Tuning bare paa froe 7 i kalibrert modell. Kontrollfroe 71 og 73.
python ev_dom.py "nettmoenster" kutt.npz [kutt..]    GEN tuningrunder, MERKE utfil, KUNSIM=1 bare kalibrert, TLA fremsyn som proeves for SDDP"""
from ev import *
from hale import *
import re
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *',''))
assert os.environ.get('FP_EKS')=='3'
t0=time.time();sy=ev_sy();D=Dommer(sy,True);AAR=int(os.environ.get('AAR','20'));G=int(os.environ.get('GEN','12'));KT=int(os.environ.get('KT','32'));PT=int(os.environ.get('PT','256'));PD=int(os.environ.get('PD','1024'));FROE=tuple(map(int,os.environ.get('FROE','71,73').split(',')))
class DT:
    la=1
    @classmethod
    def run(c,pol,P=256,years=40,seed=7,LA=1): assert seed==7;return medhale(D,D.run(pol,P=P,years=AAR,seed=7,my=MY,LA=c.la),AAR,VS)
fs=sorted(glob.glob(sys.argv[1]));th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in fs]);geo=dict(HW=int(re.search(r'_w(\d+)',fs[0])[1]),GEO=int(os.environ.get('GEO','0')));R=[];TLA=[int(q) for q in os.environ.get('TLA','1,-3').split(',')]
BP=os.environ.get('BRUKPAR');p0=json.load(open('natt/ev/par%s.json'%BP)) if BP else None;VS=sddp_v(KuttZ(p0['fil'] if BP else sys.argv[-1],sy),sy)      # verdi paa sluttvannet, samme V for alle: SDDP sine egne kutt (siste kuttfil paa kommandolinjen)
VP=pinn_v(sy,True,fs[-1],geo['HW'])      # BRUKPAR: ferdig tunede parametre, ingen ny tuning
for f in ([] if BP else sys.argv[2:]):
    c=KuttZ(f,sy)
    for la in TLA:
        DT.la=la;r=tun(DT,c,True,gen=G,K=KT,P=PT);R.append((r['verdi'],c,r,la,f));print('%-34s sv %d %.0f s LA%+d: froe 7 raa %.4f tunet %.4f (%.0f s) %s'%(os.path.basename(f),c.it,c.sek,la,r['raa'],r['verdi'],time.time()-t0,np.round(r['par'],2).tolist()),flush=True)
if BP: c=KuttZ(p0['fil'],sy);R=[(p0['alle'][0][2],c,dict(par=p0['sddp'],raa=p0['alle'][0][3]),p0['LA'],p0['fil'])]
bv,c,r,la,bf=max(R,key=lambda q:q[0]);DT.la=1;kr=dict(par=p0['korr'],raa=p0['pinn7'][0],verdi=p0['pinn7'][1]) if BP else tun_nett(DT,th[:1],True,4,geo=geo,gen=G,K=KT,P=PT);print('PINN froe 7: raa %.4f med korreksjon %.4f %s (%.0f s)'%(kr['raa'],kr['verdi'],np.round(kr['par'],3).tolist(),time.time()-t0),flush=True)
pol=[('kutt',c,c.par([r['par'],RAA11])),('nett',th,geo),('heur',),('nettk',medkorr(th,kr['par'],4),geo)];nm=['SDDP','PINN','startregel','PINN+korr'];LAS=[la,1,1,1]
json.dump(dict(sddp=r['par'],LA=la,fil=bf,korr=kr['par'],nett=fs,alle=[(q[4],q[3],q[0],q[2]['raa']) for q in R],pinn7=[kr['raa'],kr['verdi']]),open('natt/ev/par%s.json'%os.environ.get('MERKE',''),'w'))
def vis(t,o):
    if isinstance(o,tuple): D_,o=o;oP=medhale(D_,o,AAR,VP);o=medhale(D_,o,AAR,VS);kP=[round(pct(oP[i].mean(0),oP[0][0])[0],3) for i in(1,3)]
    else: kP=None
    ref=o[0][0];s='%-32s SDDP %.4f | utunet %+.3f'%(t,ref.mean(),pct(o[0][1],ref)[0]);e=dict(test=t,sddp=float(ref.mean()),utunet=pct(o[0][1],ref)[0])
    for a,v in zip(nm[1:],o[1:]): p=pct(v.mean(0),ref);al=[round(pct(x,ref)[0],3) for x in v];e[a]=dict(snitt=p[0],se=p[1],alle=al);s+=' | %s %+.3f (se %.3f) %s'%(a,*p,al if len(v)>1 else '')
    if kP: s+=' | V fra PINN paa sluttvannet: %s'%kP;e['V_PINN']=kP
    print(s,flush=True);return e
ut=[];run=lambda D_,sd:(D_,D_.run(pol,P=PD,years=AAR,seed=sd,my=MY,LA=LAS))
KH=os.environ.get('KUNHIST')
for sd in (() if KH else FROE): ut.append(vis('kalibrert modell, froe %d'%sd,run(D,sd)))
if not os.environ.get('KUNSIM'):
    for t,e in () if KH else (('pris-sd x1,5',dict(psd=1.5)),('pris-sd x0,7',dict(psd=.7)),('tilsig -20 %',dict(tils=.8)),('tilsig +20 %',dict(tils=1.2)),('tilsig 1 mnd tidligere',dict(tf=-1/12)),('vaer-CV x2',dict(vcv=2.))): ut.append(vis('modellfeil: '+t,run(Dommer(ev_sy(**e),True),FROE[0])))
    os.environ['HISTQ']='1';DH=Dommer(sy,True);H=np.load('data_ekte/hist.npz');A=len(H['aar']);t=(np.arange(365)+.5)/365;Hq=H['Hq'];sn=normal(np.arange(365)/365);w=np.array(sy.w);v=sy.vaer['v']
    # det policyene ser: y fra observert samlet tilsig samme dag / laert normal. Vannbalansen bruker observert tilsig per magasin
    yo=np.clip(np.log(np.maximum((w[:,None,None]*Hq).sum(0),1e-3)/(w[:,None]*sn).sum(0))+v/2,-4.5*math.sqrt(v),4.5*math.sqrt(v))   # (aar, dag)
    # Kalibrert paa: tilsig 1991-2020 (normaler og vaerfaktor), pris 2013-2019. 2013-2025 overlapper altsaa kalibreringen. 2021-2025 er rent ut av utvalget
    # og kjoeres for seg, med halvfulle magasiner 1. januar 2021 for alle (ellers ville policyene startet med ulik vannstand). Rekkefoelger: 35 (hele tilsigsarkivet) og 5 (bare 2021-2025)
    def historie(a0,NA,innen,felt):
        i0=list(H['aar']).index(a0);T=NA*365;j0=(a0-2013)*365;assert H['dato'][j0]=='%d-01-01'%a0 and H['dato'][j0+T-1]=='%d-12-31'%(a0+NA-1);lv=H['lv'][j0:j0+T];rk=[[i0+(o+q)%NA for q in range(NA)] for o in range(NA)] if innen else [[(i0+o+q)%A for q in range(NA)] for o in range(A)]
        Y=np.stack([yo[r_].reshape(-1) for r_ in rk],1);Bz=np.stack([np.concatenate([Hq[:,a]-sn*np.exp(yo[a]-v/2) for a in r_],1) for r_ in rk],-1)
        x=torch.tensor(H['x'][j0:j0+T],dtype=torch.float32,device='cuda');Y=torch.tensor(Y,dtype=torch.float32,device='cuda');Bz=torch.tensor(Bz,dtype=torch.float32,device='cuda');P=len(rk);kum=torch.tensor([sum(sy.hk[i:]) for i in range(4)],device='cuda',dtype=torch.float64)*torch.tensor(sy.C,device='cuda',dtype=torch.float64);ho=[]
        for a,p,la_ in zip(nm,pol,LAS):
            K=len(p[2]) if p[0]=='kutt' else 1 if p[0]=='heur' else len(p[1]);S=torch.full((K*P,4),.5,device='cuda');Dd=torch.zeros(K*P,device='cuda',dtype=torch.float64);F=Dd.clone();acc=torch.zeros(NA,K*P,device='cuda',dtype=torch.float64);kj=DH.kjerne(**(p[2] if p[0] in('nett','nettk') else {}))
            for j in range(T):
                X=torch.cat([x[j].expand(P,-1),Y[j,:,None]],1).repeat(K,1).contiguous();Z=torch.zeros(1,7,P,device='cuda');Z[0,3:]=Bz[:,j];Dd.zero_()
                if p[0]=='kutt': kj('simK',K*P,la_,K,P,j,1,MY,1,p[2].shape[1],p[2],*c.arr,c.K,c.W,c.J,Z,S,X,Dd,F)
                elif p[0]=='heur': kj('simK',K*P,la_,K,P,j,1,MY,2,0,Z,None,None,None,None,None,0,0,0,Z,S,X,Dd,F)
                else: kj('simK',K*P,la_,K,P,j,1,MY,0 if p[0]=='nett' else 3,p[1].shape[1],p[1],None,None,None,None,None,0,0,0,Z,S,X,Dd,F)
                acc[j//365]+=Dd*(lv[j]*math.exp(sy.rho*j/MY))
                if j%200==199: Brems.pust()
            # vannet som er igjen: endring i magasin fra start, verdsatt med kuttenes V (samme for alle)
            xs_=X;acc[-1]+=(VS(xs_,S)-VS(xs_,torch.full_like(S,.5))).double()*lv[-1];ho.append((acc*5559.2958*1e3/1e6).view(NA,K,P))
        ref=ho[0][:,0];hu={}
        for a,v_ in zip(nm,ho):
            s=v_.sum(0);d=100*(s/ref.sum(0)-1);d2=100*(v_[7:].sum(0)/ref[7:].sum(0)-1) if NA==13 else d;hu[a]=dict(ekte=[round(float(q),3) for q in d[:,0]],ekte_2020_25=[round(float(q),3) for q in d2[:,0]],snitt=float(d.mean()),min=float(d.mean(0).min()),maks=float(d.mean(0).max()),MEUR=float(s[:,0].mean()/NA));print('HISTORIE %-36s %-11s %.1f mill. euro/aar, mot SDDP %+.3f %% %s | %d rekkefoelger %+.3f %% (%+.2f til %+.2f)'%(felt,a,hu[a]['MEUR'],d[:,0].mean(),hu[a]['ekte'],P,hu[a]['snitt'],hu[a]['min'],hu[a]['maks']),flush=True)
        return hu
    ut.append(historie(2013,13,False,'2013-25 (overlapper kalibreringen)'));ut.append(historie(2021,5,True,'2021-25 (ut av utvalget)'))
json.dump(ut,open('natt/ev/domH%s.json'%os.environ.get('MERKE',''),'w'),indent=1);print('%.0f s'%(time.time()-t0))
