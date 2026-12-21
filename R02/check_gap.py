"""Paper XVII, Section 7, quantitative proposition. A finite test on synthetic rational inputs.
The proof in the manuscript covers arbitrary M. Requires python-flint.
"""
from fractions import Fraction as F
from flint import arb,ctx
ctx.prec=180

def check(ok,msg):
    if not ok:
        raise ArithmeticError(msg)

def toarb(x):
    return arb(x.numerator)/x.denominator

def value(P,q):
    avg=sum(toarb(p)*(-(toarb(x).log()**2)).exp() for p,x in zip(P,q))
    return -avg.log()

P=(F(1,8),F(2,8),F(5,8))
check(sum(P)==1 and value(P,[F(1)]*3).is_zero(),"identity")
for m in (2,3,5,10,25,100,500):
    ratio=F(m,m-1)
    candidates={F(i,j) for i in range(1,m+1) for j in range(1,i)}
    check(min(candidates)==ratio,"height gap")
    gap=toarb(ratio).log()
    threshold=-(1-toarb(min(P))*(1-(-gap**2).exp())).log()
    equal=value(P,[ratio,F(1),F(1)])
    larger=value(P,[F(1),1/ratio,F(1)])
    check(threshold>0 and equal.overlaps(threshold) and larger>threshold,"weighted gap")
    print("M",m,"gap ratio",ratio,"bound tau=1",threshold.str(16))
print("PASS: rational gap, interval consistency at equality, strict larger case")
