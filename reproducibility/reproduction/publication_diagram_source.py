#!/usr/bin/env python3
"""Publication-width replacements for two conceptual QPAGE schematics."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
R=Path('/mnt/data/qpage_project/output')

def out(fig, stem):
 fig.savefig(str(stem)+'.pdf',bbox_inches='tight',pad_inches=0.055)
 fig.savefig(str(stem)+'.png',dpi=320,bbox_inches='tight',pad_inches=0.055)
 plt.close(fig)

def box(ax,x,y,w,h,t,sz=6.6):
 ax.add_patch(Rectangle((x,y),w,h,fc='white',ec='#202933',lw=.78,zorder=2))
 ax.text(x+w/2,y+h/2,t,fontsize=sz,ha='center',va='center',zorder=3)

def arr(ax,a,b):
 ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=8,linewidth=.9,color='#202933',zorder=1))

# One-column (IEEE 3.5 in) CPU information flow
f,ax=plt.subplots(figsize=(3.55,1.95))
ax.set_xlim(0,10);ax.set_ylim(0,5.5);ax.axis('off')
box(ax,.10,2.7,2.45,1.6,'State $(\\ell,b)$\nEvent $e_t$',6.8)
box(ax,3.32,2.7,3.3,1.6,'Legal actions\nResource checks',6.6)
box(ax,7.35,2.7,2.55,1.6,'Cost $c$\nNext state $T$',6.7)
arr(ax,(2.60,3.5),(3.27,3.5));arr(ax,(6.67,3.5),(7.30,3.5))
ax.text(5,1.75,'Request is observed before action selection',fontsize=7.2,ha='center')
ax.text(5,.88,r'$V_t(\ell,b)=\max_e\min_a\,[c+V_{t+1}]$',fontsize=8,ha='center')
out(f,R/'CPU_QPAGE_IEEE/figures/controller_model')

# Quantum coherent transfer exact sequence, not hardware tier move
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
out(f,R/'PHYSICAL_QPAGE_IEEE/figures/coherent_transfer_model')
print('Regenerated two concept figures at intended column width')
