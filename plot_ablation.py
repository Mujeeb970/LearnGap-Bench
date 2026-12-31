import json, matplotlib.pyplot as plt, numpy as np
from pathlib import Path
p=Path(__file__).parent; d=json.loads((p/'ablation.json').read_text())['summary']; y=np.arange(len(d)); fig,ax=plt.subplots(figsize=(8,3.1));
for i,(k,c) in enumerate(zip(['overall','withheld','pair'],['#0072B2','#D55E00','#009E73'])):
 ax.scatter([v[k] for v in d.values()],y+(i-1)*.19,label=k.title(),color=c,s=28)
ax.set_yticks(y,list(d));ax.invert_yaxis();ax.set_xlim(88.8,94.2);ax.set_xlabel('Coverage (%) — restricted axis');ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.18),frameon=False);ax.grid(axis='x',alpha=.25);fig.tight_layout();fig.savefig(p/'figures/fig6.pdf');plt.close(fig)
