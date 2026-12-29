"""Hypotese: PINN taper paa Sira-Kvina fordi HJB forutsetter kontinuerlig styring mens dommeren tar dagssteg og magasin 3 bare rommer 11 dagers tilsig. Finere steg, ny kort tuning for begge ved hvert steg.
python ekte_dt.py nettmoenster kutt my"""
import sys,os;os.environ['GEN']=os.environ.get('GEN','4');my=int(sys.argv[3]);A=sys.argv[:3]
from ekte import *
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *',''))
t0=time.time();sy=ekte_sy();D=Dommer(sy,True)
class DT: run=staticmethod(lambda pol,P=256,years=40,seed=7,LA=1:D.run(pol,P=P,years=8,seed=seed,my=my,LA=1))
c=KuttG(A[2],sy);G=int(os.environ['GEN']);r=tun(DT,c,True,gen=G,K=24,P=128);th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in sorted(glob.glob(A[1]))]);k=tun_nett(DT,th[:1],True,4,gen=G,K=24,P=128)
o=D.run([('kutt',c,c.par([r['par'],RAA11])),('nett',th),('nettk',medkorr(th,k['par'],4))],P=512,years=8,seed=71,my=my,LA=1);ref=o[0][0];print('my=%d: SDDP %.4f utunet %+.3f | PINN %+.3f | PINN+korr %+.3f (se %.3f) | %.0f s'%(my,ref.mean(),pct(o[0][1],ref)[0],pct(o[1].mean(0),ref)[0],*pct(o[2].mean(0),ref),time.time()-t0),flush=True)
