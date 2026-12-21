"""Local and residual arithmetic for the specialization at primes 17 and 19."""
import json
from fractions import Fraction as Q
from math import isqrt

N = 13860
points = [(-495, 8415), (-440, 10340), (-360, 12060)]


def check(ok, where):
    if not ok:
        raise ValueError(where)


def prime(q):
    return q > 1 and all(q % d for d in range(2, isqrt(q) + 1))


def add(P, T, q=0):
    if P is None:
        return T
    if T is None:
        return P
    x, y = P
    u, v = T
    reduce = (lambda z: z % q) if q else (lambda z: z)
    if x == u:
        if not reduce(y + v):
            return None
        a, b = 3 * x * x, 2 * y
    else:
        a, b = v - y, u - x
    slope = reduce(a * pow(b, -1, q)) if q else Q(a, b)
    X = reduce(slope * slope - x - u)
    Y = reduce(slope * (x - X) - y)
    check(reduce(Y**2 - X**3 - N**2) == 0, 'addition')
    return (X, Y)


def multiple(n, P, q):
    R = None
    T = tuple(c % q for c in P)
    while n:
        if n % 2:
            R = add(R, T, q)
        T = add(T, T, q)
        n //= 2
    return R


def trace(q):
    return q-sum((y*y-x**3-N*N) % q == 0 for x in range(q) for y in range(q))


def order(a, p):
    return next(i for i in range(1, p) if pow(a, i, p) == 1)


def local(p, a, row, qs):
    check(trace(p) == a and (6*N) % p, 'good reduction and trace')
    n = p+1-a
    check(n % p, 'nonanomalous')
    raw = []
    for P in points:
        T = None
        for _ in range(n):
            T = add(T, P)
        z = -T[0]/T[1]/p
        check(z.denominator % p, 'formal kernel')
        raw.append(z.numerator * pow(z.denominator, -1, p) % p)
    check([r*pow(n, -1, p) % p for r in raw] == row, 'formal row')
    diagonal = {}
    for i, q in enumerate(qs):
        check(prime(q) and (6*N*p) % q and q % 3 == 2 and (q+1) % p == 0, 'auxiliary prime')
        vals = [multiple((q+1)//p, P, q) for P in points]
        check([j for j, P in enumerate(vals) if P is not None] == [i], 'diagonal')
        check(multiple(p, vals[i], q) is None, 'order')
        diagonal[str(q)] = vals
    return dict(count=n, trace=a, raw=raw, normalized=row, independence=diagonal)


def main():
    check(all(y*y == x**3 + N*N for x, y in points), 'points')
    a = local(17, 0, [3, 6, 1], [15809, 78233, 42737])
    b = local(19, -7, [9, 3, 2], [42407, 6269, 98837])
    check(prime(31) and trace(31) == -7, 'Frobenius at 31')
    check(all((x*x+7*x+31) % 17 for x in range(17)), 'irreducibility')
    powers = [(1, 0)]
    for _ in range(288):
        x, y = powers[-1]
        powers.append((-31*y % 17, (x-7*y) % 17))
    check(len(set(powers[:-1])) == 288 and powers[-1] == (1, 0), 'order 288')
    check(powers[17] == (10,16) and powers[18] == (14,0), 'trace and norm')
    a.update(count_31=39, trace_31=-7, order=288)
    check(prime(163) and trace(163) == 8, 'Frobenius at 163')
    check((104**2+104+1) % 163 == 0 and (11+14*104) % 163 == 0 and (-3-14*104) % 163, 'orientation')
    check(11**2-11*14+14**2 == 163 and 22-14 == 8, 'CM norm and trace')
    for w, e in ((7,14), (11,13)):
        check((w*w+w+1) % 19 == 0 and (11+14*w) % 19 == e, 'CM eigenvalue')
        check(order(e, 19) == 18 and (e*e-8*e+163) % 19 == 0, 'primitive')
    check(order(163, 19) == 3, 'cyclotomic')
    b.update(count_163=156, trace_163=8, eigenvalues=[14,13], orders=[18,18], cyclotomic_order=3)
    print(json.dumps({'17': a, '19': b}, indent=2))


if __name__ == '__main__':
    main()
