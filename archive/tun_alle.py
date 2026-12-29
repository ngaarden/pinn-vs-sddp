"""Tuner hvert SDDP.jl-sjekkpunkt (7 parametere, froe 7, veggregel) og lagrer i resultater/tun_sddp.json. python tun_alle.py moenster ... (hopper over ferdige)"""
from sddpgpu import *
import glob,re
f='resultater/tun_sddp.json'
def finn(m): return sorted([p for d in(REPO+'/results/sddpjl/','results/sddpjl/') for p in glob.glob(d+m)],key=lambda p:int(re.findall(r'_it(\d+)',p)[0]))
if __name__=='__main__':
    for m in sys.argv[1:]:
        st=None
        for p in finn(m):
            T=json.load(open(f)) if os.path.exists(f) else {};k=os.path.basename(p)
            if k in T: st=T[k]['mean'];continue
            n=int(re.findall(r'_n(\d+)',k)[0]);ku=Kutt(p,n);t0=time.time();tid=ku.it<=400
            r=tun(ku,gen=6 if st is None or tid else 4,K=32,P=256,years=25,start=st,sd=[.3,.05,.06,.05,.15,.15,.04] if tid else [.25,.025,.03,.02,.08,.08,.03]);st=r['mean']
            T=json.load(open(f)) if os.path.exists(f) else {};T[k]=dict(r,n=n,K=ku.K,W=ku.W,it=ku.it,sek=ku.sek,bound=ku.bound,kutt_per_node=ku.cpn,fil=os.path.relpath(p).replace('\\','/'));json.dump(T,open(f,'w'),indent=1)
            print(k,'%.0fs'%(time.time()-t0),'val-gevinst %+.3f'%r['gevinst_val'],np.round(r['mean'],3),flush=True)
