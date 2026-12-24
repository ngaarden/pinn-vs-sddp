import sys;sys.path.insert(0,'v2')
import numpy as np
z=np.load('v2/results/b_7.npz');nv=list(z['navn']);G=z['G'].mean(0).astype(float);J=(z['cash']+z['hS']).mean(1);d=np.diag(G);D=d+d[:,None]-2*G
s=J[0]
ix=[nv.index(n) for n in ('t60_w28dir_s1','direkte_ev_a_s0','direkte_ev_a_s3','direkte_ev_a_s4','t60_w28L_s1','t60_w28L_s0','t300_w28cpu4_s2','t60_w40b60_s0')]
print('halv H-avstand mellom policyer, i % av verdi');print(np.round(50*D[np.ix_(ix,ix)]/s,4))
