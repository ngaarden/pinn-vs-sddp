"""Hvor mye betyr sluttvannet? Samme policyer, froe 7: uten hale, med V fra PINN, med V fra SDDP, og lang horisont uten hale"""
from ev import *
from hale import *
t0=time.time();sy=ev_sy();D=Dommer(sy,True);p=json.load(open('natt/ev/par_60.json'));c=KuttZ(p['fil'],sy);th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in p['nett']]);pol=[('kutt',c,c.par([p['sddp'],[0,.85,1]+[0]*8])),('nett',th),('nettk',medkorr(th,p['korr'],4))];VP=pinn_v(sy,True,'nett/ev/t60_w28b60_s0.npy');VS=sddp_v(c,sy)
def vis(t,o): ref=o[0][0];print('%-28s SDDP %.4f utunet %+.3f | PINN %+.3f | PINN+korr %+.3f (se %.3f)  %.0f s'%(t,ref.mean(),pct(o[0][1],ref)[0],pct(o[1].mean(0),ref)[0],*pct(o[2].mean(0),ref),time.time()-t0),flush=True)
for A,P in((8,512),(20,512),(60,256)):
    o=D.run(pol,P=P,years=A,seed=7,my=365,LA=[-3,1,1]);print(A,'aar, snitt slutt-S per policy',[np.round(S.view(K,-1,4)[0].mean(0).tolist(),3).tolist() for S,x,K in D.slutt]);vis('%d aar uten hale'%A,o);vis('%d aar + V fra PINN'%A,medhale(D,o,A,VP));vis('%d aar + V fra SDDP'%A,medhale(D,o,A,VS))
