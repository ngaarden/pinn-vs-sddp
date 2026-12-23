"""Sira-Kvina (hovedstrengen) som 4-magasins kaskade + tofaktor NO2-pris, bare fra aapne data. Skriver data_ekte/sirakvina.json og historiske baner .npz
Kilder: NVE vannkraftdatabase (api.nve.no GetHydroPowerPlantsInOperation), NVE tilsigsserier 2026 (Jogla 26.26, Aardal 26.20, Gjuvvatn 25.24), sirakvina.no/magasiner (volum), Energinet energidataservice.dk (NO2 spot)."""
import json,zipfile,datetime as dt,numpy as np
from scipy.optimize import least_squares
P={r['Navn'].encode('latin1','replace').decode('latin1'):r for r in json.load(open('data_ekte/GetHydroPowerPlantsInOperation.json',encoding='utf8')) if 'SIRA' in r['HovedEier'].upper()}
kv=[next(r for k,r in P.items() if k.startswith(a)) for a in('Duge','Tj','Tonstad')]+[next(r for k,r in P.items() if k.endswith('na-Sira'))]
vol=[1398.,353.,55.+12+3,161.];e=np.array([r['EnEkv'] for r in kv]);GWh=np.array([r['MidProd_91_20'] for r in kv]);Q=np.array([r['Slukeevne'] for r in kv])*31.5576          # Mm3/aar
gj=GWh/e;gj[0]=1398/2.92                                          # Svartevatn: Duges nettotall er etter pumping; bruker selskapets reguleringsgrad 292 %
lok=np.diff(np.r_[0,gj]);F=lok.sum();E=(e*gj).sum();hk=e*F/E;C=np.array(vol)/F;w=lok/F;ub=Q/F
z=zipfile.ZipFile('../storage-floquet-perf/data/nve_tilsig_2026/zip/tekstfil_format_2026.zip')
def serie(n):
    d,v=[],[]
    for l in z.read('txt_nettside_Norden/Norge/'+n).decode('latin1').splitlines()[1:]:
        a=l.split(';')
        if len(a)>1:
            try: v.append(float(a[1]));d.append(dt.date.fromisoformat(a[0][:10]))
            except ValueError: pass
    return np.array(d),np.array(v)
navn=['jogla','jogla','gjuvvatn','aardal'];S={n:serie(n) for n in set(navn)};amp,pk,cv,fit,Hq=[],[],[],[],[]
aar=range(1991,2026)
for n in navn:
    d,v=S[n];y=np.array([q.year for q in d]);doy=np.array([min(q.timetuple().tm_yday,365)-1 for q in d]);G=np.full((len(aar),365),np.nan)
    for i,a in enumerate(aar): m=y==a;G[i,doy[m]]=np.maximum(v[m],0)
    ref=np.nanmean(G[:30]);G/=ref;nm=np.nanmean(G[:30],0);t=(np.arange(365)+.5)/365;A=np.c_[np.ones(365),np.cos(2*np.pi*t),np.sin(2*np.pi*t)];c=np.linalg.lstsq(A,nm,rcond=None)[0];r=np.hypot(c[1],c[2])/c[0]
    sm=np.convolve(np.r_[nm[-15:],nm,nm[:15]],np.ones(31)/31,'valid');amp.append(min(r,.95));pk.append(float(np.arctan2(c[2],c[1])/(2*np.pi)%1));cv.append(float(np.nanstd(np.nanmean(G[:30],1))));fit.append(float(1-((A@c-sm)**2).mean()/sm.var()));Hq.append(np.nan_to_num(G,nan=1.))
Hq=np.array(Hq)                                                   # (magasin, aar, dag), 1 = middel 1991-2020
# pris: NO2 dag, delt paa snittet av de foregaaende 364 dagene (kjent naar beslutningen tas)
acc={}
for ts,a,p in json.load(open('../storage-floquet-perf/data/prices_NO2_SE3.json')):
    if a=='NO2': k=ts[:10];u=1. if ts<'2025-10-01' else .25;s,n=acc.get(k,(0,0));acc[k]=(s+u*p,n+u)
D=sorted(acc);D=[q for q in D if acc[q][1]>12];p=np.array([acc[q][0]/acc[q][1] for q in D]);dd=np.array([dt.date.fromisoformat(q) for q in D]);cs=np.r_[0,p.cumsum()];lv=np.full(len(p),np.nan);lv[364:]=(cs[364:-1]-cs[:-365])/364;y=p/lv
tt=np.array([(q.timetuple().tm_yday-.5)/365 for q in dd]);kal=np.array([dt.date(2013,1,1)<=q<dt.date(2020,1,1) for q in dd]);B=np.c_[np.ones(kal.sum()),np.cos(2*np.pi*tt[kal]),np.sin(2*np.pi*tt[kal])];b=np.linalg.lstsq(B,y[kal],rcond=None)[0];mu_amp=float(b[1]/b[0]);res=y/b[0]-1-mu_amp*np.cos(2*np.pi*tt);rk=res[kal];rk=rk-rk.mean()
lag=np.r_[0:15,20:200:10];ac=np.array([(rk[:len(rk)-k]*rk[k:]).mean() for k in lag]);h=lambda q:np.exp(q[0])*np.exp(-np.exp(q[1])*lag/365)+np.exp(q[2])*np.exp(-np.exp(q[3])*lag/365);r=least_squares(lambda q:(h(q)-ac)/ac[0],[np.log(ac[0]*.3),np.log(30.),np.log(ac[0]*.7),np.log(3.)],bounds=([-12,np.log(8),-12,np.log(.8)],[2,np.log(80),2,np.log(8)]));v1,a1,v2,a2=np.exp(r.x)
fac=[[float(a1),float(np.sqrt(2*a1*v1)),0.,1.,0.],[float(a2),float(np.sqrt(2*a2*v2)),0.,1.,0.]]
u=dict(hk=hk.tolist(),C=C.tolist(),w=w.tolist(),ubar=ub.tolist(),amp=amp,peak=pk,nu=(np.array(cv)*w).tolist(),eps=(.1*hk/ub).tolist(),gamma=.025,mu_amp=mu_amp,fac=fac,F_Mm3=F,E_GWh=E,
  kal=dict(tilsig_R2=fit,tilsig_cv=cv,pris_nivaa=float(b[0]),pris_fase=float(np.arctan2(b[2],b[1])/(2*np.pi)),pris_sd=float(rk.std()),modell_sd=float(np.sqrt(v1+v2)),acf_rms=float(np.sqrt((r.fun**2).mean())),skjevhet=float(((rk/rk.std())**3).mean()),kurt=float(((rk/rk.std())**4).mean()),GWh=GWh.tolist(),Mm3=gj.tolist(),vol=vol))
json.dump(u,open('data_ekte/sirakvina.json','w'),indent=1)
# Kalman-filter: deler observert dagsavvik i rask og langsom faktor (bare fortid)
dtd=1/365;Ph=np.exp(-np.array([a1,a2])*dtd);Qk=np.diag(np.array([v1,v2])*(1-Ph**2));X=np.zeros((len(y),2));m=np.zeros(2);V=np.diag([v1,v2]);rs=y/b[0]-1-mu_amp*np.cos(2*np.pi*tt)
for i in range(len(y)):
    m=Ph*m;V=Ph[:,None]*V*Ph+Qk
    if np.isfinite(rs[i]): s=V.sum()+1e-8;K=V.sum(1)/s;m=m+K*(rs[i]-m.sum());V=V-np.outer(K,V.sum(0))
    X[i]=m
ix=[i for i,q in enumerate(dd) if q>=dt.date(2013,1,1) and not(q.month==2 and q.day==29)]
np.savez('data_ekte/hist.npz',x=X[ix],lv=lv[ix]*b[0],p=p[ix],dato=np.array([str(dd[i]) for i in ix]),Hq=Hq,aar=np.array(list(aar)))
if __name__=='__main__':
    for k in('hk','C','w','ubar','amp','peak','nu','eps','mu_amp','fac','F_Mm3','E_GWh'): print(k,np.round(u[k],4).tolist())
    print({k:np.round(v,3).tolist() for k,v in u['kal'].items()});ys=np.array([q.year for q in dd])
    print('avvik per aar (snitt, sd, maks):',{int(a):np.round([np.nanmean(rs[ys==a]),np.nanstd(rs[ys==a]),np.nanmax(rs[ys==a])],2).tolist() for a in range(2013,2027)});print('hist dager',len(ix),dd[ix[0]],dd[ix[-1]])
