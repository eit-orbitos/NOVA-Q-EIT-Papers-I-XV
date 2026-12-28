import json, pathlib, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import Counter
D=pathlib.Path(__file__).resolve().parent.parent
d=json.loads((D/'logs/results.json').read_text())
plt.rcParams.update({'font.size':10,'axes.titlesize':12,'axes.labelsize':11,'figure.dpi':160,
 'axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans','axes.grid':True,'grid.alpha':.23})
C=['#176b87','#e19c24','#714ab6','#26956d']
def save(n):plt.tight_layout();plt.savefig(D/f'figures/{n}.pdf',bbox_inches='tight');plt.close()
rows=d['bsd']; ranks=[3,4,5,6]; ix=[1,3,5]; counts=Counter((x['rank'],x['index']) for x in rows)
fig,ax=plt.subplots(1,2,figsize=(10,3.4));bottom=np.zeros(4)
for i,j in enumerate(ix):
 v=np.array([counts[r,j] for r in ranks]);ax[0].bar(ranks,v,bottom=bottom,label=f'index {j}',color=C[i]);bottom+=v
ax[0].set(xlabel='Reported rank',ylabel='Records',xticks=ranks,title='Archive selection (46 records)');ax[0].legend()
for j,c in zip(ix,C):
 xx=[r for r in rows if r['index']==j];ax[1].scatter([r['N'] for r in xx],[r['det_mid'] for r in xx],label=f'index {j}',c=c,s=23)
ax[1].set(xscale='log',yscale='log',xlabel='Conductor (recorded)',ylabel='Enlarged-span determinant',title='Recomputed determinants');ax[1].legend()
save('bsd_selection')
fig,ax=plt.subplots(figsize=(8,3.5))
for j,c in zip(ix,C):
 xx=[r for r in rows if r['index']==j];ax.scatter([r['N'] for r in xx],[r['q_radius'] for r in xx],label=f'index {j}',c=c,s=30)
ax.set(xscale='log',yscale='log',xlabel='Recorded conductor',ylabel='Recomputed interval radius',title='Subgroup-normalized quotient: input uncertainty');ax.legend();save('bsd_radius')
q=d['quantifier'];fig,ax=plt.subplots(figsize=(7.6,3.5))
n=[r['n'] for r in q];p=np.array([r['uniform']/r['total'] for r in q]);s=np.array([r['separators']/r['total'] for r in q])
ax.bar(n,p,label='Uniform witness',color=C[0]);ax.bar(n,s,bottom=p,label='Pointwise only',color=C[1]);ax.set(xlabel='Domain size',ylabel='Fraction of all relation tables',xticks=n,ylim=(0,1),title='Quantifier-order obstruction');ax.legend();save('quantifier')
y=[x for x in d['ym'] if x['bits']==256];fig,ax=plt.subplots(figsize=(7.6,3.5))
ax.loglog([r['n'] for r in y],[r['min_mid'] for r in y],'o-',color=C[0],label='Smallest eigenvalue')
ax.loglog([r['n'] for r in y],[r['gap_mid'] for r in y],'s-',color=C[1],label='First spacing');ax.set(xlabel='Matrix dimension n',ylabel='Positive finite spectral quantity',title='Finite positivity need not yield a uniform lower bound');ax.legend();save('ym')
fig,ax=plt.subplots(figsize=(7.6,3.5))
for k,c in zip((1,2,4,8),C):
 rr=[r for r in d['ns'] if r['bits']==256 and r['k']==k];ax.semilogy([r['t'] for r in rr],[r['mid'] for r in rr],'o-',label=f'k={k}',color=c)
ax.set(xlabel='Time t (model units)',ylabel='Mean kinetic energy',title='Exact shear solutions, ν=1/8');ax.legend();save('ns')
assert d['gate']['position_mutations']==126
assert len(d['gate']['by_mode'])==6 and set(d['gate']['by_mode'].values())=={21}
fig,ax=plt.subplots(figsize=(7.6,3.5));m=np.ones((7,3));ax.grid(False)
im=ax.imshow(m,cmap=matplotlib.colors.ListedColormap(['#2a9d8f']),vmin=0,vmax=1,aspect='auto')
ax.set(xticks=range(3),xticklabels=['Proof','Enclosure','Replay'],yticks=range(7),yticklabels=['BSD','RH','YM','NS','Topology','Hodge','Witness'],title='Synthetic receipt stress test (6 mutations per position)')
for i in range(7):
 for j in range(3):ax.text(j,i,'6/6 denied',ha='center',va='center',color='white',fontweight='bold')
save('gate')
fig,ax=plt.subplots(figsize=(8,3.4));ax.grid(False)
from hspace_v04 import demo, canon
from audit_gate_r02 import VerifiedSpace
data=demo()
assert data['space_trust']==d['hspace']['space_root']
view=VerifiedSpace(canon(data['space']),data['space_trust'],data['archive_trust'])
occupied={(f['t'],f['r']) for f in data['space']['frames']}
assert len(occupied)==d['hspace']['frames']==10
for t in range(1,5):
 for r in range(3):
  if (t,r) not in occupied:ax.scatter(t,r,facecolors='none',edgecolors='#b0bac5',s=250,marker='s',linestyle='--')
  else:ax.scatter(t,r,s=250,marker='s',color=[C[0],C[1],C[2]][r])
ax.set(xlim=(.5,4.5),ylim=(-.5,2.5),xticks=range(1,5),yticks=range(3),yticklabels=['Attempt','Commit','Simulated prediction'],xlabel='Attempt index t',title='V0.4: sparse relation occupancy (10 stored frames)');save('hspace')
fig,axs=plt.subplots(1,2,figsize=(8,3.2))
xy=np.array([[-1,-.5],[1,-.5],[0,1]])
for filled,ax in zip([False,True],axs):
 if filled:ax.fill(xy[:,0],xy[:,1],alpha=.18,color=C[2])
 for i in range(3):
  a,b=xy[i],xy[(i+1)%3];ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=C[0],lw=2,shrinkA=8,shrinkB=8))
 ax.scatter(xy[:,0],xy[:,1],s=60,color=C[0]);ax.set_title(('Filled triangle: b₁=0' if filled else 'Boundary cycle: b₁=1'));ax.set_aspect('equal');ax.axis('off')
save('topology')
