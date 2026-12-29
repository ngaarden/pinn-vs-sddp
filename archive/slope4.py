"""Pilot-only selection. Test the fourth marginal water value on frozen s1."""
from mix_economics import ev_sy,KuttZ
from hale import *
sy=ev_sy()
D=Dommer(sy,True)
v=sddp_v(KuttZ('kutt/ev/W6600_slutt.npz',sy),sy)
th=torch.tensor(np.load('nett/ev/t60_w28dir_s1.npy'),device='cuda')
def test(seed,grid):
    pars=[[0,.85,1,0,0,0,q,0,0,0,0] for q in grid]
    raw=D.run([('nettk',medkorr(th,pars,4))],P=1024,years=20,seed=seed,my=365,LA=1)
    a=medhale(D,raw,20,v)[0].cpu().numpy()
    assert np.isfinite(a).all()
    np.savez(f'slope4_{seed}.npz',q=grid,J=a)
    for q,y in zip(grid,a):
        print(seed,q,y.mean(),100*(y-a[0]).mean()/a[0].mean(),100*(y-a[0]).std(ddof=1)/32/a[0].mean(),flush=True)
    return grid[a.mean(1).argmax()]
q=test(7,[0.,-.003,.003,-.01,.01,-.03,.03,-.06,.06])
print('selected',q,flush=True)
for seed in [71,73]: test(seed,[0.,q] if q else [0.,-.003,.003])
