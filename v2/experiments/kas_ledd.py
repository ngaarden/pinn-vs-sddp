"""Leddet fra nettvekter til handling: endring i ettertilstand ved th+eps q, mot dt M J q. Ett steg uten stoey fra tilstander langs banen. python .. n d nett"""
import sys;sys.path.insert(0,'v2')
from adjungert_kas import *
n,d,fil=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];A=Adj(n,d);th=torch.tensor(np.load(fil),device='cuda').double();g=torch.Generator('cuda').manual_seed(2);P=1024;b=A.baner(th,30900,P=P,years=3);e=lambda *q:torch.empty(*q,device='cuda')
for t in (130,155,180,205):
    S0,x0=b['S'][t].contiguous(),b['x'][t].contiguous();u=dict(jd=torch.full((P,),t%100,dtype=torch.int32,device='cuda'),x=x0,S=S0,g=b['g'][t].contiguous());Aa,r,_=A.normal_lik(th,u);q=loes_gn(Aa,r,1.);z=torch.randn(A.P,device='cuda',generator=g).double()*th.abs().mean()*.01
    M,K,Sa=A.metrikk(th,u,1e-3);J=A.Jf(th.float(),u,K,Sa)
    def en(v): S,x=S0.clone(),x0.clone();A.kj('baneK',P,P,t%100,1,100,v.float().contiguous(),torch.zeros(1,n+A.d,P,device='cuda'),S,x,e(1,P,n),e(1,P,A.d),e(1,P,n),e(1,P,n));torch.cuda.synchronize();return S
    for nv,w in (('GN',q),('tilf',z)):
        dW=J@w.float();ep=2e-3/float(dW.abs().mean());sim=(en(th+ep*w)-en(th-ep*w))/(2*ep)*A.C*100;ber=torch.einsum('pij,pj->pi',M,dW);G=u['g'];fe=(sim-ber).abs().mean(0);i=int(fe.argmax());print('t %d %-4s |sim| %.3e |ber| %.3e |diff| %.3e korr %.4f | g`dv: sim %+.4e ber %+.4e | verst magasin %d (%.1e)'%(t,nv,sim.abs().mean(),ber.abs().mean(),(sim-ber).abs().mean(),float(torch.corrcoef(torch.stack([sim.flatten(),ber.flatten()]))[0,1]),float((G*sim).sum(1).mean()),float((G*ber).sum(1).mean()),i,fe[i]),flush=True)
