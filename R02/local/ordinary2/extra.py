"""First layer Fitting check, 234446.a1. Requires python-flint and cypari."""
from cypari import pari
from flint import arb,acb,ctx
from math import comb, isqrt, gcd
import json,hashlib
N=234446
ctx.prec=172
def require(test,msg):
    if not test: raise ArithmeticError(msg)
def prime(n): return n>=2 and all(n%d for d in range(2,isqrt(n)+1))
def cubic(x):
    return ((x-3)*x-1264)*x+18496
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
reference=arithmetic()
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
M=1600
P=[p for p in range(47,98) if prime(p)]
maxn=M*P[-1]**2
pari.allocatemem(2**29,2**31,silent=True)
pari('E=ellinit([1,-1,0,-79,289])')
pari("v=ellan(E,%d)"%maxn)
from array import array
A=array("i",[0])
for k in range(1,maxn+1,5000): A.extend(map(int,pari("v[%d..%d]"%(k,min(k+4999,maxn)))))
require(len(A)==maxn+1,"length")
digest=hashlib.sha256(','.join(map(str,A[1:32001])).encode()).hexdigest()
require(digest=='3242e4b250476c5b0085fa22427eb3d2f1cc2887bec8f58af58aeef37517ec9a','coefficient check')
def symbols(p,q):
    z=(-2*arb.pi()/q/arb(N).sqrt()).exp()
    zz=z**q
    BITS=80
    Q=1<<BITS
    floor=(zz*Q).floor().unique_fmpz()
    require(floor is not None,"fixed-point floor")
    w=int(floor)
    bins=[0]*q
    for k in range(M*q,0,-1):
        u=k%q
        bins[u]=((bins[u]*w)>>BITS)+((A[k]<<BITS)//k)
    bins=[arb(t,M*(M+1))/Q for t in bins]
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
    require(N%p and ap==trace(p) and ((ap%p and ap%p!=1) or ap==0),"prime hypotheses")
    ell=next(l for l in range(3,1500) if prime(l) and N%l and l!=p and pow((A[l]**2-4*l)%p,(p-1)//2,p)==p-1)
    require(A[ell]==trace(ell),"trace witness")
    u=symbols(p,p)
    v=symbols(p,p*p)
    require(all(sum(v[a+j*p] for j in range(p))==ap*u[a] for a in range(1,p)),"Hecke distribution")
    require(sum(u.values())==0,"base symbol")
    coeffs=[0]*5
    for a,val in v.items():
        j=(-((pow(a,p-1,p*p)-1)//p))%p
        w=val*pow(4,-1,p)
        for k in range(5):coeffs[k]+=w*comb(j,k)
    coeffs=[f%p for f in coeffs]
    require(coeffs[:4]==[0]*4,"lower coefficients")
    require(coeffs[4]!=0,"fourth residue")
    h=hashlib.sha256(','.join(map(str,list(u.values())+list(v.values()))).encode()).hexdigest()
    return dict(prime=p,trace=ap,witness=ell,witness_trace=A[ell],residues=coeffs,grid_sha256=h)
if __name__=='__main__':
    import sys
    out=[]
    for p in P:
        out.append(verify(p))
        print(out[-1],file=sys.stderr,flush=True)
    print(json.dumps(dict(terms=maxn,initial_digest=digest,checks=out),indent=2))
