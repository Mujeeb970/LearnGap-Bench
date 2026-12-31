"""Publication figures from archived experimental results. Requires matplotlib."""
import json,csv,math
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
P=Path(__file__).parent
F=P/'figures';F.mkdir(exist_ok=True)
r=json.loads((P/'results.json').read_text())
rob=json.loads((P/'robustness.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10.5,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,'figure.facecolor':'white','savefig.dpi':600,'xtick.direction':'out','ytick.direction':'out','axes.labelsize':10.5})
# Consistent accessible method palette across the three result figures.
PALETTE={'anchor_only':'#D6DDE3','uniform':'#2869A1','max_change':'#B95A16',
         'entropy':'#7954A1','diagnostic':'#087E75','withheld_oracle':'#707780'}
DOMAIN_COLOURS=['#2869A1','#B95A16','#087E75','#7954A1']
DARK='#24323B'
plt.rcParams.update({'pdf.fonttype':42,'ps.fonttype':42,'text.color':DARK,
                     'axes.labelcolor':DARK,'xtick.color':DARK,'ytick.color':DARK})
def save(fig,name):
    fig.savefig(F/(name+'.png'),bbox_inches='tight',pad_inches=.06,dpi=600)
    fig.savefig(F/(name+'.pdf'),bbox_inches='tight',pad_inches=.06)
    plt.close(fig)
# Four panels: complete fixed audit, actual finite counts.
fig,axs=plt.subplots(2,2,figsize=(8.7,5.1),sharex=True)
strats=['anchor_only','uniform','max_change','diagnostic']
labels=['Anchor only (1 item)','Uniform','Max-change','Diagnostic']
metrics=[('Design rules','dev_detect',768),('Withheld rule','holdout_detect',256),('All error rules','all_detect',1024),('Profile-pair separation','profile_pairs',2560)]
for i,(ax,(title,key,den)) in enumerate(zip(axs.ravel(),metrics)):
    vals=[r['strategies'][s][key]/den*100 for s in strats]
    ys=np.arange(4)
    bars=ax.barh(ys,vals,height=.61,facecolor=[PALETTE[k] for k in strats],edgecolor=DARK,linewidth=.55,zorder=3)
    for bar,v,s in zip(bars,vals,strats):
        cv=r['strategies'][s][key]
        ax.text(v-1.6,bar.get_y()+bar.get_height()/2,f'{v:.2f}%  ({cv:,})',ha='right',va='center',color=DARK if s=='anchor_only' else 'white',fontsize=9.4)
    ax.set_yticks(ys,labels if i%2==0 else ['']*4)
    ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xticks([0,25,50,75,100])
    ax.grid(axis='x',color='#DDE3E8',lw=.6,zorder=0);ax.set_title(f'({chr(97+i)}) {title} (n={den:,})',loc='left',fontweight='bold',fontsize=11)
    if i>=2:ax.set_xlabel('Discrimination coverage (%)')
fig.subplots_adjust(left=.23,right=.98,bottom=.12,top=.95,wspace=.23,hspace=.36);save(fig,'fig2')
# Actual per-template coverage improvement and per-domain observed values.
runs=[json.loads(x) for x in (P/'stress_tests.jsonl').read_text().splitlines()]
by=defaultdict(lambda:defaultdict(list))
for row in runs:by[(row['domain'],row['construct'])][row['strategy']].append(row)
doms=['Programming','Quantitative reasoning','Data science','Cybersecurity']
fig,axs=plt.subplots(1,2,figsize=(9,3.45),gridspec_kw={'width_ratios':[1.05,1.3]})
ax=axs[0]
for y,d in enumerate(doms):
    for m,mark,fc,dy in [('uniform','o',PALETTE['uniform'],-.16),('max_change','s',PALETTE['max_change'],0),('diagnostic','D',PALETTE['diagnostic'],.16)]:
        v=100*r['by_domain'][d][m]['all_detect']/256
        ax.scatter(v,y+dy,s=46,marker=mark,facecolor=fc,edgecolor=DARK,lw=.55,zorder=3)
    vals=[100*r['by_domain'][d][k]['all_detect']/256 for k in ('uniform','max_change','diagnostic')]
    ax.plot([min(vals),max(vals)],[y,y],c='#B7C1C8',lw=.9,zorder=1)
ax.set_yticks(range(4),doms);ax.invert_yaxis();ax.set_xlim(70,102);ax.set_xticks([70,80,90,100]);ax.grid(axis='x',color='#e1e1e1');ax.set_xlabel('All-rule coverage (%)');ax.set_title('(a) Domain-level coverage',loc='left',fontweight='bold',fontsize=11)
ax.legend(handles=[Line2D([0],[0],marker=k,color='none',markeredgecolor=DARK,markerfacecolor=fc,label=l,markersize=6) for k,fc,l in [('o',PALETTE['uniform'],'Uniform'),('s',PALETTE['max_change'],'Max-change'),('D',PALETTE['diagnostic'],'Diagnostic')]],loc='upper center',bbox_to_anchor=(.5,-.27),ncol=3,frameon=False,fontsize=8.8)
ax=axs[1]
for y,d in enumerate(doms):
    vals=[]
    for (dom,k),ms in sorted(by.items()):
        if dom!=d:continue
        delta=(sum(x['all_detect'] for x in ms['diagnostic'])-sum(x['all_detect'] for x in ms['uniform']))/32*100
        vals.append(delta)
    # deterministic stacked placement of duplicate values
    groups=defaultdict(int)
    for v in vals:groups[v]+=1
    for v,n in groups.items():
        for j in range(n):ax.scatter(v,y-.08+(j-(n-1)/2)*.105,marker='o',facecolors='white',edgecolors=DOMAIN_COLOURS[y],s=32,linewidth=1.15,zorder=3)
    ax.scatter(np.mean(vals),y+.23,marker='D',c=DOMAIN_COLOURS[y],edgecolors=DARK,linewidth=.5,s=50,zorder=4)
ax.axvline(0,ls='--',lw=.9,c='black');ax.set_yticks(range(4),['']*4);ax.set_ylim(3.5,-.5);ax.set_xlim(-4,61);ax.set_xticks([0,10,20,30,40,50,60]);ax.set_xlabel('Diagnostic − uniform (pp)');ax.grid(axis='x',color='#e1e1e1');ax.set_title('(b) Improvements by construct',loc='left',fontweight='bold',fontsize=11)
ax.legend(handles=[Line2D([0],[0],marker='o',color='none',markeredgecolor=DARK,markerfacecolor='white',label='Construct (n=32)',markersize=5),Line2D([0],[0],marker='D',color='none',markeredgecolor=DARK,markerfacecolor=DARK,label='Domain mean',markersize=5)],loc='upper center',bbox_to_anchor=(.5,-.27),frameon=False,ncol=2,fontsize=8.8)
fig.subplots_adjust(left=.23,bottom=.24,top=.9,right=.98,wspace=.28);save(fig,'fig3')
# Exact rotation analysis: coverage and comparative forest plot.
fig,axs=plt.subplots(1,2,figsize=(9,4.15),gridspec_kw={'width_ratios':[1.1,1.3]})
ax=axs[0]
methods=['uniform','max_change','entropy','diagnostic','withheld_oracle']
labels=['Uniform','Max-change','Entropy','Diagnostic','Withheld oracle*']
for i,(m,l) in enumerate(zip(methods,labels)):
    h=rob['summary'][m]['heldout'];a=rob['summary'][m]['overall'];c=PALETTE[m]
    if m=='withheld_oracle':
        ax.scatter(h,i,marker='o',facecolor='white',edgecolor=c,linewidth=1.4,s=54);ax.text(h+.45,i,f'{h:.2f}',va='center',fontsize=8.5)
    else:
        ax.scatter(h,i-.14,marker='o',facecolor='white',edgecolor=c,linewidth=1.4,s=48,zorder=3)
        ax.scatter(a,i+.14,marker='D',facecolor=c,edgecolor=DARK,linewidth=.4,s=42,zorder=3)
        ax.text(h+.37,i-.14,f'{h:.2f}',va='center',fontsize=8.4,color=c)
        ax.text(a+.37,i+.14,f'{a:.2f}',va='center',fontsize=8.4,color=c)
ax.set_ylim(4.5,-.5);ax.set_yticks(range(5),labels);ax.set_xlim(84.7,98.6);ax.set_xticks([85,90,95]);ax.set_xlabel('Exact expected coverage (%)')
ax.grid(axis='x',color='#ddd');ax.set_title('(a) Four-fold rule withholding',loc='left',fontweight='bold',fontsize=11)
ax.legend(handles=[Line2D([0],[0],marker='o',color='none',markerfacecolor='white',markeredgecolor=DARK,label='Withheld',markersize=6),Line2D([0],[0],marker='D',color='none',markerfacecolor=DARK,markeredgecolor=DARK,label='Overall',markersize=6)],loc='upper center',bbox_to_anchor=(.5,-.2),ncol=2,frameon=False,fontsize=9)
ax=axs[1]
items=[(met,m) for met in ['overall','heldout','pair'] for m in ['uniform','max_change','entropy']]
y=np.arange(len(items));pos=np.array([0,1,2,3.6,4.6,5.6,7.2,8.2,9.2])
for (_,m),yp,(met,_) in zip(items,pos,items):
    d=rob['bootstrap'][f'{met}_{m}'];val=d['delta_pp'];c=PALETTE[m]
    ax.errorbar(val,yp,xerr=[[val-d['lo']],[d['hi']-val]],fmt={'uniform':'o','max_change':'s','entropy':'D'}[m],markersize=4.8,markerfacecolor=c,markeredgecolor=DARK,markeredgewidth=.5,ecolor=c,capsize=2.7,lw=1.5,zorder=3)
ax.axhspan(2.8,6.4,color='#F1F4F6',zorder=0);ax.axvline(0,ls='--',color=DARK,lw=.8);ax.set_yticks(pos,[f'{dict(overall="All",heldout="Withheld",pair="Pairs")[met]}: {dict(uniform="uniform",max_change="max-change",entropy="entropy")[m]}' for met,m in items],fontsize=9.1)
ax.set_ylim(10,-.7);ax.set_xlim(-2.5,10.6);ax.set_xticks([-2,0,2,4,6,8,10]);ax.grid(axis='x',color='#ddd');ax.set_xlabel('Diagnostic − comparator (pp)')
ax.set_title('(b) Paired template sensitivity',loc='left',fontweight='bold',fontsize=11)
fig.subplots_adjust(left=.16,right=.98,top=.92,bottom=.20,wspace=.78);save(fig,'fig4')

# Framework pipeline, diagrams are descriptions of implemented design, not synthetic observations.
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'text.color':'black','axes.labelcolor':'black','xtick.color':'black','ytick.color':'black'})
def drawbox(ax,x,y,w,h,text,fs=10):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.009,rounding_size=0.012',fc='white',ec='black',lw=1.0))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=fs)
def arrow(ax,x,y,X,Y):
    ax.annotate('',(X,Y),(x,y),arrowprops={'arrowstyle':'->','lw':1.05,'color':'black'})
fig,ax=plt.subplots(figsize=(9.6,3.0));ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
for x,w,t in [(0.02,.205,'32 templates\nGold + 4 error rules'),(.267,.205,'256 anchors\nOne-feature changes'),(.514,.205,'4,543 contrasts\nGold answer changes'),(.761,.215,'Shared candidate pool\n1–55 per anchor')]:drawbox(ax,x,.67,w,.23,t,9.7)
for a,b in [(.225,.267),(.472,.514),(.719,.761)]:arrow(ax,a,.785,b,.785)
ax.plot([.869,.869,.132],[.67,.54,.54],c='black',lw=1)
for x,w,t in [(0.02,.212,'Uniform\nRandom selection'),(.264,.212,'Max-change\nGold magnitude'),(.508,.212,'Entropy\nSignature information'),(.752,.212,'Diagnostic\nGold-centred selection')]:
    arrow(ax,x+w/2,.54,x+w/2,.43);drawbox(ax,x,.19,w,.24,t,9.8)
ax.text(.5,.075,'Fixed withheld-rule audit and rotation of all four authored rules',ha='center',fontsize=10.2)
ax.text(.5,.01,'Same two-item budget and feasible candidate pool for every comparator',ha='center',fontsize=9.2)
save(fig,'fig1')
fig,ax=plt.subplots(figsize=(9.6,2.5));ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
for x,w,t in [(.02,.15,'Baseline\nNo AI'),(.21,.19,'Practice\nAssigned condition'),(.44,.15,'Immediate\nNo AI'),(.63,.15,'Delayed\nNo AI'),(.82,.16,'Transfer\nNo AI')]:drawbox(ax,x,.59,w,.26,t)
for a,b in [(.17,.21),(.40,.44),(.59,.63),(.78,.82)]:arrow(ax,a,.72,b,.72)
drawbox(ax,.17,.15,.27,.27,'Control / unrestricted /\nscaffolded AI',9.7);arrow(ax,.305,.59,.305,.42)
drawbox(ax,.63,.15,.35,.27,'Separate probes and blinded rubric\nUnexposed transfer validation form',9.7);arrow(ax,.9,.59,.84,.42)
ax.text(.5,.025,'Prospective design: randomise learners and protect alternate assessment forms.',ha='center',fontsize=9.8)
save(fig,'fig5')
