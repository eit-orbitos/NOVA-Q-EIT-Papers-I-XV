"""An exact reduction at t=2 and p=11. No class rank or Sha(11) conclusion."""
from cypari import pari as p
from hashlib import sha256
from pathlib import Path
import sys
p.allocatemem(2**27,2**30,silent=True)
def need(test):
    if not test: raise ArithmeticError("unexpected input or result")
a=13-sum((y*y-x**3-13860**2)%13==0 for x in range(13) for y in range(13))
need(a==-7 and pow((a*a-4*13)%11,5,11)==10)
need(1+sum((y*y-x**3-(13860//11)**2)%11==0 for x in range(11) for y in range(11))==12)
p('F=ellinit([0,13860^2]);q=elldivpol(F,11);g=polresultant(q,x^3+13860^2-y^2*x^2,x);g=g/content(g)')
need(int(p('poldegree(q)==60 && polisirreducible(q) && poldegree(g)==120 && polisirreducible(g)'))==1)
msg=','.join(map(str,p('Vecrev(g)')))+'\n'
path=Path(__file__).with_name('eleven_primitive.csv')
if '--write' in sys.argv:path.write_text(msg)
else:need(path.read_text()==msg)
print('a_13 = -7. Frobenius discriminant mod 11 = 8, a nonsquare.')
print('Good reduction over the cubic extension has 12 points.')
print('Degrees 60 and 120. Both polynomials are irreducible.')
print('SHA256 of the primitive resultant, coefficients in ascending order',sha256(msg.encode()).hexdigest())
print('Upper bound on class multiplicity still required. No vanishing claim.')
