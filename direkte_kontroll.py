"""Kontroll av direkte finpuss paa froe 71/73 (n=4 kaskade), parvis mot diskret Bellman-nettet fra samme start. Verdi paa sluttvannet: SDDP-kuttene"""
from hale import *
sy=fpsys(4,True,1);D=Dommer(sy,True);VS=sddp_v(KuttG('kutt/kasL/kas_n4_d1_5_800.json',sy),sy)
N=[('kontinuerlig s0','kas4_P_s0'),('kontinuerlig s1','kas4_P_s1'),('diskret Bellman s0','dbell_kas4_P_s0'),('diskret Bellman s1','dbell_kas4_P_s1'),('direkte (smaa steg) s0','direkte_kas4_b_s0'),('direkte (smaa steg) s1','direkte_kas4_b_s1'),('direkte (minst steg) s0','direkte_kas4_c_s0'),('Bellman + direkte s0','direkte_kas4_d_s0')]
th=torch.stack([torch.tensor(np.load('nett/%s.npy'%f),device='cuda').float() for _,f in N])
for sd in(71,73):
    o=medhale(D,D.run([('nett',th)],P=4096,years=40,seed=sd,my=100,LA=[1]),40,VS)[0]
    for i,(a,_) in enumerate(N): print('froe %d %-26s mot diskret Bellman, samme start: %+.4f %% (se %.4f)'%(sd,a,*pct(o[i],o[3 if a.endswith('s1') else 2])),flush=True)
print('FERDIG')
