"""Kontroll paa froe 71/73: n=16 med d faktorer, tunet SDDP (parametre fra ev_kas dom) mot nett. python direkte_16_kontroll.py d kutt "nett;nett" """
from ev import *
from hale import *
d=int(sys.argv[1]);sy=fpsys(16,True,d);D=Dommer(sy,True);c=KuttZ(sys.argv[2],sy);j=json.load(open('natt/ev/kas_n16_d%d.json'%d));ps=[v['par'] for k,v in j.items() if os.path.basename(sys.argv[2])[:-4] in k and isinstance(v,dict) and 'par' in v][0];VS=sddp_v(c,sy);m=sys.argv[3].split(';')
T=[torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in sorted(glob.glob(q))]) for q in m];kr=j['nett/evk/b_n16_d%d_t60_w28_s*.npy'%d]['par'];exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *','from gpuk import *' if 0 else ''))
pol=[('kutt',c,c.par([ps]))]+[('nett',t) for t in T]+[('nettk',medkorr(t,kr,16)) for t in T];nm=['SDDP']+m+[q+' +korr' for q in m]
for sd in(71,73):
    o=medhale(D,D.run(pol,P=1024,years=40,seed=sd,my=100,LA=[1]*len(pol)),40,VS)
    for a,v in zip(nm[1:],o[1:]): print('froe %d %-50s %+.4f %% (se %.4f) %s'%(sd,a,*pct(v.mean(0),o[0][0]),[round(pct(x,o[0][0])[0],4) for x in v]),flush=True)
print('FERDIG')
