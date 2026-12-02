from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.pathology import *
ROOT=Path(__file__).resolve().parent
PENALTIES=[0.,.002,.004,.006,.008,.012,.016,.022,.03,.04,.06,.1]
THRESHOLDS=[0.,.06,.09,.12,.15,.18,.20,.22,.24,.25]
TOL=.015

def paired_ci(a,b,seed=71):
    assert a.patient_id.equals(b.patient_id) and a.label.equals(b.label)
    rng=np.random.default_rng(seed); out=[]; y=a.label.to_numpy(); ap=a.probability.to_numpy(); bp=b.probability.to_numpy(); ns=a.n_used.to_numpy()-b.n_used.to_numpy()
    for _ in range(1000):
        ix=rng.integers(0,len(a),len(a)); yd=y[ix]; aa=ap[ix]; bb=bp[ix]
        out.append([(np.square(aa-yd)-np.square(bb-yd)).mean(),ns[ix].mean(),roc_auc_score(yd,aa)-roc_auc_score(yd,bb) if len(np.unique(yd))==2 else np.nan])
    return np.nanpercentile(out,[2.5,97.5],axis=0).T

def main():
    dev=simulate(3200,101,'dev'); val=simulate(1200,202,'val'); test=simulate(122,303,'test',exact=True)
    for name,df in [('development',dev),('tuning',val),('test',test)]: df.to_csv(ROOT/'data'/f'{name}.csv',index=False)
    models={m:CaseModel(dev,m) for m in [2,3,4,5]}; baseline=['random1','preview1','fixed2','preview2','all']; adaptive={'confidence':THRESHOLDS,'greedy':PENALTIES,'lookahead':PENALTIES}
    val_all=metrics(evaluate(val,models,'all'))['brier']; sweep=[]; chosen={}
    for name,params in adaptive.items():
        for param in params: sweep.append(dict(policy=name,parameter=param,**metrics(evaluate(val,models,name,param))))
        feasible=[r for r in sweep if r['policy']==name and r['brier']<=val_all+TOL]
        chosen[name]=min(feasible,key=lambda r:(r['mean_slides'],r['brier']))['parameter']
    # Additional exploratory safeguard: retain discrimination as well as Brier accuracy.
    val_auc=metrics(evaluate(val,models,'all'))['auc']
    strict={}
    for name in adaptive:
        feasible=[r for r in sweep if r['policy']==name and r['brier']<=val_all+.005 and r['auc']>=val_auc-.015]
        strict[name]=min(feasible,key=lambda r:(r['mean_slides'],r['brier']))['parameter']
    pd.DataFrame(sweep).to_csv(ROOT/'results'/'tuning_sweep.csv',index=False)
    (ROOT/'results'/'configuration.json').write_text(json.dumps(dict(seeds=[101,202,303],tolerance=TOL,validation_all_brier=val_all,chosen=chosen,strict_exploratory=strict,validation_all_auc=val_auc,bandwidth=2.,bin_edges=BINS.tolist()),indent=2))
    summary=[]; traces={}
    for scenario,df in [('base',test)]+[(s,simulate(122,seed,s,scenario=s,exact=True)) for s,seed in [('replicate',304),('weak_signal',305),('correlated',306),('shift',307)]]:
        for policy in baseline+list(adaptive):
            pred=evaluate(df,models,policy,chosen.get(policy,0)); summary.append(dict(scenario=scenario,policy=policy,parameter=chosen.get(policy,0),**metrics(pred)))
            if scenario=='base': traces[policy]=pred; pred.to_csv(ROOT/'results'/f'predictions_{policy}.csv',index=False)
    for scenario,df in [('base',test)]+[(s,simulate(122,seed,s,scenario=s,exact=True)) for s,seed in [('replicate',304),('weak_signal',305),('correlated',306),('shift',307)]]:
        for policy,param in strict.items():
            pred=evaluate(df,models,policy,param); name=policy+'_strict'; summary.append(dict(scenario=scenario,policy=name,parameter=param,**metrics(pred)))
            if scenario=='base': traces[name]=pred; pred.to_csv(ROOT/'results'/f'predictions_{name}.csv',index=False)
    table=pd.DataFrame(summary); table.to_csv(ROOT/'results'/'metrics.csv',index=False)
    ci=[]
    for focal,names in [('lookahead',['all','confidence','greedy','preview2']),('lookahead_strict',['all','confidence_strict','greedy_strict','preview2'])]:
        for name in names:
            a,b=traces[focal],traces[name]; am,bm=metrics(a),metrics(b)
            for k,(lo,hi) in zip(['brier','mean_slides','auc'],paired_ci(a,b)): ci.append(dict(comparison=f'{focal} minus {name}',metric=k,difference=am[k]-bm[k],lower=lo,upper=hi))
    pd.DataFrame(ci).to_csv(ROOT/'results'/'paired_bootstrap.csv',index=False)
    fig,ax=plt.subplots(figsize=(8.5,5)); v=pd.DataFrame(sweep)
    for policy,g in v.groupby('policy'):
        g=g.sort_values('mean_slides'); ax.plot(g.mean_slides,g.brier,'o-',label=policy); p=g[g.parameter==chosen[policy]].iloc[0]; ax.scatter(p.mean_slides,p.brier,s=130,facecolors='none',edgecolors='black')
    ax.axhline(val_all+TOL,ls='--',color='gray',label='Tuning tolerance'); ax.set(xlabel='Mean slides processed',ylabel='Brier score (lower is better)',title='Synthetic tuning cohort: cost–performance trade-off'); ax.legend(); fig.tight_layout(); fig.savefig(ROOT/'results'/'tuning_tradeoff.png',dpi=180); plt.close(fig)
    base=table[table.scenario=='base']; fig,ax=plt.subplots(figsize=(8.5,5))
    for _,r in base.iterrows():
        ax.scatter(r.mean_slides,r.brier,s=65); ax.annotate(r.policy,(r.mean_slides,r.brier),xytext=(5,5),textcoords='offset points',fontsize=9)
    ax.margins(.16); ax.set(xlabel='Mean slides processed',ylabel='Brier score (lower is better)',title='Held-out synthetic test: locked policies'); fig.tight_layout(); fig.savefig(ROOT/'results'/'test_tradeoff.png',dpi=180); plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(9,4)); g=table[table.policy.isin(['all','confidence_strict','greedy_strict','lookahead_strict'])]
    for ax,k,label in zip(axs,['brier','mean_slides'],['Brier score','Mean slides']):
        g.pivot(index='scenario',columns='policy',values=k).plot.bar(ax=ax); ax.set_ylabel(label); ax.set_xlabel(''); ax.tick_params(axis='x',rotation=30)
    fig.suptitle('Synthetic robustness checks; no retuning'); fig.tight_layout(); fig.savefig(ROOT/'results'/'stress_tests.png',dpi=180); plt.close(fig)
    print('Chosen:',chosen,'validation all:',val_all); print(base.to_string(index=False)); print(pd.DataFrame(ci).to_string(index=False)); print(table[table.policy.isin(['all','lookahead'])][['scenario','policy','brier','auc','mean_slides']].to_string(index=False))
if __name__=='__main__': main()
