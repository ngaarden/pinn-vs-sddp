"""Feilkompilering? Samme punkter gjennom kjernene med besl_ innlimt og som egen funksjon, pluss F mot differanser av enkeltkall. python .. n d nett"""
import sys,os;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];th=torch.tensor(np.load(fil),device='cuda').float().contiguous();t0=time.time();R={};g=torch.Generator('cuda').manual_seed(8);P=2048;e=lambda *q:torch.empty(*q,device='cuda')
for sep in '01':
    os.environ['SEP']=sep;A=Adj(n,d);g.manual_seed(8)
    if sep=='0':
        S=torch.rand(P,n,device='cuda',generator=g)*.6+.2;x=(torch.randn(P,A.d,device='cuda',generator=g)*A.sd).contiguous()
        for j in range(0,40,20): A.D.kjerne()('simK',P,1,1,P,j,20,100,0,len(th),th[None].contiguous(),None,None,None,None,None,0,0,0,torch.randn(20,n+A.d,P,device='cuda',generator=g),S,x,torch.zeros(P,device='cuda').double(),torch.zeros(P,device='cuda').double())
        Z=torch.randn(1,n+A.d,P,device='cuda',generator=g);Zm=torch.randn(2,n+A.d,P,device='cuda',generator=g)
        S1=S.clone();x1=x.clone();A.D.kjerne()('simK',P,1,1,P,40,1,100,0,len(th),th[None].contiguous(),None,None,None,None,None,0,0,0,Z,S1,x1,torch.zeros(P,device='cuda').double(),torch.zeros(P,device='cuda').double())
    b=S.clone();xb=x.clone();A.kj('baneK',P,P,40,1,100,th,Z,b,xb,e(1,P,n),e(1,P,A.d),e(1,P,n),e(1,P,n));dd,nn,F,L,W,M,K,Sa=e(P,n),e(P,n),e(P,n,n),e(P,n),e(P,n),e(P,n,n),e(P,n,n),e(P,n)
    A.kj('residK',P,P,P,40,100,2,A.beta,th,x,S,Zm,dd,nn);A.kj('FK',P*n,P,P,40,100,th,x,S,F);A.kj('lesK',P,P,40,100,th,x,S,L,W);A.kj('metK',P*n,P,100,.003,th,torch.full((P,),40,dtype=torch.int32,device='cuda'),x,S,M,K,Sa);torch.cuda.synchronize()
    R[sep]=dict(S1=b,d=dd,n=nn,F=F,Lam=L,W0=W,M=M,K=K,Sa=Sa);print('SEP %s: ett steg mot simK, stoerste avvik %.1e, andel baner over 1e-5: %.4f (%.0f s)'%(sep,float((b-S1).abs().max()),float(((b-S1).abs().amax(1)>1e-5).float().mean()),time.time()-t0),flush=True)
for k in R['0']: a,b=R['0'][k],R['1'][k];q=(a-b).abs();print('  %-4s innlimt mot egen funksjon: maks %.2e, rms %.2e (rms verdi %.2e), andel punkter over 1e-3: %.4f'%(k,float(q.max()),float(q.square().mean().sqrt()),float(b.square().mean().sqrt()),float((q.flatten(1).amax(1)>1e-3).float().mean())))
M=R['1']['M'];print('  M symmetri (1): |M-M\'| rms %.2e; F radsum maks kvantil 99: %.2f'%(float((M-M.transpose(1,2)).square().mean().sqrt()),float(torch.quantile(R['1']['F'].abs().sum(2).amax(1),.99))));print('%.0f s'%(time.time()-t0))
