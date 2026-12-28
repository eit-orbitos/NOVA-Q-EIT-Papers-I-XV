from pathlib import Path
data_dir = Path(__file__).resolve().parents[1] / "code/run/inputs/XXX/data"
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np,json,csv
mpl.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#536b80','text.color':'#142e48','axes.labelcolor':'#142e48','axes.titleweight':'bold','axes.titlelocation':'left','pdf.fonttype':42})
def save(n):
 plt.savefig(n+'.pdf',bbox_inches='tight',metadata={'CreationDate':None});plt.close()
t='#00756a';nav='#193c62';rust='#af4626'
a=json.load(open(data_dir / 'resolution.json'))
q=range(20,51)
fig,(l,r)=plt.subplots(1,2,figsize=(7.4,3.3),layout='constrained')
for ax,k,title,col in [(l,'ambiguous_neighbors','A    Adjacent sets intersect',rust),(r,'split_intervals','B    One input, multiple bins',t)]:
 ax.plot(q,[a[i][k]+1 for i in q],'o-',color=col,markersize=3)
 ax.axvline(42,ls='--',lw=.95,color=nav)
 ax.set(title=title,xlabel='Fractional bits',yscale='log',ylabel='Count + 1')
save('resolution')
a=list(csv.DictReader(open(data_dir / 'energy.csv')))
v=[float(x['low_energy'].split()[0][1:]) for x in a]
fig,(l,r)=plt.subplots(1,2,figsize=(7.45,3.08),layout='constrained')
l.plot(np.arange(1,len(a)+1),[(u-.50348)*1e6 for u in v],color=nav)
l.set(title='A    At time one',xlabel='Rank by increasing gap',ylabel='Energy above 0.50348 (×10⁻⁶)')
r.hist(np.log10(-np.diff(v)),bins=37,color=t)
r.set(title='B    Neighbor distances',xlabel='log₁₀ energy difference',ylabel='Count')
save('energies')
fig,ax=plt.subplots(figsize=(7.35,4.5))
ax.axis('off');ax.set_xlim(-.1,10.3);ax.set_ylim(-.1,6.1)
for i,(key,desc) in enumerate([('BSD','marked heights'),('RH','indexed ordinates'),('Yang–Mills','finite matrix'),('Navier–Stokes','shear and flux'),('Poincaré','global topology'),('Hodge','divisor class'),('P vs NP','witness checks')]):
 x,y=[(0,4.9),(3.65,4.9),(7.3,4.9),(7.3,2.65),(7.3,.4),(3.65,.4),(0,.4)][i]
 col=t if i in (0,4,5) else nav
 ax.add_patch(FancyBboxPatch((x,y),2.8,.92,boxstyle='round,pad=.055',fc=col,ec='none'))
 ax.text(x+1.4,y+.625,key,ha='center',va='center',color='white',fontsize=10,weight='bold')
 ax.text(x+1.4,y+.265,desc,ha='center',va='center',color='white',fontsize=8.6)
for x1,y1,x2,y2 in [(2.89,5.35,3.55,5.35),(6.54,5.35,7.2,5.35),(8.7,4.8,8.7,3.67),(8.7,2.55,8.7,1.42),(7.2,.85,6.54,.85),(3.55,.85,2.89,.85)]:
 ax.annotate('',(x2,y2),(x1,y1),arrowprops=dict(arrowstyle='-|>',color=nav,lw=1.5))
ax.annotate('',(1.4,4.78),(1.4,1.43),arrowprops=dict(arrowstyle='-|>',color=rust,lw=1.5,ls='dashed'))
ax.text(1.59,3.13,'replay',ha='left',va='center',fontsize=9,color=rust)
ax.text(4.9,3.52,'NOVA-Q OS',ha='center',weight='bold',fontsize=15)
ax.text(4.9,2.94,'state  /  query  /  evidence',ha='center',fontsize=10,color=t)
ax.text(4.9,2.42,'XXIX  ·  XXX',ha='center',fontsize=9)
save('ring')
