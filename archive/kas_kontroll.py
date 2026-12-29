"""Kontroll paa nye froe med verdi paa sluttvannet: diskret Bellman-nett mot kontinuerlige nett og tunede SDDP-er (tunet paa froe 7 MED sluttvann, start fra gammelt optimum og fra standard).
python kas_kontroll.py n "nett;nett;.." kutt.."""
from hale import *
from ev import KuttZ
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *',''))
n=int(sys.argv[1]);sy=fpsys(n,True,1);D=Dommer(sy,True);kf=sys.argv[3:];C=[KuttG(f,sy) if f.endswith('json') else KuttZ(f,sy) for f in kf];VS=sddp_v(C[0],sy);t0=time.time();G=int(os.environ.get('GEN','6'));P0=int(os.environ.get('PT','768'));PD=int(os.environ.get('PD','4096'));old=json.load(open('natt/tun_kas_n%d_K5_W52_250.json'%n))['par']
class DT:
    la=1
    @classmethod
    def run(c,pol,P=256,years=40,seed=7,LA=1): assert seed==7;return medhale(D,D.run(pol,P=P0,years=20,seed=7,my=100,LA=c.la),20,VS)
pol,nm,LA,v7=[],[],[],[];par=dict(sddp=[],nett={})      # tunede parametre lagres, saa laast_sluttest.py bruker akkurat disse
for f,c in zip(kf,C):
    for la in(1,-3):
        DT.la=la;b=max((tun(DT,c,True,gen=G,K=32,P=P0,start=s) for s in(old,None)),key=lambda r:r['verdi']);pol.append(('kutt',c,c.par([b['par'],[0,.85,1]+[0]*8])));nm.append('%s %d sv %.0f s LA%d'%(os.path.basename(f),c.it,c.sek,la));LA.append(la);v7.append(b['verdi']);par['sddp'].append(dict(fil=f,LA=la,par=b['par'],tunet7=b['verdi'],raa7=b['raa'],sek=c.sek,sveip=c.it));print('%-44s froe 7 raa %.4f tunet %.4f (%.0f s)'%(nm[-1],b['raa'],b['verdi'],time.time()-t0),flush=True)
i0=int(np.argmax(v7));DT.la=1;fs=[sorted(glob.glob(m)) for m in sys.argv[2].split(';')]
for m,f in zip(sys.argv[2].split(';'),fs):
    th=torch.stack([torch.tensor(np.load(q),device='cuda').float() for q in f]);kr=tun_nett(DT,th[:1],True,n,gen=G,K=32,P=P0);par['nett'][m]=dict(filer=f,korr=kr['par'],raa7=kr['raa'],korr7=kr['verdi']);pol+=[('nett',th),('nettk',medkorr(th,kr['par'],n))];nm+=[m,m+' +korr'];LA+=[1,1]
VP=pinn_v(sy,True,fs[0][-1]);ut={};json.dump(par,open('natt/ev/par_n%d%s.json'%(n,os.environ.get('MERKE','')),'w'),indent=1)
for sd in map(int,os.environ.get('FROE','71,73').split(',')):
    o0=D.run(pol,P=PD,years=40,seed=sd,LA=LA)
    for t,o in(('V fra SDDP',medhale(D,o0,40,VS)),('V fra PINN',medhale(D,o0,40,VP)),('uten hale',o0)):
        ref=o[i0][0];print('froe %d, %s, referanse %s %.4f'%(sd,t,nm[i0],ref.mean()))
        for a,v in zip(nm,o):
            al=[round(pct(x,ref)[0],4) for x in v];ut['%d|%s|%s'%(sd,t,a)]=al
            if t!='uten hale' or 'korr' in a or 'dbell' in a: print('   %-46s %s (se %.4f)'%(a,('tunet %+.4f utunet %+.4f'%tuple(al)) if '.json' in a or '.npz' in a else 'snitt %+.4f %s'%(np.mean(al),al),pct(v[0],ref)[1]),flush=True)
json.dump(ut,open('natt/ev/kontroll_n%d%s.json'%(n,os.environ.get('MERKE','')),'w'),indent=1);print('%.0f s'%(time.time()-t0))
