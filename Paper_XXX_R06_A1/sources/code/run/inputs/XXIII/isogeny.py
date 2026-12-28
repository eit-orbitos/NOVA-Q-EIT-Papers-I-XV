"""A self-contained rational-map and canonical-height separation witness."""
from pathlib import Path
from fractions import Fraction as Q
import sympy as s,itertools,json,math
from flint import arb,ctx,fmpq
ctx.prec=512
rows=[r for r in json.load(open('inputs/marks.json'))['models'] if '500938' in r['id']]
X=s.Symbol('X')
def params(row):
 a,b,c,d,e=row['coefficients']
 assert [a,b,c]==[1,1,1]
 return (d+Q(1,2)-Q(25,48),e+Q(1,4)-5*(d+Q(1,2))/12+Q(125,864))
A,B=params(rows[0]); C,D=params(rows[1]);r=Q(41,12)
def pts(row):
 for x,y in row['supplied_points']:
  x,y=Q(x),Q(y)
  yield (x+Q(5,12),y+(x+1)/2)
P,T=map(lambda a:list(pts(a)),rows)
for a,b,L in [(A,B,P),(C,D,T)]:
 assert 4*a**3+27*b**2 and all(y*y==x**3+a*x+b for x,y in L)
f=X**3+A*X+B; g=X**3+C*X+D
R=X-164/(X-r)+656/(X-r)**2
assert s.cancel(f*R.diff(X)**2-g.subs(X,R))==0
assert s.cancel(f*R.diff(X)**2-(g+1).subs(X,R))!=0
def image(p):
 x,y=p
 return Q(R.subs(X,x)),Q(R.diff(X).subs(X,x))*y
def add(p,q,a):
 if p is None:return q
 if q is None:return p
 (x,y),(u,v)=p,q
 if x==u and y==-v:return None
 m=(v-y)/(u-x) if u!=x else (3*x*x+a)/(2*y)
 w=m*m-x-u
 return w,m*(x-w)-y
def lc(v):
 h=None
 for c,(x,y) in zip(v,T):
  for _ in range(abs(c)):h=add(h,(x,y if c>0 else -y),C)
 return h
U=[]
for p in P:
 q=image(p)
 U.append(next(v for v in itertools.product(range(-2,3),repeat=3) if lc(v)==q))
assert abs(s.Matrix(U).det())==1
print('A B C D',A,B,C,D,'row coefficients',U,s.Matrix(U).det())
# Work in the short x-coordinate. Clear a single denominator on the quartics.
F=X**4-2*A*X**2-8*B*X+A*A
L=math.lcm(*(int(s.denom(v)) for poly in (F,4*f) for v in s.Poly(poly,X).all_coeffs()))
polys=[s.Poly(poly*L,X,domain=s.ZZ) for poly in (F,4*f)]
M=s.Matrix([[p.nth(i-j) if i>=j else 0 for p in polys for j in range(4)] for i in range(8)])
H=abs(int(M.det()));sol=M.inv()*H
K=max(H,*[sum(abs(int(x)) for x in p.all_coeffs()) for p in polys])
assert H>0
witness={}
for i in [0,7]:
 c=list(map(int,sol[:,i]))
 assert M*s.Matrix(c)==s.eye(8)[:,i]*H
 K=max(K,sum(map(abs,c)));witness[i]=c
print('F,G,L,H,K',*polys,L,H,K)
def ball(x):return arb(fmpq(str(x)))
def step(x):
 u,v=x.numerator,x.denominator
 def ev(p):return sum(int(p.nth(j))*u**j*v**(4-j) for j in range(5))
 return Q(*map(ev,polys))
d=8
rad=arb(K).log()/(3*4**d)
bits=40;scale=2**bits
def height(p):
 x=p[0]
 for _ in range(d):x=step(x)
 h=arb(max(abs(x.numerator),x.denominator)).log()/4**d
 return (Q(int(((h-rad)*scale).floor().unique_fmpz()),scale),Q(int(((h+rad)*scale).ceil().unique_fmpz()),scale))
diag=[height(p) for p in P]
lo=s.zeros(3);hi=s.zeros(3)
for i in range(3):
 lo[i,i],hi[i,i]=diag[i]
 for j in range(i):
  a,b=height(add(P[i],P[j],A))
  lo[j,i]=lo[i,j]=(a-diag[i][1]-diag[j][1])/2
  hi[j,i]=hi[i,j]=(b-diag[i][0]-diag[j][0])/2
mid=(lo+hi)/2;rho=max(sum(v for v in row) for row in ((hi-lo)/2).tolist())
minor=[]
for j in range(1,4):minor.append((mid-s.eye(3)*(rho+s.Rational(1,4)))[:j,:j].det())
print('radius',rad.str(9),'mid',mid.evalf(9),'rho',float(rho),'shift minors',list(map(float,minor)))
assert min(minor)>0
def lower(v):
 col=s.Matrix(v);return (col.T*(mid-s.eye(3)*rho)*col)[0]
vs=[v for v in itertools.product(range(-2,3),repeat=3) if 0<sum(x*x for x in v)<=6]
assert min(map(lower,vs))>1
for d0 in range(3):
 assert all(lower(v)>diag[d0][1] for v in vs if any(v[j] and diag[j][0]>=diag[d0][0] for j in range(3)) and v not in [tuple(sign*int(i==d0) for i in range(3)) for sign in [1,-1]])
assert max(b for a,b in diag)<s.Rational(8,5)
assert 8**20<500938*5**20 and 500938<2**20
print('vectors',len(vs),'min',float(min(map(lower,vs))),'diag',[[float(t) for t in p] for p in diag])
def convert(m):return [[str(x) for x in row] for row in m.tolist()]
Path('data/isogeny.json').write_text(json.dumps(dict(rows=U,H=H,L=L,K=K,certificates=witness,depth=d,lo=convert(lo),hi=convert(hi),rho=str(rho),minors=list(map(str,minor)),vectors=len(vs),minimum=str(min(map(lower,vs)))),indent=1)+'\n')
