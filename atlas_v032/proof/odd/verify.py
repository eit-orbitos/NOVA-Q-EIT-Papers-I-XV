"""Self-contained verifier for archived and enlarged tuples. Python stdlib only.
No imports from generator, from the source archive, or from any CAS.
The input points always use the original long Weierstrass equation.
"""
from pathlib import Path
from fractions import Fraction as Q
from hashlib import sha256
from functools import cache
from math import gcd, isqrt
import json, sys

def need(c,msg):
    if not c:raise ValueError(msg)

def prime(p):
    return isinstance(p,int) and p>1 and all(p%d for d in range(2,isqrt(p)+1))

def disc(a):
    u,v,w,g,k=a
    b2,b4,b6=u*u+4*v,u*w+2*g,w*w+4*k
    b8=u*u*k+4*v*k-u*w*g+v*w*w-g*g
    return -b2*b2*b8-8*b4**3-27*b6*b6+9*b2*b4*b6

@cache
def cardinal(a,q):
    need(prime(q) and q>3 and disc(a)%q!=0,'bad reduction')
    # At x, the number of affine y equals the number of square roots of
    # the quadratic discriminant. Evaluate this cubic by finite differences.
    u,v,w,g,k=a
    sq=[0]*q
    for i in range(q):sq[i*i%q]+=1
    def d(t):return (u*t+w)**2+4*(((t+v)*t+g)*t+k)
    x,b,c,d3=map(d,range(4))
    delta=(b-x)%q
    second=(c-2*b+x)%q
    third=(d3-3*c+3*b-x)%q
    x%=q
    N=1
    for _ in range(q):
        N+=sq[x]
        x=(x+delta)%q
        delta=(delta+second)%q
        second=(second+third)%q
    return N

def parse(P):
    return tuple(Q(t) for t in P)

def oncurve(a,P):
    u,v,w,g,k=a
    x,y=P
    return y*y+(u*x+w)*y==((x+v)*x+g)*x+k

def inv(a,P):
    if P is None:return None
    x,y=P
    return x,-y-a[0]*x-a[2]

def plus(a,P,R,q=None):
    if P is None:return R
    if R is None:return P
    u,v,w,g,k=a
    x,y=P
    z,t=R
    if x==z:
        opposite=y+t+u*x+w
        if (opposite%q if q else opposite)==0:return None
        num=3*x*x+2*v*x+g-u*y
        den=2*y+u*x+w
    else:
        num=y-t
        den=x-z
    m=num*pow(den,-1,q)%q if q else num/den
    X=m*m+u*m-v-x-z
    Y=m*(x-X)-y-u*X-w
    return (X%q,Y%q) if q else (X,Y)

def times(a,n,P,q=None):
    acc=None
    for digit in bin(n)[2:]:
        acc=plus(a,acc,acc,q)
        if digit=='1':acc=plus(a,acc,P,q)
    return acc

def vector_rank(rows,p):
    # Independent column-by-column elimination on the matrix transpose.
    T=[list(t) for t in zip(*rows,strict=True)]
    r=0
    for j in range(len(rows)):
        k=next((i for i in range(r,len(T)) if T[i][j]%p),None)
        if k is None:continue
        T[r],T[k]=T[k],T[r]
        for i in range(r+1,len(T)):
            T[i]=[(u*T[r][j]-v*T[i][j])%p for u,v in zip(T[i],T[r],strict=True)]
        r+=1
    return r

def reduce(P,q):
    return tuple(t.numerator*pow(t.denominator,-1,q)%q for t in P)

def check_row(a,P,p,row):
    q,h,i,v=row
    need(q!=p and h==cardinal(a,q) and h%p==0 and h%(p*p)!=0,'order')
    need(len(v)==len(P) and 0<=i<len(P) and v[i]==1 and all(type(x)==int and 0<=x<p for x in v),'row')
    images=[times(a,h//p,reduce(t,q),q) for t in P]
    A=images[i]
    need(A is not None and times(a,p,A,q) is None,'anchor')
    need(all(times(a,k,A,q)==V for k,V in zip(v,images,strict=True)),'multiple mismatch')
    return v

def verify_rows(a,P,p,rows,expected):
    vectors=[check_row(a,P,p,row) for row in rows]
    rank=vector_rank(vectors,p)
    need(rank==len(rows)==expected,'incorrect rank')
    return rank

def test(a,P,tests,expected_primes,short=False):
    need(set(tests)==set(map(str,expected_primes)),'missing primes')
    out=[]
    for p in expected_primes:
        s=len(P)
        rows=tests[str(p)]
        dim=verify_rows(a,P,p,rows,s-int(p==3 and short))
        out.append([p,dim])
    return out

def verify_tripling(a,P,claim):
    coeffs=claim['coefficients']
    j=claim['replace_index']
    need(0<=j<len(P) and coeffs[j]==1 and all(t in (1,0,-1) for t in coeffs),'nonprimitive replacement')
    Q0=parse(claim['Q'])
    need(oncurve(a,Q0),'point')
    R=None
    for t,B in zip(coeffs,P,strict=True):
        if t:R=plus(a,R,B if t==1 else inv(a,B))
    need(R==parse(claim['triple'])==times(a,3,Q0),'tripling identity')
    return P[:j]+[Q0]+P[j+1:]

def reject(fn,expected):
    try:fn()
    except ValueError as ex:
        need(str(ex)==expected,'incorrect rejection')
        return 1
    raise RuntimeError('negative test accepted')

def main():
    f=Path('../cases.json')
    cases=json.loads(f.read_text())
    certs=json.loads(Path('witnesses.json').read_text())
    enlarged=json.loads(Path('enlargements.json').read_text())
    first=json.loads(Path('division.json').read_text())
    need(certs['bound_inclusive']==251 and certs['cases_sha256']==sha256(f.read_bytes()).hexdigest(),'source binding')
    need(len(cases)==7 and set(first)==set(enlarged)==set(t[0] for t in cases[:4]),'cases')
    primes=[p for p in range(3,252) if prime(p)]
    results=[]
    print('CPython',sys.version.split()[0],'bound',max(primes),'odd primes',len(primes))
    for index,((key,n,raw,points),cert) in enumerate(zip(cases,certs['models'],strict=True)):
        a=tuple(raw)
        P=list(map(parse,points))
        s=len(P)
        need(key==cert['id']==f'R{s}-{n}' and s==(8 if index==6 else 7),'metadata')
        need(disc(a) and all(oncurve(a,t) for t in P),'invalid input')
        # Rational torsion of prime order l forces l | q*#E(F_q) at every good q.
        g=0
        for q,h in cert['torsion_witnesses']:
            need(cardinal(a,q)==h,'torsion order')
            g=gcd(g,q*h)
        need(g==1,'torsion unresolved')
        dims=test(a,P,cert['tests'],primes,key in enlarged)
        negative=0
        rows=cert['tests']['5']
        q,h,i,v=rows[0]
        j=(i+1)%s
        t=v[:]
        t[j]=(t[j]+1)%5
        negative+=reject(lambda:check_row(a,P,5,[q,h,i,t]),'multiple mismatch')
        negative+=reject(lambda:check_row(a,P,5,[q,h+1,i,v]),'order')
        negative+=reject(lambda:verify_rows(a,P,5,rows[:-1]+[rows[0]],s),'incorrect rank')
        # Rank at 5 implies independence because rational torsion is trivial.
        after=None
        factor=1
        if key in enlarged:
            ext=enlarged[key]
            need(first[key]==ext['chain'][0]['division'],'first tripling record')
            for step in ext['chain']:
                D=step['division']
                neg=D.copy()
                neg['Q']=list(map(str,inv(a,parse(D['Q']))))
                negative+=reject(lambda:verify_tripling(a,P,neg),'tripling identity')
                P=verify_tripling(a,P,D)
                factor*=3
                t=step['three_rows']
                verify_rows(a,P,3,t,len(t))
            need(P==list(map(parse,ext['points'])) and factor==ext['index'],'chain mismatch')
            after=test(a,P,ext['tests'],primes)
        item=dict(id=key,torsion_order=1,dimension=s,original_dimensions=dims,
            original_unsaturated_primes=[p for p,d in dims if d!=s],
            exact_three_primary_index_in_saturation=factor,negative_controls_rejected=negative,
            enlarged_dimensions=after,full_index='UNVERIFIED beyond tested primes')
        results.append(item)
        print(key,'original full ranks',sum(d==s for p,d in dims),'of',len(primes),
              'original unsaturated',item['original_unsaturated_primes'],'3-primary index',factor,
              'enlargement tested',len(after or []),'negatives',negative,flush=True)
    print('Distinct good-reduction counts',cardinal.cache_info().currsize)
    print('PASS verification of all supplied witnesses, including explicit failures of original 3-saturation')
    Path('results.json').write_text(json.dumps(results,separators=(',',':'))+'\n')

if __name__=='__main__':main()
