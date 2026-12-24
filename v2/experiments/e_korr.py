"""E: analytiske korreksjoner av vannverdien (integrerbar). KORR=1 HW=.. python e_korr.py nett ut runder  -> prøver delsett av basisen, kryssvalidert, og maaler dem paa froe 7"""
import sys;sys.path.insert(0,'v2')
import os;os.environ['KORR']='1'
from adjungert import *
import time
fil,ut,RU=sys.argv[1],sys.argv[2],int(sys.argv[3]);n0=torch.tensor(np.load(fil),device='cuda').float();RATE=20.035/12.64;SA=int(os.environ.get('SA','0'));KAP=float(os.environ.get('KAP','.97'));t0=time.time();gen=torch.Generator('cuda').manual_seed(5+SA)
par=lambda c:torch.cat([n0,c.float()]).contiguous()
def J(cs,seed,P=1024,years=10): r=kjor([Pol(['q']*len(cs),0,torch.stack([par(c) for c in cs]).contiguous(),HW_)],seed,P=P,years=years,gram=False);return r['cash']+hale(VS(),r['S'],r['x'],years)
ix=lambda ms,js:torch.tensor([m*22+j for m in ms for j in js],device='cuda');al=range(22)
SETT={'b4 (v1-ideen)':ix([0],[7]),'a,b,c':ix([0],range(12)),'kryss 3-4':ix([0],[13]),'kanter':ix([0],range(14,22)),'sesong':ix(range(5),range(12)),'pris+tilsig':ix([0,5,6,7],range(12)),'bare mag. 3-4':ix(range(8),[2,3,6,7,10,11,13,16,17,20,21]),'alle 176':ix(range(8),al)}
c=torch.zeros(176,device='cuda').double()
if os.environ.get('GRADTEST'):      # adjungert gradient mot parede simuleringer: dJ/dc_k for noen koeffisienter
    b=baner(par(c),41000,P=1024,years=11,M=3,S0=torch.full((1024,4),.5,device='cuda'));g=flersteg(b,1.);T=10*365;w=(BETA**torch.arange(T,device='cuda',dtype=torch.double))/365;gr=torch.zeros(1024,176,device='cuda',dtype=torch.double);jd=torch.arange(T,device='cuda')%365
    for t in range(0,T,8):
        m=min(8,T-t);x=b['x'][t:t+m].reshape(-1,3);S=b['S'][t:t+m].reshape(-1,4);u=dict(jd=jd[t:t+m].repeat_interleave(1024).int(),x=x.contiguous(),S=S.contiguous());M=metrikk(par(c),u,1e-3);xc=x.clamp(-XM,XM);Jk=u['K']@jac_korr(u['jd'],x,S)+.5*jac_korr(u['jd']+1,xc*(1-AK/365),u['Sa']);gr+=(torch.einsum('nik,nij,nj->nk',Jk,M,g[t:t+m].reshape(-1,4)).view(m,1024,176).double()*w[t:t+m,None,None]).sum(0)
    ks=[3,7,2,6,13,0*22+18,22+3,5*22+3];h=[float(5e-4/math.sqrt(float(1)))*float(CC[{3:3,7:3,2:2,6:2,13:3,18:0,25:3,113:3}[k]]) for k in ks];cs=[]
    for k,e in zip(ks,h):
        for s in(1,-1): q=c.clone();q[k]=s*e;cs.append(q)
    y=J(cs,9400,2048);print('koeff | adjungert dJ/dc (se) | simulert (se)')
    for a,(k,e) in enumerate(zip(ks,h)): d=(y[2*a]-y[2*a+1])/(2*e);print('  %3d  %+.4f (%.4f)  %+.4f (%.4f)'%(k,float(gr[:,k].mean()),float(gr[:,k].std()/32),float(d.mean()),float(d.std()/2048**.5)))
    print('%.0f s'%(time.time()-t0));sys.exit()
res={}
for ru in range(RU):
    b=baner(par(c),42000+100*SA+ru,P=1024,years=6,M=3);g=flersteg(b,KAP);Q=[]
    for s in (slice(0,512),slice(512,1024)): q={k:(v[:,s] if torch.is_tensor(v) else v) for k,v in b.items()};q['P']=512;u=utvalg(q,g[:,s].contiguous(),400000,gen);Q.append(normal_korr(u,metrikk(par(c),u)))
    A,r=[(p+q)/2 for p,q in zip(*Q)];kand=[];ut_=[]
    for n,i in (SETT.items() if ru==0 else [('alle 176',SETT['alle 176'])]):
        bst=(-9,None)
        for lam in (1e-5,1e-4,1e-3,1e-2,1e-1):
            v=0
            for (A1,r1),(A2,r2) in ((Q[0],Q[1]),(Q[1],Q[0])):
                d=loes_gn(A1[i][:,i],r1[i],lam);v+=-9 if d is None else 50*float(r2[i]@d-.5*d@A2[i][:,i]@d)/RATE
            bst=max(bst,(v,lam))
        d=torch.zeros_like(c);q=loes_gn(A[i][:,i],r[i],bst[1]);d[i]=q;kand+=[(n,a,c+a*d) for a in (.15,.4,.8)];ut_.append((n,bst))
    y=J([c]+[k[2] for k in kand],9500+100*SA+ru,512);dv=y-y[0];m=100*dv.mean(1)/y[0].mean();se=100*dv.std(1)/512**.5/y[0].mean();best={}
    for a,(n,al_,cc) in enumerate(kand): best[n]=max(best.get(n,(-9,)),(float(m[a+1]),float(se[a+1]),al_,a))
    for n,(v,l) in ut_: print('runde %d %-14s kv-gevinst %+.4f (lam %.0e) | simulert %+.4f (se %.4f) a %.2f'%(ru,n,v,l,*best[n][:3]),flush=True)
    if ru==0: res={n:kand[q[3]][2] for n,q in best.items() if q[0]>0}
    q=best['alle 176']
    if q[0]>0: c=kand[q[3]][2]
    print('   %.0f s'%(time.time()-t0),flush=True)
res['alle, %d runder'%RU]=c;y=J([torch.zeros_like(c)]+list(res.values()),7,1024,20);print('froe 7, mot ukorrigert nett (%):')
for a,n in enumerate(res): d=y[a+1]-y[0];print('  %-16s %+.4f (se %.4f)'%(n,100*float(d.mean()/y[0].mean()),100*float(d.std()/32/y[0].mean())))
np.save('v2/checkpoints/%s.npy'%ut,par(c).cpu().numpy());print('%.0f s'%(time.time()-t0))
