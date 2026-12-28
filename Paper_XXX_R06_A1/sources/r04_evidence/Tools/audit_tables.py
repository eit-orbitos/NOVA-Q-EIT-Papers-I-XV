#!/usr/bin/env python3
"""Independent Paper XXX R04 check. Usage: python3 audit_tables.py PATH_TO_EXTRACTED_RUN
Requires Python 3.10+ standard library. Reads data only. No Arb or Lean calls.
Inputs are the supplied integer root centers and their prescribed bracket radii.
This test does not isolate roots, identify zeros, or formalize an analytic bound.
"""
import csv, hashlib, json, sys
from fractions import Fraction
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit(__doc__)
root = Path(sys.argv[1])
N = 9999
ONE = 1 << 192

def check(ok, context):
    if not ok:
        raise ValueError(context)

def rows(name):
    with (root / name).open(encoding='ascii', newline='') as f:
        yield from csv.DictReader(f)

def indexed(name, key='index'):
    result = {}
    for row in rows(name):
        i = int(row[key])
        check(i not in result, ('duplicate row', name, i))
        result[i] = row
    check(set(result) == set(range(1, N+1)), ('index coverage', name))
    return result

def energy(num, power, displayed=None):
    # x = 2g = num/2**power. Enclose exp(-x) by direct Maclaurin sums
    # S79 and S80. Taylor's remainder has the sign of the next term at x>0.
    # Down/up integer divisions enclose each scaled positive term in units 2^-192.
    check(0 < num < (5 << power), 'x domain')
    lower = upper = term_lo = term_hi = ONE
    for j in range(1, 81):
        den = j << power
        term_lo = term_lo * num // den
        term_hi = -((-term_hi * num) // den)
        if j % 2:
            lower -= term_hi
            upper -= term_lo
        else:
            if j < 80:  # lower is S79, upper is S80
                lower += term_lo
            upper += term_hi
    lo, hi = lower + 2*ONE, upper + 2*ONE
    check(0 < lo <= hi, 'Taylor order')
    if displayed is not None:
        center, radius = map(Fraction, displayed[1:-1].split(' +/- '))
        check(center-radius <= Fraction(lo, 4*ONE) <= Fraction(hi, 4*ONE) <= center+radius,
              ('energy display', num))
    # E = (2 + exp(-x))/4. A unique 57-bit floor determines all
    # nearest half-up readings from 0 through 56 bits simultaneously.
    a, b = lo >> (194 - 57), hi >> (194 - 57)
    check(a == b, ('uncertain floor', num))
    return a

def scan(data):
    out, pairs = [], []
    for bits in range(57):
        # Keep the first q+1 fractional bits, then round up the half bit.
        rounded = sorted((((lo >> (56-bits)) + 1) // 2,
                          ((hi >> (56-bits)) + 1) // 2, i)
                         for i,(lo,hi) in data.items())
        contacts = 0
        for (a,b,i),(c,d,j) in zip(rounded, rounded[1:]):
            check(a <= b <= d and a <= c <= d, ('bad interval', bits, i, j))
            if b >= c:
                contacts += 1
                if bits == 41:
                    pairs.append([min(i,j), max(i,j), c])
        out.append(dict(bits=bits, ambiguous_neighbors=contacts,
                        split_intervals=sum(a!=b for a,b,_ in rounded)))
        if bits in (41,42):
            fields[bits] = {i:(a,b) for a,b,i in rounded}
    check(next(row['bits'] for row in out if row['ambiguous_neighbors']==0) == 42,
          'threshold')
    return out, sorted(pairs)

grid = indexed('inputs/XXIV/outputs/grid.csv','n')
energy_table = indexed('inputs/XXX/data/energy.csv')
refined_table = indexed('results/spectral/refined.csv')
codes = indexed('inputs/XXX/review/result/codes.csv')
registered, refined = {}, {}
for i in range(1,N+1):
    old, new, en = grid[i], refined_table[i], energy_table[i]
    d = int(old['y1_num']) - int(old['y0_num'])
    e = int(new['lambda2_num']) - int(new['lambda1_num'])
    lower, upper = 5*(d-2), 5*(d+2)
    small_lower, small_upper = 5*(e-2), 5*(e+2)
    check((lower,upper) == (int(old['gap_lower_num']),int(old['gap_upper_num']))
          == (int(en['lo_num']),int(en['hi_num'])), ('gap inputs', i))
    check((lower<<116) < small_lower < small_upper < (upper<<116), ('containment',i))
    registered[i] = energy(upper,44,en['low_energy']), energy(lower,44,en['high_energy'])
    refined[i] = energy(small_upper,160), energy(small_lower,160)
    check(refined[i] == (int(new['low_floor57']),int(new['high_floor57']))
          and refined[i][0] == refined[i][1], ('refined floors',i))
del energy_table
report = {'scope':'conditional on the input root brackets; pure Python integer bounds',
          'endpoint_enclosures':4*N}
summary = json.loads((root/'results/spectral/summary.json').read_text())
expected_observations = set()
for name,data,count in [('recorded',registered,170), ('refined',refined,0)]:
    fields = {}
    scan_result,pairs = scan(data)
    target = summary[name]
    check(scan_result == target['scan'] and target['first_disjoint']==42,
          (name,'all 57 resolutions'))
    check(len(pairs)==2 and pairs==sorted([min(a,b),max(a,b),c]
          for a,b,c in target['intersections_41']), (name,'41-bit collisions'))
    check(scan_result[42]['split_intervals']==count==target['multibin_42'], (name,'split count'))
    if name == 'recorded':
        check(scan_result==json.loads((root/'inputs/XXX/data/resolution.json').read_text()),
              'registered scans')
    for i in range(1,N+1):
        for q in (41,42):
            if name=='recorded':
                check(fields[q][i]==(int(codes[i][f'low_{q}']),int(codes[i][f'high_{q}'])),
                      ('registered endpoints',q,i))
            else:
                b = int(refined_table[i][f'bin{q}'])
                check(fields[q][i]==(b,b), ('refined bin',q,i))
        a,b = fields[42][i]
        check(0 <= b-a <= 1, ('42 bit width',i))
        if name == 'recorded':
            check((int(codes[i]['label_minus']),int(codes[i]['label_plus'])) == (2*i-2,2*i-1),
                  ('signed labels',i))
            expected_observations.update((i,q,s) for q in range(a,b+1) for s in (0,1))
    unsigned = sum(b-a+1 for a,b in fields[42].values())
    check(unsigned == N+count, (name,'reading total'))
    report[name] = dict(first_disjoint=42, precisions_checked=57,
                        collisions_41=pairs, split_rows_42=count, unsigned_42=unsigned,
                        signed_42=2*unsigned, unique_labels=2*N)

observed = set()
for r in rows('inputs/XXX/data/common.csv'):
    i,q,s = map(int,(r['recovered_index'],r['ns_bin'],r['recovered_bit']))
    check((i,q,s) not in observed,('duplicate observation',i,q,s))
    check((int(r['rh_left']),int(r['rh_right']),int(r['witness']))==(i,i+1,2*(i-1)+s)
          and r['bsd_mark']==f'NEW-R3-EI-500938-0{s+1}'
          and (r['ym_lo'],r['ym_hi'])==(grid[i]['gap_lower_num'],grid[i]['gap_upper_num'])
          and all(int(r[k])==2*s-1 for k in ['ns_vertical','top_xy','divisor_1']),
          ('signed reading',i,q,s))
    observed.add((i,q,s))
check(observed==expected_observations, 'signed reading coverage')
temporal = json.loads((root/'results/temporal.json').read_text())
check(len(observed)==temporal['observations']==20338, 'observation count')
M = 2*N-1
D = M*20*(N-1)
# Multiply both factors before performing one quotient and remainder division.
nums = [c * (20*(N-1)-c//2) for c in range(M+1)]
gap,at = min((b-a,i) for i,(a,b) in enumerate(zip(nums,nums[1:])))
check((gap,D,at)==(temporal['gap_num'],temporal['gap_den'],temporal['at'])
      and (gap<<15)>D, 'memory minimum gap')
counts, digest = {}, hashlib.sha256()
for k in range(17):
    readings = set()
    for label,n in enumerate(nums):
        units,rem = divmod(n<<k,D)
        q = units + int(2*rem>=D)
        readings.add(q)
        if k>=13:
            digest.update(f'{k},{label},{q}\n'.encode('ascii'))
    counts[k] = len(readings)
check(next(k for k,n in counts.items() if n==M+1)==15, 'memory threshold')
check({str(k):counts[k] for k in range(13,17)}==temporal['distinct'], 'memory counts')
# Anchor the independent sequence to the SHA-256 reported by the recorded Lean run.
check('PASS: 79992 / 79992 Lean and Fraction readouts '+digest.hexdigest()
      in (root.parent/'full_replay.log').read_text().splitlines(), 'readout SHA-256')
report['memory'] = dict(first_injective=15, distinct_13_to_16=[counts[k] for k in range(13,17)],
                        minimum_gap=[gap,D], at_label=at, readouts=4*(M+1),
                        sha256=digest.hexdigest())
report['status']='PASS_SCOPED'
print(json.dumps(report, indent=2))
