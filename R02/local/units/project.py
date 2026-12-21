"""Pure integer inputs, C++ products and residue witnesses. Python 3.11+."""
import subprocess,sys,json,tempfile,math
from pathlib import Path
from functools import lru_cache
here=Path(__file__).resolve().parent
f=3465
cases=[
(11,24216746401,22444618885,19736094243,13982792607,0,0,0),
(11,28971211501,28354624850,27934081392,18190548728,0,0,0),
(13,5796998707501,3194261967530,1947177504792,2551684620073,3906106452535,3369906907218,3),
(13,6679634581621,4294045506467,714656449993,1889185479662,89933564902,4604216342247,3),
(17,10579418228611,6717088087985,10205359684712,4791204023074,7750577050020,5579570561801,0),
(19,2422845449641,678395253828,1119974453301,352319135429,2340017177205,1858022126677,7),
(19,9808407724501,3269419579949,6314241483674,9449365151772,5202267077235,474341289971,7),
(17,25756317161191,10666753195525,5308331290060,4218228026937,14518565848353,23704725628994,0)]
def need(ok,s):
    if not ok:raise ArithmeticError(s)
def prod(*polys):
    v=[1]
    for h in polys:
        out=[0]*(len(v)+len(h)-1)
        for i,x in enumerate(v):
            if x:
                for j,y in enumerate(h):out[i+j]+=x*y
        v=out
    return v
def diff(u,v):
    w=[0]*max(len(u),len(v))
    for i,x in enumerate(u):w[i]+=x
    for i,x in enumerate(v):w[i]-=x
    return w
@lru_cache(None)
def psi(n):
    # Standard division polynomials. For even n store psi_n/(2Y).
    if n<=4:return [[0],[1],[1],[0,192,0,0,3],[-4096,0,0,640,0,0,2]][n]
    m=n//2
    if n%2==0:
        return prod(psi(m),diff(prod(psi(m+2),psi(m-1),psi(m-1)),prod(psi(m-2),psi(m+1),psi(m+1))))
    y4=prod([64,0,0,4],[64,0,0,4])
    return diff(prod(psi(m+2),*([psi(m)]*3),[1] if m%2 else y4),
                prod(psi(m-1),*([psi(m+1)]*3),y4 if m%2 else [1]))
def mul(A,B,q):
    a,b=A;c,d=B
    return ((a*c-b*d)%q,(a*d+b*c-b*d)%q)
def power(x,n,q):
    y=(1,0)
    while n:
        if n%2:y=mul(y,x,q)
        n//=2;x=mul(x,x,q)
    return y
def cub(a,b,r):
    if not (a*a-a*b+b*b)%r:return -1
    if r==7:return sum((1,t,t*t%7).index(pow(a+b*t,2,7)) for t in (2,4))%3
    return [(1,0),(0,1),(r-1,r-1)].index(power((a,b),(r*r-1)//3,r))
def add(A,B,q):
    if A is None:return B
    if B is None:return A
    x,y=A;u,v=B
    if x==u and (y+v)%q==0:return None
    d=3*x*x*pow(2*y,-1,q)%q if x==u else (y-v)*pow(x-u,-1,q)%q
    X=(d*d-x-u)%q
    return X,(d*(x-X)-y)%q
def mult(P,n,q):
    v=None
    while n:
        if n%2:v=add(v,P,q)
        n//=2;P=add(P,P,q)
    return v
def check_case(case):
    p,q,w,x,y,u,v,s=case
    need(all(q%j for j in range(2,math.isqrt(q)+1)), 'prime')
    need((q-1)%(p**3)==0 and (w*w+w+1)%q==0,'roots')
    P=x,y;W=(x*w%q,y)
    need((y*y-x**3-16)%q==0 and mult(P,f,q) is None,'point')
    for r in (3,5,7,11):
        A,B=mult(P,f//r,q),mult(W,f//r,q)
        need(A is not None and B not in [mult(A,j,q) for j in range(r)],'basis')
    if p!=11:
        need((v*v-u**3-16)%q==0 and mult((u,v),p,q) is None,'auxiliary point at p')
        if p%3==1:
            need(s in (3,7) and (s*s+s+1)%p==0 and mult((u,v),s,q)==(u*w%q,v),'selected CM line')
        else:
            need((u*w%q,v) not in [mult((u,v),j,q) for j in range(p)],'inert CM basis')
def weight(p,t):
    if p%3==2:
        # Teichmueller lift in Z_p[omega], inverse, field trace.
        elem=power((t%p,t//p),p**4,p**3)
        need(power(elem,p*p-1,p**3)==(1,0),'order')
        a,b=power(elem,p*p-2,p**3)
        return (2*a-b)%p**3
    return pow(t,p**2*(p-2),p**3)
def evaluate(exe,case,degree):
    p,q,w,x,y,u,v,s=case
    P=psi(degree)
    need(P[-1]==degree and len(P)==(degree**2+1)//2 and all(not a for i,a in enumerate(P) if i%3),'polynomial')
    coeff=[a%q for a in reversed(P[::3])]
    symbols=[cub(a,b,r) for r in [5,7,11] for a in range(r) for b in range(r)]
    req=' '.join(map(str,[*case,len(coeff),*coeff,*symbols]))
    raw=subprocess.check_output([str(exe)],input=req.encode())
    rows=[list(map(int,t.split())) for t in raw.splitlines()]
    need([t[0] for t in rows]==list(range(1,p*p if p%3==2 else p)),'labels')
    need(sum(weight(p,t) for t,c,v in rows)%p**3==0,'constant')
    value=1
    for t,c,v in rows:value=value*pow(v,weight(p,t),q)%q
    powers=[pow(value,(q-1)//p**j,q) for j in range(1,4)]
    return dict(p=p,q=q,auxiliary=degree,rows=sum(r[1] for r in rows),projection=value,residues=powers,products=rows)
if __name__=='__main__':
    which=list(map(int,sys.argv[1:])) or list(range(len(cases)))
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'product'
        subprocess.run(['g++','-O3','-fopenmp','-std=c++17',str(here/'product.cpp'),'-o',str(exe)],check=True)
        records=[]
        for i in which:
            case=cases[i]
            check_case(case)
            r=evaluate(exe,case,17 if case[0]==13 else 13)
            print(i,r['residues'],file=sys.stderr,flush=True)
            records.append(r)
        print(json.dumps(records,indent=1))
