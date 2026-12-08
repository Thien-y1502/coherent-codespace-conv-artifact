#!/usr/bin/env python3
"""Figures from archived QPAGE CPU and exact-circuit results. No new experiment."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np
import csv
R=Path('/mnt/data/qpage_project')
CPU=R/'source_cpu/QPAGE_CPU_ORACLE_20261104/SOURCE/cpu_paging/data'
PHY=R/'source_phy/QPAGE_PHYSICAL_PREFLIGHT_20261104/EVIDENCE/physical_colab_results'
O=R/'output'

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

# CPU source state/event/action schematic
fig,ax=plt.subplots(figsize=(7.2,2.65))
ax.set_xlim(0,10);ax.set_ylim(0,4);ax.axis('off')
textbox(ax,(.1,2.45),2.0,.65,'Current placement $\\ell$\n+ error budget $b$',9)
textbox(ax,(.1,1.15),2.0,.65,'Observed request $e_t$\n(create/read/coh)',9)
textbox(ax,(3.1,1.75),2.4,.88,'Feasible actions $A(x,e)$\nDecoder + budget tests',9,True)
textbox(ax,(6.55,2.55),2.9,.65,'Stage cost $c(x,e,a)$',9)
textbox(ax,(6.55,1.25),2.9,.65,'Next state $T(x,e,a)$',9)
arrow(ax,(2.14,2.75),(3.07,2.35));arrow(ax,(2.14,1.5),(3.07,2.05));arrow(ax,(5.55,2.35),(6.52,2.8));arrow(ax,(5.55,2.0),(6.52,1.6))
ax.text(5.03,.35,'Causal robust Bellman recursion:  $\\max_e\\min_a$',fontsize=9,ha='center')
save(fig,O/'CPU_QPAGE_IEEE/figures/controller_model')

# CPU orbit count bar
fig,ax=plt.subplots(figsize=(3.45,2.55))
labels=['Labeled','Homogeneous','Typed\n(2 classes)']; vals=[73,11,25]
ax.bar(range(3),vals,color=['#666666','#b8b8b8','#909090'],edgecolor='black',lw=.8)
for i,v in enumerate(vals):ax.text(i,v+1,f'{v}',ha='center',fontsize=8)
ax.set_xticks(range(3),labels,fontsize=8);ax.set_ylim(0,88);ax.set_ylabel('Placement-state classes',fontsize=8);ax.tick_params(axis='y',labelsize=8)
ax.spines[['top','right']].set_visible(False)
save(fig,O/'CPU_QPAGE_IEEE/figures/orbit_compression')

# CPU timing plot
v=rows(CPU/'runtime_summary.csv')
fig,ax=plt.subplots(figsize=(3.55,2.8));styles=[('homogeneous','Full','full_median_ms','o','-'),('homogeneous','Quotient','orbit_median_ms','s','--'),('two_class','Full typed','full_median_ms','^','-'),('two_class','Quotient typed','orbit_median_ms','D','--')]
for idx,(r,label,key,m,ls) in enumerate(styles):
    rr=sorted([x for x in v if x['regime']==r],key=lambda z:int(z['horizon']))
    ax.plot([int(x['horizon']) for x in rr],[float(x[key]) for x in rr],ls,marker=m,lw=1.25,ms=3.8,label=label,color=['#222222','#222222','#888888','#888888'][idx])
ax.set_xlabel('Planning horizon $H$',fontsize=8);ax.set_ylabel('Median CPU solve time (ms)',fontsize=8);ax.grid(alpha=.2);ax.tick_params(labelsize=8)
ax.legend(loc='upper left',fontsize=6.6,ncol=2,frameon=False)
ax.spines[['top','right']].set_visible(False)
save(fig,O/'CPU_QPAGE_IEEE/figures/cpu_timing')

# mismatch count by horizon
v=rows(CPU/'heterogeneous_exactness.csv')
fig,ax=plt.subplots(figsize=(3.45,2.7))
x=[int(r['horizon']) for r in v];y=[int(r['unsafe_untyped_mismatches']) for r in v]
ax.bar(x,y,color='white',edgecolor='#333333',hatch='///',lw=.9)
for xx,yy in zip(x,y):ax.text(xx,yy+2,str(yy),fontsize=8,ha='center')
ax.set_xticks(x);ax.set_ylim(0,max(y)*1.2);ax.set_xlabel('Planning horizon $H$',fontsize=8);ax.set_ylabel('Untyped value disagreements',fontsize=8);ax.tick_params(labelsize=8)
ax.spines[['top','right']].set_visible(False)
save(fig,O/'CPU_QPAGE_IEEE/figures/unsafe_quotient')

# conditional success
v=rows(CPU/'rerun_unified_pilot/summary_by_method.csv')
fig,ax=plt.subplots(figsize=(3.45,2.65))
labels=[r['method'].replace('_',' ') for r in v]; success=[int(r['n_success']) for r in v];fail=[int(r['n_failure']) for r in v]
ax.bar(labels,success,color='#cccccc',edgecolor='#222222',lw=.8,label='Viable')
ax.bar(labels,fail,bottom=success,color='#444444',edgecolor='#222222',lw=.8,label='Failed')
ax.set_ylabel('Number of legal traces (781)',fontsize=8);ax.set_ylim(0,870);ax.legend(fontsize=7,loc='lower right',frameon=False);ax.tick_params(labelsize=7.8)
ax.spines[['top','right']].set_visible(False)
save(fig,O/'CPU_QPAGE_IEEE/figures/lifecycle_trace')

# Physical conceptual register process
fig,ax=plt.subplots(figsize=(7.15,2.3));ax.axis('off');ax.set_xlim(0,12);ax.set_ylim(0,3.4)
textbox(ax,(.1,1.9),2.2,.78,'Address $A$\n$|0\\rangle$ or $|1\\rangle$',9)
textbox(ax,(.1,.45),2.2,.78,'Source $S=(1,2,3)$\n$V_B|\\psi\\rangle$',9)
textbox(ax,(4.25,1.22),2.35,1.0,'3 Fredkin gates\ncontrolled by $A$',9,True)
textbox(ax,(8.25,1.92),3.0,.72,'Address 0: source retained',9)
textbox(ax,(8.25,.42),3.0,.85,'Address 1: destination $D$\n$H^{\\otimes3}V_B|\\psi\\rangle$',9)
arrow(ax,(2.33,2.25),(4.22,1.92));arrow(ax,(2.33,.83),(4.22,1.67));arrow(ax,(6.63,1.95),(8.22,2.26));arrow(ax,(6.63,1.58),(8.22,.83))
ax.text(5.45,.25,'Controlled code conversion acts on the destination only after transfer',fontsize=8.5,ha='center')
save(fig,O/'PHYSICAL_QPAGE_IEEE/figures/coherent_transfer_model')

# address visibility which path
v=rows(PHY/'ideal_circuit_observations.csv');mp={r['circuit']:r for r in v}
labels=['Switch echo','Path leaked','Path erased'];p0=[float(mp[x]['ideal_p0_address_measured']) for x in ['SWITCH_ECHO','WHICH_TIER_LEAK','PATH_ERASE']]
fig,ax=plt.subplots(figsize=(3.35,2.6));x=np.arange(3)
ax.bar(x,p0,color=['#dedede','#777777','#dedede'],edgecolor='black',lw=.85)
for i,p in enumerate(p0): ax.text(i,p+.025,f'{p:.2f}',ha='center',fontsize=8)
ax.set_xticks(x,labels,fontsize=7.5);ax.set_ylabel('Ideal address $P(0)$',fontsize=8);ax.set_ylim(0,1.17);ax.axhline(.5,ls=':',color='gray',lw=.7);ax.spines[['top','right']].set_visible(False)
save(fig,O/'PHYSICAL_QPAGE_IEEE/figures/which_path')

# analytic noise given source (not rerun)
v=rows(PHY/'analytical_x_noise.csv');p=np.array([float(r['physical_independent_X_probability']) for r in v]);pl=np.array([float(r['analytical_logical_X_probability']) for r in v]);fig,ax=plt.subplots(figsize=(3.45,2.7))
px=np.linspace(0,.5,250)
ax.plot(px,3*px*px-2*px**3,color='#111111',lw=1.4,label='$3p^2-2p^3$ (analytic)')
ax.scatter(p[p<=.5],pl[p<=.5],facecolors='white',edgecolors='#222222',s=22,zorder=3,label='Archived check points')
ax.plot(px,px,color='gray',ls='--',lw=.8,label='Physical $p$')
ax.set(xlabel='Independent physical $X$-error $p$',ylabel='Logical $X$-error probability')
ax.tick_params(labelsize=8);ax.xaxis.label.set_fontsize(8);ax.yaxis.label.set_fontsize(8);ax.grid(alpha=.15);ax.legend(fontsize=6.8,loc='upper left',frameon=False);ax.spines[['top','right']].set_visible(False)
save(fig,O/'PHYSICAL_QPAGE_IEEE/figures/restricted_noise')

# circuit primitive resource source
v=rows(PHY/'ideal_circuit_observations.csv');nam=['SWITCH_ECHO','WHICH_TIER_LEAK','PATH_ERASE','RECOVER_X_MIDDLE'];a=[int(next(x for x in v if x['circuit']==nm)['estimated_CZ_before_routing']) for nm in nam]
fig,ax=plt.subplots(figsize=(3.45,2.65));ax.barh([n.replace('_','\n') for n in nam],a,color='#dadada',edgecolor='black',lw=.8);ax.invert_yaxis();ax.set_xlabel('Estimated CZ before routing',fontsize=8);ax.set_xlim(0,44)
for i,b in enumerate(a):ax.text(b+.5,i,str(b),fontsize=8,va='center')
ax.tick_params(labelsize=7.1);ax.spines[['top','right']].set_visible(False)
save(fig,O/'PHYSICAL_QPAGE_IEEE/figures/estimated_gate_cost')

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
save(fig,O/'PHYSICAL_QPAGE_IEEE/figures/evidence_boundary')

# 15 ideal circuit results as table grid percentages, not infer fidelity
v=rows(PHY/'ideal_circuit_observations.csv');labels=[x['circuit'] for x in v];gates=[int(x['estimated_CZ_before_routing']) for x in v]
fig,ax=plt.subplots(figsize=(7.0,2.7));xs=np.arange(len(labels));ax.bar(xs,gates,color='#cccccc',edgecolor='#222222',lw=.6)
ax.set_xticks(xs,labels,rotation=65,ha='right',fontsize=6.8);ax.set_ylabel('Estimated CZ count\n(pre-routing)',fontsize=8);ax.tick_params(axis='y',labelsize=8);ax.spines[['top','right']].set_visible(False)
save(fig,O/'PHYSICAL_QPAGE_IEEE/figures/diagnostic_gate_counts')

print('Figures generated')
