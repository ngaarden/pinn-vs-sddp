"""Parvis dom: PINN-tagger mot tunet SDDP. python nslutt.py par|kas n froe,.. "sddpfil;.." "tag;.." [korrfil]   Beste (sddpfil, fremsyn 0/1) velges paa froe 7. Baner: P=4096.  Env MY (steg/aar), BETA."""
from ntun import *
def last(p): return torch.tensor(np.load(p),device='cuda',dtype=torch.float32)
def dom(kn,n,seeds,sf,tags,korr=None,P=int(os.environ.get("BANER",4096)),my=100,beta=None,ut=None):
    k=kn=='kas';sy=system(n,k,beta);D=Dommer(sy,k);kf=[KuttG(f'kutt/{f}.json',sy) for f in sf];tp=[json.load(open(f'natt/tun_{f}.json'))['par'] for f in sf];pol=[('kutt',c,c.par([t,([0,.85,1]+[0]*8) if k else [0,1,0,0,0,0,.85]])) for c,t in zip(kf,tp)]
    v7=[D.run(pol,P=1024,seed=7,LA=la,my=my) for la in(0,1)];c=[(float(v7[la][j][0].mean()),la,j) for la in(0,1) for j in range(len(sf))];b=max(c);print('%s n=%d: beste SDDP paa froe 7: %s, fremsyn %d'%(kn,n,sf[b[2]],b[1]),' '.join('%s/LA%d %.4f'%(sf[j],la,v) for v,la,j in c));R=[]
    fil=[sorted(glob.glob(f'nett/{kn}{n}_{t}_s?.npy')) for t in tags];pn=[];nv=[]
    for t,fs in zip(tags,fil):
        th=torch.stack([last(f) for f in fs]);pn.append(('nett',th));nv.append((t,'uten'))
        if korr: pn.append(('nettk',medkorr(th,json.load(open(korr))['par'],n)));nv.append((t,'med korr'))
    for sd in seeds:
        d=D.run([pol[b[2]]]+pn,P=P,seed=sd,LA=[b[1]]+[1]*len(pn),my=my);B=d[0][0];fl=D.flom;e0=pct(d[0][1],B)
        print('  froe %d: SDDP %.4f (utunet %+.3f), flom SDDP %.4f'%(sd,B.mean(),e0[0],fl[0][0]))
        for (t,m),x,f in zip(nv,d[1:],fl[1:]):
            q=[pct(v,B) for v in x];a=[u[0] for u in q];r=dict(kn=kn,n=n,seed=sd,tag=t,korr=m,snitt=float(np.mean(a)),verste=min(a),alle=a,se=float(np.mean([u[1] for u in q])),sddp=sf[b[2]],la=b[1],V=float(B.mean()),my=my,flom=float(f.mean()),flom_sddp=float(fl[0][0]));R.append(r);print('    %-14s %-9s snitt %+.4f %%  verste %+.4f  (standardfeil %.4f)  alle %s'%(t,m,r['snitt'],r['verste'],r['se'],np.round(a,3)),flush=True)
    if ut: json.dump(R,open(ut,'w'))
    return R
if __name__=='__main__':
    a=sys.argv;my=int(os.environ.get('MY',100));beta=tuple(map(float,os.environ['BETA'].split(','))) if 'BETA' in os.environ else None;dom(a[1],int(a[2]),[int(x) for x in a[3].split(',')],a[4].split(';'),a[5].split(';'),a[6] if len(a)>6 else None,my=my,beta=beta,ut='natt/slutt/dom_%s%s_%s_my%d%s.json'%(a[1],a[2],a[5].replace(';','+'),my,'' if not beta else '_b%g'%beta[1]))
