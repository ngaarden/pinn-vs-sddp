"""Hvor er PINN-residualen stor? python ev_rest.py nett..   (paa egne tilstander, froe 7)"""
from ev import *
import re
sy=ev_sy();Flokk.__init__.__defaults__=(1/365,)
for f in sys.argv[1:]:
    g=Nett(sy,True,int(re.search(r'_w(\d+)',f)[1]),3,int('g6' in f),0);g.th=torch.tensor(np.load(f),device='cuda').double();g.ka=0.;gen=torch.Generator('cuda').manual_seed(7);fl=Flokk(g,60000,gen);fl.steg(500);z=torch.cat([fl.t[:,None],fl.x,fl.S],1).contiguous();R=g.res(g.th,z).cpu().numpy();Z=z.cpu().numpy();y=Z[:,3]/sy.sd[2];k=lambda m:'%.1e'%np.sqrt((R[m]**2).mean())
    print(os.path.basename(f),'rms %.2e median|R| %.1e snitt %+.1e'%(np.sqrt((R**2).mean()),np.median(abs(R)),R.mean()),'| y-baand',[(a,k((y>=a)&(y<a+1))) for a in(-3,-2,-1,0,1,2,3)]);print('   ved S_i<.05 / midt / >.95:',[[k(Z[:,4+i]<.05),k(abs(Z[:,4+i]-.5)<.3),k(Z[:,4+i]>.95),round(float((Z[:,4+i]>.95).mean()),2)] for i in range(4)],'mnd',[k((Z[:,0]*12).astype(int)==m) for m in range(12)])
