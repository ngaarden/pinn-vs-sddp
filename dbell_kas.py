"""Diskret Bellman paa kaskade n (1 faktor), dommerens steg 1/100. python dbell_kas.py n nett sek LA merke"""
from dbell import *
from hale import *
n=int(sys.argv[1]);sy=fpsys(n,True,1);h=1/100;sek=float(sys.argv[3]);LA=int(sys.argv[4]);me=sys.argv[5];kf='kutt/kasL/kas_n4_d1_5_800.json' if n==4 else 'kutt/kasL/kas_n16_d1_5_slutt.json';kw=eval('dict('+os.environ.get('DK','')+')')
D=Dommer(sy,True);c=KuttG(kf,sy);VS=sddp_v(c,sy);ps=json.load(open('natt/tun_kas_n%d_K5_W52_250.json'%n))['par'];ny=[];gm=[]
for f in sorted(glob.glob(sys.argv[2]))[int(os.environ.get('FRA','0')):int(os.environ.get('FRA','0'))+int(os.environ.get('ANT','5'))]:
    g=Nett(sy,True,28,3,0,0);g.th=torch.tensor(np.load(f),device='cuda').double();gm.append(g.th.float());gen=torch.Generator('cuda').manual_seed(9);z=torch.cat([torch.rand(4096,1,device='cuda',generator=gen),sy.sd[0]*torch.randn(4096,1,device='cuda',generator=gen),torch.rand(4096,n,device='cuda',generator=gen)],1)
    if not ny:      # kontroll: per-punkt-Jacobi mot endelige differanser, og konstantledd
        g64=g.th.clone();V,A=vj(g,z[:50]);e=torch.randn_like(g64);e[-1]=0;d=1e-3;g.th=g64+d*e;a=vj(g,z[:50],False)[0];g.th=g64-d*e;b=vj(g,z[:50],False)[0];g.th=g64;print('Jacobi mot differanse: %.1e relativt'%float((((a-b)/(2*d))-(A@e.float())).abs().max()/((a-b)/(2*d)).abs().max()))
    r0=steg(g,z,h,LA,J=False)[0];it,H=finpuss(g,sek,h,LA=LA,seed=int(f[-5]),**kw);r1=steg(g,z,h,LA,J=False)[0];print(os.path.basename(f),'%d steg, diskret residual rms %.2e -> %.2e (median %.1e -> %.1e)'%(it,r0.pow(2).mean().sqrt(),r1.pow(2).mean().sqrt(),r0.abs().median(),r1.abs().median()),flush=True);ny.append(g.th.float());np.save('nett/dbell_kas%d_%s_%s'%(n,me,os.path.basename(f)[-6:]),g.th.cpu().numpy())
o=medhale(D,D.run([('kutt',c,c.par([ps,[0,.85,1]+[0]*8])),('nett',torch.stack(gm)),('nett',torch.stack(ny)),('nett',torch.stack(ny))],P=1024,years=20,seed=7,my=100,LA=[1,1,LA,0]),20,VS);ref=o[0][0]
print('froe 7, mot tunet SDDP: PINN foer %+.4f %s | etter (LA%d) %+.4f %s (se %.4f) | etter LA0 %+.4f'%(pct(o[1].mean(0),ref)[0],[round(pct(x,ref)[0],3) for x in o[1]],LA,pct(o[2].mean(0),ref)[0],[round(pct(x,ref)[0],3) for x in o[2]],pct(o[2].mean(0),ref)[1],pct(o[3].mean(0),ref)[0]),flush=True)
