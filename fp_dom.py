"""Dom paa n=4: PINN (hver d) mot tunet flerfaktor-SDDP og mot forenklet PINN. Tuning paa froe 7, kontroll paa 53 og 59. python fp_dom.py par|kas d [niv;niv..]"""
from fp_gpuk import *
import re
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'))
exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *',''))
kn,d=sys.argv[1],int(sys.argv[2]);k=kn=='kas';n=4;sy=fpsys(n,k,d);D=Dommer(sy,k);last=lambda f:torch.tensor(np.load(f),device='cuda').float();seeds=(53,59);RA=[0,.85,1]+[0]*8 if k else [0,1,0,0,0,0,.85];OLD=json.load(open(f'natt/tun_{kn}_n4_K5_W52_250.json'))['par']
t0=time.time();pol=[];nm=[]
for sek in((10,20) if k else(5,10)): pol.append(('nett',torch.stack([last(f'nett/fp/{kn}4_d{d}_t{sek}_s{s}.npy') for s in(0,1,2)])));nm.append('PINN %ds'%sek)
kp=json.load(open('natt/korr_kasP.json' if k else 'natt/korr_par4.json'))['par']
for i in(0,1): pol.append(('nettk',medkorr(pol[i][1],kp,n)));nm.append(nm[i]+' korr')
f=f'nett/fp/{kn}4_d{d}_samlet.npy'
if os.path.exists(f):                    # enfaktornett som bare ser summen av fellesfaktorene
    th=last(f);W0=th[:28*17].view(28,17);sk=[1.]+[sy.sd[0]/q for q in sy.sd[1:]];v=[pc+(pz if k else 0) for *_,pc,pz in sy.fac];pol.append(('nett',torch.cat([torch.cat([W0[:,:4]]+[W0[:,4:5]*a/b for a,b in zip(v,sk)]+[W0[:,5:]],1).reshape(-1),th[28*17:]])[None]));nm.append('PINN samlet faktor')
R=[]
for niv in (sys.argv[3].split(';') if len(sys.argv)>3 else []):
    fs=sorted(glob.glob(f'kutt/fp/{kn}_n4_d{d}_{niv}_*.json'),key=lambda q:KuttG(q,sy).it)
    if not fs: continue
    ku=KuttG(fs[-1],sy);r=tun(D,ku,k,gen=4,K=32,start=OLD);
    for q in fs: c=KuttG(q,sy);pol.append(('kutt',c,c.par([r['par'],RA])));nm.append('SDDP %s sv%d %.0fs'%(niv,c.it,c.sek))
B={}
for sd in seeds:
    o=D.run(pol,P=2048,seed=sd,LA=1);i0=next((i for i in range(len(nm)-1,-1,-1) if nm[i].startswith('SDDP')),0)
    sid=[i for i,x in enumerate(nm) if x.startswith('SDDP')];ref=o[max(sid,key=lambda i:float(o[i][0].mean()))][0] if sid else o[1].mean(0)
    for a,v in zip(nm,o): B.setdefault(a,[]).append([pct(x,ref)[0] for x in v]+[pct(v[0],ref)[1]])
    print(kn,'d=%d froe %d referanse %.4f (%s)'%(d,sd,ref.mean(),nm[max(sid,key=lambda i:float(o[i][0].mean()))] if sid else 'PINN snitt'))
for a,v in B.items(): v=np.array(v).mean(0);print('  %-26s %s  se %.4f'%(a,('snitt %+.4f  alle %s'%(v[:-1].mean(),np.round(v[:-1],3))) if a.startswith('PINN') else 'tunet %+.4f  utunet %+.4f'%(v[0],v[1]),v[-1]))
json.dump(dict(kn=kn,d=d,B=B),open(f'natt/fp/dom_{kn}_d{d}.json','w'));print('  %.0f s'%(time.time()-t0))
