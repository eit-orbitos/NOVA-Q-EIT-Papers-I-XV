"""Numerical test of the degree m coefficient, with explicit arithmetic gates."""
import json,sys,hashlib,math,ctypes as C,csv
from pathlib import Path
from array import array
from flint import arb,acb,ctx,fmpz_poly
from cypari import pari
ctx.prec=144
assert __debug__ and array('i').itemsize==4
lib=C.CDLL('./bins.so')
lib.bins.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int64,C.c_void_p]
def prime(n):return n>1 and all(n%j for j in range(2,1+math.isqrt(n)))
def trace(l):
 if l==2:return 2-sum((y*y+a1*x*y+a3*y-x**3-a2*x*x-a4*x-a6)%2==0 for x in range(2) for y in range(2))
 squares={x*x%l for x in range(1,l)}
 disc=[(4*x**3+b2*x*x+2*b4*x+b6)%l for x in range(l)]
 return sum(0 if v==0 else (-1 if v in squares else 1) for v in disc)
def irred(p):
 for l in range(3,1000,2):
  if l==p or not prime(l) or N%l==0:continue
  t=A[l]
  if all((x*x-t*x+l)%p for x in range(p)):
   assert trace(l)==t
   return [l,t]
 raise ValueError(('no witness',p))
def symbols(p,q):
 z=(-2*arb.pi()/q/arb(N).sqrt()).exp();zz=z**q
 w=int((zz*2**55).floor().unique_fmpz());b=array('d',[0])*q
 assert lib.bins(A.buffer_info()[0],M,q,w,b.buffer_info()[0])==0
 rad=arb(M*(M+1))/2**55+arb(1)/2**39
 u=z;v=[]
 for x in b:
  v.append(arb(x,rad)*u);u*=z
 d=acb.dft(v[-1:]+v[:-1]);err=4*zz**M*z/(1-z)
 assert err<arb('0.01')
 ans={}
 for j in range(1,q):
  if j%p==0:continue
  k=(-pow(N*j,-1,q))%q
  val=4*(d[j].real+sign*d[k].real+arb(0,err))/omega
  a=val.unique_fmpz()
  assert a is not None,(i,p,q,j,val)
  ans[j]=int(a)
 assert all(ans[j]==ans[q-j] for j in ans)
 return ans
def test(p):
 t=trace(p);assert A[p]==t
 r=dict(label=row['label'],N=N,m=m,p=p,ap=t)
 if N%p==0 or t%p==1:
  return dict(r,status='NA',reason='bad reduction' if N%p==0 else 'anomalous')
 assert t==0 or t%p
 ell,al=irred(p)
 assert p!=mult and D%mult==0 and D%(mult*mult)!=0
 u=symbols(p,p);v=symbols(p,p*p)
 assert sum(u.values())==0
 assert all(sum(v[j+p*k] for k in range(p))==t*u[j] for j in u)
 co=[0]*(m+1)
 for j,b in v.items():
  h=(-((pow(j,p-1,p*p)-1)//p))%p
  for k in range(m+1):co[k]+=b*math.comb(h,k)
 co=[x*pow(4,-1,p)%p for x in co]
 assert not any(co[:-1]),(i,p,co)
 digest=hashlib.sha256(','.join(map(str,[*u.values(),*v.values()])).encode()).hexdigest()
 return dict(r,status='PASS' if co[m] else 'FAIL',reason='nonzero' if co[m] else 'inconclusive zero',ell=ell,al=al,tate=mult,residues=' '.join(map(str,co)),b=co[m],grid_sha256=digest)
i=int(sys.argv[1]);limit=int(sys.argv[2]);row=json.load(open('data/models.json'))[i]
N,m=row['N'],row['rank'];M=math.ceil(3.82*math.sqrt(N));sign=(-1)**m
A=array('i');A.frombytes((Path(sys.argv[3])/f'{i}.bin').read_bytes())
assert len(A)>M*limit**2
a1,a2,a3,a4,a6=row['ainvs'];e=pari.ellinit(row['ainvs']);D=int(e[11])
b2=a1*a1+4*a2;b4=a1*a3+2*a4;b6=a3*a3+4*a6
assert row['c4']**3%D!=0
mult=next(int(l) for l in pari.factor(abs(D))[0] if D%(int(l)**2) and row['c4']%int(l))
maz={p:irred(p) for p in [2,3,5,7,11,13,17,19,37,43,67,163]}
roots=sorted([z.real for z,t in fmpz_poly([16*b6,8*b4,b2,1]).complex_roots() if z.imag.is_zero()])
if D>0:
 a,b,c=roots;omega=4*arb.pi()/(c-a).sqrt().agm((c-b).sqrt())
else:
 a,=roots;B=b2+3*a;C0=(3*a*a+2*b2*a+8*b4).sqrt()
 omega=2*arb.pi()/C0.sqrt().agm((2*C0+B).sqrt()/2)
assert omega>0
dest=Path(sys.argv[4]);dest.mkdir(exist_ok=True)
out=[test(p) for p in range(5,limit+1) if prime(p)]
(dest/f'{i}.json').write_text(json.dumps(dict(row=row,disc=D,root_number=sign,period=str(omega),mazur=maz,results=out),indent=2)+'\n')
print(i,row['label'],[r.get('b','-') for r in out],flush=True)
