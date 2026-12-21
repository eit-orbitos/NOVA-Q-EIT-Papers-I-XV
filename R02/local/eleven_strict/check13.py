"""Local arithmetic for the split prime 13, using adjacent check11.py."""
from pathlib import Path
from runpy import run_path
import json
src = run_path(str(Path(__file__).with_name("check11.py")))
N, points, check, prime, add, multiple = [src[k] for k in ("N", "points", "check", "prime", "add", "multiple")]


def trace(q):
    return q - sum((y*y-x**3-N**2) % q == 0 for x in range(q) for y in range(q))


def order(a):
    return next(j for j in range(1, 13) if pow(a, j, 13) == 1)


def main():
    check(all(y*y == x**3+N*N for x, y in points), 'rational points')
    check(trace(13) == -7 and trace(61) == -13, 'traces')
    check(all((i*i+2) % 13 for i in range(13)), 'inert trace polynomial')
    check((13**2+13+1) % 61 == 0 and (-4+5*13) % 61 == 0 and (-9-5*13) % 61, 'CM prime at 61')
    check(order(61) == 3, 'cyclotomic character')
    eigenvalues = []
    for w in (3, 9):
        x = (-4+5*w) % 13
        check((w*w+w+1) % 13 == 0 and (x*x+13*x+61) % 13 == 0 and order(x) == 12, 'eigenvalue')
        eigenvalues.append(x)
    check(eigenvalues == [11, 2], 'orientation')
    row = []
    for P in points:
        T = None
        for _ in range(21):
            T = add(T, P)
        z = -T[0]/(T[1]*13)
        check(z.denominator % 13, 'formal kernel')
        row.append(z.numerator * pow(z.denominator, -1, 13) % 13)
    check(row == [8, 7, 2], 'formal parameter')
    normalized = [x*pow(21, -1, 13) % 13 for x in row]
    check(normalized == [1, 9, 10], 'localization')
    diagonal = {}
    for i, q in enumerate((51869, 5147, 3119)):
        check(prime(q) and (6*N*13) % q and q % 3 == 2 and (q+1) % 13 == 0, 'prime')
        vals = [multiple((q+1)//13, P, q) for P in points]
        check([j for j, P in enumerate(vals) if P is not None] == [i], 'diagonal')
        check(multiple(13, vals[i], q) is None, 'order')
        diagonal[str(q)] = vals
    print(json.dumps(dict(count_13=21, count_61=75, frobenius_61=eigenvalues, cyclotomic_order_61=3,
                          formal_row=row, localization=normalized, independence=diagonal,
                          elliptic_unit_index='NOT_TESTED_BY_THIS_SCRIPT'), indent=2))


if __name__ == '__main__':
    main()
