"""Regenerate README figures from stored benchmark tables, without rerunning modeling.
Usage: python render_figures.py (from project root, or any working directory).
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

ROOT=Path(__file__).resolve().parent
NAVY='#172C43'; TEAL='#087F83'; MUTED='#53677B'; PALE='#E9F5F5'; BLUE='#EAF0F8'; BORDER='#C6D2DD'; WHITE='#FFFFFF'; AMBER='#A36519'; LIGHT='#F5F8FB'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':NAVY,'axes.labelcolor':NAVY,'axes.edgecolor':BORDER,'xtick.color':MUTED,'ytick.color':MUTED,'figure.facecolor':WHITE,'axes.facecolor':WHITE,'savefig.facecolor':WHITE,'axes.spines.top':False,'axes.spines.right':False})

def canvas(width,height,title,subtitle):
    fig=plt.figure(figsize=(width,height),facecolor=WHITE)
    ax=fig.add_axes([0,0,1,1]); ax.set(xlim=(0,100),ylim=(0,100)); ax.axis('off')
    ax.text(4,94,title,fontsize=21,weight='bold',va='top'); ax.text(4,85,subtitle,fontsize=11,color=MUTED,va='top')
    return fig,ax

def card(ax,x,y,w,h,title,lines,fill=LIGHT,edge=BORDER,fs=11):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.35,rounding_size=2',fc=fill,ec=edge,lw=1.3))
    ax.text(x+2,y+h-5,title,fontsize=13,weight='bold',va='top')
    ax.text(x+2,y+h-14,'\n'.join(lines),fontsize=fs,linespacing=1.48,color=MUTED,va='top')

def arrow(ax,p,q,color=MUTED,rad=0):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=15,lw=1.6,color=color,connectionstyle=f'arc3,rad={rad}',shrinkA=0,shrinkB=0,fill=True))

def save(fig,path):
    fig.savefig(path,dpi=190,facecolor=WHITE); plt.close(fig)

def concept_figures(root):
    out=root/'assets'; out.mkdir(exist_ok=True)
    fig,ax=canvas(11,4.7,'From collecting evidence to allocating evidence','A decision layer for resource-constrained biomedical research')
    card(ax,4,27,27,45,'01  Research challenge',['Measurements consume time,','compute and laboratory capacity.','','Fixed plans cannot respond','to changing evidence.'])
    card(ax,36.5,27,27,45,'02  Mathematical approach',['Estimate predictive risk.','Forecast the value of new data.','Compare acquisition and stopping.','Account for cost and uncertainty.'],PALE,TEAL)
    card(ax,69,27,27,45,'03  Practical objective',['Prioritize informative work.','Avoid low-value acquisition.','Quantify reliability versus cost.','Support auditable decisions.'])
    arrow(ax,(31.6,49),(35.8,49)); arrow(ax,(64.1,49),(68.3,49))
    ax.text(4,16,'Contribution: optimize the acquisition policy, not just the prediction model.',fontsize=13,weight='bold',color=TEAL)
    ax.text(4,8,'Potential efficiency benefits require validation against strong baselines.',fontsize=10,color=MUTED)
    save(fig,out/'value_proposition.png')
    fig,ax=canvas(11,6.0,'Adaptive acquisition: the decision loop','Historical data support a patient-specific policy for selecting or stopping measurements.')
    card(ax,4,54,25,22,'Historical cases',['Estimate joint outcomes','and conditional transitions.'],fs=10)
    card(ax,36,54,27,22,'Current evidence',['Available slides, observed','scores, posterior risk.'],PALE,TEAL,fs=10)
    card(ax,70,54,26,22,'Evaluate actions',['Compare stopping risk with','expected future risk + cost.'],fs=10)
    arrow(ax,(29.5,65),(35.5,65)); arrow(ax,(63.5,65),(69.5,65))
    # branching decision: stop or acquire
    ax.plot([83,83],[53.5,44],color=MUTED,lw=1.6)
    ax.plot([49.5,83],[44,44],color=MUTED,lw=1.6)
    arrow(ax,(49.5,44),(49.5,35.7),TEAL); arrow(ax,(83,44),(83,35.7))
    ax.text(54,47,'Acquire',fontsize=11,color=TEAL,weight='bold',ha='center')
    ax.text(86,47,'Stop',fontsize=11,color=MUTED,weight='bold',ha='center')
    card(ax,36,13,27,22,'Acquire next slide',['Reveal the selected score.','Update posterior evidence.'],PALE,TEAL,fs=10)
    card(ax,70,13,26,22,'Return result',['Prediction, residual risk,','and acquisition trace.'],BLUE,BORDER,fs=10)
    ax.plot([35.5,20,20],[24,24,47],color=TEAL,lw=1.6)
    ax.plot([20,40],[47,47],color=TEAL,lw=1.6)
    arrow(ax,(40,47),(40,53.5),TEAL)
    ax.text(21,38,'Update and repeat',fontsize=10,color=TEAL,weight='bold')
    ax.text(4,4,'Stop is allowed after the initial observation; if no candidates remain, return the current prediction.',fontsize=10,color=MUTED)
    save(fig,out/'workflow.png')
    fig,ax=canvas(11,5.6,'One mathematical problem, multiple biomedical settings','Prospective transfer of the acquisition abstraction; not evidence of deployment in each domain.')
    card(ax,4,44,44,30,'Digital pathology',['Patient → slides or regions','Select the next informative image analysis.'],PALE,TEAL)
    card(ax,52,44,44,30,'Drug discovery',['Compound → assays','Prioritize tests that resolve developability risk.'])
    card(ax,4,10,44,30,'Biomarker research',['Sample → molecular measurements','Choose informative follow-up measurements.'])
    card(ax,52,10,44,30,'Biomedical imaging',['Imaging case → analysis or modality','Evaluate additional evidence against cost.'])
    save(fig,out/'applications.png')
    # Static math, independent of GitHub MathJax and Markdown escaping.
    fig=plt.figure(figsize=(11,3.1)); ax=fig.add_axes([0,0,1,1]); ax.axis('off')
    ax.text(.04,.90,'Finite-horizon decision objective',transform=ax.transAxes,fontsize=15,weight='bold')
    ax.text(.5,.71,r'$\min_{\pi}\;\mathbb{E}_{\pi}\,[R(s_T)+\lambda\sum_{j\in A_T}c_j]$',ha='center',va='center',fontsize=22)
    ax.text(.04,.48,'Bellman recursion',transform=ax.transAxes,fontsize=15,weight='bold')
    ax.text(.5,.28,r'$V(s)=\min\{R(s),\;\min_{j\notin A_s}[\lambda c_j+\sum_z P(Z_j=z\mid s)\,V(s\cup\{(j,z)\})]\}$',ha='center',va='center',fontsize=18)
    ax.text(.04,.06,'Stop now or acquire an observation and integrate the optimal future value over its outcomes.',fontsize=10,color=MUTED)
    save(fig,out/'bellman_equations.png')
    fig,ax=canvas(11,4.4,'Why look ahead? Complementary measurements','Analytical example: neither remaining observation alone resolves a binary target, but both together do.')
    card(ax,4,27,27,46,'Stop now',['Residual Bayes risk  0.25','Acquisition penalty  0.00','','Objective  0.25'])
    card(ax,36.5,27,27,46,'Acquire one',['Residual Bayes risk  0.25','Acquisition penalty  0.04','','Objective  0.29'])
    card(ax,69,27,27,46,'Acquire both',['Residual Bayes risk  0.00','Acquisition penalty  0.08','','Objective  0.08'],PALE,TEAL)
    arrow(ax,(31.6,50),(35.8,50)); arrow(ax,(64.1,50),(68.3,50))
    ax.text(4,15,'Greedy stopping misses the complementary value; two-step planning can capture it.',fontsize=12,weight='bold',color=TEAL)
    ax.text(4,7,'Analytical counterexample, not an observed biological relationship.',fontsize=10,color=MUTED)
    save(fig,out/'lookahead_value.png')

def benchmark_figures(root):
    res=root/'results'; out=root/'assets'; out.mkdir(exist_ok=True)
    m=pd.read_csv(res/'metrics.csv'); b=m[m.scenario=='base'].set_index('policy'); pred=pd.read_csv(res/'predictions_lookahead_strict.csv'); total=int(pred.n_available.sum()); used=int(pred.n_used.sum()); n=len(pred); early=int((pred.n_used<pred.n_available).sum())
    fig=plt.figure(figsize=(11,4.6)); ax=fig.add_axes([0,0,1,1]); ax.axis('off'); ax.set(xlim=(0,100),ylim=(0,100))
    ax.text(4,94,'Adaptive acquisition in the primary benchmark',fontsize=21,weight='bold',va='top'); ax.text(4,85,'Stricter exploratory policy compared with full acquisition',fontsize=11,color=MUTED,va='top')
    for x,num,label in [(4,f'{100*(total-used)/total:.1f}%','fewer slide analyses'),(36,f'{early}/{n}','patients stopped early'),(68,f'{used} / {total}','slides processed')]:
        ax.add_patch(FancyBboxPatch((x,52),28,24,boxstyle='round,pad=.3,rounding_size=2',fc=LIGHT,ec=BORDER))
        ax.text(x+2,68,num,fontsize=25,weight='bold',color=TEAL,va='center'); ax.text(x+2,56,label,fontsize=11,color=MUTED)
    for i,(label,k,col) in enumerate([('Full acquisition',total,'#8397AC'),('Multi-step lookahead',used,TEAL)]):
        y=38-i*12; ax.text(4,y+3,label,fontsize=11,va='center'); ax.barh(y+3,k/total*57,left=31,height=7,color=col); ax.text(90,y+3,str(k),weight='bold',fontsize=12,va='center')
    ax.text(4,8,'Trade-off: AUROC 0.760 vs 0.794; Brier 0.1709 vs 0.1625 (lower is better).',fontsize=12,weight='bold',color=AMBER)
    save(fig,out/'benchmark_summary.png')
    fig,ax=plt.subplots(figsize=(10,4.6)); counts=pred.n_used.value_counts().sort_index(); ax.bar(counts.index,counts.values,color=TEAL,width=.6); ax.bar_label(ax.containers[0],padding=4,fontsize=12); ax.set(xticks=counts.index,xlabel='Slides analyzed per patient',ylabel='Number of patients',ylim=(0,max(counts)*1.19)); ax.set_title('Different patients receive different acquisition budgets',loc='left',weight='bold',fontsize=16,pad=16); ax.grid(axis='y',alpha=.2); ax.set_axisbelow(True); fig.tight_layout(pad=2); save(fig,out/'acquisition_distribution.png')
    # No floating text labels: exact overlaps are grouped and described in a legend.
    groups=[('random1','Random 1'),('preview1','Preview 1 / permissive policies'),('fixed2','Random 2'),('preview2','Preview 2'),('all','All slides'),('confidence_strict','Confidence stopping'),('greedy_strict','Greedy'),('lookahead_strict','Multi-step lookahead')]
    colors=['#64748B','#94A3B8','#466B9E','#244B77','#222D38','#A96B2B','#7C65A9',TEAL]; markers=['o','s','^','D','P','v','X','*']
    fig,axs=plt.subplots(2,1,figsize=(10.8,7.2),sharex=True)
    for ax,metric,ylab in [(axs[0],'brier','Brier score (lower is better)'),(axs[1],'auc','AUROC (higher is better)')]:
        for (key,label),col,mk in zip(groups,colors,markers):
            row=b.loc[key]; ax.scatter(row.mean_slides,row[metric],color=col,marker=mk,s=130 if key=='lookahead_strict' else 70,label=label,zorder=3,edgecolor='white',linewidth=.5)
        ax.set_ylabel(ylab); ax.grid(alpha=.18); ax.set_axisbelow(True); ax.set_xlim(.78,3.52)
    axs[1].set_xlabel('Mean slides processed per patient'); handles,labels=axs[0].get_legend_handles_labels(); fig.suptitle('Cost–performance comparison | primary test cohort',x=.12,ha='left',fontsize=17,weight='bold'); fig.legend(handles,labels,loc='lower center',ncol=3,frameon=False,fontsize=10,bbox_to_anchor=(.5,.013)); fig.subplots_adjust(left=.13,right=.97,top=.89,bottom=.18,hspace=.19); save(fig,res/'test_tradeoff.png')
    v=pd.read_csv(res/'tuning_sweep.csv'); fig,ax=plt.subplots(figsize=(10.5,5.2));
    for policy,col,mk,label in [('confidence','#A96B2B','o','Confidence stopping'),('greedy','#7C65A9','s','Greedy'),('lookahead',TEAL,'D','Multi-step lookahead')]:
        g=v[v.policy==policy]; ax.scatter(g.mean_slides,g.brier,color=col,marker=mk,label=label,s=40,alpha=.8)
    import json
    cfg=json.loads((res/'configuration.json').read_text()); ax.axhline(cfg['validation_all_brier'],ls='--',color=MUTED,label='All-slide Brier'); ax.axhline(cfg['validation_all_brier']+.015,ls=':',color=MUTED,label='Exploratory tolerance (+0.015)'); ax.set(xlabel='Mean slides processed per patient',ylabel='Brier score (lower is better)'); ax.set_title('Operating-point sensitivity | tuning cohort',loc='left',weight='bold',fontsize=16,pad=12); ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.17),ncol=3,fontsize=9); ax.grid(alpha=.18); fig.subplots_adjust(left=.12,right=.97,top=.88,bottom=.27); save(fig,res/'tuning_tradeoff.png')
    names=['base','replicate','weak_signal','correlated','shift']; labels=['Primary','Replicate','Weak signal','High correlation','Score shift']; policies=['all','preview2','confidence_strict','greedy_strict','lookahead_strict']; pnames=['All slides','Preview 2','Confidence','Greedy','Lookahead']; cols=['#64748B','#244B77','#A96B2B','#7C65A9',TEAL]; fig,axs=plt.subplots(2,1,figsize=(10.5,7.0),sharex=True); xx=np.arange(len(names)); w=.15
    for ax,metric,yl in [(axs[0],'brier','Brier score'),(axs[1],'mean_slides','Mean slides')]:
        for k,(policy,name,col) in enumerate(zip(policies,pnames,cols)):
            vals=m[m.policy==policy].set_index('scenario').loc[names,metric]; ax.bar(xx+(k-2)*w,vals,width=w,color=col,label=name)
        ax.set_ylabel(yl); ax.grid(axis='y',alpha=.18); ax.set_axisbelow(True)
    axs[1].set_xticks(xx,labels); fig.suptitle('Robustness across modeled scenarios | no retuning',x=.1,ha='left',fontsize=17,weight='bold'); handles,labels=axs[0].get_legend_handles_labels(); fig.legend(handles,labels,loc='lower center',ncol=5,frameon=False,fontsize=10); fig.subplots_adjust(left=.11,right=.98,top=.9,bottom=.14,hspace=.16); save(fig,res/'stress_tests.png')

def render(root=ROOT):
    concept_figures(root); benchmark_figures(root)
if __name__=='__main__': render()
