"""Union av nett: V = sum w_i V_i som ETT bredere nett (blokkdiagonale lag). Policyen bruker da snittet av vannprisene i den fysiske tilstanden: ingen virtuelle magasiner, Markov-policy."""
import numpy as np
def les(f,HW=28,NI=19):
    v=np.load(f).astype(float);o=[];i=0;s=[NI,HW,HW,HW,1]
    for a,b in zip(s[1:],s[:-1]): o.append((v[i:i+a*b].reshape(a,b),v[i+a*b:i+a*b+a]));i+=a*b+a
    return o
def flat(L): return np.concatenate([np.concatenate([W.ravel(),b]) for W,b in L])
def bd(a):
    m=np.zeros((sum(x.shape[0] for x in a),sum(x.shape[1] for x in a)));r=c=0
    for x in a: m[r:r+x.shape[0],c:c+x.shape[1]]=x;r+=x.shape[0];c+=x.shape[1]
    return m
def union(nett,w):
    c=lambda l,j:[n[l][j] for n in nett]
    return [(np.vstack(c(0,0)),np.concatenate(c(0,1))),(bd(c(1,0)),np.concatenate(c(1,1))),(bd(c(2,0)),np.concatenate(c(2,1))),(np.hstack([q*n[3][0] for q,n in zip(w,nett)]),sum(q*n[3][1] for q,n in zip(w,nett)))]
def utvid(n,HW,seed=0,sk=.3):
    """bredere nett med identisk funksjon: nye nevroner har tilfeldige inn-vekter og null ut-vekt"""
    r=np.random.default_rng(seed);h=len(n[0][1]);k=HW-h;W0=np.vstack([n[0][0],sk*r.standard_normal((k,n[0][0].shape[1]))]);o=[(W0,np.r_[n[0][1],sk*r.standard_normal(k)])]
    for l in (1,2): W=np.zeros((HW,HW));W[:h,:h]=n[l][0];W[h:]=r.standard_normal((k,HW))/HW**.5;o.append((W,np.r_[n[l][1],np.zeros(k)]))
    o.append((np.hstack([n[3][0],np.zeros((1,k))]),n[3][1]));return o
