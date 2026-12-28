import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
mpl.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#536b80','text.color':'#142e48','axes.labelcolor':'#142e48','axes.titleweight':'bold','axes.titlelocation':'left','pdf.fonttype':42})
A='#005F64'; B='#D87B31'; C='#354E86'
t=np.linspace(0,2*np.pi,501)
u=np.array([1.,-1,0])/np.sqrt(2)
v=np.array([1.,1,-2])/np.sqrt(6)
n=np.ones(3)/np.sqrt(3)
P=np.stack([u,0.8*n+0.6*v])
def orbit(h,t):
    return h*n[:,None]+np.sqrt(1-h**2)*(u[:,None]*np.cos(t)+v[:,None]*np.sin(t))
fig,(a,b)=plt.subplots(1,2,figsize=(9,3.8),gridspec_kw={'width_ratios':[1,1.18]})
a.set_aspect('equal');a.axis('off')
a.add_patch(Circle((0,0),1,facecolor='#F0F6F7',edgecolor='#476878',lw=1.1))
for h in [-.86,-.58,-.30,.3,.58,.86]:
    a.plot(*(P@orbit(h,t)),color='#AECCD2',lw=.62)
a.plot(*(P@orbit(0,t)),color=A,lw=2.2)
for deg,col,txt,dx,dy in [(0,A,'A',.11,.04),(120,B,'B',-.08,.13),(240,C,'C',-.09,-.16)]:
    x,y=(P@orbit(0,np.radians(deg))).reshape(2)
    a.scatter(x,y,color=col,s=62,zorder=4,ec='white')
    a.text(x+dx,y+dy,txt,color=col,ha='center',weight='bold')
for t0,t1,r,color in [(35,66,1,A),(320,289,.83,B)]:
    def z(d):return r*(P@orbit(0,np.radians(d))).reshape(2)
    a.annotate('',xy=z(t1),xytext=z(t0),arrowprops=dict(arrowstyle='-|>',lw=2,color=color,connectionstyle='arc3,rad=0.1'))
a.text(.40,.72,'EIT',color=A,ha='center',weight='bold');a.text(.32,-.32,'TIE',color=B,ha='center',weight='bold')
a.set_xlim(-1.16,1.2);a.set_ylim(-1.1,1.1)
b.axhline(0,color='#afbbc3',lw=.9)
for j,(lab,col) in enumerate(zip('xyz',[A,B,C])):
    b.plot(np.degrees(t),orbit(0,t)[j],label=lab,lw=2.2,color=col)
b.set_xlim(0,360);b.set_xticks(np.arange(0,361,60));b.set_ylim(-1,1);b.set_yticks([-1,-.5,0,.5,1]);b.set_xlabel('Rotation angle (degrees)');b.set_ylabel('Coordinate')
b.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1.0),frameon=False)
b.grid(axis='x',lw=.5,color='#c0d0da')
fig.tight_layout()
fig.savefig('sphere.pdf',bbox_inches='tight',metadata={'CreationDate':None,'ModDate':None})
