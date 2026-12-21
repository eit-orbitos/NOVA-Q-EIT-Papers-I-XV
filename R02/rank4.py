"""Two independent bounds for 234446.a1. See rank4.md. No BSD input is used."""
from fractions import Fraction as F
from math import isqrt
import json

P = 117223
N = 2 * P
B, J, Q, K = 400, 166, 10**20, 16
M = 1 << K
R = F(21, 20)


def check(ok, label):
    if not ok:
        raise ArithmeticError(label)


def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def eq(x, y):
    return y**2 + x*y - x**3 + x**2 + 79*x - 289


def four_f(x):
    return 4*x**3 - 3*x**2 - 316*x + 1156


def local_data():
    b2, b4, b6 = 1 - 4, -2*79, 4*289
    c4 = b2*b2 - 24*b4
    c6 = -b2**3 + 36*b2*b4 - 216*b6
    check(is_prime(P) and c4**3 - c6**2 == 1728 * 4 * P, "discriminant")
    ap = {}
    for p, x, y in [(2, 0, 1), (P, 7592, 113427)]:
        check(c4 % p != 0, "multiplicative reduction")
        check(eq(x, y) % p == (y - 3*x*x + 2*x + 79) % p == (2*y + x) % p == 0,
              "singular point")
        slopes = [z for z in range(p) if (z*z + z + 1 - 3*x) % p == 0]
        check(slopes == ([] if p == 2 else [16587, 100635]), "tangent slopes")
        check([z for z in range(p) if (3801*z*z+3801*z-57201)%p==0] == slopes, "splitting convention")
        ap[p] = 1 if slopes else -1
    sign = (-1) * (-ap[2]) * (-ap[P])
    check(sign == 1, "functional equation")
    return ap, sign


def mod_two():
    points = [(6, -1), (4, 3), (5, -2), (8, 7)]
    check(all(eq(*pt) == 0 for pt in points), "rational points")
    check(all(four_f(x) % 3 != 0 for x in range(3)), "no rational 2-torsion")
    matrix = []
    for p, a in [(23, 19), (29, 1), (13, 7), (59, 36)]:
        check(is_prime(p) and N % p and four_f(a) % p == 0, "descent root")
        squares = {z*z % p for z in range(p)}
        row = []
        for x, _ in points:
            check((x-a) % p != 0, "exceptional argument")
            row.append(int((x-a) % p not in squares))
        matrix.append(row)
    check(matrix == [[int(i == j) for i in range(4)] for j in range(4)], "identity")
    return matrix


def coefficients(bad):
    a = [0, 1]
    for n in range(2, B+1):
        p = next(d for d in range(2, n+1) if n % d == 0)
        if p < n:
            corr = p*a[n//(p*p)] if p not in bad and n % (p*p) == 0 else 0
            a.append(a[p]*a[n//p] - corr)
        elif p in bad:
            a.append(bad[p])
        else:
            sq = {x*x % p for x in range(p)}
            values = [four_f(x) % p for x in range(p)]
            a.append(sum(0 if y == 0 else (-1 if y in sq else 1) for y in values))
    return a[1:]


def ceil(x):
    return -(-x // 1)


def integral_lower(a):
    # The only transcendental constant used here is bounded by 3.14 < pi < 22/7.
    low, high = F(129, 10000), F(13, 1000)
    check(F(1, 80) < low and N*low**2 < (2*F(314, 100))**2
          and (2*F(22, 7))**2 < N*high**2, "lambda")
    check(R**J > 3200, "integration cutoff")
    s = 0
    for j in range(J):
        t = R**j
        # Exp(-lambda*u) on [t,R*t]. Fixed-point scale Q with outward rounding.
        lo = (Q*(1-high*t*R/M)) // 1
        hi = ceil(Q/(1+low*t/M))
        check(0 <= lo <= hi <= Q, "initial interval")
        for _ in range(K):
            lo, hi = lo*lo//Q, (hi*hi+Q-1)//Q
        l = h = Q
        width = Q*t/20
        w, v = (width//1)*j**4, ceil(width)*(j+1)**4
        for c in a:
            l, h = l*lo//Q, (h*hi+Q-1)//Q
            s += c*(w*l if c > 0 else v*h)
    denom = 21**4 * Q**2
    check(s > 3008*denom, "truncated integral")
    # Bounds for the two omitted regions derived in rank4.md.
    check((4/F(27, 10))**4 < 5 and F(27, 10)**5 > 100, "elementary bounds")
    check(10*F(1, 100)*(80+F(6400, 401))*81 < 778, "series tail")
    check(10*F(3200*80+6400, 100**8 - 1) < 1, "integral tail")
    return s, s//denom


def main():
    ap, sign = local_data()
    matrix = mod_two()
    s, lower = integral_lower(coefficients(ap))
    print(json.dumps({
        "curve": "234446.a1", "conductor": N, "bad_ap": ap, "root_number": sign,
        "mod2_matrix": matrix, "mordell_weil_rank_at_least": 4,
        "lower_sum_numerator": s, "truncated_integral_strictly_above": lower,
        "total_tail_strictly_below": 779,
        "completed_fourth_derivative_strictly_above": 2*(lower-779),
        "analytic_order_at_most": 4,
        "rank_equality_used": False, "second_derivative_vanishing_proved_here": False,
    }, indent=2))


if __name__ == "__main__":
    main()
