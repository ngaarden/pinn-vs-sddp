"""Dom av siste sveip. python fp_dom2.py kn d merke nettfil,nettfil.. kuttfil[,kuttfil..]   Lagrer verdi per bane i natt/fp/v_{merke}.npz. FP_EKS=3: lineaer ekstrapolasjon i prisgitteret til 3 std. FP_BETA som i trening."""
import sys;A=sys.argv[:];sys.argv=['x',A[1],A[2]];exec(open('fp_dom.py',encoding='utf8').read().split('t0=time.time()')[0]);t0=time.time()
nets=[last(f) for f in A[4].split(',') if f];kf=[f for f in A[5].split(',')] if len(A)>5 else []
kp=json.load(open('natt/korr_kasP.json' if k else 'natt/korr_par4.json'))['par'];th=torch.stack(nets);pol=[('nett',th),('nettk',medkorr(th,kp,n))];nm=['PINN','PINN korr'];ut={};C=[]
for f in kf:
    c=KuttG(f,sy);r=tun(D,c,k,gen=int(os.environ.get('GEN','6')),K=32,start=OLD);C.append(r['par']);pol.append(('kutt',c,c.par([r['par'],RA])));nm.append('%s %.0fs'%(os.path.basename(f)[:-5],c.sek))
for sd in seeds:
    o=D.run(pol,P=2048,seed=sd,LA=1)
    for a,v in zip(nm,o): ut.setdefault(a,[]).append(v.cpu().numpy())
np.savez('natt/fp/v_%s.npz'%A[3],**{a:np.stack(v,1) for a,v in ut.items()});json.dump(dict(zip(nm[2:],C)),open('natt/fp/v_%s.json'%A[3],'w'))
b=ut[nm[2]] if kf else ut['PINN'];
for a in nm: x=np.stack(ut[a]);r=np.stack(b)[:,:1];d_=100*(x-r)/r.mean();print('  %-34s %s  se %.4f'%(a,np.round(d_.mean((0,2)),4),d_[:,0].mean(0).std()/2048**.5))
print('  %s verdi %.4f, %.0f s'%(A[3],np.stack(b)[:,0].mean(),time.time()-t0))
