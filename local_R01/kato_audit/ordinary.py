"""Independent ordinary-prime coefficient check, 234446.a1. Requires python-flint and cypari."""
from cypari import pari
from flint import arb,acb,ctx
from math import comb, isqrt
import json,hashlib
N=234446
ctx.prec=172
def require(test,msg):
    if not test: raise ArithmeticError(msg)
def prime(n): return n>=2 and all(n%d for d in range(2,isqrt(n)+1))
def root(a):
    def g(u,v):return ((u-3*v)*u-1264*v*v)*u+18496*v**3
    b=a+1
    require(g(a,1)*g(b,1)<0,"brackets")
    leftsign=(g(a,1)>0)
    for n in range(155):
        i=a+b
        a*=2; b*=2
        if (g(i,1<<(n+1))>0)==leftsign: a=i
        else: b=i
    return arb(a+b,1)/(1<<156)
a,b,c=[root(i) for i in (-41,20,22)]
omega=4*arb.pi()/(c-a).sqrt().agm((c-b).sqrt())
require(arb("2.97267184726333553600177730", "1e-25").contains(omega),"period")
M=1400
P=[p for p in range(5,44) if prime(p)]
maxn=M*P[-1]**2
pari.allocatemem(2**28,2**30,silent=True)
pari('E=ellinit([1,-1,0,-79,289])')
pari("v=ellan(E,%d)"%maxn)
A=[0]
for k in range(1,maxn+1,5000): A.extend(map(int,pari("v[%d..%d]"%(k,min(k+4999,maxn)))))
require(len(A)==maxn+1,"length")
digest=hashlib.sha256(','.join(map(str,A[1:32001])).encode()).hexdigest()
require(digest=='3242e4b250476c5b0085fa22427eb3d2f1cc2887bec8f58af58aeef37517ec9a','coefficient check')
def symbols(p,q):
    z=(-2*arb.pi()/q/arb(N).sqrt()).exp()
    zz=z**q
    bins=[arb(0) for _ in range(q)]
    for k in range(M*q,0,-1):
        u=k%q
        bins[u]=bins[u]*zz+arb(A[k])/k
    t=z
    for k in range(1,q+1):
        bins[k%q]*=t
        t*=z
    d=acb.dft(bins)
    err=4*zz**M*z/(1-z)
    require(err<arb("0.01"),"tail")
    out={}
    for j in range(1,q):
        if j%p==0:continue
        b=(-pow(N*j,-1,q))%q
        v=4*(d[j].real+d[b].real+arb(0,err))/omega
        i=v.unique_fmpz()
        require(i is not None,"grid")
        out[j]=int(i)
    require(all(out[j]==out[q-j] for j in out),"symmetry")
    return out
def verify(p):
    ap=A[p]
    require(ap%p,"ordinary")
    ell=next(l for l in range(3,1500) if prime(l) and N%l and l!=p and pow((A[l]**2-4*l)%p,(p-1)//2,p)==p-1)
    u=symbols(p,p)
    v=symbols(p,p*p)
    require(all(sum(v[a+j*p] for j in range(p))==ap*u[a] for a in range(1,p)),"Hecke distribution")
    require(sum(u.values())==0,"base symbol")
    coeffs=[0]*5
    r=pow(ap,-1,p)
    for a,val in v.items():
        j=(-((pow(a,p-1,p*p)-1)//p))%p
        w=(r*r*val-r**3*u[a%p])*pow(4,-1,p)
        for k in range(5):coeffs[k]+=w*comb(j,k)
    coeffs=[f%p for f in coeffs]
    require(coeffs[:4]==[0]*4,"lower coefficients")
    h=hashlib.sha256(','.join(map(str,list(u.values())+list(v.values()))).encode()).hexdigest()
    return dict(prime=p,trace=ap,witness=ell,witness_trace=A[ell],residues=coeffs,grid_sha256=h)
def exceptional_seven():
    p=7
    q=p**3
    u=symbols(p,p*p)
    v=symbols(p,q)
    symbols7=symbols(7,7)
    require(all(sum(v[a+j*p*p] for j in range(p))==A[p]*u[a]-symbols7[a%p] for a in u),"second Hecke distribution")
    r=next(x for x in range(p*p) if x%p and (x*x-A[p]*x+p)%(p*p)==0)
    require(r==16,"unit root")
    ri=pow(r,-1,p*p)
    coeffs=[0]*7
    logs={pow(1+p,(p-1)*j,q):j for j in range(p*p)}
    require(len(logs)==49,"log table")
    for a,val in v.items():
        j=logs[pow(a,p-1,q)]
        w=(ri**3*val-ri**4*u[a%(p*p)])*pow(4,-1,p*p)
        for k in range(7):coeffs[k]+=w*comb(j,k)
    c=[f%49 for f in coeffs]
    require(c[:5]==[0,0,0,0,21] and c[5]%7==0 and c[6]%7==4,"p=7")
    h=hashlib.sha256(','.join(map(str,v.values())).encode()).hexdigest()
    return dict(root_mod_49=r,branch_coefficients_mod_49=c,grid343_sha256=h)
if __name__=='__main__':
    out=[]
    for p in P:
        z=verify(p)
        out.append(z)
    require([v["prime"] for v in out if not v["residues"][4]]==[7],"unexpected zero")
    print(json.dumps(dict(terms=maxn,initial_digest=digest,checks=out,seven=exceptional_seven()),indent=2))
