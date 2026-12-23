"""Tidsstegdiagnose: samme nett og samme SDDP-kutt, dommerens steg my per aar. Rent nett uten korreksjon mot utunet og kort tunet SDDP (froe 7).  python ev_dt.py nett kutt my [aar]"""
from ev import *
import re
exec(open('ntun.py',encoding='utf8').read().split('def start_av')[0].replace('from gpuk import *','').replace('def sys_av','def _sys_av'));exec(open('nkorr.py',encoding='utf8').read().split("if __name__")[0].replace('from ntun import *',''))
my=int(sys.argv[3]);A=int(sys.argv[4]) if len(sys.argv)>4 else 8;t0=time.time();sy=ev_sy();D=Dommer(sy,True);c=KuttZ(sys.argv[2],sy);th=torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in sorted(glob.glob(sys.argv[1]))]);p=json.load(open('natt/ev/par%s.json'%os.environ.get('PAR','_60')))
o=D.run([('kutt',c,c.par([p['sddp'],RAA11])),('nett',th),('nettk',medkorr(th,p['korr'],4))],P=512,years=A,seed=7,my=my,LA=[-3,1,1]);ref=o[0][0];print('my=%d (froe 7, %d aar): SDDP %.4f utunet %+.3f | PINN %+.3f | PINN+korr %+.3f (se %.3f) | %.0f s'%(my,A,ref.mean(),pct(o[0][1],ref)[0],pct(o[1].mean(0),ref)[0],*pct(o[2].mean(0),ref),time.time()-t0),flush=True)
