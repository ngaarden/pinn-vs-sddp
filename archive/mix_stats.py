import numpy as np,io,zipfile
from pathlib import Path
root=Path(__file__).resolve().parent
data=[]
with zipfile.ZipFile(root.parent/'Floquet_WetWall.zip') as archive:
    for seed in (71,73):
        ref=np.load(io.BytesIO(archive.read(f'pinn_vs_sddp/rank_4_{seed}_1024_20.npz')))
        z=np.load(root/f'mix_{seed}.npz')
        assert np.allclose(z['J'],ref['1'],atol=1e-6,rtol=0)
        data.append(np.vstack([z['mix'],z['J'][1],ref['strong'],ref['cuts'],z['bonus'],z['w']@z['J']]))
a,b,c,d,bonus,avg=np.hstack(data)
print('mix, s1, strong, jl, dividend, dilution, terminal',*[v.mean() for v in (a,b,c,d,bonus,avg-b,a-avg-bonus)])
for label,y in zip(['s1','strong','jl'],(b,c,d)):
    r=a.mean()/y.mean()
    e=1.96*(a-r*y).std(ddof=1)/np.sqrt(len(y))/y.mean()
    print(label,100*(r-1),100*(r-1-e),100*(r-1+e))
print('paired win fraction',np.mean(a>b))
