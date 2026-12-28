"""A registered finite stress test, with a separate exact Taylor enclosure.
Run under Python with assertions and python-flint. No hardware inputs."""
from pathlib import Path
from fractions import Fraction as Q
from flint import ctx, arb, fmpq
from hashlib import sha256
import csv, json, sys
if not __debug__: raise RuntimeError('enable assertions')
root=Path(__file__).resolve().parents[1]
def sha(f):return sha256(f.read_bytes()).hexdigest()
table=root/'inputs/XXX/data/common.csv'
assert sha(table)=='c5991ef59c825342007935bb9ffef90a025ef8aacb31d8e777654cd60ea20fe0'
def taylor(i):
 # On [0,1], alternating truncations of exp(-x) at 21 and 20 bracket the value.
 x=Q(i,9998)
 t=p=Q(1)
 for k in range(1,21):
  t=-t*x/k
  p+=t
 return p-t*x/21,p
def A(v):return arb(fmpq(v.numerator,v.denominator))
def rounded(n,k):return (2*(n<<k)+den)//(2*den)
den=19997*199960
keys={}; ys={}; seen=set()
for row in csv.DictReader(table.open()):
 i=int(row['rh_left'])-1
 b=int(row['recovered_bit'])
 c=2*i+b
 assert row['bsd_mark']==f'NEW-R3-EI-500938-0{b+1}'
 assert i+1==int(row['recovered_index']) and i+2==int(row['rh_right'])
 assert int(row['ym_lo'])<=int(row['ym_hi']) and int(row['ns_bin'])>0
 assert [int(row[f]) for f in ('ns_vertical','top_xy','divisor_1')]==[2*b-1]*3
 assert int(row['witness'])==c
 e=(int(row['ns_bin']),b)
 assert e not in seen
 seen.add(e)
 keys[c]=(i,b);ys[c]=c*(199960-i)
assert len(seen)==20338 and sorted(keys)==list(range(19998))
gaps=[ys[j+1]-ys[j] for j in range(19997)]
assert min(gaps)==169967 and min(gaps)*32768>den
freq={k:len({rounded(m,k) for m in ys.values()}) for k in (13,14,15,16)}
assert freq[14]<19998==freq[15]
checks={}
brackets=[taylor(i) for i in range(9999)]
for bits in [512,1024]:
 ctx.prec=bits
 clipped=[[],[]]
 for c in range(19998):
  i,b=keys[c]
  s=Q(i,9998); m=Q(c,19997); a=Q(b+1,2)
  eta=(-A(s)).exp()
  lo,hi=brackets[i]
  if i==0: assert eta==1
  else: assert A(lo)<eta and eta<A(hi)
  now=A(a)*eta/2
  forecast=(A(m)+A(a))*eta/2
  total=A(m)+now+forecast
  assert (total-A(m)-A(m/2+a)*eta).contains(0)
  ram=A(m)*(1-A(s)/20)
  assert (ram-A(Q(ys[c],den))).contains(0)
  logits=A(s)+now/100
  assert s+a*lo/200>1 or s+a*hi/200<1
  if s+a*lo/200>1:
   assert logits>1
   clipped[b].append(i)
  else: assert logits<1
  assert (ram*32768+arb(1)/2).floor()==rounded(ys[c],15)
 checks[bits]=[dict(count=len(z),first=min(z),last=max(z)) for z in clipped]
 assert all(q==list(range(min(q),9999)) for q in clipped)
assert checks[512]==checks[1024]
data=dict(input_sha256=sha(table),
         codes=len(keys),observations=len(seen),gap_num=min(gaps),gap_den=den,at=gaps.index(min(gaps)),
         distinct=freq,clipped=checks,qualification='FINITE TEST ONLY',release='HOLD')
print(json.dumps(data,indent=2))
