"""Verify prime generators and the CM ray character on F[11] for y^2 = x^3 + 13860^2."""
import json
from math import gcd, isqrt
M=3465
one=(1,0)
w=(0,1)
units=[(1,0),(0,1),(-1,-1),(-1,0),(0,-1),(1,1)]
def need(cond,msg):
    if not cond:raise ValueError(msg)
def mul(X,Y,p):
    a,b=X
    c,d=Y
    return ((a*c-b*d)%p,(a*d+b*c-b*d)%p)
def power(z,n,p):
    r=one
    while n:
        if n&1:r=mul(r,z,p)
        n//=2
        z=mul(z,z,p)
    return r
def norm(A):
    a,b=A
    return a*a-a*b+b*b
def primary(A):
    if A[0]%3==1 and A[1]%3==0:return A
    for U in units:
        if mul(A,U,3)==one:return mul(A,U,M)
    raise ValueError('not coprime to 3')
def cubic(A,p):
    v=power(A,(p*p-1)//3,p)
    return (one,w,(p-1,p-1)).index(v)
def coords(A):
    a,b=primary(A)
    return [(a-1)//3%3,b//3%3,cubic((a,b),5),*[ (1,t, (t*t)%7).index(pow(a+b*t,2,7)) for t in (2,4) ],cubic((a,b),11)]
def chi(A):
    a,b=primary(A)
    _,c,d,e,f,g=coords((a,b))
    return mul((a,b),power(w,(c-d-e-f-g)%3,11),11)
def two(A):
    a,b=primary(A)
    return [int(power((a,b),12,5)!=one), *[int(pow(a+b*t,3,7)!=1) for t in (2,4)],int(power((a,b),60,11)!=one)]
def five(A):return int(power(primary(A),24,11)!=one)
def rank(rows,p):
    B={}
    for r in rows:
        r=[x%p for x in r]
        for i in range(len(r)):
            if r[i]==0:continue
            if i in B:r=[(v-r[i]*u)%p for u,v in zip(B[i],r)]
            else:
                B[i]=[(v*pow(r[i],-1,p))%p for v in r]
                break
    return len(B)
def cert(A):
    a,b=A
    q=norm(A)
    need(q>1 and gcd(q,M)==1 and q%3==1 and all(q%k for k in range(2,isqrt(q)+1)), 'split prime')
    need(a%3==1 and b%3==0,'primary')
    t=-a*pow(b,-1,q)%q
    need((t*t+t+1)%q==0,'residue root')
    j=(1,t,t*t%q).index(pow(M,(q-1)//3,q))
    scalar=mul(A,power(w,2*j,11),11)
    need(scalar==chi(A),'CM twist check')
    # A second label using only point counts and the zero derivative of Frobenius.
    cnt=1+sum((y*y-x*x*x-13860**2)%q==0 for x in range(q) for y in range(q))
    trace=q+1-cnt
    B=mul(A,power(w,2*j,q),q)
    # Solve X^2 - trace X + q = 0 in Z[w], retaining the root over the chosen prime.
    vals=[(x,y) for x in range(-2*q,2*q+1) for y in [2*x-trace]
          if norm((x,y))==q and (x+t*y)%q==0]
    need(len(vals)==1 and trace%q!=0,'ordinary Frobenius')
    X,Y=vals[0]
    need((X%11,Y%11)==scalar and (X%q,Y%q)==B,'direct count vs twist')
    return dict(points=cnt,trace=trace,CM_Frob=vals[0],q=q,A=A,omega=t,cubic_index=j,frob=scalar,mod2=two(A),mod3=coords(A),fifth_nontrivial=five(A))
def factor3(A):
    for i,u in enumerate(units):
        if mul(A,u,3)==one:
            _,b=mul(A,u,9)
            return mul((1 if i<3 else -1,0),power(w,b//3,11),11)
    return (0,0)
def factor7(a,t):
    j=(1,t,t*t%7).index(a*a%7)
    return power(w,(-j)%3,11)
def table(n,f):
    return [f((a,b)) for a in range(n) for b in range(n)]
V9=table(9,factor3)
V5=table(5,lambda u:power(w,(-cubic(u,5))%3,11) if u!=(0,0) else (0,0))
V72=[(0,0)]+[factor7(a,2) for a in range(1,7)]
V74=[(0,0)]+[factor7(a,4) for a in range(1,7)]
V11=table(11,lambda u:power(u,81,11))
def fast(A):
    """Return the ray value on an ideal generator (a,b), or (0,0) off the unit group."""
    a,b=A
    t=mul(V9[(a%9)*9+b%9],V5[(a%5)*5+b%5],11)
    s=mul(V72[(a+2*b)%7],V74[(a+4*b)%7],11)
    return mul(mul(t,s,11),V11[(a%11)*11+b%11],11)
def check_all():
    counts={}
    for a in range(1,M,3):
        for b in range(0,M,3):
            A=(a,b)
            v=fast(A)
            if gcd(norm(A),M)!=1:
                need(v==(0,0),'outside group')
                continue
            need(v==chi(A),'local factorization')
            need(norm(v)%11==norm(A)%11,'determinant')
            need(fast((a-b,-b))==((v[0]-v[1])%11,-v[1]%11),'conjugacy')
            counts[v]=counts.get(v,0)+1
    need(len(counts)==120 and set(counts.values())=={7776},'fibers')
    return dict(primary_classes=sum(counts.values()),image_size=len(counts),fiber_size=7776)
def main():
    gens=[(1,-3),(4,3),(-5,-3),(-2,3),(1,-6),(-5,-9)]
    rows=list(map(cert,gens))
    ranks=[rank([r['mod2'] for r in rows],2),rank([r['mod3'] for r in rows],3),
           int(any(r['fifth_nontrivial'] for r in rows))]
    need(ranks==[4,6,1],'generation')
    for A in gens:
        need(all(fast(mul(A,u,M))==chi(A) for u in units),'unit invariance')
    sizes=[len(set(T)-{(0,0)}) for T in [V9,V5,V72,V74,V11]]
    need(sizes==[6,3,3,3,40],'local orders')
    need(V9[4*9+6]==(10,10),'conductor above 3')
    print(json.dumps(dict(generators=rows,ranks=ranks,local_orders=sizes,**check_all()),indent=2))
if __name__=='__main__':main()
