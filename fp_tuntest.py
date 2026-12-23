"""Holder den raske SDDP-tuningen (gen 4, K 32)? Full tuning paa froe 7 for 3x7, kontroll paa 53."""
import sys;sys.argv=['x','par','2'];src=open('fp_dom.py',encoding='utf8').read().split('t0=time.time()')[0];exec(src)
c=KuttG('kutt/fp/par_n4_d2_3x7_60.json',sy);a=tun(D,c,k,gen=4,K=32,start=OLD);b=tun(D,c,k,gen=14,K=64)
o=D.run([('kutt',c,c.par([a['par'],b['par'],RA])),('nett',torch.stack([last('nett/fp/par4_d2_t10_s0.npy')]))],P=2048,seed=53,LA=1)
r=o[0][0];print('rask',np.round(a['par'],3),'\nfull',np.round(b['par'],3));print('froe 53 mot rask: full %+.4f (se %.4f), utunet %+.4f, PINN %+.4f'%(*pct(o[0][1],r),pct(o[0][2],r)[0],pct(o[1][0],r)[0]))
