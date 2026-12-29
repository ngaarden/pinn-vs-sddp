"""PINN med d=1..4 prisfaktorer paa n=4 (nattens oppskrift, uendret), og forenklet PINN som bare ser en samlet faktor. python fp_tren.py par|kas"""
from fp_gnk import *
kn=sys.argv[1];k=kn=='kas';n=4;S=dict(N0=4096,N1=6144,lslutt=1e-5,tau=.3)
def samlet(sy):
    """en OU-prosess med samme varians og ukekorrelasjon som summen av fellesfaktorene"""
    q=[(a,s*s*(1+c*c/2)/(2*a),c) for (a,s,c,pc,pz) in sy.fac if pc or k];v=sum(w for _,w,_ in q);ac=sum(w*math.exp(-a/52) for a,w,_ in q)/v;a=-52*math.log(ac);c=q[0][2]*q[0][1]/v;return (a,math.sqrt(2*a*v/(1+c*c/2)),c,1.,0.)
json_=[]
for sek in((10,20) if k else(5,10)):
    for d in(1,2,3,4):
        sy=fpsys(n,k,d);w=dict(S);w.update(maks=4,sek=60);tren(sy,k,0,**w)
        for sd in(0,1,2):
            o,i,g=tren(sy,k,sd,sek=sek,**S);np.save(f'nett/fp/{kn}4_d{d}_t{sek}_s{sd}.npy',o['slutt'].cpu().numpy());json_.append(dict(kn=kn,d=d,sek=sek,seed=sd,it=i['it'],mse=float(i['mse'])));print(kn,'d=%d %ds s%d: %d steg mse %.1e'%(d,sek,sd,i['it'],i['mse']),flush=True)
        if d>1 and sek==(20 if k else 10):
            s1=fpsys(n,k,fac=[samlet(sy)]);tren(s1,k,0,**w);o,i,g=tren(s1,k,0,sek=sek,**S);np.save(f'nett/fp/{kn}4_d{d}_samlet.npy',o['slutt'].cpu().numpy());print(kn,'samlet d=%d fac %s: %d steg mse %.1e'%(d,np.round(s1.fac[0],3),i['it'],i['mse']),flush=True)
json.dump(json_,open(f'natt/fp/tren_{kn}.json','w'))
