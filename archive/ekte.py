"""Sira-Kvina: system, SDDP-modell, dommer. FP_FRI=1 noedvendig."""
from fp_gnk import *
assert os.environ.get('FP_FRI')=='1';MY=365
def ekte_sy(**en):
    u=json.load(open('data_ekte/sirakvina.json'));u.update(en);n=4;return SysF(n=n,w=u['w'],r=[c/w for c,w in zip(u['C'],u['w'])],amp=u['amp'],peak=u['peak'],ubar=u['ubar'],eps=u['eps'],nu=u['nu'],gamma=u['gamma'],mu_amp=u['mu_amp'],kind=['mountain']*n,head=[0.]*n,fac=tuple(map(tuple,u['fac'])),sone=(1.,)*n,hk=tuple(u['hk']))
def modell(sy,niv,W=52):
    import fp_eksport as E;E.fpsys=lambda *a,**k:sy;D=E.lag('kas',sy.d,niv,W=W);D['hk']=list(sy.hk);D['name']='ekte_'+'x'.join(map(str,niv));return D
if __name__=='__main__' and sys.argv[1]=='sddp':
    import ekte_sddpcpu as SC;niv=tuple(map(int,sys.argv[2].split('x')));sv,mk=int(sys.argv[3]),float(sys.argv[4]);os.makedirs('kutt/ekte',exist_ok=True);SC.lag(modell(ekte_sy(),niv),sv,48,log=10,lagre='kutt/ekte/sk_'+sys.argv[2]+'_%s.json',ved=(25,60,125,250,500,sv),maks=mk)
if __name__=='__main__' and sys.argv[1]=='tren':
    sy=ekte_sy();sek=float(sys.argv[2]);wid=int(sys.argv[4]) if len(sys.argv)>4 else 28;Flokk.__init__.__defaults__=(1/365,)
    for sd in map(int,sys.argv[3].split(',')):
        kw=dict(eval('dict('+json.load(open('natt/slutt/tren_par4_P_s0.json'))['kw']+')'));kw.update(sek=sek,wid=wid,adv=8,c0=0) if 0 else kw.update(sek=sek,wid=wid,adv=8);o,i,g=tren(sy,True,sd,**kw);np.save('nett/ekte_t%s_w%d_s%d.npy'%(sys.argv[2],wid,sd),o['slutt'].cpu().numpy());print('sd%d'%sd,i,flush=True)
