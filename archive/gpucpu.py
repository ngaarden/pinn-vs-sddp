"""Alle GPU-kjerner mot g++ av samme kildekode, for alle n: fordelK, resK, flokkK, simK (nett, nett+korr, kutt, heuristikk; fremsyn 0/1)."""
from gnk import *
from kpu import KjerneCPU
torch.set_num_threads(1)
if __name__=='__main__':
    for kn in sys.argv[2].split(','):
        for n in map(int,sys.argv[1].split(',')):
            k=kn=='kas';sy=system(n,k);c=KjerneCPU(sy,k);o,i,g=tren(sy,k,0,60,N0=4096,N1=4096,maks=60);h=lambda a:a.cpu();gen=torch.Generator('cuda').manual_seed(5);N=4096
            z=torch.rand(N,n+2,device=dev,generator=gen);z[:,1]=z[:,1]*2-1;z[:300,2]=1.;z[300:600,1+n]=0.;z[600:900,3]=1.;th=g.th.float();t,x,S=z[:,0].contiguous(),z[:,1].contiguous(),z[:,2:].contiguous();W=g.W(g.th,t,x,S).float().contiguous();r=[]
            og,ug=torch.empty_like(S),torch.empty_like(S);g.kj('fordelK',N,N,t,x,S,W,og,ug);oc,uc=torch.empty(N,n),torch.empty(N,n);c('fordelK',N,N,h(t),h(x),h(S),h(W),oc,uc);r.append('fordelK %.0e'%(h(ug)-uc).abs().max())
            for ka in(0.,.4):
                g.ka=ka;JT=torch.empty(g.P,N,device=dev);Rg=h(g.res(g.th,z,JT));Rc=torch.empty(N);Jc=torch.empty(g.P,N);c('resK',N,N,sy.rho,ka,0,0,N,h(th),h(th),h(z),Rc,Jc);r.append('resK(ka=%.1f) R %.0e J %.0e'%(ka,(Rg-Rc).abs().max(),(h(JT)-Jc).norm()/Jc.norm()))
            Z=torch.randn(20,n+1,N,device=dev,generator=gen);a=[t.clone(),x.clone(),S.clone()];b=[h(v) for v in a];g.kj('flokkK',N,N,20,.01,.3,0,th,th,Z,*a);c('flokkK',N,20,.01,.3,0,h(th),h(th),h(Z),*b) if 0 else c('flokkK',N,N,20,.01,.3,0,h(th),h(th),h(Z),*b);df=(h(a[2])-b[2]).abs().max(1).values;r.append('flokk maks %.0e 99%% %.0e'%(df.max(),df.quantile(.99)))
            kf=sorted(glob.glob(f'kutt/{kn}_n{n}_K5_W52_125.json'));ku=KuttG(kf[0],sy) if kf else None;co=([-.006,.8,.985]+[.02]*8) if k else [-.006,.99,.05,.02,.03,.01,.8];P=256
            for LA in(0,1):
                for nm in('nett','nettk','kutt','heur'):
                    if nm=='kutt' and ku is None: continue
                    par=th[None] if nm=='nett' else medkorr(th,co,n) if nm=='nettk' else ku.par([co]) if nm=='kutt' else None;ty=dict(nett=0,nettk=3,kutt=1,heur=2)[nm];Z=torch.randn(100,n+1,P,device=dev,generator=gen);A=[torch.full((P,n),.5,device=dev),torch.zeros(P,device=dev),torch.zeros(P,device=dev,dtype=torch.float64),torch.zeros(P,device=dev,dtype=torch.float64)];B=[h(v) for v in A]
                    kk=(ku.arr+(ku.K,ku.W,ku.J)) if ty==1 else (None,)*5+(0,0,0);np_=par.shape[1] if par is not None else 0;p0=par if par is not None else Z
                    g.kj('simK',P,LA,1,P,0,100,100,ty,np_,p0,*kk,Z,*A);c('simK',P,LA,1,P,0,100,100,ty,np_,h(p0),*[h(v) if torch.is_tensor(v) else v for v in kk],h(Z),*B);r.append('%s/LA%d %.0e'%(nm,LA,((h(A[2])-B[2]).abs()/B[2].abs()).max()))
            print(kn,n,' | '.join(r),flush=True)
