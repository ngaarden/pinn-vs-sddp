"""Tuner SDDP-kutt for kaskade paa froe 7, samme CEM som v1 (ev_kas.py dom: GEN=8, KT=32, PT=256, start fra v1 sitt gamle optimum). En kuttfil og ett fremsyn per kall, resultatet legges til i parfila.
python v2/experiments/tun_kas_sddp.py n d kutt.npz LA halekutt.npz parfil"""
import sys;sys.path.insert(0,'v2')
import plattform
from ev import *
from hale import *
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'))
n,d,f,la,hf,pf=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),sys.argv[5],sys.argv[6];t0=time.time();sy=fpsys(n,True,d);D=Dommer(sy,True);c=KuttZ(f,sy);VS=sddp_v(KuttZ(hf,sy),sy);p=json.load(open(pf)) if os.path.exists(pf) else dict(sddp=[],nett={})
SP=os.environ.get('STARTPAR');st=max((q for q in json.load(open(SP))['sddp']),key=lambda q:q['tunet7'])['par'] if SP else p['sddp'][-1]['par'] if p['sddp'] else json.load(open('natt/tun_kas_n%d_K5_W52_250.json'%n))['par']
class DT:
    @classmethod
    def run(c_,pol,P=256,years=40,seed=7,LA=1): assert seed==7;return medhale(D,D.run(pol,P=256,years=20,seed=7,my=100,LA=la),20,VS)
r=tun(DT,c,True,gen=int(os.environ.get('GEN','8')),K=32,P=int(os.environ.get('PT','256')),start=st,log=True);p['sddp'].append(dict(fil=f,LA=la,par=r['par'],tunet7=r['verdi'],raa7=r['raa'],sek=c.sek,sveip=c.it));json.dump(p,open(pf,'w'),indent=1);print('%s LA%d %.0f s %d sveip: froe 7 raa %.4f tunet %.4f (%.0f s)'%(os.path.basename(f),la,c.sek,c.it,r['raa'],r['verdi'],time.time()-t0),flush=True)
