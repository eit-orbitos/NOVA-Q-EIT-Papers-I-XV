"""Verify the published numerical summaries and run the finite index check. Python 3.11+."""
import csv
import hashlib
import subprocess
import sys
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from math import factorial
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMBINED = 'Atlas_V02_23661.csv'
EXTENSION = 'Atlas_V02_14173.csv'
BASE = 'Atlas_V01_components.csv'


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def load(name, n):
    with (ROOT/name).open(encoding='ascii', newline='') as f:
        rows = list(csv.DictReader(f))
    check(n == len(rows) == len({r['id'] for r in rows}), name)
    return {r['id']: r for r in rows}


def check_baseline(r, row):
    k = r['id']
    rank = int(r['rank_recorded'])
    check(r['cohort'] == 'V0.1' and r['determinant_source'] == 'printed regulator', k)
    check(all(not r[field] for field in ('index','reg_lower','reg_upper','contains_one_ratio_sensitivity')), k)
    check(0 < int(r['N']) < 500000 and int(row['root_number']) == (-1)**rank, k)
    with localcontext() as ctx:
        ctx.prec = 50
        t, cp, det = (D(row[v]) for v in ('torsion','tamagawa_product','regulator'))
        check(t > 0 and cp > 0 and det > 0, k)
        for method, field in [('A','ratio_analyticrank'), ('B','ratio_lfun')]:
            der, omega = (D(row[v+method]) for v in ('derivative_', 'period_'))
            q = der*t*t / (factorial(rank)*cp*omega*det)
            check(der > 0 and omega > 0 and q == D(r[field]) and abs(q-1) < D('2e-16'), k+method)


def check_addition(r, x):
    k = r['id']
    check(r['cohort'] == 'extension' and r['determinant_source'] == 'PARI determinant / Arb midpoint', k)
    check(500000 <= int(r['N']) < 1000000, k)
    fields = [('N','N'),('rank_recorded','rank'),('rank_recorded','rank_numeric'),('index','d'),
              ('reg_lower','reg_lower'),('reg_upper','reg_upper'),('ratio_analyticrank','ratio'),
              ('ratio_lfun','ratio_check'),('contains_one_ratio_sensitivity','conditioning_contains_one')]
    for key, other in fields:
        check(r[key] == x[other], k+' '+key)
    rank, t, cp, d = (int(x[key]) for key in ('rank','torsion','tamagawa_product','d'))
    lo, hi, det, omega, der = (Q(x[key]) for key in
                               ('reg_lower','reg_upper','pari_det','omega_all','derivative'))
    check(0 < lo <= det <= hi and min(omega,der,t,cp,d) > 0, k)
    numerator = der*t*t / (factorial(rank)*cp*omega)
    low, high = numerator/hi, numerator/lo
    # Fraction arithmetic, followed by outward rounding on the published decimal grid.
    scale = 10**40
    check(Q(x['ratio_low']) == Q((low*scale)//1,scale), k+' floor')
    check(Q(x['ratio_high']) == Q(-((-high*scale)//1),scale), k+' ceiling')
    check(low <= 1 <= high and x['conditioning_contains_one'] == '1', k+' containment')
    a, b = Q(x['ratio']), Q(x['ratio_check'])
    check(low <= b <= high, k+' midpoint consistency')
    check(max(abs(a-1),abs(b-1)) < Q(1,10**18), k+' deviation')
    check(abs(numerator/det-a) < Q(1,10**30), k+' method A')
    check(abs(Q(x['ratio_before'])*d*d-a) < Q(1,10**30), k+' index')
    # Reconstruct method B using the printed A period, since its own ellbsd
    # factor was rounded separately. Thus only a consistency test is possible.
    qb = Q(x['constant_fixed_order'])*t*t*2 / (omega*cp*(lo+hi))
    check(abs(qb-b) < Q(1,10**19), k+' method B')
    with localcontext() as ctx:
        ctx.prec = 60
        lead = D(x['derivative'])/factorial(rank)
        check(lead == D(x['leading']), k+' factorial')
        gap = abs(D(x['constant_fixed_order'])/lead-1)
        check(gap == D(x['relative_coefficient_gap']), k+' coefficient gap')
        width = high-low
        check(D(width.numerator)/width.denominator == D(x['sensitivity_width']), k+' width')
        check(x['nearest_square'] == '1' and int(D(x['ratio']).sqrt().to_integral_value())**2 == 1, k)


def main():
    files = {BASE, COMBINED, EXTENSION, 'Atlas_V02_index.csv', 'verify.py',
             'verify_index.py', 'README.md', 'ecdata-LICENSE.txt'}
    for line in (ROOT/'SHA256SUMS.txt').read_text(encoding='ascii').splitlines():
        digest, name = line.split('  ', 1)
        check(name in files, name)
        files.remove(name)
        path = ROOT/name
        check(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == digest, name)
    check(not files, 'incomplete manifest')
    combined = load(COMBINED,23661)
    additions = load(EXTENSION,14173)
    original = load(BASE,9488)
    check(set(original).isdisjoint(additions) and set(combined) == set(original) | set(additions), 'labels')
    check(Counter(r['rank_recorded'] for r in combined.values()) == {'3':23640,'4':21}, 'rank counts')
    check(Counter(r['rank'] for r in additions.values()) == {'3':14153,'4':20}, 'rank split')
    check(Counter(int(r['d']) for r in additions.values()) == {1:10206,3:3226,5:625,7:97,9:17,11:2}, 'indices')
    for k,x in original.items():
        check_baseline(combined[k],x)
    for k,x in additions.items():
        check_addition(combined[k],x)
    with localcontext() as ctx:
        ctx.prec = 90
        for cohort, keys in [('original', original), ('additions', additions)]:
            for field in ('ratio_analyticrank','ratio_lfun'):
                error, model = max((abs(D(combined[k][field])-1),k) for k in keys)
                print(cohort,field,model,error,flush=True)
    check([sum(int(r['N']) < n for r in combined.values()) for n in (842776,842777)] == [18975,18976],
          'thresholds')
    print('PASS. 23,661 rows, 14,173 sensitivity intervals, 3,967 index corrections.',flush=True)
    subprocess.run([sys.executable, '-I', '-B', str(ROOT/'verify_index.py')],check=True)


if __name__ == '__main__':
    main()
