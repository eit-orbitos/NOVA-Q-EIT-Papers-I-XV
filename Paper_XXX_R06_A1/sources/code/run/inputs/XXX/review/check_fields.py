"""Check the torus velocity algebra and phase controls independently of the driver."""
from pathlib import Path
import json,sys,hashlib
from fractions import Fraction as Q
import sympy as s
if not __debug__: raise SystemExit("Assertions required")
here=Path(__file__).resolve().parent
x,y,z=s.symbols('x y z',real=True)
t=s.symbols('t',nonnegative=True)
g=s.symbols('g',positive=True)
coords=x,y,z
v=g/(4*s.pi**2)
u=s.exp(-g*t)*s.sin(2*s.pi*y)
def mean(expr):
    return s.simplify(s.integrate(expr,(x,0,1),(y,0,1),(z,0,1)))
def period(expr,normal):
    return s.simplify(s.integrate(expr,*[(a,0,1) for a in coords if a!=normal]))
def row(sign):
    U=s.Matrix([u,0,sign])
    J=U.jacobian(coords)
    lap=s.Matrix([sum(s.diff(a,c,2) for c in coords) for a in U])
    residual=(s.diff(U,t)+J*U-v*lap).applyfunc(s.simplify)
    assert residual==s.zeros(3,1) and J.trace()==0 and J*U==s.zeros(3,1)
    W=s.Matrix([J[2,1]-J[1,2],J[0,2]-J[2,0],J[1,0]-J[0,1]])
    energy=mean(U.dot(U)/2)
    omega=mean(W.dot(W)/2)
    decay=s.simplify(-s.diff(energy,t))
    Eref=s.Rational(1,2)+s.exp(-2*g*t)/4
    assert energy==Eref and omega==s.pi**2*s.exp(-2*g*t)
    assert s.simplify(decay-2*v*omega)==0
    flux=[period(a,c) for a,c in zip(U,coords)]
    assert flux==[0,0,sign]
    # Lift of the particle flow on the universal cover.
    phi=s.Matrix([x+(1-s.exp(-g*t))*s.sin(2*s.pi*y)/g,y,z+sign*t])
    assert phi.jacobian(coords).det()==1 and s.diff(phi,t)==U
    assert phi.subs(t,0)==s.Matrix(coords)
    return dict(sign=sign,bit=(sign+1)//2,periods=list(map(int,flux)),divergence=0,
                momentum_residual=[0,0,0],convection=[0,0,0],viscosity=str(v),
                kinetic_energy=str(energy),half_mean_squared_curl=str(omega),
                energy_loss_rate=str(decay),flow_determinant=1)
C=[row(sign) for sign in (-1,1)]
assert C[0]['kinetic_energy']==C[1]['kinetic_energy']
assert C[0]['periods']!=C[1]['periods']
def product(a,b):
    return [[sum(v*w for v,w in zip(r,c)) for c in zip(*b)] for r in a]
def tr(a):return a[0][0]+a[1][1]
Z=[[1,0],[0,-1]]
def initial(sign):return [[Q(1,2),Q(sign,2)],[Q(sign,2),Q(1,2)]]
P=initial(1)
def flip(A,q):
    B=product(product(Z,A),Z)
    return [[(1-q)*x+q*y for x,y in zip(a,b)] for a,b in zip(A,B)]
path=here.parent/'data/phase.json'
phase= json.loads(path.read_text())
assert [Q(r[0]) for r in phase]==[0,Q(1,8),Q(1,4),Q(1,2),1]
for r in phase:
    q,k,pur,a,b=map(Q,r)
    for sign in (-1,1):
        rho=flip(initial(sign),q)
        assert tr(rho)==1 and rho[0][0]==rho[1][1]==Q(1,2)
        assert rho[0][1]==rho[1][0]==sign*k/2
        assert rho[0][0]*rho[1][1]-rho[1][0]*rho[0][1]>=0
        assert tr(product(rho,rho))==pur
        assert tr(product(P,rho))==(a if sign==1 else b)
    assert (a==b)==(q==Q(1,2))
print(json.dumps(dict(status='PASS_SCOPED',python=sys.version.split()[0],sympy=s.__version__,
    sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    phase_input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    fields=C,phase_probabilities=5,phase_density_matrices=10,
    scope='Symbolic unit-period shear and two-by-two phase-flip control. No inference about physical coupling.'),indent=2))
