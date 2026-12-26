"""Steg 1: robusthet for v2-nettene paa Sira-Kvina mot tunet Y13200. Ingen tuning her: SDDP-parametre og LA leses fra v1 (natt/ev/par_Y13200.json, tunet paa froe 7).
Samme seks modellfeil og samme historie som ev_dom.py i v1. python v2/experiments/robust.py [baner]
Kjernen er v1 sin fp_sim.cu; eneste endring er at alle nett faar lest E-korreksjonen (176 koeffisienter, null for nett uten E). SDDP-stien er uendret."""
import sys,os;sys.path.insert(0,'v2');os.environ['KORR']='1'
from motor import *
V1=ROT.parent/'pinn_vs_sddp'
class KildeE:
    """bare E, uten opptaket av (u,b,U) i motor.Kilde"""
    def __truediv__(s,n): return s if n=='fp_sim.cu' else ROT/n
    def read_text(s): q=(ROT/'fp_sim.cu').read_text();i=q.index('FN void heur_(');q=q[:i]+KORRKODE+q[i:];i=q.index('FN void verdi_(');return q[:i]+q[i:].replace('net_(','netk_(')
gpu.HER=KildeE();PD=int(sys.argv[1]) if len(sys.argv)>1 else 1024;AAR=20;t0=time.time();FROE=tuple(int(q) for q in os.environ.get('FROE','89,97').split(','));ME=os.environ.get('MERKE','')
p0=json.load(open(V1/'natt/ev/par_Y13200.json'));c=KuttZ(str(V1/p0['fil']),SY);VS=sddp_v(c,SY);VP=pinn_v(SY,True,'nett/ev/t60_w28dirv_s1.npy');la=p0['LA']
if os.environ.get('SDDPPAR'): p0['sddp']=max(json.load(open(os.environ['SDDPPAR']))['sddp'],key=lambda a:a['tunet7'])['par']   # sterkere tuning (tun_sddp_mag.py)
NL=lambda h:20*h+2*(h*h+h)+h+1
def nett(filer,HW): return ('nett',torch.stack([torch.nn.functional.pad(q,(0,NL(HW)+KORR-len(q))) for q in (torch.tensor(np.load(f),device='cuda').float() for f in filer)]).contiguous(),dict(HW=HW))
C='v2/checkpoints/';pol=[('kutt',c,torch.cat([c.par([p0['sddp']]),c.par([[0,.85,1]+[0]*8])])),nett(['nett/ev/t60_w28dirv_s%d.npy'%i for i in range(5)],28),nett(['v2/nett/v2S_w28_s%d.npy'%i for i in range(5)],28),nett([C+'v3_W%d_HW56.npy'%i for i in (1,2,3)]+[C+'v3_eW%d_HW56.npy'%i for i in (1,2,3)],56)]
nm=[['SDDP','SDDP utunet'],['v1 s%d'%i for i in range(5)],['v2 S%d'%i for i in range(5)],['W1','W2','W3','eW1','eW2','eW3']];LAS=[la,1,1,1];ut=dict(sddp=dict(fil=p0['fil'],sek=c.sek,LA=la),baner=PD,sim=[],hist=[]);raa={}
print('SDDP %s %.0f s, LA %d, %d baner'%(p0['fil'],c.sek,la,PD),flush=True)
def sim(t,D,froe):
    e=dict(test=t,froe={});dl=[]
    for sd in froe:
        o0=D.run(pol,P=PD,years=AAR,seed=sd,my=365,LA=LAS);oP=medhale(D,o0,AAR,VP);o=medhale(D,o0,AAR,VS);ref=o[0][0];rP=oP[0][0];r={}
        for N,v,vP in zip(nm,o,oP):
            for a,x,y in zip(N,v,vP): r[a]=[*pct(x,ref),pct(y,rP)[0]];raa['%s|%d|%s'%(t,sd,a)]=(x-ref).cpu().numpy()/float(ref.mean())*100
        e['froe'][sd]=dict(sddp=float(ref.mean()),res=r);dl.append(r)
    e['samlet']={a:[float(np.mean([q[a][0] for q in dl])),float(np.sqrt(sum(q[a][1]**2 for q in dl))/len(dl)),float(np.mean([q[a][2] for q in dl]))] for a in dl[0]};ut['sim'].append(e);s=e['samlet'];v1=[s['v1 s%d'%i][0] for i in range(5)];v2=[s['v2 S%d'%i][0] for i in range(5)]
    print('%-24s utunet %+.3f | v1 snitt %+.3f %s | v2 smale %+.3f %s | '%(t,s['SDDP utunet'][0],np.mean(v1),np.round(v1,3),np.mean(v2),np.round(v2,3))+' '.join('%s %+.4f (se %.4f, PINN-hale %+.4f)'%(a,*s[a]) for a in nm[3])+' (%.0f s)'%(time.time()-t0),flush=True)
sim('kalibrert',Dommer(SY,True),FROE)
if os.environ.get('KUNKAL'): json.dump(ut,open('v2/results/robust%s.json'%ME,'w'),indent=1);np.savez_compressed('v2/results/robust_baner%s.npz'%ME,**{k:v.astype('f4') for k,v in raa.items()});sys.exit()
for t,e in (('pris-sd x1,5',dict(psd=1.5)),('pris-sd x0,7',dict(psd=.7)),('tilsig -20 %',dict(tils=.8)),('tilsig +20 %',dict(tils=1.2)),('tilsig 1 mnd tidligere',dict(tf=-1/12)),('vaer-CV x2',dict(vcv=2.))): sim(t,Dommer(ev_sy(**e),True),FROE)
# historie: som i ev_dom.py (samme data, samme startvann, samme verdsetting av restvannet)
os.environ['HISTQ']='1';DH=Dommer(SY,True);H=np.load('data_ekte/hist.npz');A=len(H['aar']);Hq=H['Hq'];sn=normal(np.arange(365)/365);w=np.array(SY.w);v_=SY.vaer['v'];yo=np.clip(np.log(np.maximum((w[:,None,None]*Hq).sum(0),1e-3)/(w[:,None]*sn).sum(0))+v_/2,-4.5*math.sqrt(v_),4.5*math.sqrt(v_))
def historie(a0,NA,innen,felt):
    i0=list(H['aar']).index(a0);T=NA*365;j0=(a0-2013)*365;assert H['dato'][j0]=='%d-01-01'%a0 and H['dato'][j0+T-1]=='%d-12-31'%(a0+NA-1);lv=H['lv'][j0:j0+T];rk=[[i0+(o+q)%NA for q in range(NA)] for o in range(NA)] if innen else [[(i0+o+q)%A for q in range(NA)] for o in range(A)]
    Y=np.stack([yo[r_].reshape(-1) for r_ in rk],1);Bz=np.stack([np.concatenate([Hq[:,a]-sn*np.exp(yo[a]-v_/2) for a in r_],1) for r_ in rk],-1);x=torch.tensor(H['x'][j0:j0+T],dtype=torch.float32,device='cuda');Y,Bz=(torch.tensor(q,dtype=torch.float32,device='cuda') for q in (Y,Bz));P=len(rk);ho=[]
    for N,p,l_ in zip(nm,pol,LAS):
        kutt=p[0]=='kutt';th=p[2] if kutt else p[1];K=len(th);S=torch.full((K*P,4),.5,device='cuda');Dd=torch.zeros(K*P,device='cuda',dtype=torch.float64);F=Dd.clone();acc=torch.zeros(NA,K*P,device='cuda',dtype=torch.float64);kj=DH.kjerne(**({} if kutt else p[2]))
        for j in range(T):
            X=torch.cat([x[j].expand(P,-1),Y[j,:,None]],1).repeat(K,1).contiguous();Z=torch.zeros(1,7,P,device='cuda');Z[0,3:]=Bz[:,j];Dd.zero_()
            kj('simK',K*P,l_,K,P,j,1,365,int(kutt),th.shape[1],th,*(c.arr if kutt else [None]*5),*((c.K,c.W,c.J) if kutt else (0,0,0)),Z,S,X,Dd,F);acc[j//365]+=Dd*(lv[j]*math.exp(SY.rho*j/365))
        acc[-1]+=(VS(X,S)-VS(X,torch.full_like(S,.5))).double()*lv[-1];ho.append((acc*5559.2958*1e3/1e6).view(NA,K,P).cpu().numpy())
    ref=ho[0][:,0];hu={}
    for N,q in zip(nm,ho):
        for k,a in enumerate(N):
            y=q[:,k];d=100*(y.sum(0)/ref.sum(0)-1);da=y[:,0]-ref[:,0]      # aarlige forskjeller i den ene ekte rekkefoelgen, mill. euro
            hu[a]=dict(ekte=float(d[0]),snitt=float(d.mean()),min=float(d.min()),maks=float(d.max()),andel_pos=float((d>0).mean()),MEUR=float(y[:,0].mean()),aar=da.round(3).tolist(),ki_aar=float(100*__import__('scipy.stats').stats.t.ppf(.975,NA-1)*da.std(ddof=1)/NA**.5/ref[:,0].mean()))
            print('HISTORIE %-12s %-12s %.1f mill. euro/aar | ekte %+.3f %% (KI95 over aar +-%.3f) | %d rekkefoelger %+.3f (%+.2f til %+.2f), positiv i %.0f %%'%(felt,a,hu[a]['MEUR'],hu[a]['ekte'],hu[a]['ki_aar'],P,hu[a]['snitt'],hu[a]['min'],hu[a]['maks'],100*hu[a]['andel_pos']),flush=True)
    ut['hist'].append(dict(periode=felt,sddp_MEUR=float(ref[:,0].mean()),res=hu))
historie(2013,13,False,'2013-25');historie(2021,5,True,'2021-25')
json.dump(ut,open('v2/results/robust%s.json'%ME,'w'),indent=1);np.savez_compressed('v2/results/robust_baner%s.npz'%ME,**{k:v.astype('f4') for k,v in raa.items()});print('%.0f s'%(time.time()-t0))
