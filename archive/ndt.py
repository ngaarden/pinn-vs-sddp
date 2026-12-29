from npinn import *
kask=sys.argv[1]=='kas';n=int(sys.argv[2]);sy=system(n,kask);tren(sy,kask,0,60,maks=4);D=Dommer(sy,kask);f=sys.argv[3];ku=KuttG(f,sy);t=json.load(open(HER/'natt'/f'tun_{Path(f).stem}.json'));T=[]
for sd,sek in((0,5),(0,20),(1,20)): T.append(tren(sy,kask,sd,sek)[0]['slutt'].float())
raa=[0,.85,1]+[0]*8 if kask else [0,1,0,0,0,0,.85]
for my in(50,100,200,400,800):
    r=D.run([('kutt',ku,ku.par([t['par'],raa])),('nett',torch.stack(T))],my=my,P=1024 if my<800 else 512);b=r[0][0];print('dt=1/%d: SDDP tunet %.4f, raa %+.3f %% | PINN'%(my,b.mean(),pct(r[0][1],b)[0]),['%+.3f'%pct(v,b)[0] for v in r[1]],'verdi %.4f'%r[1][1].mean(),flush=True)
