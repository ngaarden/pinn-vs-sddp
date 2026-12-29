"""Tren og lagre. python ntren.py par|kas n tag froe "sek=.., ..."  -> nett/{par|kas}{n}_{tag}_s{froe}.npy (+ _t{snap}) og natt/slutt/tren_*.json. DEV=cpu for en CPU-kjerne. BETA='.3,1.' for sterk fallhoeyde."""
from gnk import *
if __name__=='__main__':
    kask=sys.argv[1]=='kas';n=int(sys.argv[2]);tag=sys.argv[3];beta=tuple(map(float,os.environ['BETA'].split(','))) if 'BETA' in os.environ else None;sy=system(n,kask,beta);kw=eval('dict('+sys.argv[5]+')')
    w=dict(kw);w.update(maks=4,sek=60);w.pop('snaps',None);tren(sy,kask,0,**w)          # varm opp cuSOLVER/minne utenfor klokka
    for sd in map(int,sys.argv[4].split(',')):
        o,i,g=tren(sy,kask,sd,**kw);b=f'{sys.argv[1]}{n}_{tag}_s{sd}'
        for k,v in o.items(): np.save(f'nett/{b}'+('' if k=='slutt' else f'_t{k:g}')+'.npy',v.cpu().numpy())
        i.update(kw=sys.argv[5],dev=dev,brems=Brems.g if dev=='cuda' else None,n=n,kask=kask,seed=sd);json.dump({k:(float(v) if hasattr(v,'item') else v) for k,v in i.items()},open(f'natt/slutt/tren_{b}.json','w'));print(b,'%.1f s, %d steg, mse %.1e'%(i['tid'],i['it'],i['mse']),flush=True)
