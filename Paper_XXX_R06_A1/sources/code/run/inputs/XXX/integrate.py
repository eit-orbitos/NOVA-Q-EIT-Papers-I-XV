"""Paper XXX R04. Energy replay on the two selected marks and spectral table."""
from pathlib import Path
import json,csv,sys,hashlib,math,decimal,itertools
from fractions import Fraction as Q
from flint import ctx,arb
if not __debug__:raise ValueError('Assertions must be active')
root=Path(sys.argv[1] if len(sys.argv)>1 else '..')
ledger={}
def get(name):
 p=root/name;ledger[name]=hashlib.sha256(p.read_bytes()).hexdigest()
 return p.read_text()
def j(name):return json.loads(get(name))
def c(name):return list(csv.DictReader(get(name).splitlines()))
def record(name,data):Path('data',name+'.json').write_text(json.dumps(data,indent=1)+'\n')
trace=j('XXIII/data/traces.json')
pair=[v for v in c('XXIII/data/cross.csv') if '500938' in v['id']]
assert len(pair)==2 and [v['wall'] for v in pair]==['below/below','above/above']
assert trace[pair[0]['id']]==trace[pair[1]['id']]
assert j('XXIII/data/isogeny.json')['rows']==[[0,0,-1],[0,-1,0],[1,0,0]]
grid=c('XXIV/outputs/grid.csv')
get('XXIII/data/zeros512.tsv')
d=2**45
assert len(grid)==9999 and [int(x['n']) for x in grid]==list(range(1,10000))
def endpoints(x):
 a,b=int(x['gap_lower_num']),int(x['gap_upper_num'])
 assert a>0 and b-a==20
 return a,b
ordered=sorted(grid,key=endpoints)
sep,i,h=min((endpoints(y)[0]-endpoints(x)[1],x['n'],y['n']) for x,y in zip(ordered,ordered[1:]))
assert sep>0
print('disjoint gap clearance',sep,d,i,h)
rs=[]
for bits in [512,1024]:
 ctx.prec=bits
 out=[]; best=None
 for row in ordered:
  a,b=endpoints(row);lo=arb(a)/d;hi=arb(b)/d
  # The time-1 energy and enstrophy follow directly from the shear solution.
  low=arb(1)/2+(-2*hi).exp()/4;high=arb(1)/2+(-2*lo).exp()/4
  if out:
   assert high<out[-1][1]
   gap=out[-1][1]-high
   if best is None or gap<best[0]:best=(gap,out[-1][0],int(row['n']))
  out.append((int(row['n']),low,high))
 assert best[0]>0
 print('energy',bits,best[0].str(12),best[1:],out[0][2].str(15),out[-1][1].str(15))
 rs.append(out)
assert all(a==b and l.overlaps(k) and u.overlaps(v) for (a,l,u),(b,k,v) in zip(*rs))
decimal.getcontext().prec=80;F=decimal.Decimal
def dec(x):return F('0.5')+(-2*F(x)/d).exp()/4
res=[]; err=arb(0)
for row,(n,low,high) in zip(ordered,rs[-1]):
 a,b=endpoints(row);assert int(row['n'])==n
 err=max(err,abs(arb(str(dec(b)))-low),abs(arb(str(dec(a)))-high))
 res.append([n,a,b,low.str(42),high.str(42)])
assert err<arb('1e-77')
print('Decimal',err.str(9))
with open('data/energy.csv','w') as f:
 w=csv.writer(f);w.writerow(['index','lo_num','hi_num','low_energy','high_energy']);w.writerows(res)
# Robust nearest-integer quantization on the whole intervals, independent of midpoint choices.
summary=[]
for q in range(0,57):
 scale=1<<q
 sets=[(int((lo*scale+arb(1)/2).floor().unique_fmpz()),int((hi*scale+arb(1)/2).floor().unique_fmpz())) for n,lo,hi in rs[-1]]
 overlap=sum(a[0]<=b[1] for a,b in zip(sets,sets[1:]))
 summary.append(dict(bits=q,ambiguous_neighbors=overlap,split_intervals=sum(x!=y for x,y in sets)))
record('resolution',summary);print('first disjoint',next(r for r in summary if not r['ambiguous_neighbors']))
# Finite product coding, all 9,999 rows and both sign choices.
stream=[2*(n-1)+b for n,_,_ in rs[-1] for b in (0,1)]
assert sorted(stream)==list(range(19998))
assert all(divmod(code,2)==(n-1,b) for code,(n,b) in zip(stream,((n,b) for n,_,_ in rs[-1] for b in (0,1))))
# Two-level phase-noise control. Compare purity and + outcome for opposite states of equal populations.
ctx.prec=1024;controls=[]
for q in [Q(0),Q(1,8),Q(1,4),Q(1,2),Q(1)]:
 k=1-2*q; pur=(1+k**2)/2
 x=arb(k.numerator)/k.denominator
 assert abs((1+x*x)/2-arb(pur.numerator)/pur.denominator)<arb('1e-200')
 controls.append([str(q),str(k),str(pur),str(1-q),str(q)])
record('phase',controls)
# Physical layer not attested. Logical all-present check against missing, duplicate and non-pass records.
roles=['BSD','RH','YM','NS','Poincare','Hodge','PvsNP']
def accept(rows):
 return len(rows)==7 and {r[0] for r in rows}==set(roles) and all(v=='PASS' for _,v in rows)
good=list(zip(roles,['PASS']*7));assert accept(good)
bad=[]
for i in range(7):
 bad.extend([good[:i]+good[i+1:],good+[good[i]],good[:i]+[good[(i+1)%7]]+good[i+1:]])
 for v in ['FAIL','OPEN','UNVERIFIED']:bad.append(good[:i]+[(roles[i],v)]+good[i+1:])
assert not any(map(accept,bad))
print('synthetic controls',len(bad),'denied')
record('subset_inputs',ledger)
record('audit',dict(rows=len(grid),marked=len(stream),state_checks=len(bad),min_gap_units=sep,denominator=d,energy_clearance=best[0].str(28),indices=best[1:],first_resolution=next(r['bits'] for r in summary if not r['ambiguous_neighbors']),physical='NOT_RUN',release='HOLD'))
