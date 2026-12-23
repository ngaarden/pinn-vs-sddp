"""Bredere egen V for grensen: kaldstart HJB-trening, deretter stramming. python dual_bred.py par|kas n policyfil wid sek1 sek2"""
from dual_stram import *
kn=sys.argv[1];n=int(sys.argv[2]);k=kn=='kas';f=sys.argv[3];wid=int(sys.argv[4]);s1,s2=float(sys.argv[5]),float(sys.argv[6]);sy=fpsys(n,k,1);J=None
g0=last(sy,k,f);e,se=egen(g0);J=float(g0.V(g0.th,torch.cat([torch.zeros(1,2),torch.full((1,n),.5)],1).cuda()))+e
w=dict(eval('dict('+json.load(open('natt/slutt/tren_par4_P_s0.json'))['kw']+')'));w.update(sek=s1,wid=wid,N0=6144,N1=8192);o,i,g=tren(sy,k,0,**w);g.pt=0.;g.ka=0.;g.ank=0
b=1e9
for q in range(4):                                             # beste (laveste) grense beholdes: hver av dem er gyldig
    it=stram(g,s2/4,seed=q,wx=1.3);U,I,V0,M,A=ovre(g);b=min(b,U);print('%s n=%d bredde %d, %s, runde %d (%d steg): V0 %.4f tillegg %.4f OEVRE %.5f | J_pinn %.5f (se %.5f) GAP %.4f %%'%(kn,n,wid,i['it'],q,it,V0,I,U,J,se,100*(U/J-1)),flush=True)
    if U==b: np.save('nett/dualb_%s%d.npy'%(kn,n),g.th.cpu().numpy())
U2=ovre(g,nt=104,nx=49,N0=16384,run=10,top=24,seed=5)[0];print('  kontroll med 3x finere (t,x) og 4x flere S-punkter: %.5f mot %.5f; beste grense %.5f GAP %.4f %%'%(U2,U,b,100*(b/J-1)));json.dump(dict(U=b,U_fin=U2,U_siste=U,J=J,se=se),open('natt/fp/dual_%s%d.json'%(kn,n),'w'))
