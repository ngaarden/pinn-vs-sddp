"""Kaskade: tunet SDDP (alle kuttfiler, tunet paa froe 7 fra nattens optimum og fra standardstart) mot PINN med og uten korreksjon. Nye kontrollfroe 71 og 73.  python kas_dom.py n "nettmoenster[;..]" kutt [kutt..]"""
from fp_gpuk import *
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));assert os.environ.get('FP_EKS')=='3'
n=int(sys.argv[1]);mo=sys.argv[2].split(';');sy=fpsys(n,True,1);D=Dommer(sy,True);kp=json.load(open('natt/korr_kasP.json'))['par'];pol=[];nm=[];t0=time.time()
for m in mo: th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in sorted(glob.glob(m))]);pol+=[('nett',th),('nettk',medkorr(th,kp,n))];nm+=[m,m+' +korr']
G=int(os.environ.get('GEN','8'));K,P=(48,1024) if n<=8 else (32,768);old=json.load(open(f'natt/tun_kas_n{n}_K5_W52_250.json'))['par'];R=[]
for f in sys.argv[3:]:
    c=KuttG(f,sy);r=[tun(D,c,True,gen=G,K=K,P=P,start=old)]+([tun(D,c,True,gen=G,K=K,P=P)] if os.environ.get('TO') else []);b=max(r,key=lambda q:q['verdi']);pol.append(('kutt',c,c.par([b['par'],RAA11])));nm.append('SDDP %d sv %.0f s'%(c.it,c.sek));R.append(b['verdi']);print('%s tunet froe 7: %s (%.0f s)'%(nm[-1],['%.4f'%q['verdi'] for q in r],time.time()-t0),flush=True)
i0=len(mo)*2+int(np.argmax(R));ut={}
for sd in(71,73):
    o=D.run(pol,P=4096 if n<=8 else 2048,seed=sd,LA=1);ref=o[i0][0]
    for a,v in zip(nm,o): ut.setdefault(a,[]).append(([round(pct(x,ref)[0],4) for x in v],round(pct(v.mean(0) if 'SDDP' not in a else v[0],ref)[0],4),round(pct(v.mean(0),ref)[1],4),float(ref.mean())))
print('kaskade n=%d, referanse: %s'%(n,nm[i0]))
for a,v in ut.items(): print('  %-38s froe 71 %+.4f  froe 73 %+.4f  se %.4f  alle %s'%(a,v[0][1],v[1][1],v[0][2],v[0][0]),flush=True)
json.dump(ut,open(f'natt/fp/kasdom_n{n}{os.environ.get("MERKE","")}.json','w'));print('%.0f s'%(time.time()-t0))
