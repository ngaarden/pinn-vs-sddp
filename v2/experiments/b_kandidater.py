"""Steg 1 (B): alle kompatible policyer paa samme baner. python b_kandidater.py froe P  -> v2/results/b_<froe>.npz"""
import sys;sys.path.insert(0,'v2')
from motor import *
import time,hashlib
sd,P=int(sys.argv[1]),int(sys.argv[2]);t0=time.time()
fs=['nett/ev/t60_w28dir_s1.npy']+sorted(f for f in glob.glob('nett/ev/*_w28*.npy')+glob.glob('nett/*_ev_*.npy'));u=[];h=set();dup=0
for f in fs:
    a=np.load(f);q=hashlib.md5(a.tobytes()).hexdigest()
    if a.shape!=(2213,) or not np.isfinite(a).all(): print('hopper over',f,a.shape);continue
    if q in h: dup+=1;continue
    h.add(q);u.append(f)
gr=[nettpol(u)]
gr.append(nettpol(['nett/ev/t60_w40b60_s0.npy'],40))
par=json.load(open('natt/ev/par_W6600.json'))['sddp'];RAA=[0,.5,1]+[0]*8
c=KuttZ('v2/kutt/prove96_slutt.npz',SY);gr.append(kuttpol(['SDDPkort_tunet'],c,[par],-3));gr.append(kuttpol(['SDDPkort_raa'],c,[RAA],1))
class KuttJ(KuttG): pass
try: j=KuttG('natt/ev/jl_kutt.json',SY);gr.append(kuttpol(['SDDPjl_raa'],j,[RAA],1));gr.append(kuttpol(['SDDPjl_tunet'],j,[par],-3))
except Exception as e: print('SDDP.jl utelatt:',repr(e)[:200])
print('kandidater',sum(g.K for g in gr),'duplikater',dup,flush=True)
r=kjor(gr,sd,P=P);VP=pinn_v(SY,True,'nett/ev/t60_w28dirv_s1.npy')
np.savez(f'v2/results/b_{sd}.npz',navn=np.array(r['navn']),cash=r['cash'].cpu().numpy(),S=r['S'].cpu().numpy(),x=r['x'].cpu().numpy(),G=r['G'].cpu().numpy().astype('f4'),hS=hale(VS(),r['S'],r['x']).cpu().numpy(),hP=hale(VP,r['S'],r['x']).cpu().numpy())
print('ferdig %.0f s, GPU-minne %.1f GB'%(time.time()-t0,torch.cuda.max_memory_allocated()/1e9))
