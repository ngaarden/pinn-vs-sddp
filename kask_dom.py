"""Felles simulering paa kaskaden (froe 7): enkle regler, SDDP raa og med proevde korreksjoner, PINN-nett. python kask_dom.py n sddpfil nett.npy ..."""
from kaskade import *
n=int(sys.argv[1]);ku=SG.Kutt(sys.argv[2],n);T=[torch.tensor(np.load(f),device=dev) for f in sys.argv[3:]];J=DomK(n);g=GNK(n);P,Y=int(os.environ.get('P',1024)),int(os.environ.get('Y',12))
X=np.array([SG.RAA,[.5,1,0,0,0,0,.85],[.5,.95,0,0,0,0,.85],[.5,.95,.08,0,.05,0,.85],[.5,.95,.08,-.01,.05,-.08,.85],[.5,.93,.1,-.02,.07,-.08,.85],[.5,.9,.05,0,0,0,.85],[.5,1,.08,0,.05,0,.85]])
hs=[(a,b) for a in(.7,.8,.9) for b in(.3,.6)]
hp=lambda a,b:(1,lambda t,x,S:a*(heurK(S)+(S-.5))-b*(S-.5))
t0=time.time();d,p=J.flere([ku.pol(torch.tensor(X))]+[hp(*h) for h in hs],ths=T,g=g,P=P,years=Y,seed=int(os.environ.get('SEED',7)));sd,he=d[:len(X)],d[len(X):];v=sd.mean(1);b=sd[v.argmax()];h=he[he.mean(1).argmax()]
print('SDDP %d it, %.0fs: raa %+.3f %% mot beste korreksjon (nr %d), enkel regel %+.3f (%.3f) %%'%(ku.it,ku.sek,pct(sd[0],b)[0],int(v.argmax()),*pct(h,b)))
for f,q in zip(sys.argv[3:],p): print('  %-28s mot beste SDDP %+.3f (%.3f) %%, mot raa SDDP %+.3f'%(Path(f).name,*pct(q,b),pct(q,sd[0])[0]))
print('flom: PINN',J.flom[:len(T)].sum(1).cpu().numpy().round(4),'SDDP',J.flom[len(T)].sum().item(),'(%.0fs)'%(time.time()-t0))
