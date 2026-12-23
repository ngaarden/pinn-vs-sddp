"""Strammer grensen: ettertrener en EGEN kopi av V paa punktene der R er stoerst (aktivt valgte S). Policyen som vurderes er uendret; grensen gjelder for enhver V."""
from dual import *
def stram(g,sek,seed=0,NB=4096,NF=2048,NU=1024,NV=3072,B=2048,log=0,wx=1.5,p=0.):
    sy=g.sy;n,d=sy.n,sy.d;gen=torch.Generator('cuda').manual_seed(500+seed);fl=Flokk(g,8192,gen);fl.steg(60);g.hub=1e4;g.pt=0.;g.ka=0.;g.vl=None;g.lmin=1e-7;g.lam=1e-3;g.nw=0;buf=None;Brems.les();t0=Brems.naa();it=0;sd=torch.tensor(sy.sd,device='cuda').float();U=lambda *a:torch.rand(*a,device='cuda',generator=gen);best=(1e9,None)
    while Brems.naa()-t0<sek:
        t=U(B);x=(wx*sd*torch.randn(B,d,device='cuda',generator=gen)).clamp(-5*sd,5*sd);K=128;S=U(B,K,n);m=U(B,K,n);S=torch.where(m<.2,torch.zeros_like(S),torch.where(m>.8,torch.ones_like(S),S))
        if buf is not None: j=torch.randint(len(buf),(B,16),device='cuda',generator=gen);S[:,:16]=buf[j][...,1+d:]
        zz=lambda S:torch.cat([torch.cat([t[:,None],x],1)[:,None].expand(B,S.shape[1],1+d),S],2);f=lambda S:Rf(g,zz(S).reshape(-1,1+d+n).contiguous()).view(B,-1);v=f(S)
        for q in(.1,.04):
            i=v.topk(4,1)[1];P=torch.gather(S,1,i[...,None].expand(-1,-1,n));S=torch.cat([P,(P[:,:,None]+q*torch.randn(B,4,16,n,device='cuda',generator=gen)).clamp(0,1).view(B,-1,n)],1);v=f(S)
        i=v.topk(1,1)[1];z=zz(torch.gather(S,1,i[...,None].expand(-1,-1,n))).reshape(-1,1+d+n);i2=v.topk(1,1,largest=False)[1];z2=zz(torch.gather(S,1,i2[...,None].expand(-1,-1,n))).reshape(-1,1+d+n)[:B//4];buf=torch.cat([z,z2]+([buf] if buf is not None else []))[:30000]
        fl.steg(4);i=torch.randint(8192,(NF,),device='cuda',generator=gen);a=torch.cat([fl.t[i,None],fl.x[i],fl.S[i]],1);u=torch.cat([U(NU,1),wx*sd*torch.randn(NU,d,device='cuda',generator=gen),U(NU,n)],1);j=torch.randint(len(buf),(NB-B//2,),device='cuda',generator=gen);Z=torch.cat([z[:B//2],buf[j],a,u]);Z[:,1+d:]=Z[:,1+d:].clamp(1e-6,1-1e-6);W=torch.cat([Z[torch.randint(len(Z),(NV,),device='cuda',generator=gen)]]);m=U(NV,n);e=torch.randint(n,(NV,),device='cuda',generator=gen);r=torch.arange(NV,device='cuda');q=W[:,1+d:];q=torch.where(m<.12,torch.zeros_like(q),torch.where(m>.88,torch.ones_like(q),q));q[r,e]=(U(NV)<.5).float();W[:,1+d:]=q;Z=torch.cat([Z,W]);L=g.step(Z.contiguous());it+=1;Brems.pust()
        if log and it%log==0: print('   %3.0f s it %d mse %.1e snitt sup R %.4f lam %.0e'%(Brems.naa()-t0,it,L[1],float(v.max(1)[0].mean()),g.lam),flush=True)
    return it
if __name__=='__main__':     # python dual_stram.py par|kas n policyfil sek [startfil for V]
    kn=sys.argv[1];n=int(sys.argv[2]);k=kn=='kas';sy=fpsys(n,k,1);f=sys.argv[3];sek=float(sys.argv[4]);p=last(sy,k,f);e,se=egen(p);z0=torch.zeros(1,2+n,device='cuda');z0[:,2:]=.5;J=float(p.V(p.th,z0))+e;g=last(sy,k,sys.argv[5] if len(sys.argv)>5 else f);b=1e9;R=max(1,round(sek/20));H=[]
    for q in range(R):                 # hver runde gir en gyldig grense; den laveste beholdes og etterproeves med finere soek
        it=stram(g,sek/R,seed=q,wx=1.3);U,I,V0,M,A=ovre(g);H.append(U);print('%s n=%d runde %d (%d steg): V0 %.4f tillegg %.4f OEVRE %.5f | J_pinn %.5f (se %.5f) GAP %.4f %%'%(kn,n,q,it,V0,I,U,J,se,100*(U/J-1)),flush=True)
        if U<b: b=U;bt=g.th.clone()
    g.th=bt;np.save('nett/dual_%s%d.npy'%(kn,n),bt.cpu().numpy());U2=ovre(g,nt=104,nx=49,N0=16384,run=10,top=24,seed=5)[0];print('  etterproevd med finere (t,x) og 4x flere S-punkter: %.5f mot %.5f. ENDELIG GAP %.4f %%'%(U2,b,100*(max(U2,b)/J-1)));json.dump(dict(U=b,U_fin=U2,J=J,se=se,H=H),open('natt/fp/dual_%s%d.json'%(kn,n),'w'))
