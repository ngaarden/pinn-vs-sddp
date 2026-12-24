"""H, del 1 (GPU): paa-policy-baner med straffvektorer. python h_baner.py nett ut P aar M
Lagrer per steg: pris P_t, tilsig q_t, policyens (u,b), martingaldifferansen w_{t+1}=L(z_{t+1})-E[L(z_{t+1})|F_t] (E med M uavhengige antitetiske par: betinget middel null uansett M), og sluttprisen."""
import sys;sys.path.insert(0,'v2')
from adjungert import *
nett,ut,P,A_,M=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]);v=torch.tensor(np.load(nett),device='cuda').float().contiguous();kj=kjerne(HW_);gen=torch.Generator('cuda').manual_seed(31000);T=A_*365
# innkjoering: 1 aar fra tilfeldig start, saa hele maaneder/aar fra 1. januar
b0=baner(v,30999,P=P,years=1,M=1);S0=b0['S1'][-1].contiguous();b=baner(v,31000,P=P,years=A_,M=M,S0=S0)
# skyggepris L og handling i hvert punkt: fra ett-stegs residualen er E L = (d+W)/beta; W og L leses med en egen kjerne
S,x,S1=b['S'],b['x'],b['S1'];N=T*P;W=torch.empty(T,P,4,device='cuda');L=torch.empty_like(W);u=torch.empty_like(W);o=torch.empty_like(W)
for j0 in range(0,T,73): m=min(73,T-j0);kj('lesK',P*m,P*m,P,j0,365,v,x[j0:j0+m],S[j0:j0+m],W[j0:j0+m],L[j0:j0+m],u[j0:j0+m],o[j0:j0+m])
EL=(b['d']+W)/BETA;w=L[1:]-EL[:-1]          # w[t] hoerer til v_{t+1}
np.savez(ut,x=x.cpu().numpy(),S=S.cpu().numpy(),S1=S1.cpu().numpy(),u=u.cpu().numpy(),o=o.cpu().numpy(),w=w.cpu().numpy(),W=W.cpu().numpy(),L=L.cpu().numpy(),EL=EL.cpu().numpy());print('w middel',w.mean((0,1)).tolist(),'sd',w.std((0,1)).tolist())
