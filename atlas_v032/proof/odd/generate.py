"""Create small-prime reduction witnesses for the marked rational point lists.
Run in odd/ with ../cases.json. The verifier does not need NumPy.
"""
from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
from math import isqrt
import json
import numpy as np

f = Path('../cases.json')
inputs = json.loads(f.read_text())
BOUND = 251
MAX_AUX = 30000

def primes(n):
    return [i for i in range(2,n+1) if all(i%j for j in range(2,isqrt(i)+1))]

ells = primes(BOUND)[1:]

def lift(a, points):
    u,v,w,l,m = a
    b = u*u + 4*v
    c = 8*(u*w + 2*l)
    d = 16*(w*w + 4*m)
    disc = b*b*c*c - 4*c**3 - 4*b**3*d - 27*d*d + 18*b*c*d
    P = [(4*F(x),8*F(y)+4*u*F(x)+4*w) for x,y in points]
    if not disc or not all(y*y==x**3+b*x*x+c*x+d for x,y in P):
        raise ValueError('curve membership')
    return b,c,d,disc,P

def add(P,Q,b,c,q):
    if P is None:return Q
    if Q is None:return P
    x,y = P
    z,w = Q
    if x==z:
        if (y+w)%q==0:return None
        t=(3*x*x+2*b*x+c)*pow(2*y,-1,q)%q
    else:
        t=(w-y)*pow(z-x,-1,q)%q
    u=(t*t-b-x-z)%q
    return u,(t*(x-u)-y)%q

def mul(n,P,b,c,q):
    r=None
    while n:
        if n&1:r=add(P,r,b,c,q)
        P=add(P,P,b,c,q)
        n//=2
    return r

def row(q,h,p,b,c,P):
    def mod(x):return x.numerator*pow(x.denominator,-1,q)%q
    images=[mul(h//p,(mod(x),mod(y)),b,c,q) for x,y in P]
    i=next((i for i,v in enumerate(images) if v is not None),None)
    if i is None:return
    # Explicit coordinate chart of a small cyclic summand. Verify all
    # claimed multiples in a separate program on the original model.
    labels={}
    point=None
    for j in range(p):
        labels[point]=j
        point=add(point,images[i],b,c,q)
    if point is not None or len(labels)!=p:
        raise ArithmeticError('invalid finite chart')
    a=[labels[t] for t in images]
    return [q,h,i,a]

def extend(basis,row,p):
    a=row[:]
    for i,t in enumerate(a):
        if t:
            if i not in basis:
                c=pow(t,-1,p)
                basis[i]=[x*c%p for x in a]
                return True
            for j in range(i,len(a)):
                a[j]=(a[j]-t*basis[i][j])%p
    return False

def main():
    curves=[lift(a,pts) for _,_,a,pts in inputs]
    reports=[dict(id=k,torsion_witnesses=[],tests={str(p):[] for p in ells}) for k,n,a,pts in inputs]
    spans=[{p:{} for p in ells} for _ in inputs]
    remaining=[set(ells) for _ in inputs]
    for q in primes(MAX_AUX)[2:]:
        if not any(remaining):break
        X=np.arange(q,dtype=np.int64)
        ns=np.bincount(X*X%q,minlength=q)
        for i,(b,c,d,disc,P) in enumerate(curves):
            if not remaining[i] or disc%q==0:continue
            size=1+int(ns[(((X+b)*X+c)*X+d)%q].sum())
            if len(reports[i]['torsion_witnesses'])<15:
                reports[i]['torsion_witnesses'].append([q,size])
            for p in sorted(remaining[i]):
                if q==p or size%p or size%(p*p)==0:continue
                r=row(q,size,p,b,c,P)
                if r is None or not extend(spans[i][p],r[3],p):continue
                reports[i]['tests'][str(p)].append(r)
                if len(spans[i][p])==len(P):
                    remaining[i].remove(p)
    for i,out in enumerate(reports):
        unresolved=sorted(remaining[i])
        print(out['id'],'complete',len(ells)-len(unresolved),'of',len(ells),'unresolved',unresolved,
              'largest q',max(r[0] for rows in out['tests'].values() for r in rows),flush=True)
    obj=dict(cases_sha256=sha256(f.read_bytes()).hexdigest(),bound_inclusive=BOUND,
        row_fields=['good_prime_q','reduction_cardinality','zero_based_anchor','row_mod_p'],models=reports)
    Path('witnesses.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')

if __name__=='__main__':main()
