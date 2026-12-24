"""Adjungert Gauss-Newton for kaskade. python v2/experiments/c_adj_kas.py n d startnett ut iterasjoner
Miljoe: KAP (hukommelse per steg), P baner, AAR, N punkter, M antitetiske par, SA (egen froeserie per nett), ALFA steglengder, LAMS demping,
BR: vekt paa straff for prisendring i jevnt spredte tilstander (S uniform, x med 1,4 sd), ellers endrer nettet seg fritt der banene sjelden er.
RHO: tidligere runders normallikninger tas med med vekt RHO, der hoeyresiden er flyttet til det nye punktet (r - A steg).
Treningsbaner 5000+, steglengde 9000+. Froe 7 brukes bare til aa logge. Restvannverdien i steglengdetesten er startnettets egen V: SDDP brukes ikke i treningen."""
import sys,os;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil,ut,IT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4],int(sys.argv[5]);E=lambda k,v:type(v)(os.environ.get(k,v));KAP,P,AAR,N,M,SA,RHO=E('KAP',1.),E('P',1024),E('AAR',6),E('N',80000),E('M',2),E('SA',0),E('RHO',.7);BR=E('BR',.1)
LAMS=eval(os.environ.get('LAMS','(1e-3,1e-2,1e-1,1.)'));ALFA=eval(os.environ.get('ALFA','(.15,.3,.6,1.)'));os.makedirs('v2/checkpoints',exist_ok=True);print('oppsett',dict(KAP=KAP,P=P,AAR=AAR,N=N,M=M,SA=SA,RHO=RHO,BR=BR,LAMS=LAMS,ALFA=ALFA,start=fil),flush=True)
A=Adj(n,d);th=torch.tensor(np.load(fil),device='cuda').double();th0=th.clone();VP=pinn_v(A.sy,True,fil);gen=torch.Generator('cuda').manual_seed(77+SA);A.verdi(torch.stack([th,th]),9999,8,1,VP);G=None
t0=time.time()      # kompilering holdes utenfor klokka, som i v1
for it in range(IT):
    b=A.baner(th,5000+1000*SA+it,P=P,years=AAR,M=M,kap=KAP);torch.cuda.synchronize();tb=time.time();H=P//2;Q=[A.normal_lik(th,A.utvalg(b,N//2,gen,s)) for s in (slice(0,H),slice(H,P))];tn=time.time();dr=b['drms'];del b;kv=[]
    if RHO and G: Q=[tuple((x+RHO*y)/(1+RHO) for x,y in zip(q,o)) for q,o in zip(Q,G)]
    if BR: c=dict(device='cuda',generator=gen);nb=16000;Ab=A.normal_lik(th,dict(jd=torch.randint(100,(nb,),dtype=torch.int32,**c),x=(1.4*torch.randn(nb,A.d,**c)*A.sd).contiguous(),S=torch.rand(nb,n,**c),g=torch.zeros(nb,n,device='cuda')),eI=.05)[0]
    else: Ab=0.
    Q0=Q;Q=[(x+BR*Ab,y,z) for x,y,z in Q]
    for lam in LAMS:       # kryssvalidert gevinst (vilkaarlig enhet, bare fortegn og rekkefoelge brukes): loest paa en halvdel, maalt paa den andre
        v=0.
        for (Aa,r,_),(B,s,_) in ((Q[0],Q[1]),(Q[1],Q[0])): q=loes_gn(Aa,r,lam);v+=-9e9 if q is None else float(s@q-.5*q@B@q)/2
        kv.append((v,lam))
    Aa,r,gg=[(p+q)/2 for p,q in zip(*Q)];ls=[l for _,l in sorted(kv,reverse=True)[:2]];ds={l:loes_gn(Aa,r,l) for l in ls};ks=[(l,a) for l in ls if ds[l] is not None for a in ALFA]
    v=A.verdi(torch.stack([th]+[th+a*ds[l] for l,a in ks]),9000+100*SA+it,512,10,VP);dv=v-v[0];m=dv.mean(1);i=int(m.argmax());bs=float(v[0].mean());se=float(dv[i].std())/512**.5
    print('it %d %.0f s (sist: likninger %.0f, resten %.0f) | d rms %.4f, g`Mg %.3e | kv %s | steg lam %.0e a %.2f: %+.4f %% (se %.4f)'%(it,time.time()-t0,tn-tb,time.time()-tn,dr,gg,' '.join('%.0e:%+.2e'%(l,q/bs) for q,l in kv),*(ks[i-1] if i else (0,0)),100*float(m[i])/bs,100*se/bs),flush=True)
    st=ks[i-1][1]*ds[ks[i-1][0]] if i else torch.zeros_like(th);th=th+st;G=[(x,y-x@st,z) for x,y,z in Q0] if RHO else None;np.save('v2/checkpoints/%s_it%d.npy'%(ut,it),th.cpu().numpy());del Q,Q0,Aa
sek=time.time()-t0;os.makedirs('v2/nett/kas',exist_ok=True);np.save('v2/nett/kas/%s.npy'%ut,th.cpu().numpy());y=A.verdi(torch.stack([th0,th]),7,1024,20,VP);print('FERDIG %s: froe 7 mot start %+.4f %% (se %.4f), %.0f s trening, minne %.1f GB'%(ut,*pct(y[1],y[0]),sek,torch.cuda.max_memory_allocated()/1e9),flush=True)
