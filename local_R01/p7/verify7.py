"""t=2, prime seven. Check an explicit unit lattice, its index at 7 and the
class-number quotient by interval arithmetic. No large-field bnf input.
Run with Python 3.12, cypari 2.5.7, python-flint 0.9.0.
"""
from fractions import Fraction
from math import isqrt
from pathlib import Path
import json
from cypari import pari as p
from flint import arb, acb, arb_mat, fmpq, fmpq_poly, ctx
p.allocatemem(2**27,2**30)
ctx.prec=340
S=1250362575
D=405327628989793125
A=694645875
B=138929175
C=36018675
data=json.loads(Path(__file__).with_name("witness7.json").read_text())

def need(b,why):
    if not b: raise ValueError(why)

def horner(u,z,start=0):
    a=start
    for v in reversed(u):a=a*z+v
    return a

def rank7(rows):
    basis={}
    for orig in rows:
        v=orig.copy()
        for i in sorted(basis):
            v=[(x-v[i]*y)%7 for x,y in zip(v,basis[i])]
        if not any(v):continue
        j=next(i for i,e in enumerate(v) if e)
        basis[j]=[(x*pow(v[j],-1,7))%7 for x in v]
    return len(basis)

def saturate(U):
    rows=[]
    for q in range(43,50000,42):
        if any(q%k==0 for k in range(2,isqrt(q)+1)):continue
        if any(Fraction(t).denominator%q==0 for v in U for t in v):continue
        u=[[Fraction(t).numerator*pow(Fraction(t).denominator,-1,q)%q for t in v] for v in U]
        mu=next(z for z in range(2,q) if pow(z,7,q)==1)
        symbols={pow(mu,i,q):i for i in range(7)}
        for z in range(q):
            if (pow(z,12,q)-S*pow(z,6,q)+D)%q:continue
            if (6*pow(z,5,q)*(2*pow(z,6,q)-S))%q==0:continue
            row=[symbols[pow(horner(v,z),(q-1)//7,q)] for v in u]
            if rank7(rows+[row])>len(rows):
                rows.append(row)
                print('unit pivot',q,z,mu,row)
            if len(rows)==5:return
    raise ValueError("unit rank lower than five")

def units(r,disc):
    U=data[str(r)]
    f=f'x^{2*r}-{S}*x^{r}+{D}'
    p('g='+f+';K=nfinit(g)')
    need(int(p('K.disc'))==disc and list(p('K.sign'))==[0,r],'field data')
    need(int(p('nfrootsof1(K)[1]'))==6,'torsion units')
    need(len(U)==r-1,'unit count')
    def expr(v):return 'Mod('+ '+'.join(f'({t})*x^{i}' for i,t in enumerate(v))+',g)'
    p('U=['+','.join(expr(v) for v in U)+']')
    need(int(p('vecmin(vector(#U,i,denominator(nfalgtobasis(K,U[i]))==1 && abs(nfeltnorm(K,U[i]))==1))'))==1,'units')
    if r==2:
        p('J=bnfinit(K,1)')
        need(int(p('bnfcertify(J)'))==int(p('J.no'))==1,'small class number')
        need(abs(int(p('bnfisunit(J,U[1])[1]')))==1,'small regulator')
    else:saturate(U)
    roots=fmpq_poly([D]+[0]*(r-1)+[-S]+[0]*(r-1)+[1]).complex_roots()
    pos=[z for z,m in roots if m==1 and z.imag>0]
    need(len(pos)==r,'embeddings')
    u=[[fmpq(t) for t in v] for v in U]
    mat=[[2*abs(horner(v,z)).log() for v in u] for z in pos[:-1]]
    R=abs(arb_mat(mat).det())
    need(R>0,'independent units')
    print('degree',2*r,'D',disc,'regulator of listed units',R.str(32))
    return R

def eisenstein_product(u,v,q):
    a,b=u;c,d=v
    return ((a*c-b*d)%q,(a*d+b*c-b*d)%q)
def power(u,n,q):
    v=(1,0)
    while n:
        if n%2:v=eisenstein_product(v,u,q)
        u=eisenstein_product(u,u,q);n//=2
    return v
def symbols(q):
    # z=exp(pi*i/3)=-w^2=1+w in the Eisenstein basis, w^2+w+1=0.
    if q==2:return [5]
    if q%3==2:
        roots=[power((1,1),i,q) for i in range(6)]
        return [roots.index(power((A%q,B%q),(q*q-1)//6,q))]
    for t in range(2,q):
        w=pow(t,(q-1)//3,q)
        if w!=1:break
    out=[]
    for w0 in [w,w*w%q]:
        roots=[pow(1+w0,i,q) for i in range(6)]
        out.append(roots.index(pow(A+B*w0,(q-1)//6,q)))
    return out

def series(N):
    sieve=list(range(N+1))
    for q in range(2,isqrt(N)+1):
        if sieve[q]==q:
            for j in range(q*q,N+1,q):sieve[j]=q
    vals={1:[0]}
    cache={}
    for n in range(2,N+1):
        q=sieve[n]
        if q in (3,5,7,11):continue
        v=0;m=n
        while m%q==0:m//=q;v+=1
        if m not in vals or (q%3==2 and v%2):continue
        if q not in cache:cache[q]=symbols(q)
        t=cache[q]
        powers=[v//2*t[0]] if len(t)==1 else [i*t[0]+(v-i)*t[1] for i in range(v+1)]
        vals[n]=[(i+j)%6 for i in powers for j in vals[m]]
    return vals

def Lterm(N):
    c=2*arb.pi()/arb(C).sqrt()
    a=[arb(0) for _ in range(6)];b=a[:];theta=a[:]
    for n,terms in series(N).items():
        x=n*c;e=(-x).exp();v=e/n;w=c*x.expint(1)
        for t in terms:
            a[t]+=v;b[t]+=w;theta[t]+=e
    u=(-c).exp()
    tail=u**(N+1)*(N+1-N*u)/(1-u)**2
    need(tail<arb('1e-68'),'tail')
    print('tail majorant',tail.str(12))
    roots=[(acb(j)/3).exp_pi_i() for j in range(6)]
    def val(vec,k):
        R=arb(0,tail)
        return sum(x*roots[(i*k)%6] for i,x in enumerate(vec))+acb(R,R)
    product=arb(1)
    for k in [1,2]:
        t=val(theta,k)
        need(abs(t)>0,'root number')
        eps=t/t.conjugate()
        L=val(a,k)+eps*val(b,k).conjugate()
        product*=abs(L)**2
        print("character",k,"L(1)",L.str(24))
    return product

def main():
    need(2*A-B==S and A*A-A*B+B*B==D,'b')
    p('F=ellinit([0,13860^2]); FF=x^6-109771200*x^3+84348014446080000')
    need(p('elldivpol(F,7)%FF')==0,'seventh polynomial')
    need(p('subst(factor(polresultant(FF,x^3+13860^2-y^2*x^2,x))[1,1],y,x)')==p(f'x^12-{S}*x^6+{D}'),'torsion field')
    need(int(p(f'polisirreducible(x^12-{S}*x^6+{D})'))==1,'irreducible')
    need(int(p(f'nfdisc(x^6-{S}*x^3+{D})'))==-3*C**2,'middle conductor')
    need(int(p(f'idealprimedec(nfinit(x^4-{S}*x^2+{D}),2)[1].f'))==4,'inert at 2')
    ctx.prec=800
    R4=units(2,189)
    R12=units(6,189*C**4)
    ctx.prec=340
    prod=Lterm(190000)
    print('residue quotient',prod.str(48))
    ratio=prod*C**2*R4/((2*arb.pi())**4*R12)
    print('class number / unit index',ratio)
    need(abs(ratio-1323)<arb('1e-55'),'class-number ratio')
    need(R12<10**9,'regulator')
    # Six arguments in eight bins. The proof gives R_K >= (4e-8)^5.
    need((arb(8**6)/10**7).exp()-1+arb.pi()/4 < 1,'angle bound')
    need(arb(10)**9/arb('4e-8')**5<arb('1e46'),'unit index bound')
    need(1323%49==0 and 1323%343!=0,'7-part')
    print('PASS: v7(h_K)=2 using the theorems in the accompanying proof.')
if __name__=='__main__':main()
