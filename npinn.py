"""Tren PINN-er og doem mot tunet SDDP paa froe 7 (utvikling). python npinn.py par|kas n sddpfil froe "sek=.., ..." ["..."] (hver spesifikasjon er kwargs til tren)"""
from gnk import *
def spes(k): return eval('dict('+k+')')
if __name__=='__main__':
    kask=sys.argv[1]=='kas';n=int(sys.argv[2]);sy=system(n,kask);D=Dommer(sy,kask);f=sys.argv[3];ku=KuttG(f,sy);t=json.load(open(HER/'natt'/f'tun_{Path(f).stem}.json'));LA=int(os.environ.get('LA',1));b=D.run([('kutt',ku,ku.par([t['par']]))],LA=LA)[0][0];fr=[int(a) for a in sys.argv[4].split(',')];tren(sy,kask,0,60,maks=4)
    print('SDDP',Path(f).stem,'%.0fs verdi %.4f'%(t['sek'],b.mean()))
    for sp in sys.argv[5:]:
        kw=spes(sp);kw2=dict(kw);tag=kw2.pop('lagre',None);r=[];inf=[];nk=dict(HW=kw.get('wid',28),DEP=kw.get('depth',3),GEO=kw.get('geo',0))
        for sd in fr:
            o,i,g=tren(sy,kask,sd,**kw2);d=D.run([('nett',torch.stack([v.float() for v in o.values()]),nk)],LA=LA)[0];r.append([pct(v,b)[0] for v in d]);inf.append(i)
            if tag: np.save(f'nett/{tag}_s{sd}.npy',o['slutt'].cpu().numpy())
        r=np.array(r);print('%-70s'%sp,'it %d, %.0f ms'%(inf[0]['it'],1e3*inf[0]['tid']/inf[0]['it']),'mse',' '.join('%.0e'%i['mse'] for i in inf));
        for j,k in enumerate(o): print('     @%-6s snitt %+.3f verste %+.3f  alle'%(k,r[:,j].mean(),r[:,j].min()),np.round(r[:,j],3),flush=True)
