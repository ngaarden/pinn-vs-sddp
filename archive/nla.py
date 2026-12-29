from npinn import *
kask=sys.argv[1]=='kas';n=int(sys.argv[2]);sy=system(n,kask);tren(sy,kask,0,60,maks=4);D=Dommer(sy,kask);f=sys.argv[3];ku=KuttG(f,sy);t=json.load(open(HER/'natt'/f'tun_{Path(f).stem}.json'));T=torch.stack([tren(sy,kask,sd,sek)[0]['slutt'].float() for sd,sek in((0,5),(0,20),(1,20))]);raa=[0,.85,1]+[0]*8 if kask else [0,1,0,0,0,0,.85]
for my in(100,400):
    b=None
    for la in(0,1,2,4,8):
        r=D.run([('kutt',ku,ku.par([t['par'],raa])),('nett',T)],my=my,LA=la);b=r[0][0] if b is None else b;print('dt=1/%d fremsyn %d: mot SDDP tunet uten fremsyn: SDDP tunet %+.3f raa %+.3f | PINN'%(my,la,pct(r[0][0],b)[0],pct(r[0][1],b)[0]),['%+.3f'%pct(v,b)[0] for v in r[1]],flush=True)
