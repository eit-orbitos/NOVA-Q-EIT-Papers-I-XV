"""Arb evaluation of zeta_K/zeta_K8 at 1 using the eight finite-order Hecke characters."""
from flint import arb,acb,ctx
from cypari import pari as p
from collections import Counter
from math import isqrt
import time
ctx.prec=392
lim=240000
N=36018675
C=2*arb.pi()/arb(N).sqrt()
def require(b,s="check failed"):
 if not b: raise ValueError(s)
# Enumerate F_25^x for Frobenius trace and determinant
def mul(x,y):return ((x[0]*y[0]+2*x[1]*y[1])%5,(x[0]*y[1]+x[1]*y[0])%5)
F=[(1,0)]
for i in range(23):F.append(mul(F[-1],(2,1)))
require(len(set(F))==24, F)
trace={(2*a%5,(a*a-2*b*b)%5):i for i,(a,b) in enumerate(F)}
def eigenvalues():
 p("F=ellinit([0,13860^2])")
 sieve=list(range(lim+1))
 for q in range(2,isqrt(lim)+1):
  if sieve[q]==q:
   for m in range(q*q,lim+1,q):sieve[m]=q
 data={1: [0]}
 for n in range(2,lim+1):
  q=sieve[n]
  if q in (3,5,7,11):continue
  v,m=0,n
  while m%q==0:v+=1;m//=q
  if m not in data:continue
  if q%3==1:
   if n==q:
    a=int(p(f"ellap(F,{q})"))
    i=trace[(a%5,q%5)]
   else:i=data[q][0]
   powers=[(j+5*(v-j))*i%24 for j in range(v+1)]
  else:
   if v%2:continue
   i=F.index((-q%5,0))
   powers=[v//2*i%24]
  data[n]=[(i+j)%24 for i in powers for j in data[m]]
 return data
def residue():
 data=eigenvalues()
 print("N, limit, nonzero indices",N,lim,len(data),flush=True)
 # Accumulate once on exponents mod 24 for all eight characters
 st=[arb(0) for _ in F];a=[arb(0) for _ in F];b=[arb(0) for _ in F]
 for n,v in data.items():
  y=n*C;e=(-y).exp();u=e/n;w=C*y.expint(1)
  for j in v:
   st[j]+=e;a[j]+=u;b[j]+=w
 r=(-C).exp()
 cap=r**(lim+1)*((lim+1)-lim*r)/(1-r)**2
 print("Series bound",cap)
 require(cap < arb("1e-95"))
 z=acb(1)/12
 z=z.exp_pi_i()
 Z=[z**j for j in range(24)]
 def apply(V,k):
  err=arb(0,cap)
  return sum(V[t]*Z[t*k%24] for t in range(24))+acb(err,err)
 total=acb(1)
 for k in [1,2,4,7,8,13,14,19]:
  t=apply(st,k)
  require(abs(t)>0,"theta vanishes")
  epsilon=t/t.conjugate()
  val=apply(a,k)+epsilon*apply(b,k).conjugate()
  print("k,theta abs,L1",k,str(abs(t))[:14],val.str(22))
  total*=val
 require(total.imag.contains(0))
 print("product",total.real)
 return total.real
if __name__=="__main__":residue()
