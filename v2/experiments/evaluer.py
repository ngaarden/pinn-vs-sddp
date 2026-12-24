"""Felles dom: python evaluer.py froe P ut navn=fil ...   Foerste policy er referanse. Vekter fra v2/results/vekter_<ut>.json hvis den finnes, ellers beregnes de her (bare tillatt paa froe 7).
FAST=navn:v2/fil.json legger til en ferdig frosset blanding {policynavn: vekt}. LA=navn:tall overstyrer fremsynspass."""
import sys;sys.path.insert(0,'v2')
from motor import *
from blanding import *
import time
t0=time.time();sd,P,ut=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];par=[a.split('=',1) for a in sys.argv[4:]];LAo=dict((q.split(':')[0],int(q.split(':')[1])) for q in os.environ.get('LA','').split(',') if q)
gr=[];NL=lambda h:20*h+2*(h*h+h)+h+1      # parametre i nettet; med KORR=1 fylles rene nett med null-korreksjon
for n,f in par:
    p=nettpol([f],int(re.search(r'HW(\d+)',f)[1]) if (re:=__import__('re')).search(r'HW(\d+)',f) else 28);p.navn=[n];p.par=torch.nn.functional.pad(p.par,(0,(NL(p.HW)+KORR)-p.par.shape[1])).contiguous();p.LA=LAo.get(n,1)
    if gr and gr[-1].HW==p.HW and gr[-1].LA==p.LA: q=gr[-1];q.par=torch.cat([q.par,p.par]).contiguous();q.navn+=[n];q.K+=1
    else: gr.append(p)
if os.environ.get('SDDP'): gr.append(kuttpol(['SDDP'],KuttZ(os.environ['SDDP'],SY),[json.load(open('natt/ev/par_W6600.json'))['sddp']],-3))      # tunet SDDP som policy; sett VSFIL til samme fil
r=kjor(gr,sd,P=P);nv=r['navn'];VP=pinn_v(SY,True,'nett/ev/t60_w28dirv_s1.npy');h1=lambda S:hale(VS(),S,r['x']);h2=lambda S:hale(VP,S,r['x']);J=(r['cash']+h1(r['S'])).cpu().numpy();JP=(r['cash']+h2(r['S'])).cpu().numpy();G=r['G'].cpu().numpy();b=J[0].mean();res={}
def vis(n,y,y2): d=y-J[0];d2=y2-JP[0];res[n]=[100*d.mean()/b,100*d.std(ddof=1)/P**.5/b,100*d2.mean()/JP[0].mean()];print('  %-14s %+.4f (se %.4f) | PINN-hale %+.4f'%(n,*res[n]))
print('froe %d, %d baner, mot %s (%%)'%(sd,P,nv[0]))
for i,n in enumerate(nv): vis(n,J[i],JP[i])
def bl(n,w): S=torch.einsum('k,kpi->pi',torch.tensor(w,device='cuda'),r['S'].double());c=w@r['cash'].cpu().numpy()+(G.diagonal(axis1=1,axis2=2)@w-w@G@w)/2;y=c+h1(S).cpu().numpy();vis(n,y,c+h2(S).cpu().numpy());return y
v1=['s1','v0','v2','v3','v4']
if all(q in nv for q in v1): w=np.zeros(len(nv));o=np.load('mix_weights.npy');[w.__setitem__(nv.index(n),o[i]) for n,i in zip(v1,(1,0,2,3,4))];y1=bl('v1-blanding',w)
fv=V2/'results'/('vekter_%s.json'%ut)
if fv.exists(): d=json.load(open(fv));w=np.array([d.get(n,0.) for n in nv]);assert abs(w.sum()-1)<1e-6
else: assert sd==7,'vekter velges bare paa froe 7';w=qp(J.mean(1),G.mean(0));json.dump({n:float(q) for n,q in zip(nv,w) if q>0},open(fv,'w'))
print('  vekter',{n:round(float(q),3) for n,q in zip(nv,w) if q>1e-4});ym=bl('ny blanding',w)
if 'y1' in dir(): print('  ny blanding mot v1-blanding %+.4f (se %.4f), vinner paa %.1f %% av banene'%(100*(ym-y1).mean()/y1.mean(),100*(ym-y1).std(ddof=1)/P**.5/y1.mean(),100*(ym>y1).mean()))
g=G.mean(0);d=np.diag(g);print('  halv H-avstand (%):');print(np.round(50*(d+d[:,None]-2*g)/b,4)[:12,:12])
if 'SDDP' in nv:
    q=J[nv.index('SDDP')];print('  MOT TUNET SDDP (%s):'%os.environ['SDDP'])
    for n,y in [*zip(nv,J),('ny blanding',ym)]: d=y-q;print('    %-12s %+.4f (se %.4f)'%(n,100*d.mean()/q.mean(),100*d.std(ddof=1)/P**.5/q.mean()))
json.dump(dict(froe=sd,P=P,res=res),open(V2/'results'/('dom_%s_%d%s.json'%(ut,sd,'_sddp' if 'SDDP' in nv else '')),'w'),indent=1);np.savez(V2/'results'/('dom_%s_%d%s.npz'%(ut,sd,'_sddp' if 'SDDP' in nv else '')),J=J,navn=np.array(nv),mix=ym,cash=r['cash'].cpu().numpy());print('  %.0f s'%(time.time()-t0))
