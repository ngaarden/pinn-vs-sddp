"""Vannregnskap: hvor mye vann gir/tar klippingen i simulatoren per metode?  VANN=1|2|4 python vann.py ekte|kas|par [my]"""
import os,sys;from ekte import *
kn=sys.argv[1];my=int(sys.argv[2]) if len(sys.argv)>2 else (365 if kn=='ekte' else 100);mode=os.environ.get('VANN','0');t0=time.time();sd=79;T=lambda fs:torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in fs])
if kn=='ekte':
    p=json.load(open('natt/fp/ekte_par%s.json'%os.environ.get('PAR','_g12')+''));sy=ekte_sy();k=True;c=KuttG(p['fil'],sy);th=T(p['nett']);pk=p['korr'];ps=p['sddp']
elif kn=='kas': sy=fpsys(4,True,1);k=True;c=KuttG('kutt/kasL/kas_n4_d1_5_800.json',sy);th=T([f'nett/kas4_P_s{i}.npy' for i in range(5)]);pk=json.load(open('natt/korr_kasP.json'))['par'];ps=json.load(open('natt/tun_kas_n4_K5_W52_250.json'))['par']
else: sy=fpsys(4,False,1);k=False;c=KuttG('kutt/fprL/par_n4_d1_5_Lslutt.json',sy);th=T([f'nett/fpr/P4_d1_s{i}.npy' for i in range(5)]);pk=json.load(open('natt/korr_par4.json'))['par'];ps=json.load(open('natt/tun_par_n4_K5_W52_250.json'))['par']
raa=[0,.85,1]+[0]*8 if k else [0,1,0,0,0,0,.85]
def kjoer(sy,tit):
    D=Dommer(sy,k);o=D.run([('kutt',c,c.par([ps,raa])),('nett',th),('nettk',medkorr(th,pk,4))],P=1024,years=20,seed=sd,my=my,LA=1);ref=o[0][0];V=[o[0][0],o[0][1],o[1].mean(0),o[2].mean(0)];F=[D.flom[0][0],D.flom[0][1],D.flom[1].mean(),D.flom[2].mean()]
    for a,v,f in zip(('SDDP tunet','SDDP utunet','PINN','PINN+korr'),V,F): print('%-5s my=%d %-10s VANN=%s %-12s verdi %.4f  mot SDDP %+.3f (se %.3f) %%  vann %.3f %% av aarlig energi'%(kn,my,tit,mode,a,v.mean(),*pct(v,ref),100*float(f)),flush=True)
kjoer(sy,'normal')
if mode=='1': kjoer(dataclasses.replace(sy,nu=[0.]*4),'uten stoey')
print('%.0f s'%(time.time()-t0))
