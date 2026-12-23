"""Homotopidiagnose: python ndiag.py kas n froe "spes" ... : siste mse ved ka=1, .5, .2, 0 og slutt"""
from gnk import *
import io,contextlib,re
if __name__=='__main__':
    kask=sys.argv[1]=='kas';sy=system(int(sys.argv[2]),kask);tren(sy,kask,0,60,maks=4)
    for sp in sys.argv[4:]:
        for sd in map(int,sys.argv[3].split(',')):
            b=io.StringIO()
            with contextlib.redirect_stdout(b): o,i,g=tren(sy,kask,sd,log=5,**eval('dict('+sp+')'))
            if os.environ.get('VIS'): print(b.getvalue())
            L=[tuple(map(float,re.findall(r'mse (\S+) lam (\S+) ka (\S+)',l)[0])) for l in b.getvalue().splitlines()];q=lambda lo,hi:[m for m,_,k in L if lo<=k<=hi];f=lambda v:'%.0e'%np.median(v[-5:]) if v else '-'
            print('%-62s s%d it %d | ka=1 %s .5-.8 %s .2-.5 %s 0-.2 %s 0 %s vakt %d'%(sp,sd,i['it'],f(q(1,1)),f(q(.5,.8)),f(q(.2,.5)),f(q(.001,.2)),f(q(0,0)),i['vakt']),flush=True)
