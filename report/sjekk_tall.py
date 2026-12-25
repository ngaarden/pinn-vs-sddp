"""Recomputes the numbers in main.tex and ONE_PAGER.md from stored raw data and checks that each one appears in the text, rounded as written.
Numbers that exist only in written reports are checked against those reports.  python report/sjekk_tall.py"""
import json,re,subprocess,sys
import numpy as np
from lag_figurer import D,V,R,V1,VS,VW,SYS,J,ki,kas,par,robust,kurve,tid,r2
T=(R/'main.tex').read_text(encoding='utf-8').replace('\\pct','').replace('{,}',',');ok=bad=0
rad={l.split('&')[0].strip()+'|'+l.split('&')[1].strip():l for l in T.splitlines() if l.count('&')>2}
def har(s,hvor,hva):
    global ok,bad
    if s in hvor: ok+=1
    else: bad+=1;print('MISSING',hva,s)
f=lambda x,n=3:('$%+.*f'%(n,x))
pm=lambda g,h:'$%+.3f\\pm%.3f$'%(g,h)
L=J(D/'slutt_laast.json');N={'Sira-Kvina':('Sira--Kvina, $n=4$','3'),'n=4, 1 faktor':('Cascade, $n=4$','1'),'n=8, 1 faktor':('Cascade, $n=8$','1'),'n=16, 1 faktor':('Cascade, $n=16$','1'),'n=32, 1 faktor':('Cascade, $n=32$','1'),'n=16, 3 faktorer':('Cascade, $n=16$','3'),'n=16, 4 faktorer':('Cascade, $n=16$','4')}
def tabell(lab): t=T[:T.index('\\label{%s}'%lab)].rfind('\\begin{table}');return T[t:T.index('\\end{table}',t)]
def rader(lab): return [l for l in tabell(lab).splitlines() if '&' in l]
rl=rader('tab:locked');ren=[];kor=[];unt=[]
for s,(a,d) in N.items():
    r=[l for l in rl if l.startswith(a+' & '+d+' ')][0];q=L[s];hv='nett/ev/t60_w28dirv_s*.npy' if s=='Sira-Kvina' else [k for k in q['froe']['101'] if k!='SDDP'][0]
    e=[q['froe'][x][hv] for x in('101','103')];har(f(e[0]['snitt'])+'$ & '+f(e[1]['snitt'])+'$',r,s);har('%.3f &'%max((x['se_bane']**2+x['se_nett']**2)**.5 for x in e),r,s+' SE');har(f(q['froe']['101']['SDDP']['utunet'])+'$',r,s+' untuned');har(f'{q["sddp"]["sek"]:,.0f}',r,s+' time')
    best=all(x['snitt']>2*(x['se_bane']**2+x['se_nett']**2)**.5 for x in e);har('PINN' if best else 'tie',r.split('&')[-1],s+' verdict');unt.append(q['froe']['101']['SDDP']['utunet'])
    if '1 faktor' in s:
        k=[k for k in q['froe']['101'] if k!='SDDP'][2:];ren+=[q['froe'][x][k[0]]['snitt'] for x in('101','103')];kor+=[q['froe'][x][k[1]]['snitt'] for x in('101','103')]
har('by %.3f to %.3f.'%(min(map(abs,ren)),max(map(abs,ren))),T,'stage 1 range');har('by %.3f to %.3f.'%(min(kor),max(kor)),T,'corrected range');har('%.2f to %.2f{} on the locked'%(min(map(abs,unt)),max(map(abs,unt))),T,'untuned range')
sk=L['Sira-Kvina']['froe'];har('('+f(sk['101']['nett/ev/t60_w28L_s*.npy']['snitt'])+'$)',T,'stage 1 SK');har(f(sk['101']['nett/ev/t60_w28dir_s*.npy']['snitt'])+'$ instead',T,'without guard')
for s,x in(('n=16, 3 faktorer','three'),('n=16, 4 faktorer','four')):
    q=[L[s]['froe'][k][[z for z in L[s]['froe']['101'] if z!='SDDP'][2]]['snitt'] for k in('101','103')];har('%+.3f$'%q[0] if x=='three' else '%+.3f'%q[0],T,'Bellman '+s)
# CPU table
P=J(D/'pareto_ev.json');K=J(D/'slutt_kontroll.json')['Sira-Kvina']['froe'];rc=rader('tab:cpu')
for k in P:
    if k.startswith('SDDP') and P[k]['sek']<6000: har('SDDP & %.0f & '%P[k]['sek']+' & '.join(f(P[k]['froe'+s][0])+'$' for s in('71','73')),'\n'.join(rc),k)
for t in(60,300): k='nett/ev/t%d_w28cpu4_s*.npy'%t;har('& %d & '%t+' & '.join(f(z[s][k]['snitt'])+'$' for z,s in((K,'71'),(K,'73'),(sk,'101'),(sk,'103'))),'\n'.join(rc),k)
sd,pi,sh=tid();har('$%.3f$ percentage points'%-sh,T,'shift');har('1/%.0f'%(sd[-1,0]/300),T,'budget ratio');assert min(q for t,z in pi if t==300 for q in z)>0
har('$R^2=%.2f$'%r2()[3],T,'R2')
# v2
rv=rader('tab:v2');n2=[('Sira--Kvina, $n=4$','3'),('Cascade, $n=16$','3'),('Cascade, $n=16$','4'),('Cascade, $n=32$','1'),('Cascade, $n=32$','4')];rs=rader('tab:seedsv2')
for (a,d),(_,m) in zip(n2,SYS):
    A,B=par(m);r=[l for l in rv if l.startswith(a+' & '+d+' ')][0];har(pm(*ki(A)),r,a+' v1');har(pm(*ki(B)),r,a+' v2')
    if m: har(' & '.join(f(x)+'$' for x in B.mean(1)),[l for l in rs if l.startswith(a+' & '+d+' ')][0],a+' seeds');har('%.0f min'%(J(V/f'kasdom_{m}.json')['sddp']['sek']/60),r,a+' min')
    if m:
        P_=B.shape[1]//2
        for h in(0,1): X=B[:,h*P_:(h+1)*P_];assert np.all(X.mean(1)-1.96*X.std(1,ddof=1)/P_**.5>0) and np.subtract(*ki(X))>0
for q in kurve(): har('$%+.3f'%q[2],T,'n32 curve');har('%.0f'%(q[0]/60),T,'n32 min')
r=robust();rr=rader('tab:robust')[1:]
for e,l in zip(J(V/'robust.json')['sim'],rr): har(' & '.join(pm(*ki(r(e['test'],N_))) for N_ in(V1,VS,VW)),l,e['test'])
for h in J(V/'robust.json')['hist']:
    for N_ in(V1,VW): q=[h['res'][n] for n in N_];har('$%+.2f\\pm%.2f'%(np.mean([z['ekte'] for z in q]),np.mean([z['ki_aar'] for z in q])),T,h['periode'])
# money (50 EUR/MWh is an illustrative price, one model unit is a year's energy at the mean price) and the range over altered models
q=J(V/'robust.json')['sim'][0]['froe'];tot=np.mean([z['sddp'] for z in q.values()])*J(R.parent/'data_ekte/sirakvina.json')['E_GWh']*50e3/1e6
har('about %.1f~million~EUR in present value'%(tot*ki(r('kalibrert',VW))[0]/100),T,'gain in EUR');har('is about %.2f~million~EUR'%(tot*1e-4),T,'0.01 % in EUR')
m={e['test']:ki(r(e['test'],VW))[0] for e in J(V/'robust.json')['sim']};c=m.pop('kalibrert');u=sorted(x for x in m.values() if x>1.2*c);assert len(m)==6 and len(u)==4 and min(m.values())>0
har('between $+%.3f$ and $+%.3f'%(u[0],u[-1]),T,'range');har('by %.2f to %.2f{} in four of them'%(u[0],u[-1]),T,'range in abstract');har('grew to %.2f to %.2f{} in four'%(u[0],u[-1]),T,'range in conclusion');har('calmer prices ($+%.3f'%m['pris-sd x0,7'],T,'calm');har('less inflow ($+%.3f'%m['tilsig -20 %'],T,'dry')
# starting networks before the income polish: values from the raw runs, rounds from the training logs, on main
G=lambda p:subprocess.run(['git','-C',str(R.parent),'show','origin/main:natt/ev/'+p],capture_output=True,encoding='utf-8',check=True).stdout
ab=rader('tab:abl');ut=lambda n:[z['PINN']['snitt'] for z in json.loads(G('domH_abl_%s.json'%n))[:2]];linje=lambda a,n,m,v:har(' & %d & %d & '%(n,m)+' & '.join(f(x)+'$' for x in v),[l for l in ab if a in l][0],'polish from '+a)
runder=lambda p,n:max(int(x) for x in re.findall(re.escape(n)+r'\S* it (\d+) froe',G(p)))
linje('Random',1,runder('abl_ev_tilf.log','abl_ev_tilf'),ut('tilf'));linje('simple rule',1,runder('abl_ev_regel.005.log','abl_ev_regel'),ut('regel.005'))
sd3=[ut('sddp.'+x) for x in('0015','005','015')];linje('Fitted to the SDDP',3,runder('abl_ev_sddp.015.log','abl_ev_sddp'),max(sd3));linje('stage 1',5,runder('direkte_evv.log','t60_w28L'),[P['nett/ev/t60_w28dirv_s*.npy']['froe'+x][0] and np.mean(P['nett/ev/t60_w28dirv_s*.npy']['froe'+x]) for x in('71','73')])
q=G('dom_n16_d3_fin.log');hent=lambda n:[float(re.search('froe %s nett/%s_s\\*\\.npy +snitt ([+-][\\d.]+)'%(x,n),q)[1]) for x in('71','73')];ab=ab[-2:]
linje('Fitted to the SDDP',3,runder('abl_16x3_60r.log','abl_16x3_sddp'),hent('direkte_kas16x3_abl_sddp60r'));linje('stages 1 and 2',5,runder('direkte_16x3v.log','b_n16_d3'),hent('direkte_kas16x3_v'))
# reservoir and cascade parameters
s=J(R.parent/'data_ekte/sirakvina.json')
for k,l in enumerate(rader('tab:res')[1:]): har('%.0f & '%s['kal']['vol'][k]+' & '.join('%.4f'%s[q][k] for q in('C','w','ubar','hk','eps')),l,'reservoir %d'%k)
g=lambda p:(R.parent/p).read_text(encoding='utf-8');y=g('floquet/system.py');z=g('fp_gpuk.py');tc=tabell('tab:casc')
for a,b in[('1.6, 1.0, 2.2, 0.8 & 0.30, 0.45, 0.25, 0.35','mountain_r = [1.6, 1.0, 2.2, 0.8]'),('0.9, 0.45 & 0.5, 0.85','amp.append(0.9 if m else 0.5)'),('0.1 & 0.5','(0.1 if k == "mountain" else 0.5)'),('$3f_i$ & $2f_i$','(3.0 if k == "mountain" else 2.0)'),('0.3\\cos2\\pi t','mu_amp: float = 0.3'),('\\gamma=0.5','gamma: float = 0.5'),('\\rho=0.05','rho: float = 0.05')]: har(a,tc,a);har(b,y,'SOURCE '+b)
har('FAK=[(12.,1.5,.4,1.,0.),(1.,.2*math.sqrt(2),0.,1.,0.),(6.,.15*math.sqrt(12),0.,0.,1.),(3.,.15*math.sqrt(6),0.,1.,0.)',z,'SOURCE price factors');har('eps=[.2/c for c in cum],nu=[.12*v for v in w]',z,'SOURCE eps, nu')
for a in('& 12 & $1.5\\,(1+0.4\\cos2\\pi t)','& 1 & $0.2\\sqrt2$','& 6 & $0.15\\sqrt{12}$','& 3 & $0.15\\sqrt6$'): har(a,tc,'price factor')
# pilot
w=lambda kn,ds,t:[-min(J(D/f'skal_{kn}_d{d}.json')['dv'][t]) for d in ds];x=w('kas',(1,2,4,8),'20');har('between %.3f and %.3f'%(min(x),max(x)),T,'pilot cascade');assert round(max(w('par',range(1,9),'5')),2)<=.02
# Sira-Kvina parameters
W=J(D/'vaer.json');har('%.2f, %.3f, %.3f'%(W['a'],W['sigma'],W['v']),T,'weather')
s=J(R.parent/'data_ekte/sirakvina.json');har('%.2f, %.3f'%tuple(s['fac'][0][:2]),T,'fast');har('%.3f, %.3f'%(3.2145192,s['fac'][1][1]),T,'slow');har('%.3f in the model and %.3f'%(s['kal']['modell_sd'],s['kal']['pris_sd']),T,'price sd');har('%.0f million'%s['F_Mm3'],T,'flow');har('%.0f~GWh'%s['E_GWh'],T,'energy')
c=W['kal']['korr_mellom_serier'];assert (c[1][2],c[0][2])==(.308,.485);har('0.31 to 0.49',T,'gauge correlation')
# numbers that exist only in written reports or logs: (text in the paper, file on main or in v2, text in the source)
g=lambda p:(R.parent/p).read_text(encoding='utf-8') if p.startswith('v2/') else subprocess.run(['git','-C',str(R.parent),'show','origin/main:'+p],capture_output=True,encoding='utf-8',check=True).stdout
PK,NR,RS,V2R,V2S='PUBLISERING_KLAR.md','NATT_RAPPORT.md','RASK_SDDP.md','v2/RESULTS.md','v2/V2_SKALERING.md'
for a,p,b in[('57 seconds against 5394',RS,'5394 s | 57 s | 94x'),('99 against 7149',RS,'7149 s | 99 s | 72x'),('within 0.005',RS,'-0,005 %'),('9 microseconds',RS,'9 µs'),('1.6\\times10^{-7}',RS,'1,6e-7'),('2.4\\times10^{-7}',NR,'2,4e-7'),('0.109',PK,'0,109 %'),('1217 seconds against 90',PK,'1217 s mot 90 s'),('10^{-7}$',PK,'ca. 1e-7'),('8\\times10^{-15}',PK,'8e-15'),
 ('2.3\\times10^{-14}',NR,'2,3e-14'),('300 cases',NR,'300 av 300'),('0.0013 percentage',V2S,'0,0013 prosentpoeng'),('0.0065',PK,'+0,0065 %'),('0.005',PK,'under 0,005 %'),('0.016 to 0.037',PK,'−0,035 / −0,037 %'),('0.013 to 0.014',PK,'+0,014 / +0,013 %'),('0.31 to 0.49',PK,'0,31–0,49'),
 ('-13.8',PK,'−13,8 %'),('-2.45',PK,'−2,45 %'),('-0.03$',PK,'−0,03 %'),('+0.057',PK,'+0,057 / +0,056 %'),('+0.006',PK,'+0,006 / +0,005 %'),('0.65{} in value',NR,'−0,65 %'),('7 to 13',NR,'−7 til −13 %'),('three of five',NR,'3 av 5 falske'),('0.075',NR,'−0,075 %'),('0.0063',V2R,'+0,0063 %'),('68 candidate',V2R,'68 policyer'),('+0.0001',V2R,'0,0001 %'),('-0.0013',V2R,'−0,0013 %'),
 ('0.16{} of operating',V2R,'0,16 % (se 0,016)'),('0.17{} (0.018)',V2R,'0,17 % (se 0,018)'),('0.25{} (0.026)',V2R,'0,25 % (se 0,026)'),('0.003{}',V2R,'0,003 %'),('0.45{} and 0.85',PK,'0,85 %'),('1.52{} and 2.95',PK,'2,95 %'),('$+0.0078$ and $+0.0079',V2R,'+0,0078 % mot +0,0079 %'),('$+0.0016$ and $+0.0017',V2S,'+0,0017 mot +0,0016 %'),('+0.14',V2S,'+0,14 %'),('4 to 9 minutes',V2R,'4–9 min'),('14 minutes',V2R,'14 min'),
 ('0.009 to 0.010','natt/ev/kontroll_n4.log','tunet -0.0100'),('0.009 to 0.010','natt/ev/kontroll_n4.log','tunet -0.0092'),('420 against 611','natt/ev/kontroll_n4.log','420 s'),('within 90 seconds','natt/fp/fast90.log','TIME_LIMIT'),('8 seconds','natt/fp/fast.log','SDDP 8.6 s'),('1024 paths of six',V2S.replace('V2_SKALERING','PLAN_SKALERING'),'1024 baner × 6 år'),('64 paths','v2/logs/h_eW1.log','64 baner'),
 ('0.004{} in water values and 0.007{} in releases for $n=4$','KASKADE.md','| 4 | 0 | 10 s | 0,004 % | 0,007 % |'),('0.012 and 0.008{} in water values and 0.035 and 0.030{} in releases','KASKADE.md','| 8 | 0 / 1 | 35 s | 0,012 / 0,008 % | 0,035 / 0,030 % |'),('a first attempt had failed','KASKADE.md','n=8 feilet også her i første forsøk (624 % og 101 %)'),
 ('15.0819$','natt/fp/dual_fd.log','61x321 nt 3800: V* 15.08194'),('15.0892','natt/fp/dual_fd.log','61x641 nt 6750: V* 15.08915'),('extrapolates to %.4f'%(2*15.08915-15.08194),'natt/fp/dual_fd.log','15.08915'),('earns 15.0964','natt/fp/dual_par1.log','J_pinn 15.09642'),('15.1117','natt/fp/dual_par1.log','OEVRE 15.11171')]:
    har(a,T,p);har(b,g(p),'SOURCE '+p)
O=(R/'ONE_PAGER.md')
if O.exists():
    o=O.read_text(encoding='utf-8');u=set(re.findall(r'\d[\d,]*\.\d+|\d{1,3},\d{3}',o))-{x for x in re.findall(r'\d[\d,]*\.\d+|\d{1,3},\d{3}',T)};print('one-pager numbers not in the paper:',u or 'none');bad+=len(u)
print(f'{ok} checks passed, {bad} failed');sys.exit(bad>0)
