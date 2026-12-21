"""Verify field models, subgroup generators, saturation at 5, and determinants."""
from flint import arb, acb, ctx, fmpq, fmpq_poly, arb_mat
from fractions import Fraction
from math import isqrt
from cypari import pari as p
from pathlib import Path
import json
def require(b,s="unit check failed"):
 if not b:raise ValueError(s)
def ev(coeff,x):
 y=0
 for c in reversed(coeff):y=y*x+c
 return y
def modpoly(c,q):
 return [u.numerator*pow(u.denominator,-1,q)%q for u in c]
def sat5(d):
 C=[[Fraction(x) for x in u] for u in d['units']]
 P=[Fraction(x) for x in d['P']]
 pivots={};cert=[]
 for q in range(11,3000,10):
  if any(q%i==0 for i in range(2,isqrt(q)+1)):continue
  if any(k.denominator%q==0 for u in C for k in u):continue
  pp=modpoly(P,q)
  rr=[x for x in range(q) if ev(pp,x)%q==0 and ev([i*w for i,w in enumerate(pp)][1:],x)%q]
  for x in rr:
   e=(q-1)//5
   z=next(pow(i,e,q) for i in range(2,q) if pow(i,e,q)!=1)
   roots={pow(z,i,q):i for i in range(5)}
   row=[roots[pow(ev(modpoly(u,q),x),e,q)] for u in C]
   raw=row.copy()
   for i in range(len(C)):
    if not row[i]:continue
    if i not in pivots:
     pivots[i]=[(k*pow(row[i],-1,5))%5 for k in row]
     cert.append((q,x,z,raw))
     break
    row=[(a-row[i]*b)%5 for a,b in zip(row,pivots[i])]
   if len(pivots)==len(C):return cert
 raise ValueError("insufficient 5-saturation rank")
def compute(n):
 data=json.loads(Path(__file__).with_name(f'units{n}.json').read_text())
 def poly(c):return 'Polrev(['+','.join(c)+'],y)'
 spec='y^2*x^2' if n==24 else 'y^2'
 p('D=13860^2;F=ellinit([0,D]);g=polresultant(elldivpol(F,5),x^3+D-'+spec+',x);h='+poly(data['h'])+';P='+poly(data['P'])+';alpha=Mod('+poly(data['image'])+',P)')
 require(p('g % h == 0 && poldegree(h)=='+str(n)+' && poldegree(P)=='+str(n)+' && polisirreducible(h) && polisirreducible(P) && subst(h,y,alpha)==0')==1)
 require(p('poldegree(g)==24 && g==pollead(g)*h^'+str(24//n)+' && pollead(h)==1 && pollead(P)==1')==1)
 p('A=nfinit(P)')
 target=3**46*5**23*7**16*11**16 if n==24 else 3**6*5**7
 require(int(p('A.disc'))==target)
 require(list(p('A.sign'))==[4,(n-4)//2])
 p('U=['+','.join("Mod("+poly(u)+",P)" for u in data['units'])+']')
 require(p('vecmin(vector(#U,i,denominator(nfalgtobasis(A,U[i]))==1 && abs(nfeltnorm(A,U[i]))==1))')==1)
 if n==8:
  p("B=bnfinit(A,1)")
  require(p('bnfcertify(B)')==1 and p('B.no')==1)
  require(p('abs(matdet(matrix(5,5,i,j,bnfisunit(B,U[j])[i])))')==1)
 else:
  cert=sat5(data)
  require(len(cert)==13)
  for q,x,z,row in cert:print("q,x,mu,row",q,x,z,''.join(map(str,row)))
 prev=ctx.prec;ctx.prec=4000
 roots=fmpq_poly([fmpq(c) for c in data['P']]).complex_roots()
 require(len(roots)==n and all(m==1 for t,m in roots))
 real=[t for t,m in roots if t.imag==0];plus=[t for t,m in roots if t.imag>0]
 require(len(real)==4 and len(plus)==(n-4)//2)
 U=[[fmpq(c) for c in u] for u in data['units']]
 require(len(U)==3+(n-4)//2)
 rows=[[abs(ev(u,t)).log()*mult for u in U] for t,mult in [(t,1) for t in real]+[(t,2) for t in plus]]
 reg=abs(arb_mat(rows[:-1]).det())
 require(reg>0)
 ctx.prec=prev
 reg=reg*arb(1)
 print("n,disc,reg",n,target,reg,flush=True)
 return reg
if __name__=="__main__":
 ctx.prec=392
 for n in (8,24):compute(n)
