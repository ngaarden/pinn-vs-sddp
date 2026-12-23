"""Samme etterkorreksjon og samme CEM-tuning (froe 7, 40 aar) for PINN som for SDDP. python nkorr.py par|kas n fil.npy [flere] -> natt/korr_<stem>.json"""
from ntun import *
def tun_nett(D,th,kask,n,geo={},gen=6,K=40,LA=1,seed=7,P=1024,log=False):
    raa=np.array([0,.85,1]+[0]*8 if kask else [0,1,0,0,0,0,.85],float);kn=1 if kask else 6
    m=raa.copy();sd=np.array([.004,.05,.012]+[.03]*4+[.05]*4) if kask else np.array([.004,.012,.03,.03,.05,.05,.05]);rng=np.random.default_rng(0);best=(-1e9,None)
    f=lambda X:D.run([('nettk',medkorr(th,X,n),geo)],P=P,years=40,seed=seed,LA=LA)[0].mean(1).cpu().numpy()
    for q in range(gen):
        X=m+sd*rng.normal(size=(K,len(m)));X[0]=m;X[1]=raa;X[:,kn]=X[:,kn].clip(.4,.97)
        if best[1] is not None: X[2]=best[1]
        v=f(X);r0=v[1];i=np.argsort(-v);best=max(best,(v[i[0]],X[i[0]].tolist()),key=lambda a:a[0]);e=i[:10];w=np.log(10.5)-np.log(np.arange(1,11));w/=w.sum();m2=w@X[e];sd=.35*sd+.65*np.sqrt(w@(X[e]-m)**2);m=m2
        if log: print('   gen %d best %+.4f snitt %+.4f'%(q,100*(v.max()/r0-1),100*(v[0]/r0-1)),flush=True)
    v=f(np.array([m,best[1],raa]));x=m.tolist() if v[0]>=v[1] else best[1];return dict(par=x,raa=float(v[2]),verdi=float(max(v[:2])),gevinst=100*(max(v[:2])/v[2]-1))
if __name__=='__main__':
    k=sys.argv[1]=='kas';n=int(sys.argv[2]);be=os.environ.get('BETA');sy=system(n,k,tuple(map(float,be.split(','))) if be else None);D=Dommer(sy,k)
    for f in sys.argv[3:]:
        r=tun_nett(D,torch.tensor(np.load(f),device='cuda'),k,n,log=True);json.dump(r,open(HER/'natt'/f'korr_{Path(f).stem}.json','w'));print(Path(f).stem,'%+.4f %%'%r['gevinst'],np.round(r['par'],3),flush=True)
