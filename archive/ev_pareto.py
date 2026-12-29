"""Kvalitet mot tid paa Sira-Kvina: hver SDDP-mellomlagring tunes paa froe 7 og doemmes paa 71/73 mot beste SDDP, sammen med PINN-gruppene. Samme sluttverdi (siste kuttfil) for alle.
python ev_pareto.py "nett;nett" kutt.. (den siste er referansen for sluttverdi)"""
from ev import *
from hale import *
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'))
assert os.environ.get('FP_EKS')=='3'
t0=time.time();sy=ev_sy();D=Dommer(sy,True);kf=sys.argv[2:];C=[KuttZ(f,sy) for f in kf];VS=sddp_v(C[-1],sy);G=int(os.environ.get('GEN','8'));AAR=20;pol,nm,LA,ut=[],[],[],{}
class DT:
    la=1
    @classmethod
    def run(c,pol,P=256,years=40,seed=7,LA=1): assert seed==7;return medhale(D,D.run(pol,P=256,years=AAR,seed=7,my=MY,LA=c.la),AAR,VS)
st=json.load(open('natt/ev/par%s.json'%os.environ['STARTPAR']));LAF=st['LA'];s0=st['sddp']
for f,c in zip(kf,C): DT.la=LAF;b=tun(DT,c,True,gen=G,K=32,P=256,start=s0);pol.append(('kutt',c,c.par([b['par']])));nm.append('SDDP %s %d sv %.0f s'%(os.path.basename(f)[:-4],c.it,c.sek));LA.append(LAF);ut[nm[-1]]=dict(sek=c.sek,froe7=b['verdi'],raa7=b['raa'],par=b['par'],V0=c.bound);print('%-36s froe 7 raa %.4f tunet %.4f V0 %.4f (%.0f s)'%(nm[-1],b['raa'],b['verdi'],c.bound,time.time()-t0),flush=True)
for m in sys.argv[1].split(';'): pol.append(('nett',torch.stack([torch.tensor(np.load(q),device='cuda').float() for q in sorted(glob.glob(m))]),dict(HW=28,GEO=0)));nm.append(m);LA.append(1)
i0=max(range(len(kf)),key=lambda i:ut[nm[i]]['froe7']);print('referanse:',nm[i0])
for sd in(71,73):
    o=medhale(D,D.run(pol,P=1024,years=AAR,seed=sd,my=MY,LA=LA),AAR,VS);ref=o[i0][0]
    for a,v in zip(nm,o): p=pct(v.mean(0),ref);al=[round(pct(x,ref)[0],4) for x in v];ut.setdefault(a,{})['froe%d'%sd]=al;print('froe %d %-42s %+.4f (se %.4f) %s'%(sd,a,*p,al if len(al)>1 else ''),flush=True)
json.dump(ut,open('natt/ev/pareto_ev.json','w'),indent=1);print('%.0f s'%(time.time()-t0))
