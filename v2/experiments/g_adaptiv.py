"""G: adaptive vekter med bevart vann. python g_adaptiv.py pool froe P ut   (pool: v1|ny|alle). Vekttabeller tilpasses paa treningsfroe 44000+ og lagres i results/g_vekter_<pool>.npz; finnes filen, brukes den."""
import sys;sys.path.insert(0,'v2')
from adjungert import *
from blanding import qp
import time
pool,sd,P,ut=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];C='v2/checkpoints/';t0=time.time();AAR=int(os.environ.get('AAR','20'))
V1=[('s1','nett/ev/t60_w28dir_s1.npy',28)]+[(f'v{i}',f'nett/ev/t60_w28dir_s{i}.npy',28) for i in (0,2,3,4)];NY=[('W',C+'eksW_HW56_it1.npy',56),('S1',C+'eksS1_it3.npy',28)]+[(f'S{i}',C+f'v2_S{i}.npy',28) for i in (0,2,3,4)]
N_=dict(v1=V1,ny=NY,alle=NY+V1)[pool];K=len(N_);TH=[torch.tensor(np.load(f),device='cuda').float().contiguous() for _,f,_ in N_];HWs=[h for *_,h in N_]
SK_=torch.tensor(SY.sd,device='cuda').float();BIN=dict(fast=lambda d,x:torch.zeros_like(d),mnd=lambda d,x:(d%365)*12//365,tilst=lambda d,x:((d%365)*12//365)*9+((x[:,1]>-.43*SK_[1]).long()+(x[:,1]>.43*SK_[1]).long())*3+(x[:,2]>-.43*SK_[2]).long()+(x[:,2]>.43*SK_[2]).long());NB=dict(fast=1,mnd=12,tilst=108)
def tilpass():
    import adjungert as Ad
    ref=TH[0];Ad.HW_=HWs[0];Q=[]
    for s_ in range(2):          # to uavhengige bansett: tilpasning og kryssvalidering
        b=baner(ref,44000+s_,P=768,years=6,M=3);g=flersteg(b,.99);u=utvalg(b,g,400000,torch.Generator('cuda').manual_seed(s_));del b,g;M=metrikk(ref,u);p=torch.empty(K,400000,4,device='cuda');d=[torch.empty(400000,4,device='cuda') for _ in range(3)]
        o=u['jd'].long().argsort();u={k:v[o].contiguous() for k,v in u.items()};M=M[o]
        for dag in range(365):    # lesK tar en dag per blokk
            i=(u['jd']==dag).nonzero()[:,0]
            if len(i)==0: continue
            a,z=int(i[0]),int(i[-1])+1;n=z-a
            for k in range(K): kjerne(HWs[k])('lesK',n,n,n,dag,365,TH[k],u['x'][a:z].contiguous(),u['S'][a:z].contiguous(),p[k,a:z],*[q[a:z] for q in d])
        q=(p-p[:1]).permute(1,2,0);Mq=M@q;B_=torch.einsum('nik,ni->nk',Mq,u['g']).double();A_=torch.einsum('nik,nil->nkl',q,Mq).double();Q.append((A_,B_,u['jd'].long(),u['x']))
    tab={};R_=20.035/12.64
    for n,f in BIN.items():
        W=[];v=0
        def sum_(q): A_,B_,d,x=q;i=f(d,x);return torch.zeros(NB[n],K,K,device='cuda',dtype=torch.double).index_add_(0,i,A_).cpu().numpy(),torch.zeros(NB[n],K,device='cuda',dtype=torch.double).index_add_(0,i,B_).cpu().numpy(),len(A_)
        s=[sum_(q) for q in Q];lo=lambda A,B:np.stack([qp(b/N-np.diag(a/N)/2,a/N) for a,b,N in zip(A,B,[max(1e-9,1.)*400000/NB[n]]*len(A))])
        for a,b in((0,1),(1,0)): w=lo(*s[a][:2]);A2,B2,N=s[b];v+=50*(np.einsum('bk,bk',w,B2)-.5*np.einsum('bk,bkl,bl',w,A2,w))/N/R_
        tab[n]=lo(s[0][0]+s[1][0],s[0][1]+s[1][1]);print('  vekttabell %-6s (%d celler): kryssvalidert gevinst mot %s %+.4f %%'%(n,NB[n],N_[0][0],v),flush=True)
    print('  faste vekter',dict(zip([q[0] for q in N_],tab['fast'][0].round(3))));return tab
fv=V2/'results'/('g_vekter_%s.npz'%pool);tab=dict(np.load(fv)) if fv.exists() else tilpass()
if not fv.exists(): np.savez(fv,**tab)
tab={k:torch.tensor(v,device='cuda').double() for k,v in tab.items()}
VAR=[('fast, ingen nullstilling',None,'fast',0)]+[('fast, nullstilt hver %d. dag'%R,R,'fast',0) for R in (365,30,7,1)]+[('maanedsvekter, 30 d',30,'mnd',0),('maanedsvekter, 1 d',1,'mnd',0),('tilstandsvekter, 7 d',7,'tilst',0),('tilstandsvekter, 1 d',1,'tilst',0),('nullrom ukentlig, tilstand',7,'tilst',1)]
if os.environ.get('VAR'): VAR=[VAR[int(i)] for i in os.environ['VAR'].split(',')]
if pool!='alle': VAR=[v for v in VAR if not v[3]]      # nullrommet krever minst seks kopier og reell frihet
def nullrom(w,S,wt):
    """w (P,K), S (P,K,4) -> nye vekter med samme S-snitt og sum, naermest mulig wt, ikke-negative"""
    fri=torch.ones_like(w)
    for _ in range(4):
        m=(w[:,:,None]*S).sum(1,keepdim=True);A=torch.cat([(S-m)*50,torch.ones_like(w)[:,:,None]],2).transpose(1,2)*fri[:,None];d=(wt-w)*fri;Gm=A@A.transpose(1,2);Gm=Gm+1e-11*torch.eye(5,device='cuda').double()*Gm.diagonal(dim1=1,dim2=2).amax(1)[:,None,None];d=(d-(A.transpose(1,2)@torch.linalg.solve(Gm,A@d[:,:,None]))[:,:,0])*fri;al=torch.where(d<-1e-14,w/(-d).clamp_min(1e-300),torch.full_like(w,1e9)).amin(1).clamp(0,1);w=(w+al[:,None]*d).clamp_min(0);fri=fri*(~((w<1e-10)&(d<0))).double()
    return w
m_=len(VAR);gr=[(h,[i for i in range(K) if HWs[i]==h]) for h in sorted(set(HWs))];gen=torch.Generator('cuda').manual_seed(sd);assert sd not in LAAST
par={h:torch.stack([TH[i] for _ in VAR for i in ix]).contiguous() for h,ix in gr};Sg={h:torch.full((m_*len(ix)*P,4),.5,device='cuda') for h,ix in gr};xg={h:torch.zeros(m_*len(ix)*P,3,device='cuda') for h,ix in gr};D={h:torch.zeros(m_*len(ix)*P,device='cuda',dtype=torch.double) for h,ix in gr};Fl={h:q.clone() for h,q in D.items()};bf={h:torch.empty(1,m_*len(ix),P,9,device='cuda') for h,ix in gr}
w=torch.stack([tab['fast'][0]]*m_)[:,:,None].repeat(1,1,P);cash=torch.zeros(m_,P,device='cuda',dtype=torch.double);T=AAR*365;x=torch.zeros(P,3,device='cuda');brudd=0.;beveg=torch.zeros(m_,device='cuda').double();allS=torch.empty(m_,K,P,4,device='cuda').double()
for j0 in range(0,T,20):
    Z=torch.randn(20 if T-j0>=20 else T-j0,7,P,device='cuda',generator=gen)
    for q in range(len(Z)):
        j=j0+q
        for v,(_,R,tb,nl) in enumerate(VAR):          # vektvalg foer handling, bare fra (t, x) som er kjent
            if R is None or (j%R and j): continue
            wt=tab[tb][BIN[tb](torch.full((P,),j%365,device='cuda'),x)]
            if j:
                for h,ix in gr: allS[v,ix]=Sg[h].view(m_,len(ix),P,4)[v].double()
                ph=torch.einsum('kp,kpi->pi',w[v],allS[v])
                if nl: wn=nullrom(w[v].T,allS[v].permute(1,0,2),wt).T;beveg[v]+=(wn-w[v]).abs().sum(0).mean();w[v]=wn;brudd=max(brudd,float((torch.einsum('kp,kpi->pi',wn,allS[v])-ph).abs().max()),float((wn.sum(0)-1).abs().max()))
                else:
                    for h,ix in gr: Sg[h].view(m_,len(ix),P,4)[v]=ph.float().clamp(0,1)
                    w[v]=wt.T
            else: w[v]=wt.T
        a=torch.zeros(m_,P,9,device='cuda',dtype=torch.double)
        for h,ix in gr: n=m_*len(ix);kjerne(h)('simK',n*P,1,n,P,j,1,365,0,par[h].shape[1],par[h],None,None,None,None,None,0,0,0,Z[q:q+1].contiguous(),Sg[h],xg[h],D[h],Fl[h],bf[h]);a+=torch.einsum('vkp,vkpi->vpi',w[:,ix],bf[h][0].view(m_,len(ix),P,9).double())
        pr=pris(x,(j%365)/365).repeat(m_);cash+=math.exp(-SY.rho*j/365)/365*inntekt(a[...,:4].reshape(-1,4),a[...,4:8].reshape(-1,4),pr).view(m_,P);x=xg[gr[0][0]][:P].clone()
for h,ix in gr: allS[:,ix]=Sg[h].view(m_,len(ix),P,4).double()
J=(cash+hale(VS(),torch.einsum('vkp,vkpi->vpi',w,allS),x,AAR)).cpu().numpy();b=J[0].mean();print('pool %s, froe %d, %d baner, mot faste vekter uten nullstilling (%%), vannbrudd ved vektbytte %.1e'%(pool,sd,P,brudd));rs={}
for v,(n,*_) in enumerate(VAR): d=J[v]-J[0];rs[n]=[100*d.mean()/b,100*d.std(ddof=1)/P**.5/b];print('  %-30s %+.5f (se %.5f)%s'%(n,*rs[n],' vektbevegelse/uke %.3f'%(float(beveg[v])/(T/7)) if VAR[v][3] else ''))
json.dump(rs,open(V2/'results'/('g_%s_%d.json'%(ut,sd)),'w'),indent=1);np.savez(V2/'results'/('g_%s_%d.npz'%(ut,sd)),J=J,navn=np.array([v[0] for v in VAR]));print('%.0f s'%(time.time()-t0))
