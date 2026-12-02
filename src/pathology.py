"""Synthetic case-guided sequential information acquisition; not clinical software."""
from functools import lru_cache
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, brier_score_loss, log_loss
BINS=np.array([-0.9,0.,0.9]); K=4
COUNTS=np.repeat([2,3,4,5],[24,58,22,18])

def simulate(n,seed,prefix,scenario='base',exact=False):
    rng=np.random.default_rng(seed); sizes=rng.permutation(COUNTS) if exact else rng.choice(COUNTS,n); rows=[]
    for i,m in enumerate(sizes):
        y=rng.binomial(1,.32); sign=2*y-1; shared=rng.normal(0,1.5 if scenario=='correlated' else .75)
        q=rng.uniform(.05,1,m); preview=np.clip(q+rng.normal(0,.18,m),0,1)
        for rank,j in enumerate(np.argsort(-preview,kind='stable')):
            signal=(.38+.95*q[j])*(.65 if scenario=='weak_signal' else 1)
            score=sign*(-1 if rng.random()<.12 else 1)*signal+shared+rng.normal(0,1.15+.45*(1-q[j]))+(.65 if scenario=='shift' else 0)
            rows.append((f'{prefix}-{i:05d}',rank+1,m,y,preview[j],score,int(np.digitize(score,BINS)),1.))
    return pd.DataFrame(rows,columns=['patient_id','rank','n_slides','label','preview_quality','slide_score','score_bin','cost_units'])

class CaseModel:
    """Historical joint case distribution with exponential categorical smoothing.
    Exact finite-horizon Bellman planning replaces MCTS for this small state space.
    """
    def __init__(self,dev,m,bandwidth=2.):
        self.m=m; subset=dev[dev.n_slides==m]
        wide=subset.pivot(index='patient_id',columns='rank',values='score_bin').sort_index()
        y=subset.groupby('patient_id').label.first().reindex(wide.index).to_numpy()
        hist=np.full((2,)+(K,)*m,1e-8); np.add.at(hist,(y,*wide.to_numpy().T),1)
        channel=np.exp(-bandwidth*np.abs(np.arange(K)[:,None]-np.arange(K)[None,:])); channel/=channel.sum(axis=0,keepdims=True)
        for axis in range(1,m+1): hist=np.moveaxis(np.tensordot(channel,hist,axes=(1,axis)),0,axis)
        self.joint=hist/hist.sum(); self.root=(-1,)*m
    @lru_cache(None)
    def stats(self,s):
        a=self.joint[(slice(None),)+tuple(slice(None) if v==-1 else v for v in s)]; total=a.sum(); return float(a[1].sum()/total),float(total)
    def child(self,s,j,b): return s[:j]+(b,)+s[j+1:]
    @lru_cache(None)
    def branches(self,s,j):
        total=self.stats(s)[1]; return tuple((self.child(s,j,b),self.stats(self.child(s,j,b))[1]/total) for b in range(K))
    def risk(self,s):
        p=self.stats(s)[0]; return p*(1-p)
    @lru_cache(None)
    def plan(self,s,penalty,depth):
        risk=self.risk(s); options=[j for j,v in enumerate(s) if v==-1]
        if not options or depth==0: return risk,-1
        best=(float('inf'),-1) if s==self.root else (risk,-1)
        for j in options:
            value=penalty+sum(prob*self.plan(child,penalty,depth-1)[0] for child,prob in self.branches(s,j))
            if value<best[0]-1e-12: best=(value,j)
        return best
    def run(self,observations,order,policy,param=0.):
        s=self.root; trace=[]
        while -1 in s:
            available=[j for j in order if s[j]==-1]
            if policy=='all': j=available[0]
            elif policy in ('random1','fixed2','preview1','preview2'):
                if len(trace)>=(1 if policy.endswith('1') else 2): break
                j=available[0] if policy in ('random1','fixed2') else min(available)
            elif policy=='confidence':
                if trace and self.risk(s)<=param: break
                j=min(available)
            elif policy in ('greedy','lookahead'):
                _,j=self.plan(s,param,1 if policy=='greedy' else len(available))
                if j==-1: break
            else: raise ValueError(policy)
            s=self.child(s,j,int(observations[j])); trace.append(j+1)
        assert trace
        return self.stats(s)[0],len(trace),trace

def evaluate(df,models,policy,param=0.,seed=99):
    rng=np.random.default_rng(seed); out=[]
    df=df.sort_values(['patient_id','rank']); ids=df.patient_id.to_numpy(); bins=df.score_bin.to_numpy(); labels=df.label.to_numpy(); boundaries=np.r_[0,np.flatnonzero(ids[1:]!=ids[:-1])+1,len(ids)]
    for lo,hi in zip(boundaries[:-1],boundaries[1:]):
        m=hi-lo; p,n,trace=models[m].run(bins[lo:hi],rng.permutation(m),policy,param)
        out.append((ids[lo],int(labels[lo]),p,n,m,','.join(map(str,trace))))
    return pd.DataFrame(out,columns=['patient_id','label','probability','n_used','n_available','trace'])

def metrics(df):
    y=df.label.to_numpy(); p=df.probability.to_numpy(); pred=p>=.5
    return dict(auc=roc_auc_score(y,p),brier=brier_score_loss(y,p),log_loss=log_loss(y,p,labels=[0,1]),sensitivity=pred[y==1].mean(),specificity=(~pred[y==0]).mean(),mean_slides=df.n_used.mean(),early_stop=(df.n_used<df.n_available).mean(),wrong_early_stop=((pred!=y)&(df.n_used<df.n_available)).mean())
