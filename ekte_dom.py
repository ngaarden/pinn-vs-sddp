"""Sira-Kvina: PINN mot tunet SDDP. (a) kalibrert modell, (b) forstyrret modell, (c) ekte historie 2013-2025 (NO2-pris og NVE-tilsig). Dagssteg. Begge laert bare paa den kalibrerte modellen; SDDP tunet paa froe 7 i den kalibrerte modellen.
python ekte_dom.py "nettmoenster" kutt [kutt..]"""
from ekte import *
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *',''))
assert os.environ.get('FP_EKS')=='3'  # SDDP skal ha samme forlengelse av prisgitteret som i piloten
t0=time.time();sy=ekte_sy();D=Dommer(sy,True);_r=D.run
def run(pol,P=1024,years=40,seed=7,LA=1,D_=None): return (D_ or D).__class__.run(D_ or D,pol,P=P,years=AAR,seed=seed,my=MY,LA=LA)
AAR=int(os.environ.get('AAR','20'))
class DT:                                   # samme grensesnitt som Dommer for tuning
    run=staticmethod(lambda pol,P=256,years=40,seed=7,LA=1:run(pol,P,years,seed,1))
G=int(os.environ.get('GEN','5'));fs=sorted(glob.glob(sys.argv[1]));th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in fs]);HW=int(os.environ.get('WID','28'));geo=dict(HW=HW)
R=[]
for f in sys.argv[2:]:
    c=KuttG(f,sy);r=tun(DT,c,True,gen=G,K=32,P=256);R.append((r['verdi'],c,r));print('%s sv %d %.0f s: raa %.4f tunet %.4f (%.0f s)'%(f,c.it,c.sek,r['raa'],r['verdi'],time.time()-t0),flush=True)
_,c,r=max(R,key=lambda q:q[0]);pol=[('kutt',c,c.par([r['par'],RAA11])),('nett',th,geo),('heur',)];nm=['SDDP','PINN','startregel']
if not os.environ.get('UTENK'): kr=tun_nett(DT,th[:1],True,4,geo=geo,gen=G,K=32,P=256);pol.append(('nettk',medkorr(th,kr['par'],4),geo));nm.append('PINN+korr')
json.dump(dict(sddp=r['par'],fil=[f for f in sys.argv[2:]][[q[1] is c for q in R].index(True)],korr=kr['par'] if 'PINN+korr' in nm else None,nett=fs),open('natt/fp/ekte_par%s.json'%os.environ.get('MERKE',''),'w'))
def vis(t,o):
    ref=o[0][0];s='%-34s SDDP %.4f | utunet %+.3f'%(t,ref.mean(),pct(o[0][1],ref)[0])
    for a,v in zip(nm[1:],o[1:]): p=pct(v.mean(0),ref);s+=' | %s %+.3f (se %.3f) %s'%(a,*p,[round(pct(x,ref)[0],2) for x in v] if len(v)>1 else '')
    print(s,flush=True);return s
ut=[]
for sd in(71,73): ut.append(vis('kalibrert modell, froe %d'%sd,run(pol,1024,seed=sd)))
if os.environ.get('KUNSIM'): print('%.0f s'%(time.time()-t0));sys.exit()
fa=lambda k:[[a,s*k,m,p,z] for a,s,m,p,z in sy.fac];W=np.array(sy.w)
for t,e in(('pris-sd x1,5',dict(fac=fa(1.5))),('pris-sd x0,7',dict(fac=fa(.7))),('tilsig -20 %',dict(w=(.8*W).tolist())),('tilsig +20 %',dict(w=(1.2*W).tolist())),('tilsig 1 mnd tidligere',dict(peak=[(p-1/12)%1 for p in sy.peak])),('tilsigsstoey x2',dict(nu=(2*np.array(sy.nu)).tolist()))): ut.append(vis('modellfeil: '+t,run(pol,1024,seed=71,D_=Dommer(ekte_sy(**e),True))))
# (c) historie
os.environ['HISTQ']='1';DH=Dommer(sy,True);H=np.load('data_ekte/hist.npz');T=13*365;x=torch.tensor(H['x'][:T],dtype=torch.float32,device='cuda');lv=H['lv'][:T];A=len(H['aar']);i13=list(H['aar']).index(2013);t=(np.arange(365)+.5)/365;Hq=H['Hq'];sn=np.stack([1+a*np.cos(2*np.pi*(t-p)) for a,p in zip(sy.amp,sy.peak)])
B=np.stack([np.concatenate([Hq[:,(i13+o+y)%A]-sn for y in range(13)],1) for o in range(A)],-1);B=torch.tensor(B,dtype=torch.float32,device='cuda')      # (n,T,P): bane 0 = ekte par av pris og tilsig
P=A;kum=torch.tensor([sum(sy.hk[i:]) for i in range(4)],device='cuda',dtype=torch.float64)*torch.tensor(sy.C,device='cuda',dtype=torch.float64);ho=[]
for a,p in zip(nm,pol):
    K=len(p[2]) if p[0]=='kutt' else 1 if p[0]=='heur' else len(p[1]);S=torch.full((K*P,4),.5,device='cuda');Dd=torch.zeros(K*P,device='cuda',dtype=torch.float64);F=Dd.clone();tot=np.zeros((13,K*P));acc=torch.zeros(13,K*P,device='cuda',dtype=torch.float64);kj=DH.kjerne(**(p[2] if p[0] in('nett','nettk') else {}))
    for j in range(T):
        X=x[j].expand(K*P,-1).contiguous();Z=torch.zeros(1,6,P,device='cuda');Z[0,2:]=B[:,j];Dd.zero_()
        if p[0]=='kutt': q=c.arr;kj('simK',K*P,1,K,P,j,1,MY,1,p[2].shape[1],p[2],*q,c.K,c.W,c.J,Z,S,X,Dd,F)
        elif p[0]=='heur': kj('simK',K*P,1,K,P,j,1,MY,2,0,Z,None,None,None,None,None,0,0,0,Z,S,X,Dd,F)
        else: kj('simK',K*P,1,K,P,j,1,MY,0 if p[0]=='nett' else 3,p[1].shape[1],p[1],None,None,None,None,None,0,0,0,Z,S,X,Dd,F)
        acc[j//365]+=Dd*(lv[j]*math.exp(sy.rho*j/MY))
    acc[-1]+=(S.double()*kum).sum(1)*lv[-1];ho.append((acc*5559.2958*1e3/1e6).view(13,K,P))                 # mill. euro (E_GWh * 1000 MWh * EUR/MWh)
print('historie ferdig %.0f s'%(time.time()-t0));ref=ho[0][:,0]
for a,v in zip(nm,ho):
    s=v.sum(0);d=100*(s/ref.sum(0)-1);print('HISTORIE 2013-25 %-11s ekte bane: %.0f mill. euro/aar, mot SDDP %+.3f %% %s | snitt over %d tilsigsrekkefoelger %+.3f %% (min %+.2f maks %+.2f)'%(a,s[:,0].mean()/13,d[:,0].mean(),[round(float(q),2) for q in d[:,0]],P,d.mean(),d.mean(0).min(),d.mean(0).max()),flush=True)
d=ho[1].mean(1)-ref;print('PINN minus SDDP per aar, ekte bane (%):',{2013+y:round(float(100*d[y,0]/ref[y,0]),2) for y in range(13)});print('snittpris per aar:',{2013+y:round(float(H['p'][y*365:(y+1)*365].mean()),0) for y in range(13)});print('%.0f s'%(time.time()-t0))
np.savez('natt/fp/ekte_hist%s.npz'%os.environ.get('MERKE',''),**{a.replace('+','_'):v.cpu().numpy() for a,v in zip(nm,ho)});json.dump(ut,open('natt/fp/ekte_dom%s.json'%os.environ.get('MERKE',''),'w'))
