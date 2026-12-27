"""Builds every figure in report/fig from stored raw data. No simulation, no typed-in results.
Run from anywhere:  python report/lag_figurer.py"""
import json
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t as tf
R=Path(__file__).resolve().parent;D=R/'data';V=R.parent/'v2/results';(R/'fig').mkdir(exist_ok=True)
J=lambda p:json.load(open(p,encoding='utf-8'))
INK,GRAY,GRID,AX='#191919','#666666','#e7e7e7','#c2c2c2';BL,OR,AQ='#257de0','#f47230','#00b894'
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral'],'mathtext.fontset':'stix','font.size':9,'axes.labelsize':9,'axes.titlesize':9.5,'axes.titlelocation':'left','xtick.labelsize':8.5,'ytick.labelsize':8.5,'legend.fontsize':8.5,'legend.frameon':False,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':AX,'axes.labelcolor':INK,'xtick.color':GRAY,'ytick.color':GRAY,'text.color':INK,'axes.grid':True,'grid.color':GRID,'grid.linewidth':.6,'axes.axisbelow':True,'lines.linewidth':1.6,'pdf.fonttype':42,'savefig.dpi':300})
def lagre(f,n):
    for e in('pdf','png'): f.savefig(R/'fig'/f'{n}.{e}',bbox_inches='tight',pad_inches=.03)
    plt.close(f)
def ki(X):
    """mean and 95 % half-width: Student t over training seeds plus path noise, as in v2/analysis/kas_tabell.py"""
    X=np.asarray(X,float);K=len(X);m=X.mean(1);b=X.mean(0).std(ddof=1)/X.shape[1]**.5
    return m.mean(),((tf.ppf(.975,K-1)*m.std(ddof=1)/K**.5)**2+(1.96*b)**2)**.5
def kas(n): z=np.load(V/f'kasdom_{n}.npz');return {k:z[k].astype(float) for k in z.files}
def robust():
    Z=np.load(V/'robust_baner_mag.npz');return lambda test,nett:np.stack([np.concatenate([Z[f'{test}|{s}|{q}'] for s in(131,137)]) for q in nett])
V1=[f'v1 s{i}' for i in range(5)];VS=[f'v2 S{i}' for i in range(5)];VW=['W1','W2','W3']

def tid():
    """gain against the 13,201 s SDDP on four CPU cores. The SDDP rows were stored relative to the 6,605 s run; the shift between the two references
    is measured with the three networks judged against both (same seeds)."""
    P=J(D/'pareto_ev.json');K=J(D/'slutt_kontroll.json')['Sira-Kvina'];ks=[k for k in P if k.startswith('SDDP')]
    c=['nett/ev/t60_w28cpu4_s*.npy','nett/ev/t300_w28cpu4_s*.npy'];sh=np.mean([np.array(P[k]['froe%d'%s][:3])-np.array(K['froe'][str(s)][k]['alle'][:3]) for k in c for s in(71,73)])
    sd=sorted((P[k]['sek'],np.mean([np.mean(P[k]['froe%d'%s]) for s in(71,73)])-sh) for k in ks)+[(K['sddp']['sek'],0.)]
    pi=[(t,np.array([K['froe'][str(s)][k]['alle'] for s in(71,73)]).mean(0)) for t,k in zip((60,300),c)];return np.array(sd),pi,sh
def fig_tid():
    sd,pi,sh=tid();f,a=plt.subplots(figsize=(6.4,3.7));x1,xr=pi[-1][0],sd[-1,0];assert (pi[0][1]<-1e-3).sum()==4 and (pi[-1][1]>0).all()
    a.axhline(0,color=GRAY,lw=1,ls='--');a.plot(sd[:,0],sd[:,1],'-o',color=OR,ms=6,lw=2,label='tuned SDDP');a.plot([p[0] for p in pi],[p[1].mean() for p in pi],'-s',color=BL,ms=6.5,lw=2,label='HJB-PINN (stage 1), mean of five seeds')
    for t,q in pi: a.plot([t]*5,q,'o',mfc='none',mec=BL,ms=4.5,mew=.9,alpha=.8,label='HJB-PINN, single seeds' if t==60 else None)
    a.annotate('after 5 min all five seeds\nare above the reference',(x1,pi[-1][1].max()),(x1*1.35,.0335),va='center',fontsize=8.5,arrowprops=dict(arrowstyle='-',color=GRAY,lw=.8,shrinkB=4))
    a.annotate('',(xr,.008),(x1,.008),arrowprops=dict(arrowstyle='<->',color=GRAY,lw=1,shrinkA=0,shrinkB=0));a.text((x1*xr)**.5,.0095,'%.0f times the computing time'%(xr/x1),ha='center',va='bottom',fontsize=8.5)
    a.text(48,.0012,'SDDP after 220 min',fontsize=8.5,color=GRAY,va='bottom')
    a.set_xscale('log');a.set_xlim(45,18000);a.set_ylim(-.065,.04);a.set_xticks([60,300,800,2500,6600,13200],['1 min','5 min','13 min','42 min','110 min','220 min']);a.minorticks_off();a.set_ylabel('value relative to SDDP\nafter 220 min (%)');a.set_xlabel('computing time on the same four CPU cores (logarithmic)');a.legend(loc='lower right');a.xaxis.grid(False);lagre(f,'fig_time_to_quality')
def fig_faktor():
    f,ax=plt.subplots(1,2,figsize=(6.6,2.75),sharey=True);C=['#84b9f3','#257de0','#0e3d7e'];M='o^s'
    for a,kn,ds,ts,ti in((ax[0],'par',range(1,9),('2','5','10'),'(a) four parallel reservoirs'),(ax[1],'kas',(1,2,4,8),('4','10','20'),'(b) four-reservoir cascade')):
        for t,c,m in zip(ts,C,M): a.plot(ds,[-min(J(D/f'skal_{kn}_d{d}.json')['dv'][t]) for d in ds],'-'+m,color=c,ms=5,label=f'{t} s of training')
        a.set_yscale('log');a.set_xticks(list(ds));a.set_xlabel('number of stochastic price factors');a.set_title(ti);a.xaxis.grid(False);a.minorticks_off()
        a.legend(loc='lower right' if kn=='par' else 'lower left')
    ax[0].set_yticks([.001,.01,.1,1],['0.001','0.01','0.1','1']);ax[0].set_ylim(4e-4,1);ax[0].set_ylabel('distance to long-trained\nPINN, worst seed (%)');f.tight_layout(w_pad=1.2);lagre(f,'fig_price_factors')
# (label, tag, verdict file with the v1 networks, verdict file with the v2 networks): all against SDDP with separate tuned values per reservoir, seeds 131 and 137
SYS=[('Sira–Kvina, 4 res., 3 factors',None,None,None),('cascade, 4 res., 1 factor','n4_d1','n4_d1_mag','n4_d1_mag'),('cascade, 8 res., 1 factor','n8_d1','n8_d1_mag','n8_d1_mag'),('cascade, 16 res., 1 factor','n16_d1','n16_d1_mag','n16_d1_mag'),('cascade, 32 res., 1 factor','n32_d1','n32_d1_v1mag','n32_d1_mag'),('cascade, 16 res., 3 factors','n16_d3','n16_d3_v1mag','n16_d3_mag'),('cascade, 16 res., 4 factors','n16_d4','n16_d4_v1mag','n16_d4_mag'),('cascade, 32 res., 4 factors','n32_d4',None,'n32_d4_480min_mag_f131')]
def par(s):
    """(v1, v2) for one row of SYS, nets x paths; v1 is None where no v1 network exists"""
    if s[1] is None: r=robust();return r('kalibrert',V1),r('kalibrert',VW)
    for m in s[2:]: assert m is None or set(J(V/f'kasdom_{m}.json')['froe'])=={'131','137'}
    return kas(s[2])['v1'] if s[2] else None,kas(s[3])['v2']
K11=('n32_d4_30min','n32_d4_60min','n32_d4','n32_d4_180min_f107','n32_d4_240min_f107','n32_d4_480min_f131');KMAG=('n32_d4_240min_mag_f131','n32_d4_480min_mag_f131')
def kurve(M=K11): return [(J(V/f'kasdom_{m}.json')['sddp']['sek'],J(V/f'kasdom_{m}.json')['sddp']['sveip'],*ki(kas(m)['v2'])) for m in M]
def fig_v2():
    f,(a,b)=plt.subplots(1,2,figsize=(6.6,3.3),gridspec_kw=dict(width_ratios=[1.45,1]));y=np.arange(len(SYS))[::-1]
    for i,s in enumerate(SYS):
        for X,dy,c,mk,l in zip(par(s),(.17,-.17),(OR,BL),'so',('before (v1)','after (v2)')):
            if X is None: continue
            g,h=ki(X);a.plot(X.mean(1),[y[i]+dy]*len(X),mk,mfc='none',mec=c,ms=3.6,mew=.8,alpha=.75);a.errorbar(g,y[i]+dy,xerr=h,fmt=mk,color=c,ms=5,capsize=2.5,lw=1.3,label=l if i==0 else None)
    a.axvline(0,color=GRAY,lw=1);a.set_yticks(y,[s[0] for s in SYS],color=INK);a.set_xlabel('gain over the stronger SDDP (%)');a.yaxis.grid(False);a.legend(loc='lower left',bbox_to_anchor=(-.02,.1),handletextpad=.3);a.set_title('(a) all systems')
    for M,c,mk,l,fmt in((K11,GRAY,'D','11 parameters','--'),(KMAG,BL,'o','separate values\nper reservoir','-')):
        k=kurve(M);b.errorbar([q[0]/60 for q in k],[q[2] for q in k],[q[3] for q in k],fmt=fmt+mk,color=c,ms=4.5,capsize=2.5,lw=1.3,label=l)
    b.axhline(0,color=GRAY,lw=1);b.set_xscale('log');b.set_xticks([30,60,120,240,480],['0.5','1','2','4','8']);b.minorticks_off();b.set_xlim(25,600);b.set_ylim(0,.34);b.set_xlabel('SDDP time (hours)');b.set_ylabel('gain over SDDP (%)');b.xaxis.grid(False);b.set_title('(b) 32 res., 4 factors');b.legend(loc='upper right',title='SDDP correction',title_fontsize=8.5)
    f.tight_layout(w_pad=1);lagre(f,'fig_adjoint_scaling')
TEST={'kalibrert':'calibrated model'};NAVN=['calibrated model','price volatility × 1.5','price volatility × 0.7','inflow −20 %','inflow +20 %','inflow one month earlier','weather variability × 2']
def fig_robust():
    r=robust();T=[e['test'] for e in J(V/'robust_mag.json')['sim']];f,a=plt.subplots(figsize=(5.6,2.9));y=np.arange(len(T))[::-1]
    for N,dy,c,mk,l in((V1,.15,OR,'s','before adjoint training (five nets)'),(VW,-.15,BL,'o','after adjoint training (three wide nets)')):
        q=np.array([ki(r(t,N)) for t in T]);a.errorbar(q[:,0],y+dy,xerr=q[:,1],fmt=mk,color=c,ms=5,capsize=2.5,lw=1.3,label=l)
    a.axvline(0,color=GRAY,lw=1);a.set_yticks(y,NAVN,color=INK);a.set_xlabel('gain over the stronger SDDP (%)');a.yaxis.grid(False);a.set_xlim(-.005,.21);a.legend(loc='upper center',bbox_to_anchor=(.42,1.2),ncol=2,columnspacing=1,handletextpad=.3);print(T);lagre(f,'fig_model_error')
LS=[('Sira–Kvina, 4 res., 3 factors','Sira-Kvina'),('cascade, 4 res., 1 factor','n=4, 1 faktor'),('cascade, 8 res., 1 factor','n=8, 1 faktor'),('cascade, 16 res., 1 factor','n=16, 1 faktor'),('cascade, 32 res., 1 factor','n=32, 1 faktor'),('cascade, 16 res., 3 factors','n=16, 3 faktorer'),('cascade, 16 res., 4 factors','n=16, 4 faktorer')]
def laast(s):
    """locked test: [(five networks averaged over seeds 101 and 103, larger of the two standard errors)] before and after the last v1 step"""
    F=J(D/'slutt_laast.json')[s]['froe'];k=[q for q in F['101'] if q!='SDDP' and '+korr' not in q];k=('nett/ev/t60_w28L_s*.npy','nett/ev/t60_w28dirv_s*.npy') if s=='Sira-Kvina' else (k[1],k[0])
    return [(np.mean([F[x][q]['alle'] for x in('101','103')],0),max((F[x][q]['se_bane']**2+F[x][q]['se_nett']**2)**.5 for x in('101','103'))) for q in k]
def fig_laast():
    f,a=plt.subplots(figsize=(5.8,3.3));y=np.arange(len(LS))[::-1]
    for i,(n,s) in enumerate(LS):
        for (X,se),dy,c,mk,l in zip(laast(s),(.17,-.17),(OR,BL),'so',('before the last v1 step','v1 as judged')):
            a.plot(X,[y[i]+dy]*len(X),mk,mfc='none',mec=c,ms=3.8,mew=.8,alpha=.75);a.errorbar(X.mean(),y[i]+dy,xerr=2*se,fmt=mk,color=c,ms=5.2,capsize=2.5,lw=1.3,label=l if i==0 else None)
    a.axvline(0,color=GRAY,lw=1);a.set_yticks(y,[n for n,_ in LS],color=INK);a.set_xlabel('gain over tuned SDDP (%)');a.yaxis.grid(False);a.legend(loc='upper center',bbox_to_anchor=(.4,1.13),ncol=2,columnspacing=1.2,handletextpad=.3);lagre(f,'fig_locked_test')
def r2(): k=J(D/'vaer.json')['kal'];d,m=np.array(k['data']),np.array(k['modell']);return k['k'],d,m,1-((d-m)**2).sum()/((d-d.mean())**2).sum()
def fig_vaer():
    k,d,m,r=r2();q=J(D/'vaer.json')['kal']['kvantiler'];f,(a,b)=plt.subplots(1,2,figsize=(6.6,2.6))
    a.plot(k,m,'-',color=BL,label='model');a.plot(k,d,'o',color=OR,ms=5.5,label='gauges');a.set_xscale('log');a.set_xticks([1,3,7,14,30,91,365],['1','3','7','14','30','91','365']);a.minorticks_off();a.set_ylim(0,.85);a.set_xlabel('averaging window (days)');a.set_ylabel('standard deviation of\nnormalised inflow');a.legend(loc='lower left');a.xaxis.grid(False);a.set_title('(a) variability, $R^2=%.2f$'%r)
    p=[100*x for x in q['p']];x=range(len(p));b.plot(x,q['modell'],'-',color=BL,label='model');b.plot(x,q['data'],'o',color=OR,ms=5.5,label='gauges');b.set_xticks(x,['%g'%z for z in p]);b.set_xlabel('percentile of daily inflow (%)');b.set_ylabel('normalised inflow');b.set_title('(b) distribution, tails too thin');b.xaxis.grid(False);b.legend(loc='upper left');f.tight_layout(w_pad=1.5);lagre(f,'fig_inflow_calibration')
if __name__=='__main__':
    for g in(fig_vaer,fig_tid,fig_faktor,fig_v2,fig_robust,fig_laast): g()
    sd,pi,sh=tid();print('reference shift %.4f'%sh,sd.round(4).tolist(),[(t,q.mean().round(4)) for t,q in pi]);print('R2 %.4f'%r2()[3])
    for s in SYS: print(s[0],*('%+.3f ± %.3f'%ki(X) if X is not None else 'no v1' for X in par(s)))
    for M in(K11,KMAG): print([('%.0f s'%q[0],q[1],'%+.3f ± %.3f'%q[2:]) for q in kurve(M)])
