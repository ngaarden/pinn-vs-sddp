"""Adjungert Gauss-Newton paa vannverdien. python c_adj.py startnett ut iterasjoner [P aar N]. Treningsfroe 5000+, steglengdefroe 9000+. Froe 7 brukes bare til aa logge."""
import sys;sys.path.insert(0,'v2')
from adjungert import *
import time
fil,ut,IT=sys.argv[1],sys.argv[2],int(sys.argv[3]);P,A_,N=(int(q) for q in (sys.argv[4:7] or (768,6,300000)));sa=int(os.environ.get('SA','0'));RATE=20.035/12.64;LAMS=eval(os.environ.get('LAMS','(1e-4,1e-3,1e-2,1e-1,1.)'))
th=torch.tensor(np.load(fil),device='cuda').double();th0=th.clone();gen=torch.Generator('cuda').manual_seed(77+sa);t0=time.time();snitt=[]
def J(ths,seed,P=512,years=10):
    r=kjor([Pol(['q']*len(ths),0,ths.float().contiguous(),HW_)],seed,P=P,years=years,gram=False);return r['cash']+hale(VS(),r['S'],r['x'],years)
for it in range(IT):
    b=baner(th,5000+1000*sa+it,P=P,years=A_,M=int(os.environ.get('M','3')));g=flersteg(b,float(os.environ.get('KAP','1')));H=P//2;h=[{k:(v[:,s] if torch.is_tensor(v) else v) for k,v in b.items()} for s in (slice(0,H),slice(H,P))];Q=[]
    for q,s in zip(h,(slice(0,H),slice(H,P))): q['P']=H;u=utvalg(q,g[:,s].contiguous(),N//2,gen);Q.append([q_.cpu() for q_ in normal_lik(th,u,metrikk(th,u))]);torch.cuda.empty_cache()
    ut_=[]
    for lam in LAMS:       # kryssvalidert gevinst: loest paa en halvdel, maalt paa den andre
        v=0
        for (A,r),(B,s) in ((Q[0],Q[1]),(Q[1],Q[0])): d=loes_gn(A.cuda().double(),r.cuda().double(),lam);d=d if d is None else d.cpu();v+=50*float(s.double()@d-.5*d@(B.double()@d))/RATE if d is not None else -9;torch.cuda.empty_cache()
        ut_.append((v,lam))
    A,r=[(p+q)/2 for p,q in zip(*Q)];del b,g,h
    ls=sorted(ut_,reverse=True)[:2];ks=[(l,a) for _,l in ls for a in (.12,.25,.5)];dd={l:loes_gn(A.cuda().double(),r.cuda().double(),l) for _,l in ls};ds=[dd[l] for l,_ in ks];K=torch.stack([th]+[th+a*d for (l,a),d in zip(ks,ds)]);v=J(K,9000+100*sa+it);dv=(v-v[0]);m=dv.mean(1);se=dv.std(1)/v.shape[1]**.5;i=int(m.argmax());bs=float(v[0].mean())
    print('it %d %.0f s | kv-gevinst %s | steg lam %.0e a %.1f: %+.4f %% (se %.4f)'%(it,time.time()-t0,' '.join('%.0e:%+.4f'%(l,v_) for v_,l in ut_),*(ks[i-1] if i else (0,0)),100*float(m[i])/bs,100*float(se[i])/bs),flush=True)
    if i: th=K[i].double()
    np.save('v2/checkpoints/%s_it%d.npy'%(ut,it),th.cpu().numpy())
r=kjor([Pol(['a']*2,0,torch.stack([th0,th]).float().contiguous(),HW_)],7,gram=False);y=r['cash']+hale(VS(),r['S'],r['x']);print('froe 7 mot start: %+.4f %% (se %.4f), %.0f s'%(*[100*float(q)/float(y[0].mean()) for q in ((y[1]-y[0]).mean(),(y[1]-y[0]).std()/32)],time.time()-t0),flush=True)
