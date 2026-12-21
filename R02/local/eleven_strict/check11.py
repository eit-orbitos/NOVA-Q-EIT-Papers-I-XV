"""Local and finite arithmetic for the strict 11-Selmer comparison.
Run python3 -I -B check11.py (standard library). No class group is assumed.
"""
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


def red11(x):
    return x.numerator * pow(x.denominator, -1, 11) % 11


def times_x(z):
    # The image of X in F_11[X] / (X^2 + 7X + 13).
    a, b = z
    return -13*b % 11, (a-7*b) % 11


def main():
    check(N == 4 * 3**2 * 5 * 7 * 11, 'bad primes')
    check(all(y**2 == x**3 + N**2 for x, y in points), 'points')
    triples = [add(P, add(P, P)) for P in points]
    reduction = [list(map(red11, T)) for T in triples]
    check(reduction == [[5, 9], [1, 1], [4, 3]], 'triples modulo 11')
    check(all(y and (y*y-x**3) % 11 == 0 for x, y in reduction), 'smooth')
    row = [x * pow(3*y, -1, 11) % 11 for x, y in reduction]
    check(row == [1, 4, 9], 'normalized localization')
    kernel = [[-4, 1, 0], [-9, 0, 1]]
    check(all(sum(x*y for x, y in zip(row, k)) % 11 == 0 for k in kernel), 'kernel')
    good_count = 1 + sum((y*y-x**3-(N//11)**2) % 11 == 0
                         for x in range(11) for y in range(11))
    check(good_count == 12, 'good model over the cubic extension')

    diagonal = {}
    for i, q in enumerate([16631, 51941, 7457]):
        check(prime(q) and (6*N*11) % q and q % 3 == 2 and (q+1) % 11 == 0, 'auxiliary prime')
        vals = [multiple((q+1)//11, P, q) for P in points]
        check([j for j, P in enumerate(vals) if P is not None] == [i], 'diagonal')
        check(multiple(11, vals[i], q) is None, 'order eleven')
        diagonal[str(q)] = vals

    count13 = 1 + sum((y*y - x**3 - N*N) % 13 == 0 for x in range(13) for y in range(13))
    check(14 - count13 == -7, 'trace')
    check(all((i*i + 7*i + 13) % 11 for i in range(11)), 'irreducible')
    powers = [(1, 0)]
    for i in range(120):
        powers.append(times_x(powers[-1]))
    check(len(set(powers[:-1])) == 120 and powers[-1] == (1, 0), 'Cartan order')
    check(powers[11] == (4, 10) and powers[12] == (2, 0), 'trace and determinant')
    weights = [j for j in range(120)
               if tuple((a+b) % 11 for a,b in zip(powers[j], powers[11*j%120])) == (4,0)
               and powers[12*j%120] == (2,0)]
    check(weights == [1, 11], 'character selection')
    result = dict(three_P=[[str(x), str(y)] for x, y in triples], reduced_mod_11=reduction,
                  localization=row, kernel=kernel, good_count_11=good_count,
                  independence=diagonal, count_13=count13, trace_13=-7, order_13_mod_11=120,
                  trace_norm_weights=weights, class_multiplicity='UNCOMPUTED',
                  sha_11='OPEN')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
