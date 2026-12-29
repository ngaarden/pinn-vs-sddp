"""Samledommer. Ingen tuning her: alle parametre er funnet paa froe 7 paa forhaand og leses fra natt/ev/. SDDP-referansen er den som var best paa froe 7.
python laast_sluttest.py kontroll [system ..]     froe 71 og 73 -> natt/ev/slutt_kontroll.json
python laast_sluttest.py laast                    froe 101 og 103, EN gang -> natt/ev/slutt_laast.json. Krever merkelappen v1-frozen paa HEAD, ingen ukommiterte endringer og at utfila ikke finnes
Alle policyer faar samme stoey og samme verdi paa sluttvannet. se_bane: standardfeil over baner (parvis differanse, snitt over nett). se_nett: standardfeil over treningsfroe (standardavvik/rot(antall))."""
import os,sys,subprocess,hashlib;os.environ.update(FP_FRI='1',FP_EKS='3')
MODUS=sys.argv[1] if len(sys.argv)>1 else '';assert MODUS in('kontroll','laast'),__doc__
UT='natt/ev/slutt_%s.json'%MODUS;git=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,check=True).stdout.strip()
if MODUS=='laast':
    assert len(sys.argv)==2 and not os.path.exists(UT),'sluttesten er allerede kjoert';assert git('rev-parse','HEAD')==git('rev-parse','v1-frozen^{commit}'),'HEAD er ikke v1-frozen';assert not git('status','--porcelain','--untracked-files=no','--','*.py','*.cu','*.h','*.cpp','*.npy','*.json'),'ukommiterte endringer';os.environ['LAAST_SLUTTEST']='ja'
from ev import *
from hale import *
SHA=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()
def kas1(n,par):          # kaskade med en prisfaktor, parametre fra kas_kontroll.py
    p=json.load(open(par));b=max(p['sddp'],key=lambda q:q['tunet7']);return dict(sy=lambda:fpsys(n,True,1),my=100,aar=40,sddp=(b['fil'],b['LA'],b['par']),nett={m:v['korr'] for m,v in p['nett'].items()})
def kasd(n,d,par,LA):     # flere prisfaktorer, parametre fra ev_kas.py dom
    p=json.load(open(par));S={k:v for k,v in p.items() if k.startswith('SDDP')};k=max(S,key=lambda q:S[q]['tunet7']);return dict(sy=lambda:fpsys(n,True,d),my=100,aar=40,sddp=('kutt/evk/%s.npz'%k.split()[1],LA,S[k]['par']),nett={m:v['par'] for m,v in p.items() if m.startswith('nett') and 'abl' not in m})
def sira(par,nett):       # parametre fra ev_dom.py
    p=json.load(open(par));return dict(sy=ev_sy,my=365,aar=20,sddp=(p['fil'],p['LA'],p['sddp']),nett={m:p['korr'] for m in nett})
E='natt/ev/'
SYST={'Sira-Kvina':lambda:sira(E+'par_Y13200.json',['nett/ev/t60_w28L_s*.npy','nett/ev/t60_w28dir_s*.npy','nett/ev/t60_w28dirv_s*.npy','nett/ev/t60_w28cpu4_s*.npy','nett/ev/t300_w28cpu4_s*.npy']),
 'n=4, 1 faktor':lambda:kas1(4,E+'par_n4_frys.json'),'n=8, 1 faktor':lambda:kas1(8,E+'par_n8_frys.json'),'n=16, 1 faktor':lambda:kas1(16,E+'par_n16_frys.json'),'n=32, 1 faktor':lambda:kas1(32,E+'par_n32_frys.json'),
 'n=16, 3 faktorer':lambda:kasd(16,3,E+'kas_n16_d3_fin.json',1),'n=16, 4 faktorer':lambda:kasd(16,4,E+'kas_n16_d4_fin.json',1)}
def dom(navn,froe,P=1024):
    q=SYST[navn]();sy=q['sy']();n=sy.n;D=Dommer(sy,True);f,la,par=q['sddp'];c=KuttG(f,sy) if f.endswith('json') else KuttZ(f,sy);VS=sddp_v(c,sy);RAA=[0,.85,1]+[0]*8
    pol,nm,LA=[('kutt',c,c.par([par,RAA]))],['SDDP'],[la];ut=dict(sddp=dict(fil=f,sha256=SHA(f),sek=c.sek,sveip=c.it,LA=la),froe={})
    for m,kr in q['nett'].items(): fs=sorted(glob.glob(m));assert len(fs)==5,(m,len(fs));th=torch.stack([torch.tensor(np.load(g),device='cuda').float() for g in fs]);pol+=[('nett',th),('nettk',medkorr(th,kr,n))];nm+=[m,m+' +korr'];LA+=[1,1]
    for sd in froe:
        o=medhale(D,D.run(pol,P=P,years=q['aar'],seed=sd,my=q['my'],LA=LA),q['aar'],VS);ref=o[0][0];e=dict(SDDP=dict(verdi=float(ref.mean()),utunet=pct(o[0][1],ref)[0]));print('%s froe %d: SDDP %s (%.0f s) %.4f, utunet %+.4f'%(navn,sd,os.path.basename(f),c.sek,ref.mean(),e['SDDP']['utunet']),flush=True)
        for a,v in zip(nm[1:],o[1:]): al=[pct(x,ref)[0] for x in v];s,se=pct(v.mean(0),ref);e[a]=dict(snitt=s,se_bane=se,se_nett=float(np.std(al,ddof=1)/len(al)**.5),alle=al);print('   %-46s %+.4f (se bane %.4f, nett %.4f) %s'%(a,s,se,e[a]['se_nett'],[round(z,4) for z in al]),flush=True)
        ut['froe'][str(sd)]=e
    return ut
if __name__=='__main__':
    froe=(101,103) if MODUS=='laast' else (71,73);nv=sys.argv[2:] or list(SYST);res=json.load(open(UT)) if os.path.exists(UT) else {}
    for a in nv: SYST[a]()                      # alle parameterfiler maa finnes foer noe doemmes
    for a in nv:
        t=time.time();res[a]=dom(a,froe);res[a]['kode']=git('rev-parse','HEAD');json.dump(res,open(UT,'w'),indent=1);print('   (%.0f s)'%(time.time()-t),flush=True)
