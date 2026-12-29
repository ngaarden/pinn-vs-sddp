"""Tabeller til NATT_RAPPORT.md: leser dommene, tar for hvert nett den dommen som har sterkeste (lengst kjoerte) SDDP. python lagtabell.py"""
import json,glob,numpy as np
D={}
for f in glob.glob('natt/slutt/dom_*_my100.json'):
    for r in json.load(open(f)):
        s=int(r['sddp'].split('_')[-1]);D.setdefault((r['kn'],r['n'],r['tag'],r['korr']),{}).setdefault(250 if s==250 or any(x in f for x in ('+F','cpuP300','cpuP500','_L_')) else 125,{})[r['seed']]=r
def c(kn,n,t,k,s):
    q=D.get((kn,n,t,k),{}).get(s)
    if not q: return '–'
    return '%+.3f (%+.3f)'%(np.mean([r['snitt'] for r in q.values()]),min(r['verste'] for r in q.values()))
def ant(kn,n,t):
    q=D[(kn,n,t,'uten')];return len(next(iter(next(iter(q.values())).values()))['alle'])
for kn,L in (('par',[(4,'P'),(8,'P'),(16,'P'),(32,'P'),(4,'F'),(8,'F'),(16,'F'),(32,'F'),(4,'cpu30'),(4,'cpu180'),(8,'cpu90'),(8,'cpu180'),(16,'cpuP300')]),('kas',[(4,'P'),(4,'PP'),(8,'P'),(8,'PP'),(16,'P'),(32,'P'),(16,'L'),(32,'L'),(4,'F'),(8,'F'),(16,'F'),(32,'F'),(4,'cpuP60'),(4,'cpuP180'),(8,'cpuP400'),(16,'cpuP500')])):
    for n,t in L:
        if (kn,n,t,'uten') in D: print(kn,n,t,'nett',ant(kn,n,t),'| 125: uten',c(kn,n,t,'uten',125),'med',c(kn,n,t,'med korr',125),'| 250: uten',c(kn,n,t,'uten',250),'med',c(kn,n,t,'med korr',250))
import re,sys
if len(sys.argv)>1:
    s=open(sys.argv[1],encoding='utf8').read()
    def f(m):
        a=m[1].split(',');return c(a[0],int(a[1]),a[2],'uten' if a[3]=='u' else 'med korr',int(a[4]) if len(a)>4 else 250).replace('-','−').replace('.',',')
    s=re.sub(r'\[\[(.*?)\]\]',f,s);open(sys.argv[2],'w',encoding='utf8',newline='\n').write(s);print('igjen:',re.findall(r'\{\{.*?\}\}',s))
