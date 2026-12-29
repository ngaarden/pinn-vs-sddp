"""Tid til kvalitet for 1-8 prisfaktorer, n=4, lik forbitappingsregel. Hvert budsjett trenes fra bunnen (planen avhenger av budsjettet). Referanse: 2 nett med lang trening. python fp_skal.py par|kas d.."""
from fp_gnk import *
assert os.environ.get('FP_FRI')=='1';kn=sys.argv[1];k=kn=='kas';S=dict(N0=4096,N1=6144,lslutt=1e-5,tau=.3);B=(2,4,6,10,20) if k else (1,2,3,5,10);L=90 if k else 60
for d in map(int,sys.argv[2:]):
    sy=fpsys(4,k,d);w=dict(S);w.update(maks=4,sek=60);tren(sy,k,0,**w);th=[];nm=[];ST={};t0=time.time()
    for sek in B+(L,):
        for sd in((0,1,2) if sek!=L else (10,11)):
            o,i,g=tren(sy,k,sd,sek=sek,**S);v=o['slutt'];np.save(f'nett/fp8/{kn}4_d{d}_t{sek}_s{sd}.npy',v.cpu().numpy());th.append(v.float());nm.append((sek,sd));ST.setdefault(sek,[]).append((i['it'],float(i['mse'])))
    D=Dommer(sy,k);V=[D.run([('nett',torch.stack(th))],P=2048,seed=q,LA=1)[0].cpu().numpy() for q in(53,59)];V=np.stack(V,1);ref=V[-2:].mean(0);r=ref.mean();dv=100*(V-ref).mean((1,2))/r;se=100*(V-ref).mean(1).std(1)/2048**.5/r
    ut={str(b):[float(x) for x,(c,_) in zip(dv,nm) if c==b] for b in B+(L,)};json.dump(dict(kn=kn,d=d,verdi=float(r),dv=ut,se=se.tolist(),steg=ST),open(f'natt/fp/skal_{kn}_d{d}.json','w'))
    print(kn,'d=%d verdi %.4f sluttresidual %.1e/%.1e | '%(d,r,ST[B[-1]][0][1],ST[L][0][1])+' | '.join('%ss %s'%(b,np.round(v,3).tolist()) for b,v in ut.items())+' | se %.4f | %.0f s'%(se.max(),time.time()-t0),flush=True)
