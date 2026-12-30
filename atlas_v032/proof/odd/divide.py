from generate import *
from itertools import product
from flint import fmpz_poly
from math import isqrt

def plus(P,Q,b,c):
    if P is None:return Q
    if Q is None:return P
    x,y=P
    u,v=Q
    if x==u:
        if y+v==0:return None
        t=(3*x*x+2*b*x+c)/(2*y)
    else:t=(y-v)/(x-u)
    x3=t*t-b-x-u
    return x3,t*(x-x3)-y

def divide(point,b,c,d):
    z=point[0]
    x=fmpz_poly([0,1])
    V=4*(x**3+b*x*x+c*x+d)
    fp=3*x*x+2*b*x+c
    U=fp*fp-(b+2*x)*V
    w=U-x*V
    T=(fp*w+V*V)**2-((b+x)*V+U)*w**2
    T=z.denominator*T-z.numerator*(V*w**2)
    for p,k in T.factor()[1]:
        if p.degree()!=1:continue
        t=F(-int(p[0]),int(p[1]))
        y2=t**3+b*t*t+c*t+d
        if y2<0:continue
        u=F(isqrt(y2.numerator),isqrt(y2.denominator))
        if u*u!=y2:continue
        for v in (u,-u):
            P=(t,v)
            if plus(plus(P,P,b,c),P,b,c)==point:return P

def original(a,P):
    x,y=P
    return [str(x/4),str((y-a[0]*x-4*a[2])/8)]

def search(a,pts,rows):
    b,c,d,disc,P=lift(a,pts)
    for z in product([0,1,-1],repeat=len(pts)):
        if not any(z) or next(t for t in z if t)!=1 or any(sum(x*y for x,y in zip(z,row[3]))%3 for row in rows):
            continue
        point=None
        for s,(x,y) in zip(z,P):
            if s: point=plus(point,(x,s*y),b,c)
        D=divide(point,b,c,d)
        if D:
            return dict(coefficients=z,Q=original(a,D),triple=original(a,point),replace_index=z.index(1))

if __name__=='__main__':
    proof={}
    for m,(key,n,a,pts) in zip(json.load(open('witnesses.json'))['models'],inputs,strict=True):
        print(key)
        rows=m['tests']['3']
        if len(rows)==len(pts):continue
        data=search(a,pts,rows)
        print(data)
        if data:proof[key]=data
    Path('division.json').write_text(json.dumps(proof,indent=2)+'\n')

def rebuild(pts,a):
    b,c,d,disc,P=lift(a,pts)
    fresh=[]
    span={}
    for q in primes(1500)[2:]:
        if disc%q==0:continue
        X=np.arange(q,dtype=np.int64)
        ns=np.bincount(X*X%q,minlength=q)
        h=1+int(ns[(((X+b)*X+c)*X+d)%q].sum())
        if h%3 or h%9==0: continue
        r=row(q,h,3,b,c,P)
        if r and extend(span,r[3],3):fresh.append(r)
        if len(fresh)==len(pts):break
    return fresh

if __name__=='__main__':
    results={}
    for m,(key,n,a,pts) in zip(json.load(open('witnesses.json'))['models'],inputs,strict=True):
        rows=m['tests']['3']
        if len(rows)==len(pts):continue
        D=proof[key]
        chain=[]
        while True:
            idx=D['replace_index']
            pts=pts[:idx]+[D['Q']]+pts[idx+1:]
            rows=rebuild(pts,a)
            chain.append(dict(division=D,three_rows=rows))
            if len(rows)==len(pts):break
            D=search(a,pts,rows)
            if not D or len(chain)>=5:raise ArithmeticError('additional division unresolved')
        # Verify the new points also at all other tested primes, using the
        # original auxiliary primes again when their span is unchanged.
        tests={'3':rows}
        b,c,d,disc,P=lift(a,pts)
        for p in ells[1:]:
            test=[]
            basis={}
            for q,h,_,_ in m['tests'][str(p)]:
                r=row(q,h,p,b,c,P)
                if r and extend(basis,r[3],p):
                    test.append(r)
            if len(test)!=len(pts):raise ArithmeticError('deficient')
            tests[str(p)]=test
        results[key]=dict(chain=chain,points=pts,index=3**len(chain),tests=tests)
        print('enlargement',key,3**len(chain),pts[0],len(tests),'primes')
    Path('enlargements.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
