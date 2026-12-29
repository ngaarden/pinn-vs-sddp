"""simK (nett) GPU mot CPU paa TRENTE nett, og fordelD gitt samme vannverdier. python simsjekk.py kas 16 nett/...npy"""
from gnk import *
from kpu import KjerneCPU
kask=sys.argv[1]=='kas';n=int(sys.argv[2]);sy=system(n,kask);kj=Kjerne(sy,kask);c=KjerneCPU(sy,kask);h=lambda a:a.cpu()
for f in sys.argv[3:]:
    th=torch.tensor(np.load(f),device=dev).float()[None];P=512;gen=torch.Generator('cuda').manual_seed(5);Z=torch.randn(200,n+1,P,device=dev,generator=gen);r=[]
    for LA in(0,1):
        A=[torch.full((P,n),.5,device=dev),torch.zeros(P,device=dev),torch.zeros(P,device=dev,dtype=torch.float64),torch.zeros(P,device=dev,dtype=torch.float64)];B=[h(v) for v in A];a=(LA,1,P,0,200,100,0,th.shape[1])
        kj('simK',P,*a,th,*(None,)*5,0,0,0,Z,*A);c('simK',P,*a,h(th),*(None,)*5,0,0,0,h(Z),*B);d=(h(A[2])-B[2]).abs()/B[2].abs();r.append('LA%d maks %.0e snitt %.0e'%(LA,d.max(),((h(A[2])-B[2]).mean()/B[2].mean()).abs()))
    print(f,' '.join(r),flush=True)
