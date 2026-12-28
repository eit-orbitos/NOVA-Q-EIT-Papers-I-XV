"""Recreate the two R04 vector charts. Run in the manuscript folder with the path to results/sensitivity.json."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np, json,sys
source = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1] / "code/run/results/sensitivity.json"
r=json.load(open(source))
ink='#162f4d';green='#00726e';orange='#ad451f';gray='#49617a'
mpl.rcParams.update({'pdf.fonttype':42,'font.size':10,'text.color':ink,'axes.labelcolor':gray,'axes.edgecolor':'#bfcbd5','xtick.color':gray,'ytick.color':gray,'axes.spines.right':False,'axes.spines.top':False})
def save(name):
 plt.savefig(name+'.pdf',bbox_inches='tight',metadata={'CreationDate':None,'Creator':'NOVA Q / EIT'});plt.close()
fig, (a,b)=plt.subplots(1,2,figsize=(7.35,3.05),layout='constrained',gridspec_kw={'width_ratios':[1.55,1]})
def axis(ax,title):
 ax.set_title(title,loc='left',fontweight='bold',fontsize=11,pad=13)
 ax.set_axisbelow(True);ax.grid(axis='y',color='#dce5ed',lw=.65)
for ax,key,rows,ttl in [(a,'t',[z for z in r['times'] if z['offset']=='1/2' and z['grid']=='registered'],'A    Observation time'),(b,'offset',[z for z in r['times'] if z['t']=='1' and z['grid']=='registered'],'B    Quantizer offset')]:
 x=np.arange(len(rows)); y=[i['first'] for i in rows];axis(ax,ttl)
 if ax==a:
  ax.plot(x,y,color=green,lw=2.1);ax.set_ylim(35,64);ax.set_yticks([36,42,48,54,60]);ax.set_ylabel('First separating precision (bits)')
  ax.set_xlabel('Time at fixed offset 1/2')
 else:
  ax.vlines(x,40,y,colors=green,linewidth=2.1);ax.set_ylim(40,44);ax.set_yticks([40,41,42,43,44]);ax.set_xlabel('Offset at time 1')
 ax.set_xticks(x,[v[key] for v in rows]);ax.set_xlim(-.42,len(x)-.58)
 for k,v in enumerate(y):
  color=orange if (rows[k]['t']=='1' and rows[k]['offset']=='1/2') else green
  ax.scatter(k,v,color=color,edgecolor='white',s=62,zorder=3)
  ax.annotate(str(v),(k,v),xytext=(0,8),textcoords='offset points',ha='center',color=color,fontweight='bold')
save('timing')
fig,ax=plt.subplots(figsize=(7.35,3.15),layout='constrained')
x=np.arange(len(r['memory']));axis(ax,'Missing distinctions after the memory update')
for j,(k,color) in enumerate(zip([15,16,17],[ink,green,orange])):
 y=[19998-m['counts_13_to_19'][k-13] for m in r['memory']]
 ax.bar(x+(j-1)*.235,y,color=color,label=f'{k} bits',width=.219)
ax.set_xticks(x,[v['beta'] for v in r['memory']]);ax.set_xlabel('Memory coefficient β')
ax.set_ylabel('Labels minus distinct words');ax.legend(frameon=False,loc='upper left',ncol=3)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:,.0f}'));ax.set_ylim(0,7500)
ax.annotate('All three grids\nseparate every label',(.9,0),xytext=(.9,2020),ha='center',fontsize=9,color=gray,arrowprops={'arrowstyle':'->','color':gray})
save('gain')
