"""Exact finite inputs for the local argument at 5 and 7. Python 3.11+."""
from math import isqrt, prod
D=13860
def check(test,why):
    if not test: raise ArithmeticError(why)
def prime(q):
    return q>=2 and all(q%i for i in range(2,isqrt(q)+1))
def count(p,d):
    return 1+sum((y*y-x**3-d*d)%p==0 for x in range(p) for y in range(p))
points=[(-495,8415),(-440,10340),(-360,12060)]
check(D==4*9*5*7*11 and all(y*y==x**3+D**2 for x,y in points),"curve")
check(D%4==0 and (D//4)%2==1 and D%23!=0,"integral model")
check(1+sum((y*y+3465*y-x**3)%2==0 for x in range(2) for y in range(2))==3,"trace at two")
rows=[]
for q,b in [(23,10),(29,20),(41,16)]:
    check(prime(q) and (b**3+D*D)%q==0 and 3*b*b%q,"simple root")
    vals=[pow(x-b,(q-1)//2,q) for x,y in points]
    check(set(vals)<={1,q-1},"unit")
    rows.append(''.join('1' if x==q-1 else '0' for x in vals))
check(rows==['011','001','101'],"independent columns")
check(all(any((int(row,2)&j).bit_count()%2 for row in rows) for j in range(1,8)),"rank")
print('independence',rows)
for p in (5,7):
    check(D%p==0 and (D//p)%p!=0 and 3<p-1,"ramification")
    check(all((x*x+2)%p for x in range(p)),"irreducible at 2")
    n=count(p,D//p)
    check(n%p!=0,"no local torsion on good extension")
    print('p',p,'residue order over cubic extension',n,'formal torsion excluded by e=3<p-1')
print('PASS. Finite data for the strict local bound.')
