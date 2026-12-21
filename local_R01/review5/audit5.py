"""Cross-check theta5.py inputs by a second computation. See CHECK.md."""
import sys
import hashlib
from pathlib import Path
from collections import Counter
from math import gcd, isqrt
from cypari import pari as pari

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import theta5

def mul(a,b):
    x,y=divmod(a,5)
    z,w=divmod(b,5)
    return 5*((x*w+y*z)%5)+(2*x*z+w*y)%5

def conj(a):
    x,y=divmod(a,5)
    return 5*((-x)%5)+y

def norm(a):
    return mul(a,conj(a))

def tr(a):
    return 2*(a%5)%5

one=1
g=7   # 2 + v where v^2 = 2
powg=[one]
for _ in range(23):powg.append(mul(powg[-1],g))
check(set(powg)==set(range(1,25)) and mul(powg[-1],g)==one, "generator")
raw=Path(sys.argv[2]).read_bytes()
traces={int(q):int(t) for q,t in (s.split() for s in raw.decode().splitlines())}
print('SHA256, direct split-prime trace file:',hashlib.sha256(raw).hexdigest())
print('Direct traces:',len(traces))
L=theta5.lim
check(L==240000,'cutoff')
spf=list(range(L+1))
for p in range(2,isqrt(L)+1):
    if spf[p]==p:
        for m in range(p*p,L+1,p):spf[m]=min(spf[m],p)
check(set(traces)=={p for p in range(2,L+1) if spf[p]==p and p%3==1 and p!=7},'coverage')
alpha={}
pari('E_check=ellinit([0,13860^2])')
for p,t in traces.items():
    check(int(pari(f'ellap(E_check,{p})'))==t,f'trace at {p}')
    eigen=next(a for a in range(1,25) if norm(a)==p%5 and tr(a)==t%5)
    alpha[p]=(eigen,conj(eigen))
print('All direct traces agree with PARI.')
# Work in the integral group ring of F_25^*. For each good prime use the
# recurrence of the reciprocal characteristic polynomial in that ring.
def bump(A,B):
    C=Counter()
    for a,u in A.items():
        for b,v in B.items():C[mul(a,b)]+=u*v
    return C
def add(A,B,s=1):
    C=A.copy()
    for b,v in B.items():C[b]+=s*v
    return C
identity=Counter([one])
powers={}
for p in range(2,L+1):
    if spf[p]!=p or p in (3,5,7,11):continue
    if p%3==1:
        A=Counter(alpha[p])
        B=Counter([p%5])
        sign=-1
    else:
        A=Counter()
        B=Counter([(-p)%5])
        sign=1
    powers[p]=A
    last,current=identity,A
    m=p*p
    while m<=L:
        last,current=current,add(bump(A,current),bump(B,last),sign)
        powers[m]=current
        m*=p
check(theta5.N==3**5*5**2*7**2*11**2,'conductor')
orig=theta5.eigenvalues()
validated={1:identity}
for n in range(2,L+1):
    if gcd(n,theta5.N)!=1:continue
    p=spf[n]
    m=n
    while m%p==0:m//=p
    if m not in validated:continue
    C=bump(validated[m],powers[n//m])
    if +C:validated[n]=+C
check(set(orig)==set(validated),'support')
for n, v in orig.items():
    check(Counter(powg[a] for a in v)==validated[n],f'coefficient {n}')
print('All',L,'coefficient multisets agree, including',len(orig),'nonempty terms.')
