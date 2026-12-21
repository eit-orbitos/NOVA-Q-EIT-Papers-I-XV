#!/usr/bin/env python3
"""Finite arithmetic for the 5-primary calculation on 234446.a1. Python 3.11+."""
from fractions import Fraction as Q
from math import isqrt, factorial, gcd, prod
from functools import lru_cache
from hashlib import sha256
import json
S=10**24
N=234446
TERMS=32000
def require(ok,why):
    if not ok: raise ArithmeticError(why)
def ceildiv(a,b):
    return -((-a)//b)
def box(l,h):
    require(l<=h,"inverted interval")
    return int(l*S//1), int(-((-h*S)//1))
def mul(A,B):
    z=[a*b for a in A for b in B]
    return min(z)//S,ceildiv(max(z),S)
def sqrtbox(A):
    require(A[0]>0,"square root")
    return isqrt(A[0]*S),isqrt(A[1]*S)+1
def fmt(t):
    a,b=divmod(abs(t),S)
    return ("-" if t<0 else "")+str(a)+"."+str(b).zfill(24)
def qpi():
    def atan(d):
        u=sum(Q((-1)**k,d**(2*k+1)*(2*k+1)) for k in range(20))
        return u,u+Q(1,41*d**41)
    a,b=atan(5)
    c,d=atan(239)
    return box(16*a-4*d,16*b-4*c)
PI=qpi()
def cubic(x):
    return ((x-3)*x-1264)*x+18496
def period():
    roots=[]
    for a,b in ((-41,-40),(20,21),(22,23)):
        sign=1 if cubic(a)>0 else -1
        require(sign*cubic(b)<0,"root bracket")
        l,h=S*a,S*b
        while h-l>1:
            c=(l+h)//2
            v=((c-3*S)*c-1264*S**2)*c+18496*S**3
            if sign*v>0:l=c
            else:h=c
        roots.append((l,h))
    a,b,c=roots
    x,y=[sqrtbox((c[0]-z[1],c[1]-z[0])) for z in (a,b)]
    for _ in range(9):
        x,y=((x[0]+y[0])//2,ceildiv(x[1]+y[1],2)),sqrtbox(mul(x,y))
    return 4*PI[0]*S//max(x[1],y[1]), ceildiv(4*PI[1]*S,min(x[0],y[0]))
def trace(p):
    if p==2:return 2-sum((y*y+x*y-x**3+x*x+79*x-289)%2==0 for x in range(2) for y in range(2))
    chi=[-1]*p
    chi[0]=0
    for x in range(1,(p+1)//2):chi[x*x%p]=1
    return -sum(chi[(((4*x-3)*x-316)*x+1156)%p] for x in range(p))
def arithmetic():
    D=468892
    c4=3801
    require(-(-3)**2*(-3*289-79**2)-8*(-158)**3-27*(4*289)**2+9*(-3)*(-158)*(4*289)==D,"discriminant")
    require(c4==(-3)**2-24*(-158) and gcd(c4,D)==1 and D==4*117223 and N==2*117223,"minimal semistable")
    require(all(117223%k for k in range(2,isqrt(117223)+1)),"prime")
    traces={p:trace(p) for p in (2,3,5,7,11,71,117223)}
    require(traces=={2:-1,3:-3,5:-4,7:-5,11:-6,71:-13,117223:1},"traces")
    witnesses={}
    for r in (2,3,5,7,11,13,17,19,37,43,67,163):
        choices=[q for q in [3,5,11] if q!=r and all((x*x-traces[q]*x+q)%r for x in range(r))]
        require(choices,"reducibility test")
        witnesses[r]=choices[0]
    require(71%5==1 and traces[71]%5==2 and (72-traces[71])%25==10,"nontrivial unipotent")
    pts=[(6,-1),(4,3),(5,-2),(8,7)]
    require(all((8*y+4*x)**2==cubic(4*x) for x,y in pts),"points")
    rows=[]
    for p,b in ((13,2),(17,0),(17,8),(19,6)):
        require(cubic(b)%p==0 and (3*b*b-6*b-1264)%p,"simple root")
        signs=[pow((4*x-b)%p,(p-1)//2,p) for x,y in pts]
        require(all(k in (1,p-1) for k in signs),"nonzero")
        rows.append(''.join('1' if k==p-1 else '0' for k in signs))
    require(all(any((int(row,2)&v).bit_count()%2 for row in rows) for v in range(1,16)),"rank")
    return traces,witnesses,rows
def coefficients(n):
    fac=list(range(n+1))
    for p in range(2,isqrt(n)+1):
        if fac[p]==p:
            for i in range(p*p,n+1,p):fac[i]=p
    a=[0,1]
    for k in range(2,n+1):
        p=fac[k]; m=k//p
        if p==k:
            t=trace(p)
            require(t*t<=4*p,"Hasse")
        else:
            t=a[p]*a[m]-(p*a[m//p] if m%p==0 and N%p else 0)
        a.append(t)
    return a
def expminus(q):
    # exp(-2 pi / (q sqrt(N))) enclosed by consecutive Taylor sums.
    l,h=sqrtbox((S*N,S*N))
    x,y=Q(2*PI[0],q*h),Q(2*PI[1],q*l)
    require(0<x<=y<1,"exp range")
    def t(z,n):return sum((-z)**j/factorial(j) for j in range(n+1))
    return box(t(y,11),t(x,12))
@lru_cache(None)
def cosine(k,q):
    k=min(k%q,(-k)%q)
    a,b=Q(2*k*PI[0],q*S),Q(2*k*PI[1],q*S)
    require(0<=a<=b<Q(PI[0],S),"cos range")
    def t(z,n):return sum((-1)**j*z**(2*j)/factorial(2*j) for j in range(n+1))
    return box(t(b,19),t(a,20))
def symbols(A,q,omega):
    z=expminus(q)
    sums=[[0,0] for _ in range(q)]
    power=(S,S)
    for n in range(1,len(A)):
        power=mul(power,z)
        t=min(A[n]*k for k in power)
        u=max(A[n]*k for k in power)
        sums[n%q][0]+=t//n
        sums[n%q][1]+=ceildiv(u,n)
    # Prime-power recurrence gives |a_n| <= d(n)sqrt(n) <= 2n.
    # Two evaluation rays, each with tail at most 2 z^(K+1)/(1-z).
    tail=ceildiv(4*power[1]*z[1],S-z[1])
    require(1000*tail<S,"tail size")
    vals={}
    cert={}
    for a in [3,4]:
        b=(-pow(N*a,-1,q))%q
        pieces=[mul(sm,cosine(k*i,q)) for k in (a,b) for i,sm in enumerate(sums)]
        L=sum(s[0] for s in pieces)-tail
        H=sum(s[1] for s in pieces)+tail
        quot=[Q(u,v) for u in [L,H] for v in omega]
        lo,hi=min(quot),max(quot)
        # 4 Re(F)/Omega is integral, also without the rectangular-lattice shortcut.
        u=-((-lo*4)//1);v=(hi*4)//1
        require(u==v,"ambiguous modular symbol")
        vals[a]=Q(u,4)
        cert[a]={"partner":b,"interval":[fmt(w) for w in box(lo,hi)],"exact":str(vals[a])}
    return vals,{"tail_both_rays":fmt(tail),"symbols":cert}
def run():
    ap,witnesses,rows=arithmetic()
    w=period()
    require(29*S<10*w[0]<=10*w[1]<30*S,"period")
    A=coefficients(TERMS)
    u,low=symbols(A,5,w)
    v,high=symbols(A,25,w)
    reps=[j for j in range(25) if pow(j,4,25)==1]
    classes=sorted(j*pow(6,4,25)%25 for j in reps)
    require(classes==[3,4,21,22],"Teichmueller classes")
    alphas=[a for a in range(1,5) if (a*a-ap[5]*a+5)%5==0]
    require(alphas==[1],"unit root")
    m=2*sum(v[i]-u[i] for i in [3,4])
    residue=m.numerator*pow(m.denominator,-1,5)%5
    require(residue==1,"fourth coefficient")
    return {"model":[1,-1,0,-79,289],"N":N,"traces":ap,"irreducibility_witnesses":witnesses,
        "descent_rows":rows,"period_all_real_components":[fmt(x) for x in w],
        "terms":TERMS,"an_sha256":sha256(','.join(map(str,A[1:])).encode('ascii')).hexdigest(),
        "denominator_5":low,"denominator_25":high,"teichmuller_mod_25":reps,"fourth_classes":classes,
        "ordinary_unit_root_mod_5":alphas[0],"T4_residue_mod_5":residue}
if __name__=='__main__':print(json.dumps(run(),indent=2))
