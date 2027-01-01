#!/usr/bin/env python3
"""Recreate the incremental-value result figure from the exact extended audit."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent
d=json.loads((p/'extended_budget_audit.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'axes.titlesize':11,'axes.labelsize':10,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,2,figsize=(9.7,3.55),sharey=True)
methods=['uniform','entropy','diagnostic']
colors=['#8795A1','#247A9B','#B75F25']
for ax, vals, title in [
    (axs[0], {k:v['withheld'] for k,v in d['summary'].items()}, '(a) All eligible folds (n = 1,000)'),
    (axs[1], d['anchor_collision_matched'], '(b) Anchor-collision folds (n = 233)')]:
    x=np.arange(2); wid=.24
    for i,(m,c) in enumerate(zip(methods,colors)):
        h=[vals[f'{k} {m}'] for k in ['one','two']]
        bars=ax.bar(x+(i-1)*wid,h,width=wid,color=c,label=m.capitalize(),zorder=3)
        ax.bar_label(bars,labels=[f'{v:.1f}' for v in h],padding=3,fontsize=8)
    ax.set_title(title,loc='left',fontweight='bold')
    ax.set_xticks(x,['2 items','3 items'])
    ax.set_ylim(0,106)
    ax.set_yticks([0,20,40,60,80,100])
    ax.grid(axis='y',alpha=.22,zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel('Assessment budget (including anchor)')
axs[0].set_ylabel('Withheld-rule coverage / recovery (%)')
handles,labels=axs[0].get_legend_handles_labels()
fig.legend(handles,labels,loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,-.002))
fig.subplots_adjust(left=.085,right=.985,top=.89,bottom=.24,wspace=.15)
out=p/'figures';out.mkdir(exist_ok=True)
for ext in ('pdf','png'):
    fig.savefig(out/f'fig7.{ext}',dpi=300 if ext=='png' else None,metadata={'Creator':'Matplotlib'} if ext=='pdf' else None)
plt.close(fig)
