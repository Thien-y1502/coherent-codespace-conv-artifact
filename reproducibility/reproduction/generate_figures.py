#!/usr/bin/env python3
"""Figures from archived QPAGE CPU and exact-circuit results. No new experiment."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np
import csv
R=Path(__file__).resolve().parents[1]
CPU=R/'frozen_evidence/data'
PHY=R/'frozen_evidence/recorded_results'
O=R

def save(fig, target):
    fig.savefig(str(target)+'.pdf', bbox_inches='tight', pad_inches=0.11)
    fig.savefig(str(target)+'.png', dpi=360, bbox_inches='tight', pad_inches=0.11)
    plt.close(fig)

def rows(path):
    with open(path) as f:return list(csv.DictReader(f))

def textbox(ax, pos, w,h,t,fontsize=9,light=False):
    x,y=pos
    patch=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02',facecolor='#fafafa' if light else 'white',edgecolor='#343f4a',lw=.8)
    ax.add_patch(patch)
    ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fontsize)

def arrow(ax, xy1,xy2):
    ax.add_patch(FancyArrowPatch(xy1,xy2,arrowstyle='-|>',mutation_scale=9,lw=1,color='#343f4a'))


# address visibility which path

v=rows(PHY/'ideal_circuit_observations.csv');mp={r['circuit']:r for r in v}
labels=['Switch echo','Path leaked','Path erased'];p0=[float(mp[x]['ideal_p0_address_measured']) for x in ['SWITCH_ECHO','WHICH_TIER_LEAK','PATH_ERASE']]
fig,ax=plt.subplots(figsize=(3.35,2.6));x=np.arange(3)
ax.bar(x,p0,color=['#dedede','#777777','#dedede'],edgecolor='black',lw=.85)
for i,p in enumerate(p0): ax.text(i,p+.025,f'{p:.2f}',ha='center',fontsize=8)
ax.set_xticks(x,labels,fontsize=7.5);ax.set_ylabel('Ideal address $P(0)$',fontsize=8);ax.set_ylim(0,1.17);ax.axhline(.5,ls=':',color='gray',lw=.7);ax.spines[['top','right']].set_visible(False)
save(fig,O/'figures/which_path')

# analytic noise given source (not rerun)
v=rows(PHY/'analytical_x_noise.csv');p=np.array([float(r['physical_independent_X_probability']) for r in v]);pl=np.array([float(r['analytical_logical_X_probability']) for r in v]);fig,ax=plt.subplots(figsize=(3.45,2.7))
px=np.linspace(0,.5,250)
ax.plot(px,3*px*px-2*px**3,color='#111111',lw=1.4,label='$3p^2-2p^3$ (analytic)')
ax.scatter(p[p<=.5],pl[p<=.5],facecolors='white',edgecolors='#222222',s=22,zorder=3,label='Archived check points')
ax.plot(px,px,color='gray',ls='--',lw=.8,label='Physical $p$')
ax.set(xlabel='Independent physical $X$-error $p$',ylabel='Logical $X$-error probability')
ax.tick_params(labelsize=8);ax.xaxis.label.set_fontsize(8);ax.yaxis.label.set_fontsize(8);ax.grid(alpha=.15);ax.legend(fontsize=6.8,loc='upper left',frameon=False);ax.spines[['top','right']].set_visible(False)
save(fig,O/'figures/restricted_noise')

# circuit primitive resource source
v=rows(PHY/'ideal_circuit_observations.csv');nam=['SWITCH_ECHO','WHICH_TIER_LEAK','PATH_ERASE','RECOVER_X_MIDDLE'];a=[int(next(x for x in v if x['circuit']==nm)['estimated_CZ_before_routing']) for nm in nam]
fig,ax=plt.subplots(figsize=(3.45,2.65));ax.barh([n.replace('_','\n') for n in nam],a,color='#dadada',edgecolor='black',lw=.8);ax.invert_yaxis();ax.set_xlabel('Estimated CZ before routing',fontsize=8);ax.set_xlim(0,44)
for i,b in enumerate(a):ax.text(b+.5,i,str(b),fontsize=8,va='center')
ax.tick_params(labelsize=7.1);ax.spines[['top','right']].set_visible(False)
save(fig,O/'figures/estimated_gate_cost')

# model vs ideal facts table heatmap (truthful flags)
fig,ax=plt.subplots(figsize=(6.8,2.45));ax.axis('off');ax.set_xlim(0,10);ax.set_ylim(0,3)
heads=['6q controlled\nswitch','7q logical\nregister echo','Restricted\nX-noise','Heterogeneous\ntier migration','Real QPU\nexecution']
statuses=['IDEAL','IDEAL','MODEL','NOT TESTED','NOT RUN']
for i in range(5):
 x=i*2+.1
 ax.add_patch(Rectangle((x,.9),1.8,1.2,facecolor='white',edgecolor='black',lw=.75))
 ax.text(x+.9,1.68,heads[i],ha='center',va='center',fontsize=8.3)
 ax.text(x+.9,1.13,statuses[i],ha='center',va='center',fontsize=8,fontweight='bold')
ax.text(5,.35,'Certification levels must not be conflated',ha='center',fontsize=9)
save(fig,O/'figures/evidence_boundary')

# 15 ideal circuit results as table grid percentages, not infer fidelity
v=rows(PHY/'ideal_circuit_observations.csv');labels=[x['circuit'] for x in v];gates=[int(x['estimated_CZ_before_routing']) for x in v]
fig,ax=plt.subplots(figsize=(7.0,2.7));xs=np.arange(len(labels));ax.bar(xs,gates,color='#cccccc',edgecolor='#222222',lw=.6)
ax.set_xticks(xs,labels,rotation=65,ha='right',fontsize=6.8);ax.set_ylabel('Estimated CZ count\n(pre-routing)',fontsize=8);ax.tick_params(axis='y',labelsize=8);ax.spines[['top','right']].set_visible(False)
save(fig,O/'figures/diagnostic_gate_counts')

print('Figures generated')

# Quantum coherent transfer exact sequence
#!/usr/bin/env python3
"""Publication-width replacements for two conceptual QPAGE schematics."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
R=Path(__file__).resolve().parents[1]

def out(fig, stem):
 fig.savefig(str(stem)+'.pdf',bbox_inches='tight',pad_inches=0.055)
 fig.savefig(str(stem)+'.png',dpi=320,bbox_inches='tight',pad_inches=0.055)
 plt.close(fig)

def box(ax,x,y,w,h,t,sz=6.6):
 ax.add_patch(Rectangle((x,y),w,h,fc='white',ec='#202933',lw=.78,zorder=2))
 ax.text(x+w/2,y+h/2,t,fontsize=sz,ha='center',va='center',zorder=3)

def arr(ax,a,b):
 ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=8,linewidth=.9,color='#202933',zorder=1))

f,ax=plt.subplots(figsize=(3.55,2.25))
ax.set_xlim(0,10);ax.set_ylim(0,6.6);ax.axis('off')
box(ax,.1,2.45,2.55,2.15,'Address $A$\nSource $V_B|\\psi\\rangle$\nBlank target $T$',6.6)
box(ax,3.35,2.5,3.0,2.0,'$F$: 3 CSW gates\n$K$: 3 CH gates\n$W=KF$',6.45)
box(ax,7.25,4.1,2.65,1.25,'$A=0$:\nSource stays',6.6)
box(ax,7.25,1.65,2.65,1.5,'$A=1$:\n$S=|000\\rangle$\n$T=V_P|\\psi\\rangle$',6.5)
arr(ax,(2.70,3.55),(3.29,3.55))
ax.plot([6.40,6.75,6.75,7.16],[4.1,4.1,4.7,4.7],lw=.9,color='#202933',zorder=1)
arr(ax,(7.03,4.7),(7.23,4.7))
ax.plot([6.40,6.75,6.75,7.16],[2.9,2.9,2.4,2.4],lw=.9,color='#202933',zorder=1)
arr(ax,(7.03,2.4),(7.23,2.4))
ax.text(5,.72,'Ideal transfer on distinct wires, not physical tiers',fontsize=6.95,ha='center')
out(f,R/'figures/coherent_transfer_model')
print('Regenerated two concept figures at intended column width')

