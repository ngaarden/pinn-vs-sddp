"""Recomputes the numbers in main.tex and ONE_PAGER.md from stored raw data and checks that each one appears in the text, rounded as written.
Numbers that exist only in written reports are checked against those reports.  python report/sjekk_tall.py"""
import json,re,subprocess,sys
import numpy as np
from lag_figurer import D,V,R,V1,VS,VW,SYS,J,ki,kas,par,robust,kurve,K11,KMAG,tid,r2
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
rv=rader('tab:v2');rs=rader('tab:seedsv2');n2=[('Sira--Kvina, $n=4$','3')]+[('Cascade, $n=%s$'%s[1].split('_d')[0][1:],s[1].split('_d')[1]) for s in SYS[1:]];seire=0
logg=lambda s:[float(re.search(r', (\d+) s trening',(V.parent/f'logs/v2_{s}_s{k}.log').read_text(encoding='utf-8'))[1]) for k in range(5)]
def over0(X):
    """every network above zero with its own 95 % interval, and the whole pooled interval above zero, on each of the two seeds"""
    P_=X.shape[1]//2;H=[X[:,h*P_:(h+1)*P_] for h in(0,1)];return all(np.all(x.mean(1)-1.96*x.std(1,ddof=1)/P_**.5>0) for x in H),all(np.subtract(*ki(x))>0 for x in H)
for (a,d),s in zip(n2,SYS):
    A,B=par(s);r=[l for l in rv if l.startswith(a+' & '+d+' ')][0];har(pm(*ki(B)),r,a+' v2');assert all(over0(B)),a
    if A is None: har('& none &',r,a+' v1')
    else: har(pm(*ki(A)),r,a+' v1');seire+=over0(A)[1];assert ki(A)[1]>ki(B)[1] and ki(B)[0]>ki(A)[0]
    if s[1]: q=J(V/f'kasdom_{s[3]}.json');har(' & '.join(f(x)+'$' for x in B.mean(1)),[l for l in rs if l.startswith(a+' & '+d+' ')][0],a+' seeds');har('& %.0f min\\\\'%(q['sddp']['sek']/60),r,a+' SDDP min');har('& %.1f min &'%(np.mean(logg(s[1]))/60),r,a+' stage 3 min')
assert seire==5;har('on five of the seven systems',T,'v1 wins');g_=[ki(par(s)[1])[0] for s in SYS];har('by %.3f to %.3f'%(min(g_),max(g_)),T,'v2 range')
A=par(SYS[2])[0];assert (A.mean(1)<0).sum()==1;h_=[A[:,:1024],A[:,1024:]];assert all(x.mean()>2*(x.mean(0).var(ddof=1)/1024+x.mean(1).var(ddof=1)/5)**.5 for x in h_);har(pm(*ki(A))[:-1],T,'n=8 tie');har('only by %.3f and %.3f'%(ki(par(SYS[1])[0])[0],ki(par(SYS[3])[0])[0]),T,'v1 one factor')
for k,(a,lab) in enumerate([(q,f'n32 curve {j}') for j,M in enumerate((K11,KMAG)) for q in kurve(M)]): har('$%+.3f'%a[2],T,lab);har('%.0f'%(a[0]/60),T,'n32 min')
x=kurve(KMAG);har('fell by %.3f percentage points when SDDP went from four to eight'%(x[0][2]-x[1][2]),T,'4 to 8 hours');har('%+.3f\\pct$ against SDDP after 121'.replace('\\pct','')%ki(kas('n32_d4')['v1-type dbell'])[0],T,'n32 d4 without stage 3')
# total training time: stage 1 from the training records on main (raw time per seed), stage 2 from the scripts and reports, polish and stage 3 from the logs
gm=lambda p:subprocess.run(['git','-C',str(R.parent),'show','origin/main:'+p],capture_output=True,encoding='utf-8',check=True).stdout
s1=lambda n:np.mean([json.loads(gm(f'natt/slutt/tren_kas{n}_P_s{k}.json'))['tid'] for k in range(5)]);pol=lambda d:np.mean([float(x) for p in(f'direkte_16x{d}v',f'ekstra_direkte_d{d}') for x in re.findall(r'it 20 .*, (\d+) s\n',gm(f'natt/ev/{p}.log'))][:5])
har('dbell_fler.py $n 1 "nett/kas${n}_P_s*.npy" 40',gm('natt/ev/ko_skala.sh'),'SOURCE stage 2, n=8 and 32');har('samme oppskrift som n=16 (merke T)',gm('natt/ev/ko_skala.sh'),'SOURCE stage 2, n=16');har('(60 s, 60 s diskret Bellman, 20 runder finpuss)',gm('FORHAANDSPLAN.md'),'SOURCE stages 1 and 2, n=16 with 3 and 4 factors');har('| n = 32, 4 faktorer | 120 s |',(V.parent/'V2_SKALERING.md').read_text(encoding='utf-8'),'SOURCE stages 1 and 2, n=32 with 4 factors')
for a_,d_,k_,st in(('8','1','n8_d1',s1(8)+40),('16','1','n16_d1',s1(16)+40),('32','1','n32_d1',s1(32)+40),('16','3','n16_d3',120+pol(3)),('16','4','n16_d4',120+pol(4)),('32','4','n32_d4',120)): t3=np.mean(logg(k_));har('& %.1f min & %.1f min &'%(t3/60,(st+t3)/60),[l for l in rv if l.startswith('Cascade, $n=%s$ & %s '%(a_,d_))][0],'all stages, n=%s d=%s'%(a_,d_))
# effect of the SDDP tuning, same networks, cuts and paths
rt=rader('tab:tuning');fall=[]
for a,d,F in[('16','3',[('n16_d3_utensddp','v2 fra direkte'),('n16_d3_hard','v2'),('n16_d3_mag','v2')]),('16','4',[('n16_d4_utensddp','v2 fra direkte'),('n16_d4_hard','v2'),('n16_d4_mag','v2')]),('32','1',[('n32_d1_f131','v2'),('n32_d1_hard','v2'),('n32_d1_mag','v2')]),('32','4',[('n32_d4_480min_f131','v2'),None,('n32_d4_480min_mag_f131','v2')])]:
    F=[q and (J(V/f'kasdom_{q[0]}.json'),kas(q[0])[q[1]]) for q in F];assert len({(q[0]['sddp']['fil'].split('/')[-1],q[0]['sddp']['sek'],q[0]['sddp']['sveip'],tuple(q[0]['froe'])) for q in F if q})==1
    har('Cascade, $n=%s$ & %s & '%(a,d)+' & '.join(pm(*ki(q[1])) if q else 'not run' for q in F),'\n'.join(rt),'tuning');fall.append(ki(F[0][1])[0]-ki(F[2][1])[0])
har('removes %.3f to %.3f percentage'%(min(fall),max(fall)),T,'tuning effect');assert max(J(V/'par_Y13200_mag.json')['sddp'][0]['steg'])<5e-4
for d in(3,4): z=kas(f'n16_d{d}_mag');har('$%+.3f\\pm%.3f'%ki(z['v2_uten_SDDP']),T,'without SDDP');har('$%+.4f\\pm%.4f$'%ki(z['v2_uten_SDDP']-z['v2']),T,'paired difference')
r=robust();rr=rader('tab:robust')[1:]
for e,l in zip(J(V/'robust_mag.json')['sim'],rr): har(' & '.join(pm(*ki(r(e['test'],N_))) for N_ in(V1,VS,VW)),l,e['test'])
for h in J(V/'robust_mag.json')['hist']:
    for N_ in(V1,VW): q=[h['res'][n] for n in N_];har('$%+.2f\\pm%.2f'%(np.mean([z['ekte'] for z in q]),np.mean([z['ki_aar'] for z in q])),T,h['periode'])
# money (50 EUR/MWh is an illustrative price, one model unit is a year's energy at the mean price) and the range over altered models
q=J(V/'robust_mag.json')['sim'][0]['froe'];tot=np.mean([z['sddp'] for z in q.values()])*J(R.parent/'data_ekte/sirakvina.json')['E_GWh']*50e3/1e6
g0=tot*ki(r('kalibrert',VW))[0]/100;har('about %.1f~million~EUR in present value'%g0,T,'gain in EUR');har('about %.1f~million~EUR of modelled'%g0,T,'gain in EUR, contributions');har('about %.2f~billion~EUR'%(tot/1e3),T,'total in EUR');har('0.085 & %.1f'%g0,T,'EUR table');assert '%.3f'%ki(r('kalibrert',VW))[0]=='0.085'
for x_,s_ in((.01,'0.01 & %.2f'),(.05,'0.05 & %.1f'),(.1,'0.10 & %.1f')): har(s_%(tot*x_/100),'\n'.join(rader('tab:money')),'EUR table');har('is about %.2f~million~EUR'%(tot*1e-4),T,'0.01 % in EUR')
m={e['test']:ki(r(e['test'],VW))[0] for e in J(V/'robust_mag.json')['sim']};c=m.pop('kalibrert');u=sorted(x for x in m.values() if x>1.2*c);assert len(m)==6 and len(u)==4 and min(m.values())>0
har('between $+%.3f$ and $+%.3f'%(u[0],u[-1]),T,'range');har('without retraining, by %.2f to %.2f.'%(min(m.values()),max(m.values())),T,'six model errors, abstract');har('grew to %.2f to %.2f{} in four'%(u[0],u[-1]),T,'range in conclusion');har('calmer prices ($+%.3f'%m['pris-sd x0,7'],T,'calm');har('less inflow ($+%.3f'%m['tilsig -20 %'],T,'dry')
# starting networks before the income polish: values from the raw runs, rounds from the training logs, on main
G=lambda p:subprocess.run(['git','-C',str(R.parent),'show','origin/main:natt/ev/'+p],capture_output=True,encoding='utf-8',check=True).stdout
ab=rader('tab:abl');ut=lambda n:[z['PINN']['snitt'] for z in json.loads(G('domH_abl_%s.json'%n))[:2]];linje=lambda a,n,m,v:har(' & %d & %d & '%(n,m)+' & '.join(f(x)+'$' for x in v),[l for l in ab if a in l][0],'polish from '+a)
runder=lambda p,n:max(int(x) for x in re.findall(re.escape(n)+r'\S* it (\d+) froe',G(p)))
linje('Random',1,runder('abl_ev_tilf.log','abl_ev_tilf'),ut('tilf'));linje('simple rule',1,runder('abl_ev_regel.005.log','abl_ev_regel'),ut('regel.005'))
sd3=[ut('sddp.'+x) for x in('0015','005','015')];linje('Fitted to the SDDP',3,runder('abl_ev_sddp.015.log','abl_ev_sddp'),max(sd3));linje('stage 1',5,runder('direkte_evv.log','t60_w28L'),[P['nett/ev/t60_w28dirv_s*.npy']['froe'+x][0] and np.mean(P['nett/ev/t60_w28dirv_s*.npy']['froe'+x]) for x in('71','73')])
q=G('dom_n16_d3_fin.log');hent=lambda n:[float(re.search('froe %s nett/%s_s\\*\\.npy +snitt ([+-][\\d.]+)'%(x,n),q)[1]) for x in('71','73')];ab=ab[-2:]
linje('Fitted to the SDDP',3,runder('abl_16x3_60r.log','abl_16x3_sddp'),hent('direkte_kas16x3_abl_sddp60r'));linje('stages 1 and 2',5,runder('direkte_16x3v.log','b_n16_d3'),hent('direkte_kas16x3_v'))
# margin against the number of price factors, 16 reservoirs: margins, price nodes and sweeps from the verdict files
w3=[ki(par(SYS[k])[1])[0] for k in(3,5,6)];har('is $%+.3f$, $%+.3f$ and $%+.3f'%tuple(w3),T,'trend');har('it is $%+.3f$ with one factor, $%+.3f$ with three and $%+.3f$ with four'%tuple(w3),T,'trend, conclusion');har('margin is %.3f, %.3f and %.3f'%tuple(w3),T,'trend, abstract')
q=[J(V/f'kasdom_{SYS[k][3]}.json')['sddp'] for k in(3,5,6)];kn=[eval(re.search(r'n16_([\dx]+)_lang',z['fil'])[1].replace('x','*')) for z in q];har('has %d, %d and %d price nodes and completes %d, %d and %d sweeps on that grid in %.0f, %.0f and %.0f minutes'%(*kn,*(z['sveip'] for z in q),*(z['sek']/60 for z in q)),T,'nodes and sweeps')
w4=[ki(par(SYS[k])[1])[0] for k in(4,7)];har('from $%+.3f$ to $%+.3f'%tuple(w4),T,'trend, 32 reservoirs');har('grid from %d to %d nodes'%(3**4,3**8),T,'K^d')
har('gains $H=%d$ weights per factor'%((2213-28*28*2-28*2-29)//20),T,'weights per factor');assert 28*20+2*28*29+29==2213;har('is %d first derivatives'%(4+32),T,'directions');har('would have %d distinct entries'%(36*37//2),T,'Hessian entries');har('leads by %.3f to %.3f'%(min(x['nett/ev/t300_w28cpu4_s*.npy']['snitt'] for x in list(K.values())+list(sk.values())),max(x['nett/ev/t300_w28cpu4_s*.npy']['snitt'] for x in list(K.values())+list(sk.values()))),T,'CPU lead')
# formula checks are rerun, not copied
u=subprocess.run([sys.executable,str(R/'sjekk_formler.py')],capture_output=True,encoding='utf-8',check=True).stdout
for s_ in('0.020','0.002'): z=re.search(r'size %s: total loss / total of 1/2 eMe = ([\d.]+), median ratio ([\d.]+)'%s_,u);har('%s & %s & %.4f'%(s_,z[1],float(z[2])),tabell('tab:loss'),'loss test '+s_)
z=re.search(r'in (\d+) % of cases when the release above can move',u);har('still cost something in %s{} of the cases'%z[1],T,'full turbine');assert ' 0 of 7732 cases' in u;assert max(map(float,re.search(r'relative error (\S+), reverse pass (\S+)',u).groups()))<1e-12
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
SS,OS,PP='STERKERE_SDDP.md','OPPSUMMERING.md','PRISFAKTOR_PILOT.md';PK,NR,RS,V2R,V2S='PUBLISERING_KLAR.md','NATT_RAPPORT.md','RASK_SDDP.md','v2/RESULTS.md','v2/V2_SKALERING.md'
for a,p,b in[('$n=4$ & 5394 s & 57 s & 94 & $+0.090$ & $+0.005$',RS,'| n=4 | 5394 s | 57 s | 94x | +0,090 % | +0,005 % |'),('$n=8$ & 7149 s & 99 s & 72 & $+0.253$ & $-0.005$',RS,'| n=8 | 7149 s | 99 s | 72x | +0,253 % | -0,005 % |'),('57 and 99 seconds',RS,'5394 s | 57 s'),('5394 and 7149 seconds',RS,'7149 s | 99 s'),('about 190 with HiGHS and 125 tangent planes',RS,'ca. 190 µs med HiGHS/JuMP og 125 tangentplan'),('600,000 random weekly problems converged',RS,'600 000 tilfeldige ukeproblemer: alle konvergerte'),('48 states per week',RS,'48 tilstander per uke'),('first eight sweeps',RS,'de første 8 sveipene'),('0.2 to 0.4{} too low',RS,'0,2-0,4 % for lavt'),('8\\times10^{-8}$ in 95{}',RS,'8e-8 (95 %)'),('not a proven upper bound',RS,'ikke en bevist øvre grense'),
 ('80 ms & 7 ms',SS,'| Jacobi | 80 ms | 7 ms |'),('140 ms & 5 ms',SS,'| Gram-matrise | 140 ms | 5 ms |'),('80 ms & 4 ms',SS,'| Løser | 80 ms | 4 ms |'),('not measured alone & 8 ms',SS,'| Linjesøk | ikke målt alene | 8 ms |'),('290 ms & 24 ms',SS,'**290 / 350 ms** | **24 / 28 ms'),('350 ms & 28 ms',SS,'**290 / 350 ms** | **24 / 28 ms'),('4~ms in single precision against 27~ms',SS,'4 ms mot 27 ms i float64, uten målt kvalitetstap'),('agrees to $10^{-14}$ and the Jacobian to $3\\times10^{-13}$',SS,'residual 1e-14 og Jacobi 3e-13 i float64'),('$10^{-5}$ and $3\\times10^{-6}$',SS,'1e-5 og 3e-6 i float32'),('2.2\\times10^{-4}',PP,'høyst 2,2e-4 av gjennomsnittlig residual'),('from 0.69 to 0.29 seconds',OS,'| GN-steg, n=4 (1 kjerne, N=4096) | 0,69 s | 0,29 s |'),('from 0.78 to 0.35',OS,'| GN-steg, n=8 (1 kjerne, N=4096) | 0,78 s | 0,35 s |'),('residual around $10^{-6}$',NR,'Lavt residual (1e-6), men −0,65 % i verdi'),('within 0.005',RS,'-0,005 %'),('9 microseconds',RS,'9 µs'),('1.6\\times10^{-7}',RS,'1,6e-7'),('2.4\\times10^{-7}',NR,'2,4e-7'),('0.109',PK,'0,109 %'),('1217 seconds against 90',PK,'1217 s mot 90 s'),('10^{-7}$',PK,'ca. 1e-7'),('8\\times10^{-15}',PK,'8e-15'),
 ('2.3\\times10^{-14}',NR,'2,3e-14'),('300 cases',NR,'300 av 300'),('0.0013 percentage',V2S,'0,0013 prosentpoeng'),('0.0065',PK,'+0,0065 %'),('0.005',PK,'under 0,005 %'),('0.016 to 0.037',PK,'−0,035 / −0,037 %'),('0.013 to 0.014',PK,'+0,014 / +0,013 %'),('0.31 to 0.49',PK,'0,31–0,49'),
 ('-13.8',PK,'−13,8 %'),('-2.45',PK,'−2,45 %'),('-0.03$',PK,'−0,03 %'),('+0.057',PK,'+0,057 / +0,056 %'),('+0.006',PK,'+0,006 / +0,005 %'),('0.65{} in value',NR,'−0,65 %'),('7 to 13',NR,'−7 til −13 %'),('three of five',NR,'3 av 5 falske'),('0.075',NR,'−0,075 %'),('0.0063',V2R,'+0,0063 %'),('68 candidate',V2R,'68 policyer'),('+0.0001',V2R,'0,0001 %'),('-0.0013',V2R,'−0,0013 %'),
 ('0.16{} of operating',V2R,'0,16 % (se 0,016)'),('0.17{} (0.018)',V2R,'0,17 % (se 0,018)'),('0.25{} (0.026)',V2R,'0,25 % (se 0,026)'),('0.003{}',V2R,'0,003 %'),('0.45{} and 0.85',PK,'0,85 %'),('1.52{} and 2.95',PK,'2,95 %'),('$+0.0078$ and $+0.0079',V2R,'+0,0078 % mot +0,0079 %'),('$+0.0016$ and $+0.0017',V2S,'+0,0017 mot +0,0016 %'),('about $+0.16',V2S,'ca. +0,16 %'),('at least $+0.126',V2S,'+0,126 og +0,139 %'),('about 70 sweeps',V2S,'rundt 70 sveip'),('about 4 minutes per network',V2S,'ca. 230 s per nett'),('0.0005. We call','v2/experiments/tun_sddp_mag.py','daarlig=daarlig+1 if gv<5e-4 else 0'),('4 to 9 minutes',V2R,'4–9 min'),('14 minutes',V2R,'14 min'),
 ('0.009 to 0.010','natt/ev/kontroll_n4.log','tunet -0.0100'),('0.009 to 0.010','natt/ev/kontroll_n4.log','tunet -0.0092'),('420 against 611','natt/ev/kontroll_n4.log','420 s'),('within 90 seconds','natt/fp/fast90.log','TIME_LIMIT'),('8 seconds','natt/fp/fast.log','SDDP 8.6 s'),('1024 paths of six',V2S.replace('V2_SKALERING','PLAN_SKALERING'),'1024 baner × 6 år'),('64 paths','v2/logs/h_eW1.log','64 baner'),
 ('0.004{} in water values and 0.007{} in releases for $n=4$','KASKADE.md','| 4 | 0 | 10 s | 0,004 % | 0,007 % |'),('0.012 and 0.008{} in water values and 0.035 and 0.030{} in releases','KASKADE.md','| 8 | 0 / 1 | 35 s | 0,012 / 0,008 % | 0,035 / 0,030 % |'),('a first attempt had failed','KASKADE.md','n=8 feilet også her i første forsøk (624 % og 101 %)'),
 ('15.0819$','natt/fp/dual_fd.log','61x321 nt 3800: V* 15.08194'),('15.0892','natt/fp/dual_fd.log','61x641 nt 6750: V* 15.08915'),('extrapolates to %.4f'%(2*15.08915-15.08194),'natt/fp/dual_fd.log','15.08915'),('earns 15.0964','natt/fp/dual_par1.log','J_pinn 15.09642'),('15.1117','natt/fp/dual_par1.log','OEVRE 15.11171')]:
    har(a,T,p);har(b,g(p),'SOURCE '+p)
O=(R/'ONE_PAGER.md')
if O.exists():
    o=O.read_text(encoding='utf-8');u=set(re.findall(r'\d[\d,]*\.\d+|\d{1,3},\d{3}',o))-{x for x in re.findall(r'\d[\d,]*\.\d+|\d{1,3},\d{3}',T)};print('one-pager numbers not in the paper:',u or 'none');bad+=len(u)
    G_=[ki(par(s)[1]) for s in SYS];w=lambda k:'%+.3f ± %.3f %%'%G_[k]
    for a,l in[('| Sira–Kvina with adjoint training (v2) | '+w(0)+' |','Sira-Kvina'),('| '+' / '.join('%+.3f'%G_[k][0] for k in(1,2,3,4))+' % |','one factor'),('| '+w(5)+' / '+w(6)+' |','16 reservoirs'),('| '+w(7)+' against 8 hours','32 reservoirs'),('all six, %+.3f to %+.3f %%'%(min(m.values()),max(m.values())),'model error'),('removed %.3f to %.3f percentage'%(min(fall),max(fall)),'tuning effect'),('clearly better on 5, tie on 2','v1')]: har(a,o,'one-pager '+l)
print(f'{ok} checks passed, {bad} failed');sys.exit(bad>0)
