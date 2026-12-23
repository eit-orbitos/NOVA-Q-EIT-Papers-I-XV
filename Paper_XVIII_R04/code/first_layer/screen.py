"""PARI class enumeration and necessary early gates, no symbol implication."""
import csv,json,collections,math,itertools
from cypari import pari
from pathlib import Path
from exception import obstruction
assert __debug__ and obstruction()
pari.allocatemem(128*2**20,512*2**20,silent=True)
P=[n for n in range(5,98) if all(n%j for j in range(2,math.isqrt(n)+1))]
aux=[2,3]+P+[j for j in range(101,402,2) if all(j%l for l in range(2,math.isqrt(j)+1))]
more=[l for l in range(2,20001) if all(l%j for j in range(2,math.isqrt(l)+1))]
groups=collections.defaultdict(list)
for r in csv.DictReader(open('data/Atlas_V02_index.csv')):
 groups[r['class_key']].append(r)
stats=collections.Counter(); sizes=collections.Counter();counts=collections.Counter()
seen=set()
def minmodel(e):return pari("ellminimalmodel(ellinit("+str(e[:5])+"))")
def minimal(e):
 e=minmodel(e);return int(e[9]),int(e[10])
with open('results/auxiliary.csv','w') as f2, open('results/classes.csv','w') as f:
 ww=csv.writer(f2);ww.writerow(['class_key','ainvs','minimal_degree_matrix']+['p'+str(p) for p in P])
 w=csv.writer(f);w.writerow(['class_key','id','N','rank','listed','enumerated','match','multiplicative_prime']+['p'+str(p) for p in P])
 for g,rs in groups.items():
  r=rs[0];N=int(r['N']);assert len({(s['N'],s['rank']) for s in rs})==1
  a,b=int(r['c4']),int(r['c6']);e=minmodel(pari.ellinit([-27*a,-54*b]))
  assert int(pari.ellglobalred(e)[0])==N
  curves,degrees=pari.ellisomat(e,0,1)
  actual={minimal(pari.ellinit(x)) for x in curves}
  isog=math.prod(int(x) for col in degrees for x in col)
  listed={(int(s['c4']),int(s['c6'])) for s in rs}
  assert len(rs)==len(listed)
  match='equal' if actual==listed else ('subset' if listed<actual else 'mismatch')
  overlap=bool(actual&seen);seen|=actual
  if overlap:stats['overlap']+=1
  stats[match]+=1;sizes[len(listed),len(actual)]+=1
  D=int(e[11]);q=next((int(l) for l in pari.factor(abs(D))[0] if D%(int(l)**2) and a%int(l)),0)
  if not q:stats['no_simple_prime']+=1
  traces=list(map(int,pari.ellan(e,401)))
  ap={};out=[];wits=[]
  for p in P:
   wit=""
   t=traces[p-1]
   if N%p==0:v='B'
   elif t%p==1:v='A'
   elif not t%p and t:v='S'
   elif isog%p==0:v='I'
   elif (l0:=next((l for l in aux if l!=p and N%l and pow((traces[l-1]**2-4*l)%p,(p-1)//2,p)==p-1),0)):
    wit=str(l0)
    if q:v='G'
    else:
     v='U'
     for l in more:
      if N%l==0 or l==p:continue
      if l not in ap:ap[l]=int(pari.ellap(e,l))
      disc=ap[l]**2-4*l
      if disc%p==0 and disc%(p*p):v='F';wit+=':'+str(l);break
   else:v='U'
   if v=='U':
    if r['j'] in ['0','1728']:v='C'
    elif r['id']=='133956a1' and p==5 and (a,b)==(26352,-4269024):v='X'
   wits.append(wit if v in ('G','F') else '')
   out.append(v);counts[v]+=1
  ww.writerow([g,str(e[:5]),str(degrees)]+wits)
  w.writerow([g,r['id'],N,r['rank'],len(rs),len(actual),match,q]+out)
print(dict(stats),dict(sizes),dict(counts))
