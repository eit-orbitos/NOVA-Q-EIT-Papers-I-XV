"""Independent full-logarithmic-x height enclosure. No imports from Atlas.
Run at package root after extracting both source archives with integrity.py.
"""
from fractions import Fraction as Q
from math import gcd, prod
from pathlib import Path
import csv, json, sys
import flint
from flint import arb, arb_mat, ctx, fmpz, fmpz_mat
ctx.prec = 2048
STEPS = 28
S = 10**22

def need(condition, msg):
    if not condition: raise ArithmeticError(msg)

def cubic(a):
    u,v,w,z,t = a
    return u*u+4*v, 8*u*w+16*z, 16*w*w+64*t

def curvepoints(a, pts):
    b,c,d=cubic(a)
    for x,y in pts:
        X,Y=4*Q(x),8*Q(y)+4*a[0]*Q(x)+4*a[2]
        need(Y**2==X**3+b*X**2+c*X+d,'off transformed curve')
        yield X,Y

def construction(b,c,d):
    # Degree 4 coefficients in increasing order of X in (X:Z).
    f=[c*c-4*b*d,-8*d,-2*c,0,1]
    g=[4*d,4*c,4*b,4,0]
    for t in range(-2,3):
        need(tuple(sum(h[i]*t**i for i in range(5)) for h in (f,g))==dup(t,1,b,c,d),'quartic interpolation')
    # Columns are the two quartics times cubic monomials, in degree 7.
    A=fmpz_mat([[h[i-j] if 0<=i-j<=4 else 0 for h in (f,g) for j in range(4)] for i in range(8)])
    R=abs(int(A.det()))
    disc=b*b*c*c-4*c**3-4*b**3*d-27*d*d+18*b*c*d
    need(R>0 and R==4**4*disc**2,'resultant')
    fac=[(int(p),int(e)) for p,e in fmpz(R).factor()]
    need(prod(p**e for p,e in fac)==R and all(fmpz(p).is_prime() for p,e in fac),'factor')
    B=A.inv()*R
    C=max(sum(abs(int(x)) for x in f),sum(abs(int(x)) for x in g))
    cert=[]
    for col in (0,7):
        v=[int(B[i,col]) for i in range(8)]
        need(A*fmpz_mat(8,1,v)==fmpz_mat(8,1,[R*int(i==col) for i in range(8)]),'Bezout')
        C=max(C,sum(map(abs,v)))
        cert.append(v)
    return R,fac,C,cert

def dup(x,z,b,c,d):
    # Slope formula on Y^2 = X^3+bX^2+cX+d in homogeneous coordinates.
    w=4*(x**3+b*x*x*z+c*x*z*z+d*z**3)
    u=3*x*x+2*b*x*z+c*z*z
    return u*u-(b*z+2*x)*w,z*w

def local_corrections(x,z,co,fac):
    # Work at each bad prime separately. After removing the common p-power
    # the reduced pair equals the true primitive pair up to a p-adic unit.
    gs=[1]*STEPS
    for p,k in fac:
        pk=p**k
        modulus=pk**(STEPS+1)
        a,b=x%modulus,z%modulus
        for i in range(STEPS):
            u,v=dup(a,b,*co)
            g=gcd(u,v,pk)
            need((u//g)%p!=0 or (v//g)%p!=0,'p-adic precision')
            gs[i]*=g
            modulus//=pk
            a,b=(u//g)%modulus,(v//g)%modulus
    return gs

def height(X,co,fac,tail):
    x,z=X.numerator,X.denominator
    gs=local_corrections(x,z,co,fac)
    # Check first three steps against direct primitive integer arithmetic.
    a,b=x,z
    for i in range(3):
        u,v=dup(a,b,*co)
        need(gcd(u,v)==gs[i],'initial cancellation')
        a,b=u//gs[i],v//gs[i]
    m=max(abs(x),z)
    h=arb(m).log()
    a,b=arb(x)/m,arb(z)/m
    for i,g in enumerate(gs,1):
        u,v=dup(a,b,*co)
        m=abs(u).max(abs(v))
        need(m>0 and m.is_finite(),'unstable real recurrence')
        h+=(m.log()-arb(g).log())/(4**i)
        a,b=u/m,v/m
    return h+arb(0,tail)

def box(a):
    # Integer outward rounding of a dyadic bound at the audit scale.
    def down(x):
        m,e=map(int,x.man_exp())
        return (m*S << e) if e>=0 else (m*S >> -e)
    return [down(a.lower()),-down((-a).lower())]

def enclosed(pair,target,scale):
    return target[0]*S < pair[0]*scale <= pair[1]*scale < target[1]*S

def audit(row,cert,tab):
    key,N,aa,pts=row
    r=len(pts)
    need((key,N,r)==(cert['id'],cert['N'],cert['r'])==(tab['id'],int(tab['N_reported']),int(tab['s'])),'join')
    co=cubic(aa)
    P=list(curvepoints(aa,pts))
    R,fac,C,bez=construction(*co)
    tail=arb(C).log()/(3*4**STEPS)
    ht=lambda X:height(X,co,fac,tail)
    h=[ht(x) for x,y in P]
    M=[[None]*r for _ in P]
    details=[]
    for i,(x,y) in enumerate(P):
        for j in range(i+1):
            if i==j:
                scores=[h[i]]
            else:
                u,v=P[j]
                hp,hm=(ht(((y-s*v)/(x-u))**2-co[0]-x-u) for s in (1,-1))
                scores=[(hp-h[i]-h[j])/2,(h[i]+h[j]-hm)/2]
                need(scores[0].overlaps(scores[1]),'polarization disjoint')
            target=cert['entries'][len(details)]
            for z in scores:
                need(enclosed(box(z),target,cert['scale']),f'{key} invalid height enclosure {i},{j}')
            # An equal-width deliberately disjoint copy must be rejected.
            shifted=[t+2*(target[1]-target[0]) for t in target]
            need(not enclosed(box(scores[0]),shifted,cert['scale']),'negative control')
            M[i][j]=M[j][i]=sum(scores)/len(scores)
            details.append(dict(i=i+1,j=j+1,independent_enclosures=list(map(box,scores))))
    need(len(details)==len(cert['entries']),'length')
    det=arb_mat(M).det()
    d1,d2=box(det)
    need(0<Q(tab['D_lo'])<Q(d1,S)<=Q(d2,S)<Q(tab['D_hi']),'determinant')
    for i in range(1,r+1):
        need(arb_mat([row[:i] for row in M[:i]]).det()>0,'leading minor')
    print(key,'heights',r*r,'entries',len(details),'SPD PASS, D =',det.str(20),'shift rejects',len(details),flush=True)
    return dict(id=key,rank_lower_bound=r,steps=STEPS,arb_bits=ctx.prec,height_evaluations=r*r,
      transformed_coefficients=co,resultant=R,factorization=fac,bezout_columns_Z7_X7=bez,
      uniform_constant=C,tail_bound_numerator=box(tail)[1],scale=S,entries=details,
      negative_disjoint_boxes_rejected=len(details),positive_leading_minors=r,det=box(det),status='PASS')

if __name__=='__main__':
    base=Path('orig/tables')
    rows=[json.loads(x) for x in (base/'points_23711.jsonl').read_text().splitlines()[-6:]]
    certs=[json.loads(x) for x in (base/'six_certificates.jsonl').read_text().splitlines()]
    control=json.loads((base/'outside_rank8.json').read_text())
    tabs=[m for name in ('six_additions.csv','outside_rank8.csv') for m in csv.DictReader((base/name).read_text().splitlines())]
    print('Python',sys.version.split()[0],'python-flint',flint.__version__,'FLINT',flint.__FLINT_VERSION__,'Arb bits',ctx.prec)
    results=[audit(*v) for v in zip(rows+[control['input']],certs+[control['certificate']],tabs,strict=True)]
    need(len(results)==7,'scope')
    Path('logs/arb.json').write_text(json.dumps(results,indent=2)+'\n')
