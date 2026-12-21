"""Independent finite check of the two R02 p=11 witnesses.

Run with Python 3.11+ from the directory containing this script.
    python3 -I -B check11_alt.py

Only local/units/products.json is read from the local supplement
for a final comparison of each case. No archive code is imported.
The prime generators and two torsion witnesses are the R02 inputs.
This computes the ray character from Frobenius at the generators,
then evaluates the full division polynomials pointwise. Neither the
closed cubic-symbol shortcut nor the expanded polynomial is used.
The finite check cannot validate the class field and Selmer theorems.
"""
from math import gcd,isqrt
from pathlib import Path
import json,sys
from collections import Counter
if not __debug__: raise RuntimeError('Run without -O or -OO')
if len(sys.argv)!=1: raise SystemExit(__doc__)
m=3465
# A pair denotes a+b*omega with omega^2= -omega-1.
def mul(A,B,d):
 a,b=A;c,e=B
 return ((a*c-b*e)%d,(a*e+b*(c-e))%d)
def power(A,n,d):
 v=(1,0)
 for i in bin(n)[2:]:
  v=mul(v,v,d)
  if i=='1':v=mul(v,A,d)
 return v
def prime(q):return q>1 and all(q%i for i in range(2,isqrt(q)+1))
# Extend the primary representatives and their images together.
# Check each relative order, its relation and absence of collisions.
sub={(1,0):(1,0)}
for a,b,order in [(1,-3,120),(4,3,12),(-5,-3,12),(-2,3,3),(-5,-6,2),(4,-3,3),(-5,-9,3)]:
 r=a*a-a*b+b*b
 assert a%3==1 and b%3==0 and prime(r) and gcd(r,m)==1
 w=-a*pow(b,-1,r)%r
 assert (w*w+w+1)%r==0
 exponent=[1,w,w**2%r].index(pow(m,(r-1)//3,r))
 theta=mul((a,b),power((0,1),2*exponent,11),11)
 x=y=(1,0)
 new={}
 for j in range(order):
  for L,H in sub.items():
   new[mul(L,x,m)]=mul(H,y,11)
  x=mul(x,(a,b),m)
  y=mul(y,theta,11)
 assert x in sub and sub[x]==y and len(new)==order*len(sub)
 sub=new
counts=Counter(sub.values())
assert len(sub)==933120 and len(counts)==120 and set(counts.values())=={7776}
print("Prime generator ray image confirmed",len(sub),len(counts),flush=True)
def add(P,Q,q):
 if not P:return Q
 if not Q:return P
 x,y=P;u,v=Q
 if u==x and (y+v)%q==0:return None
 s=((v-y)*pow(u-x,-1,q) if x!=u else 3*x*x*pow(2*y,-1,q))%q
 h=(s*s-u-x)%q
 return h,((x-h)*s-y)%q
def d13(P,q):
 # h,v,w,j,k,n,l are psi_2 through psi_8. We keep the factor 2Y
 # in even degrees and evaluate directly in the residue field.
 x,y=P
 h=2*y%q
 i=pow(h,-1,q)
 a=x*x*x%q
 v=3*x*(a+64)%q
 w=2*h*(a*a+320*a-2048)%q
 j=(w*h**3-v**3)%q
 k=v*i*(j*h*h-w*w)%q
 n=(j*v**3-h*w**3)%q
 l=w*i*(k*v*v-h*j*j)%q
 return (l*k**3-j*n**3)%q
# Raising to 121 removes principal units modulo 11^3. The power 119
# then inverts the 120th root of unity. The trace is 2a-b.
weights={}
for t in counts:
 a,b=power(t,119*121,1331)
 assert power((a,b),120,1331)==(1,0) and mul((a,b),t,11)==(1,0)
 weights[t]=(2*a-b)%1331
assert sum(weights.values())%1331==0
for q,w,x,y,a0,b0,ref in [(24216746401,22444618885,19736094243,13982792607,24256,-142065,12705700927),(28971211501,28354624850,27934081392,18190548728,13861,-162855,4248643083)]:
 assert prime(q) and (q-1)%1331==0 and (w*w+w+1)%q==0
 assert q==a0*a0+b0*b0-a0*b0 and (a0-1)%m==b0%m==0
 P=x,y
 assert (x**3+16-y*y)%q==0
 A=[None]
 for i in range(m): A.append(add(A[-1],P,q))
 B=[(w*U[0]%q,U[1]) if U else None for U in A]
 assert A[-1]==None and len(set(A[:-1]))==m and set(A).intersection(B)=={None}
 products={t:1 for t in counts}
 for (a,b),t in sub.items():
  val=d13(add(A[a],B[b],q),q)
  assert val
  products[t]=products[t]*val%q
 z=1
 for t in counts:
  z=z*pow(products[t],weights[t],q)%q
 results=[pow(z,(q-1)//11**i,q) for i in [1,2,3]]
 print('Independent',q,z,results,flush=True)
 assert results==[1,1,ref]
 with (Path(__file__).resolve().parent/'local/units/products.json').open() as source:
  recorded=json.load(source)
  row=next(r for r in recorded if r['q']==q)
  assert row['projection']==z and sorted(row['products'])==sorted([a+11*b,7776,v] for (a,b),v in products.items())
 print('All 120 independent products identical to archived entries',flush=True)

