"""Rigorous Mellin quadrature for ordinary L''(234446.a1,1), no BSD assumption.

Let b=2*pi/sqrt(N) and F(z)=exp(z)*sum_{n>=1} a_n exp(-b*n*exp(z)).
Modularity and root number +1 imply F(-z)=F(z) on |Im z|<pi/2.
The completed Lambda(1+w)=int_R F(u)*exp(w*u) du. Its first derivative
vanishes exactly by evenness. Bound its zeroth and second derivatives by
the trapezoidal rule on the whole line, including the following errors.

1. On |Im z|<=1, Re z=u>=0, put x=b*exp(u)*cos(Im z)>exp(u)/160.
   Hasse gives |a_n|<=d(n)*sqrt(n)<=2n, so
   |F(z)|<=exp(u)*2*exp(-x)/(1-exp(-x))^2<=2*160^2*exp(-u)
   by 2*sinh(x/2)>=x. Evenness gives the bound with |u| everywhere.
   Both F and z^2 F have horizontal L1 norm <=20*160^2 since
   int_0^infty exp(-u)*(1+u)^2 du=5. The infinite trapezoidal error
   is <=2*20*160^2/(exp(2*pi/h)-1). Indeed shift each nonzero Fourier
   mode by +/-i and sum the geometric series in the Poisson formula.
2. For u>=U, exp(-b*exp(u))<1/2. Thus |u^k F(u)| for k=0,2 is bounded by
   8*exp(2*u-exp(u)/80), using u^2<=exp(u). By convexity exp(u)/80
   >= A*(1+u-U) for A=exp(U)/80. Sum both omitted grid tails geometrically.
3. For 0<=u<=U use q=exp(-1/80). The omitted Fourier terms contribute
   <= 2*q^(m+1)*((m+1)/(1-q)+q/(1-q)^2) before multiplication by
   exp(u)*u^k, bounded by exp(U)*U^2. Total grid weight is 2*U+h.
The reciprocal completion factor is expanded in Arb through degree two,
retaining the full central-value error. All numerical operations on
transcendentals and power series use outward-rounded real balls.
"""
import sys
import cypari
import flint
from flint import arb, arb_poly, arb_series, ctx
from cypari import pari


def require(test, msg):
    if not test:
        raise ArithmeticError(msg)


def main():
    ctx.prec = 1024
    ctx.cap = 3
    N, m, U, H = 234446, 45000, 11, 88
    h, J = arb(1)/H, U*H
    print("Python", sys.version.split()[0], "python-flint", flint.__version__,
          "cypari", cypari.__version__, "PARI", pari("version()"))
    print("curve=234446.a1 bits=", ctx.prec, " h=1/", H, " J=", J, " m=", m, sep="")
    E = pari("ellinit([1,-1,0,-79,289])")
    require(int(E.ellglobalred()[0]) == N and int(E.ellrootno()) == 1, "model")
    coeffs = [0] + [int(c) for c in E.ellan(m)]
    require(len(coeffs) == m+1 and coeffs[1:6] == [1,-1,-3,1,-4], "coefficients")
    P = arb_poly(coeffs)
    b = 2*arb.pi()/arb(N).sqrt()
    require(b > arb(1)/80 and arb(1).cos() > arb(1)/2, "strip")
    eu = arb(U).exp()
    A = eu/80
    require(A > 2 and (-A).exp() < arb(1)/2, "grid tail")
    q = (-arb(1)/80).exp()
    alias = 40*160**2 / ((2*arb.pi()/h).exp()-1)
    grid = 16*h*(2*U-A).exp() / (((A-2)*h).exp()-1)
    fourier = (2*U+h)*eu*U**2*2*q**(m+1)*((m+1)/(1-q)+q/(1-q)**2)
    for label, err in (("infinite_rule",alias),("grid_tail",grid),("Fourier_tail",fourier)):
        print(label, err.str(15))
    error = arb(0, (alias+grid+fourier).upper())
    sum0, sum2 = arb(0), arb(0)
    for j in range(J+1):
        u = h*j
        t = u.exp()
        term = (1 if j == 0 else 2)*t*P((-b*t).exp())
        sum0 += term
        sum2 += term*u*u
    L0, L1, L2 = h*sum0+error, arb(0), h*sum2+error
    print("Lambda(1)", L0.str(24))
    print("Lambda'(1)", L1, "(evenness)")
    print("Lambda''(1)", L2.str(24))
    s = arb_series([1,1])
    inv = (s*b.log()).exp()/s.gamma()
    completed = arb_series([L0, L1, L2/2])
    ordinary = completed*inv
    d2 = 2*ordinary[2]
    print("L(1)", ordinary[0].str(24))
    print("L'(1)", ordinary[1].str(24))
    print("L''(1)", d2.str(24))
    print("absolute upper endpoint", abs(d2).upper().str(20))
    require(abs(d2) < arb("6.74181e-59"), "target enclosure")
    require(abs(d2) < arb("1e-220"), "stronger enclosure")
    require(abs(d2) < arb("1.03e-230"), "published upper bound")
    print("PASS |L''(E,1)| < 1e-220 < 6.74181e-59")
    print("No exact second-derivative vanishing is inferred from this interval.")


if __name__ == "__main__":
    main()
