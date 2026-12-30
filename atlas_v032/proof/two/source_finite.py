"""Independent, standard-library-only finite certificate audit. Python 3.11+.
Run in finite/ adjacent to orig/tables/. No imports from the source archive.
"""
import json
import math
from fractions import Fraction as Q
from pathlib import Path

TABLES = Path(__file__).resolve().parent.parent / 'orig' / 'tables'

class Invalid(ValueError):
    pass

def check(ok, reason):
    if not ok:
        raise Invalid(reason)

def prime(p):
    return type(p) is int and p >= 3 and p % 2 == 1 and all(p % k for k in range(3, math.isqrt(p)+1, 2))

def coeff(a):
    a1,a2,a3,a4,a6 = a
    return (4*a2+a1*a1, 16*a4+8*a1*a3, 64*a6+16*a3*a3)

def discriminant(c):
    b,d,e = c
    return b*b*d*d - 4*d**3 - 4*b**3*e + 18*b*d*e - 27*e*e

def cubic(c,x):
    b,d,e = c
    return x**3+b*x*x+d*x+e

def derivative(c,x):
    b,d,_ = c
    return 3*x*x+2*b*x+d

def rational_points(a,raw):
    a1,a2,a3,a4,a6 = a
    c = coeff(a)
    result = []
    for px,py in raw:
        x,y = Q(px),Q(py)
        check(y*y+a1*x*y+a3*y == x**3+a2*x*x+a4*x+a6,'point off original curve')
        X,Y = 4*x,8*y+4*a1*x+4*a3
        check(Y*Y == cubic(c,X),'point off transformed curve')
        # Primitive ordinary projective coordinates for the integral plane cubic.
        Z = math.lcm(X.denominator,Y.denominator)
        A,B = int(X*Z),int(Y*Z)
        check(math.gcd(A,B,Z)==1 and B*B*Z == A**3+c[0]*A*A*Z+c[1]*A*Z*Z+c[2]*Z**3,'projective lift')
        result.append((A,B,Z))
    return result

def reduce_mod(P,p):
    x,y,z=P
    if z%p==0:
        check(x%p==0 and y%p!=0,'invalid point at infinity')
        return None
    u=pow(z,-1,p)
    return x*u%p, y*u%p

def group(c,p):
    check(prime(p),'not an odd prime')
    check(discriminant(c)%p!=0,'bad reduction')
    ys = {}
    for y in range(p):
        ys.setdefault(y*y%p,[]).append(y)
    pts=[None] + [(x,y) for x in range(p) for y in ys.get(cubic(c,x)%p,())]
    return pts,set(ys)

def add(c,p,P,Q0):
    if P is None: return Q0
    if Q0 is None: return P
    x,y=P
    u,v=Q0
    if x!=u:
        slope=(y-v)*pow((x-u)%p,-1,p)%p
    elif (y+v)%p==0:
        return None
    else:
        slope=derivative(c,x)*pow(2*y,-1,p)%p
    a=(slope*slope-c[0]-x-u)%p
    return a,(slope*(x-a)-y)%p

def character(c,p,t,pts,squares):
    check(0<=t<p and cubic(c,t)%p==0 and derivative(c,t)%p!=0,'invalid simple root')
    chi={None:0}
    for x,y in pts[1:]:
        w=(x-t)%p if x!=t else derivative(c,t)%p
        chi[(x,y)]=int(w not in squares)
    return chi

def mask(chi,points,p):
    return sum(chi[reduce_mod(P,p)]<<i for i,P in enumerate(points))

def exhaustive(c,p,pts,chi):
    for P in pts:
        for R in pts:
            check(chi[add(c,p,P,R)] == chi[P]^chi[R],'character identity violated')
    return len(pts)**2

def image(rows,n):
    return [sum((((i&r).bit_count()&1)<<j) for j,r in enumerate(rows)) for i in range(1<<n)]

def dim(rows,n):
    size=len(set(image(rows,n)))
    check(size>0 and size&(size-1)==0,'binary image size')
    return size.bit_length()-1

def full(rows,n):
    hits=image(rows,n)
    check(len(set(hits))==1<<n and hits[0]==0 and 0 not in hits[1:],'kernel nonzero')
    return len(hits)-1

def odd(c,p):
    pts,_=group(c,p)
    check(all(cubic(c,t)%p for t in range(p)) and len(pts)%2==1,'not root-free')
    return {'p':p,'order':len(pts)}

def verify_witness(c,points,record):
    p,t,claimed=record
    pts,sq=group(c,p)
    chi=character(c,p,t,pts,sq)
    observed=mask(chi,points,p)
    check(observed==claimed,'mask mismatch')
    pairs=exhaustive(c,p,pts,chi)
    images=[reduce_mod(P,p) for P in points]
    return {'p':p,'root':t,'claimed':claimed,'observed':observed,'order':len(pts),
            'ordered_pairs':pairs,'images':images,
            'root_hits':sum(P==(t,0) for P in images),
            'infinity_hits':images.count(None)}, chi

def fresh(c,points):
    # Completely different primes, in decreasing order, at most one character per prime.
    witness=[]
    no_root=None
    n=len(points)
    for p in range(149,53,-2):
        if not prime(p) or discriminant(c)%p==0: continue
        pts,sq=group(c,p)
        roots=[x for x in reversed(range(p)) if cubic(c,x)%p==0]
        if not roots and no_root is None: no_root=odd(c,p)
        if len(witness)<n:
            for t in roots:
                trial=mask(character(c,p,t,pts,sq),points,p)
                if dim([w[2] for w in witness]+[trial],n)>len(witness):
                    witness.append([p,t,trial])
                    break
        if len(witness)==n and no_root: break
    hits=full([w[2] for w in witness],n)
    check(no_root is not None,'secondary odd-order prime')
    return {'root_free':no_root,'nonzero_inputs':hits,'characters':[verify_witness(c,points,w)[0] for w in witness]}

def expected_failure(reason,call):
    try: call()
    except Invalid as err:
        check(str(err)==reason,'wrong failure mode: '+str(err))
        return reason
    raise RuntimeError('unexpected acceptance: '+reason)

def combine(a,P,R):
    a1,a2,a3,a4,a6=a
    x,y=map(Q,P)
    u,v=map(Q,R)
    if x==u:
        m=(3*x*x+2*a2*x+a4-a1*y)/(2*y+a1*x+a3)
    else:
        m=(v-y)/(u-x)
    w=m*m+a1*m-a2-x-u
    return str(w),str(m*(x-w)-y-a1*w-a3)

def audit(row,g,control):
    key,N,a,raw=row
    n=len(raw)
    check((key,N,n,n)==(g['id'],g['N'],g['r'],g['mod2_rank']),'header')
    check((n,N<900_000_000_000)==((8,False) if control else (7,True)),'scope')
    c=coeff(a)
    D=discriminant(c)
    check(D!=0 and D%(256*N)==0,'nonsingularity or reported N divisibility')
    points=rational_points(a,raw)
    cert={'root_free':odd(c,g['odd_order_prime'])}
    records=g['characters']
    check(len(records)==n,'number of characters')
    details,chars=zip(*(verify_witness(c,points,w) for w in records))
    cert['characters']=details
    rows=[d['observed'] for d in details]
    cert['nonzero_inputs']=full(rows,n)
    cert['image_dimension']=dim(rows,n)
    # Dependence controls use fresh reductions and masks, without comparing to the old masks.
    x,y=map(Q,raw[0])
    variants={'duplicate':raw[0],'inverse':(str(x),str(-y-a[0]*x-a[2])),
              'sum_of_first_two':combine(a,raw[0],raw[1]),'double_first':combine(a,raw[0],raw[0])}
    negatives={}
    for name,last in variants.items():
        changed=rational_points(a,raw[:-1]+[last])
        masks=[mask(ch,changed,d['p']) for ch,d in zip(chars,details)]
        kernel=[v for v,val in enumerate(image(masks,n)) if v and not val]
        expected=(1<<(n-1)) | {'duplicate':1,'inverse':1,'sum_of_first_two':3,'double_first':0}[name]
        check(kernel==[expected] and dim(masks,n)==n-1,'dependence control')
        negatives[name]={'new_last':last,'masks':masks,'dimension':n-1,'nonzero_kernel':kernel,
                         'rejected':expected_failure('kernel nonzero',lambda:full(masks,n))}
    p,t,bits=records[0]
    wrong=next(x for x in range(p) if cubic(c,x)%p)
    bad_y=next(y+j for j in [1,2] if y+j!=-y-a[0]*x-a[2])
    bad={'off_curve':('point off original curve',lambda:rational_points(a,[(str(x),str(bad_y))]+raw[1:])),
         'bit_flip':('mask mismatch',lambda:verify_witness(c,points,[p,t,bits^1])),
         'non_root':('invalid simple root',lambda:verify_witness(c,points,[p,wrong,bits])),
         'composite':('not an odd prime',lambda:verify_witness(c,points,[p*p,t,bits])),
         'false_odd_prime':('not root-free',lambda:odd(c,p))}
    for name,(reason,fn) in bad.items():
        negatives[name]={'rejected':expected_failure(reason,fn)}
    return {'id':key,'control':control,'points_checked':n,'curve_discriminant':D//256,'transformed_coefficients':c,
            'projective_points':points,'deposited':cert,'fresh':fresh(c,points),'negative_tests':negatives}

def main():
    rows=list(map(json.loads,(TABLES/'points_23711.jsonl').read_text().splitlines()))
    certs=list(map(json.loads,(TABLES/'six_certificates.jsonl').read_text().splitlines()))
    control=json.loads((TABLES/'outside_rank8.json').read_text())
    check(len(rows)==23711 and len(certs)==6 and [r for r in rows if len(r[3])==7]==rows[-6:],'scope count')
    check(control['input'][0] not in {r[0] for r in rows},'control in scope')
    cases=[audit(row,g,False) for row,g in zip(rows[-6:],certs,strict=True)]
    cases.append(audit(control['input'],control['certificate'],True))
    for result in cases:
        d=result['deposited']
        print(result['id'],'dimension',d['image_dimension'],'odd-order (p,#E)',list(d['root_free'].values()),
              'nonzero inputs',d['nonzero_inputs'],'negatives rejected',len(result['negative_tests']))
    counts={}
    for scope,group0 in [('six',cases[:-1]),('outside',cases[-1:])]:
        count={'points':sum(c['points_checked'] for c in group0),'negatives':sum(len(c['negative_tests']) for c in group0)}
        for kind in ['deposited','fresh']:
            entries=[ch for c in group0 for ch in c[kind]['characters']]
            count[kind]={'characters':len(entries),'nonzero_inputs':sum(c[kind]['nonzero_inputs'] for c in group0),
                         **{f:sum(ch[f] for ch in entries) for f in ['ordered_pairs','root_hits','infinity_hits']}}
        counts[scope]=count
        print(scope,count)
    print('PASS')
    print('Finite arithmetic only. No upper bounds, exact ranks, or odd-prime saturation.')
    Path('finite.json').write_text(json.dumps({'counts':counts,'cases':cases},indent=2)+'\n')

if __name__=='__main__':
    main()
