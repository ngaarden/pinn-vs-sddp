"""Vannregnskap for de konstruerte systemene n=8,16,32 (og 4): vann som klippingen gir (VANN=1) og tar (VANN=2), og verdien naar gratis vann maa betales (VANN=4). python vann_alle.py par|kas n[,n]"""
from ekte import *
kn=sys.argv[1];k=kn=='kas';t0=time.time();T=lambda fs:torch.stack([torch.tensor(np.load(f),device='cuda').float() for f in fs])
for n in map(int,sys.argv[2].split(',')):
    sy=fpsys(n,k,1);kf=[f for f in((f'kutt/kasL/kas_n{n}_d1_5_800.json',f'kutt/kasL/kas_n{n}_d1_5_slutt.json',f'kutt/kas_n{n}_K5_W52_250.json') if k else (f'kutt/fprL/par_n{n}_d1_5_250.json',f'kutt/fpr/par_n{n}_d1_5_250.json')) if os.path.exists(f)][0]
    g=not(k and n in(8,32))      # gamle kaskadekutt (n=8, 32) er i eldre format: bare PINN maales der
    c=KuttG(kf,sy) if g else None;ps=json.load(open(f'natt/tun_{kn}_n{n}_K5_W52_250.json'))['par'];raa=[0,.85,1]+[0]*8 if k else [0,1,0,0,0,0,.85];th=T(sorted(glob.glob(f'nett/kas{n}_P_s*.npy' if k else f'nett/fpr/P{n}_d1_s*.npy')));V={}
    for m in('0','1','2','4'):
        if m=='0': os.environ.pop('VANN',None)
        else: os.environ['VANN']=m
        D=Dommer(sy,k);o=D.run(([('kutt',c,c.par([ps,raa]))] if g else [('nett',th[:1])])+[('nett',th)],P=256,years=12,seed=7,my=100,LA=1);V[m]=(o[0][0],o[1].mean(0),*( (100*float(D.flom[0][0]),100*float(D.flom[1].mean())) if m!='0' else ()))
    print('%s n=%-2d %-22s '%(kn,n,os.path.basename(kf)[:-5] if g else '(SDDP = PINN-nett 0)')+'gratis vann: SDDP %.4f %% PINN %.4f %% av aarlig energi | tapt i klipping: %.4f / %.4f %% | PINN mot SDDP %+.4f %%, naar gratis vann betales %+.4f %% (%.0f s)'%(V['1'][2],V['1'][3],V['2'][2],V['2'][3],pct(V['0'][1],V['0'][0])[0],pct(V['4'][1],V['4'][0])[0],time.time()-t0),flush=True)
