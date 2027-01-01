#!/usr/bin/env python3
"""Regenerate all revised manuscript figures from archived data, no reanalysis.
The schematic example shows deterministic rule outputs, not learner observations.
Outputs are separate from the unchanged v0.5 figure directory.
"""
from pathlib import Path
from collections import defaultdict, Counter
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
P=Path(__file__).resolve().parent
F=P/'manuscript_figures'; F.mkdir(exist_ok=True)
r=json.loads((P/'results.json').read_text())
rob=json.loads((P/'robustness.json').read_text())
abl=json.loads((P/'ablation.json').read_text())['summary']
ext=json.loads((P/'extended_budget_audit.json').read_text())
NAVY='#183348'; INK='#223746'; MUTED='#536674'; GRID='#E2E8EC'; TEAL='#007F78'; LT='#E8F4F2'; BLUE='#3B6C9D'; ORANGE='#C56A31'; PURPLE='#7862A3'; GREY='#B9C5CD'; WHITE='#FFFFFF'; PALE='#F3F6F8'
C={'anchor_only':GREY,'uniform':BLUE,'max_change':ORANGE,'entropy':PURPLE,'diagnostic':TEAL,'withheld_oracle':'#677783'}
L={'anchor_only':'Anchor only (1 item)','uniform':'Uniform','max_change':'Max-change','entropy':'Entropy','diagnostic':'Diagnostic','withheld_oracle':'Withheld oracle'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':10.8,'axes.labelsize':10,'axes.titleweight':'semibold','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9BAAB4','axes.linewidth':.8,'axes.labelcolor':INK,'text.color':INK,'xtick.color':MUTED,'ytick.color':INK,'xtick.labelsize':9,'ytick.labelsize':9,'legend.fontsize':9,'figure.facecolor':'white','axes.facecolor':'white','pdf.fonttype':42,'ps.fonttype':42,'savefig.dpi':600})
def save(fig,name):
    fig.savefig(F/(name+'.pdf'),bbox_inches='tight',pad_inches=.08,metadata={'Creator':'Matplotlib'})
    fig.savefig(F/(name+'.png'),bbox_inches='tight',pad_inches=.08,dpi=450)
    plt.close(fig)
def title(ax,t):ax.set_title(t,loc='left',pad=10,color=NAVY)
def grid(ax,axis='x'):ax.grid(axis=axis,color=GRID,lw=.7,zorder=0);ax.set_axisbelow(True)
def box(ax,x,y,w,h,fc=PALE,ec=GRID,rounding=.012):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0.006,rounding_size={rounding}',fc=fc,ec=ec,lw=.9))
def arrow(ax,x,y,X,Y,color=MUTED,lw=1.2):
    ax.add_patch(FancyArrowPatch((x,y),(X,Y),arrowstyle='-|>',mutation_scale=10,color=color,lw=lw,shrinkA=1,shrinkB=1))
def diagram(w,h):
    f,a=plt.subplots(figsize=(w,h)); a.set(xlim=(0,1),ylim=(0,1)); a.axis('off');f.subplots_adjust(left=.01,right=.99,top=.98,bottom=.02);return f,a
# Figure 1: type-set computational example, using the actual generated family.
# Black type, an accent only for the changed threshold and the resulting split.
from matplotlib.patches import Rectangle
samples={d['role']:d for d in map(json.loads,(P/'tasks.jsonl').read_text().splitlines()) if d['family']=='branch_update-01'}
roles=['transfer','invariant','contrast']
assert [samples[k]['gold'] for k in roles]==['8','8','3']
assert [samples[k]['params']['t'] for k in roles]==[6,6,9]
start=samples['transfer']['params']['x']; add=samples['transfer']['params']['a']; sub=samples['transfer']['params']['b']
fig,ax=diagram(8.15,3.18)
black='#222222'; grey='#6B6B6B'
def hline(y,x0,x1,weight=.7,color='#909090'):ax.plot([x0,x1],[y,y],lw=weight,color=color,solid_capstyle='butt')
def head(x,y,t):ax.text(x,y,t,fontsize=11,weight='bold',color=black,va='center')
head(.012,.93,'(a) Reference computation')
head(.465,.93,'(b) Controlled item family')
hline(.865,.012,.416,1.05,black); hline(.865,.465,.986,1.05,black)
ax.text(.025,.777,'Parameters shared by all three items',fontsize=9.7,color=grey)
ax.text(.025,.662,f'x = {start}; a = {add}; b = {sub}',family='DejaVu Sans Mono',fontsize=12,weight='bold',color=black)
ax.text(.025,.53,'if x >= t:',family='DejaVu Sans Mono',fontsize=11.0,color=black)
ax.text(.025,.425,'    return x + a',family='DejaVu Sans Mono',fontsize=11.0,color=black)
ax.text(.025,.32,'else:',family='DejaVu Sans Mono',fontsize=11.0,color=black)
ax.text(.025,.215,'    return x - b',family='DejaVu Sans Mono',fontsize=11.0,color=black)
ax.plot([.443,.443],[.13,.865],color='#BBBBBB',lw=.8)
headers=[(.478,'Item','left'),(.719,'t','center'),(.814,'Gold','center'),(.932,'Always add','center')]
for x,t,ha in headers:ax.text(x,.784,t,weight='bold',fontsize=9.5,ha=ha,color=black)
hline(.731,.465,.986,.65,black)
for row,y,role in zip(['Transfer anchor','Invariant','Minimal contrast'],[.63,.505,.38],roles):
    d=samples[role]; change=role=='contrast'
    ax.text(.478,y,row,fontsize=10.2,color=black,va='center',weight='bold' if change else 'normal')
    ax.text(.719,y,str(d['params']['t']),ha='center',va='center',fontsize=12,color=TEAL if change else black,weight='bold' if change else 'normal')
    ax.text(.814,y,d['gold'],ha='center',va='center',fontsize=12,color=TEAL if change else black,weight='bold' if change else 'normal')
    ax.text(.932,y,str(d['params']['x']+d['params']['a']),ha='center',va='center',fontsize=12,color=black)
    if change:hline(y-.058,.698,.835,1.1,TEAL)
hline(.288,.465,.986,.85,black)
ax.text(.478,.197,'Reference signature',fontsize=9.9,color=grey)
ax.text(.985,.197,'(8, 8, 3)',fontsize=11,weight='bold',color=TEAL,ha='right')
ax.text(.478,.103,'Always-add signature',fontsize=9.9,color=grey)
ax.text(.985,.103,'(8, 8, 8)',fontsize=11,weight='bold',color=black,ha='right')
hline(.035,.012,.986,.7,black)
save(fig,'overview')
# Figure 2: formal research workflow with numbered stages, sharp rule lines and
# explicit matching. No ornamental cards. All quantitative labels derive from the bank.
fig,ax=diagram(8.15,3.65)
black='#222222';slate='#555555'
def rule(y,x0,x1,lw=.8): ax.plot([x0,x1],[y,y],color=black,lw=lw,solid_capstyle='butt')
def stage(x,y,n,t):
    ax.text(x,y,n,fontsize=10,va='center',weight='bold',color=TEAL)
    ax.text(x+.048,y,t,fontsize=10.0,va='center',weight='bold',color=black)
stage(.012,.95,'01','Construct and constrain the candidate space')
rule(.9,.012,.988,1)
xs=[.02,.268,.516,.764]; widths=[.202,.202,.202,.216]
labels=[('32','Construct templates','Gold + four error rules'),('256','Transfer anchors','One per family'),('4,543','Admissible contrasts','Gold-changing edits'),('1–55','Candidates per anchor','Common feasible pool')]
for i,(x,w,(n,t,d)) in enumerate(zip(xs,widths,labels)):
    ax.text(x,.796,n,fontsize=18,weight='bold',va='center',color=TEAL if i==2 else black)
    ax.text(x,.705,t,fontsize=9.75,weight='bold',color=black)
    ax.text(x,.646,d,fontsize=8.9,color=slate)
    if i<3:arrow(ax,x+w,.775,xs[i+1]-.012,.775,color='#444444',lw=1.0)
rule(.599,.012,.988,.8)
# stage 02: four methods on same constrained pool. Shared branch not a network of cards.
stage(.012,.536,'02','Select a contrast from the same feasible pool')
row_y=.412
for i,(x,w,t,desc) in enumerate(zip(xs,widths,['Uniform','Maximum change','Entropy','Diagnostic'],['Random / exact','Gold-answer change','Response partitions','Gold first; pairs second'])):
    if i==3:
        ax.add_patch(Rectangle((x-.006,.298),w+.006,.163,facecolor='white',edgecolor=TEAL,linewidth=1.25))
    ax.text(x+.005,row_y,t,fontsize=10.2,weight='bold',color=TEAL if i==3 else black,va='center')
    ax.text(x+.005,.347,desc,fontsize=8.65,color=black,va='center')
rule(.269,.012,.988,.8)
stage(.012,.211,'03','Evaluate under matched assessment budgets')
ax.text(.02,.103,'Fixed and rotated rule withholding',fontsize=10.1,color=black,weight='bold')
ax.text(.02,.042,'Common anchors and constraints',fontsize=9.1,color=slate)
ax.plot([.492,.492],[.032,.156],color='#9C9C9C',lw=.8)
ax.text(.53,.103,'Coverage and profile separation',fontsize=10.1,color=black,weight='bold')
ax.text(.53,.042,'Exact expectations; descriptive sensitivity',fontsize=9.1,color=slate)
save(fig,'fig1')
# Fixed experiment, all observed finite counts, same denominator per panel.
fig,axs=plt.subplots(2,2,figsize=(7.8,4.9),sharex=True)
methods=['anchor_only','uniform','max_change','diagnostic']
for i,(ax,(name,key,den)) in enumerate(zip(axs.flat,[('Design rules','dev_detect',768),('Withheld rule','holdout_detect',256),('All error rules','all_detect',1024),('Profile pairs','profile_pairs',2560)])):
    v=[r['strategies'][m][key]*100/den for m in methods]
    bars=ax.barh(range(4),v,color=[C[m] for m in methods],height=.68,zorder=3)
    for bar,m,y in zip(bars,methods,v):
        ax.text(y-2.0,bar.get_y()+bar.get_height()/2,f'{y:.2f}%',ha='right',va='center',color=NAVY if m=='anchor_only' else WHITE,fontsize=9.3,weight='semibold' if m=='diagnostic' else 'normal')
    ax.set_yticks(range(4),[L[m] for m in methods] if i%2==0 else ['']*4)
    ax.tick_params(axis='y',length=0);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xticks([0,25,50,75,100]);grid(ax)
    title(ax,f'({chr(97+i)}) {name} (n={den:,})')
    if i>=2:ax.set_xlabel('Discrimination coverage (%)')
fig.subplots_adjust(left=.235,right=.975,bottom=.11,top=.93,wspace=.15,hspace=.44)
save(fig,'fig2')
# Domain coverage plus within-domain construct effects.
run=[json.loads(l) for l in (P/'stress_tests.jsonl').read_text().splitlines()]
by=defaultdict(lambda:defaultdict(list))
for row in run:by[(row['domain'],row['construct'])][row['strategy']].append(row)
doms=['Programming','Quantitative reasoning','Data science','Cybersecurity']
fig,axs=plt.subplots(1,2,figsize=(7.8,3.65),gridspec_kw={'width_ratios':[1,1.12]})
ax=axs[0]
for y,d in enumerate(doms):
    vals=[100*r['by_domain'][d][m]['all_detect']/256 for m in ['uniform','max_change','diagnostic']]
    ax.hlines(y,min(vals),max(vals),color=GREY,lw=1.4,zorder=1)
    for m,mark,off,v in zip(['uniform','max_change','diagnostic'],['o','s','D'],[-.11,0,.11],vals):
        ax.scatter(v,y+off,marker=mark,s=42,color=C[m],edgecolors=WHITE,lw=.65,zorder=3)
    ax.text(vals[-1]+.8,y+.11,f'{vals[-1]:.1f}',color=TEAL,va='center',fontsize=8.8,weight='semibold')
ax.set_yticks(range(4),doms);ax.set_ylim(3.5,-.5);ax.set_xlim(70,108);ax.set_xticks([70,80,90,100]);grid(ax);ax.set_xlabel('All-rule coverage (%)');title(ax,'(a) Coverage by domain')
ax=axs[1]
for y,d in enumerate(doms):
    vals=[100*(sum(x['all_detect'] for x in m['diagnostic'])-sum(x['all_detect'] for x in m['uniform']))/32 for (domain,k),m in sorted(by.items()) if domain==d]
    for v,n in Counter(vals).items():
        for j in range(n):ax.scatter(v,y-.08+(j-(n-1)/2)*.105,s=36,marker='o',facecolors=WHITE,edgecolors=BLUE,lw=1.25,zorder=3)
    ax.scatter(np.mean(vals),y+.23,s=54,marker='D',color=TEAL,edgecolors=WHITE,lw=.6,zorder=4)
ax.axvline(0,c=MUTED,ls='--',lw=1);ax.set_yticks(range(4),['']*4);ax.set_ylim(3.5,-.5);ax.set_xlim(-4,61);ax.set_xticks([0,10,20,30,40,50,60]);grid(ax);ax.set_xlabel('Diagnostic − uniform (pp)');title(ax,'(b) Construct-level improvement')
handles=[Line2D([0],[0],marker=s,color='none',markerfacecolor=C[m],markeredgecolor=C[m],label=L[m],markersize=6) for m,s in [('uniform','o'),('max_change','s'),('diagnostic','D')]]
axs[0].legend(handles=handles,loc='upper center',bbox_to_anchor=(.5,-.24),frameon=False,ncol=3,fontsize=8.1)
axs[1].legend(handles=[Line2D([0],[0],marker='o',color='none',markeredgecolor=BLUE,markerfacecolor=WHITE,label='Construct',markersize=6),Line2D([0],[0],marker='D',color='none',markeredgecolor=TEAL,markerfacecolor=TEAL,label='Domain mean',markersize=6)],loc='upper center',bbox_to_anchor=(.5,-.24),frameon=False,ncol=2,fontsize=8.5)
fig.subplots_adjust(left=.235,right=.98,top=.90,bottom=.22,wspace=.28)
save(fig,'fig3')
# Rotation: exact means and bootstrap descriptor intervals (not learner CIs).
fig,axs=plt.subplots(1,2,figsize=(8.0,4.15),gridspec_kw={'width_ratios':[1,1.18]})
ax=axs[0]
methods=['uniform','max_change','entropy','diagnostic','withheld_oracle']
for i,m in enumerate(methods):
    h=rob['summary'][m]['heldout']; a=rob['summary'][m]['overall']
    ax.scatter(h,i-.14 if m!='withheld_oracle' else i,marker='o',facecolor=WHITE,edgecolor=C[m],lw=1.4,s=46,zorder=3)
    ax.text(h+.33,i-.14 if m!='withheld_oracle' else i,f'{h:.2f}',va='center',fontsize=8.2,color=C[m])
    if m!='withheld_oracle':
        ax.scatter(a,i+.15,marker='D',color=C[m],edgecolor=WHITE,lw=.5,s=45,zorder=3)
        ax.text(a+.33,i+.15,f'{a:.2f}',va='center',fontsize=8.2,color=C[m])
ax.set_yticks(range(5),[L[m]+('*' if m=='withheld_oracle' else '') for m in methods]);ax.set_ylim(4.5,-.5);ax.set_xlim(84.6,99);ax.set_xticks([85,90,95]);grid(ax);ax.set_xlabel('Exact expected coverage (%)');title(ax,'(a) Rotated withholding')
ax.legend(handles=[Line2D([0],[0],marker='o',color='none',markeredgecolor=INK,markerfacecolor=WHITE,label='Withheld',markersize=6),Line2D([0],[0],marker='D',color='none',markeredgecolor=INK,markerfacecolor=INK,label='Overall',markersize=6)],loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2,frameon=False)
ax=axs[1]
items=[(met,m) for met in ['overall','heldout','pair'] for m in ['uniform','max_change','entropy']]
pos=[0,1,2,3.65,4.65,5.65,7.3,8.3,9.3]
for (met,m),y in zip(items,pos):
    q=rob['bootstrap'][f'{met}_{m}'];v=q['delta_pp'];lo=q['lo'];hi=q['hi']
    ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt={'uniform':'o','max_change':'s','entropy':'D'}[m],color=C[m],markeredgecolor=WHITE,markeredgewidth=.5,markersize=5.2,lw=1.5,capsize=3,zorder=3)
ax.axhspan(2.75,6.55,color=PALE,zorder=0);ax.axvline(0,color=MUTED,ls='--',lw=1)
ax.set_yticks(pos,[f'{dict(overall="All",heldout="Withheld",pair="Pairs")[met]}: {L[m]}' for met,m in items],fontsize=8.2)
ax.set_ylim(10,-.7);ax.set_xlim(-2.7,10.7);ax.set_xticks([-2,0,2,4,6,8,10]);grid(ax);ax.set_xlabel('Diagnostic − comparator (pp)');title(ax,'(b) Paired template sensitivity')
fig.subplots_adjust(left=.15,right=.98,top=.91,bottom=.17,wspace=.90)
save(fig,'fig4')
# Objective ablation: three explicitly labelled coverage measures, values directly from JSON.
keys=['overall','withheld','pair']; labels=['Overall','Withheld rule','Profile pairs']
names=list(abl); data=np.array([[abl[n][k] for k in keys] for n in names])
fig,ax=plt.subplots(figsize=(7.2,2.95))
cmap=LinearSegmentedColormap.from_list('audit',['#F4F8FA','#9CCAC8','#187570'])
im=ax.imshow(data,aspect='auto',cmap=cmap,vmin=89,vmax=94)
for i in range(len(names)):
    for j in range(len(keys)):
        best=np.isclose(data[i,j],data[:,j].max())
        ax.text(j,i,f'{data[i,j]:.2f}%',ha='center',va='center',fontsize=11,color=WHITE if data[i,j]>=92.3 else NAVY,weight='bold' if best else 'normal')
ax.set_xticks(range(3),labels,fontsize=10,weight='semibold');ax.xaxis.tick_top();ax.tick_params(length=0,pad=8);ax.set_yticks(range(len(names)),names)
ax.set_xticks(np.arange(-.5,3,1),minor=True);ax.set_yticks(np.arange(-.5,5,1),minor=True);ax.grid(which='minor',color=WHITE,lw=1.5);ax.tick_params(which='minor',length=0)
for sp in ax.spines.values():sp.set_visible(False)
cb=fig.colorbar(im,ax=ax,fraction=.035,pad=.03,ticks=[89,90,91,92,93,94]);cb.set_label('Coverage (%)',fontsize=9);cb.outline.set_visible(False)
fig.subplots_adjust(left=.235,right=.93,top=.83,bottom=.08)
save(fig,'fig6')
# Figure 7: paired-budget dumbbells. Unequal x-axis ranges are explicit; no bars.
# Exact archive values, including equal entropy/diagnostic 3-item results.
fig,axs=plt.subplots(1,2,figsize=(8.3,3.48),gridspec_kw={'width_ratios':[1,1.02]})
methods=['uniform','entropy','diagnostic']
for ax,vals,t,xlim,ticks in [
    (axs[0],{k:v['withheld'] for k,v in ext['summary'].items()},'(a) All matched folds (n=1,000)',(84.2,95.2),[85,87,89,91,93,95]),
    (axs[1],ext['anchor_collision_matched'],'(b) Anchor collisions (n=233)',(39,74),[40,50,60,70])]:
    for i,m in enumerate(methods):
        a,b=[vals[f'{k} {m}'] for k in ['one','two']]
        co=C[m]; y=2-i
        ax.hlines(y,a,b,color=co,lw=2.4,zorder=2)
        ax.scatter(a,y,s=57,marker='o',color='white',edgecolor=co,linewidth=1.7,zorder=4)
        ax.scatter(b,y,s=66,marker='D',color=co,edgecolor='white',linewidth=.55,zorder=4)
        ax.annotate(f'{a:.2f}',(a,y),xytext=(-3,-12),textcoords='offset points',ha='right',va='top',fontsize=9.1,color=INK)
        ax.annotate(f'{b:.2f}',(b,y),xytext=(3,-12),textcoords='offset points',ha='left',va='top',fontsize=9.1,weight='semibold',color=INK)
        ax.annotate(f'+{b-a:.2f} pp',((a+b)/2,y),xytext=(0,8),textcoords='offset points',ha='center',va='bottom',fontsize=9.2,color=co,weight='semibold')
    ax.set_xlim(*xlim);ax.set_ylim(-.53,2.55);ax.set_xticks(ticks);ax.set_yticks([2,1,0],[L[m] for m in methods] if ax==axs[0] else ['','',''])
    ax.tick_params(axis='y',length=0,pad=8);grid(ax);title(ax,t);ax.set_xlabel('Withheld-rule coverage (%)' if ax==axs[0] else 'Conditional recovery (%)')
    ax.spines['left'].set_visible(False)
h=[Line2D([0],[0],marker='o',ls='none',markeredgecolor=INK,markerfacecolor='white',markeredgewidth=1.5,label='2 items (anchor + 1 contrast)',markersize=7),Line2D([0],[0],marker='D',ls='none',markeredgecolor=INK,markerfacecolor=INK,label='3 items (anchor + 2 contrasts)',markersize=6.7)]
fig.legend(handles=h,loc='lower center',bbox_to_anchor=(.5,.005),ncol=2,frameon=False,fontsize=9.5)
fig.subplots_adjust(left=.145,right=.98,bottom=.24,top=.85,wspace=.22)
save(fig,'fig7')
print('Generated 7 vector PDFs + PNG previews from the unchanged data.')
