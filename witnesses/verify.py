"""Exact mod-two character checks on derived rational points. Python 3.11+."""
import csv
import hashlib
import json
import re
from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q
from functools import cache
from itertools import permutations
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / 'two_witnesses.jsonl'
INDEX = HERE.parent / 'atlas' / 'Atlas_V02_index.csv'


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


@cache
def squares(p):
    check(type(p) is int and 3 <= p <= 107 and p % 2 == 1 and
          all(p % k for k in range(2, isqrt(p)+1)), 'prime')
    return {u*u % p for u in range(p)}


def verify(item, atlas=None):
    label, c4, c6, b2, free, even, q, rows = item
    check(re.fullmatch(r'EI-[0-9]{6}-[0-9]{2}', label), label)
    check(all(type(i) is int for i in (c4,c6,b2,q)), 'type')
    check(b2 in {-4,-3,0,1,4,5}, 'b2')
    b4, rem = divmod(b2*b2-c4,24)
    check(not rem, 'b4')
    b6, rem = divmod(-b2**3+36*b2*b4-c6,216)
    check(not rem, 'b6')
    delta, rem = divmod(c4**3-c6**2,1728)
    check(not rem and delta, 'discriminant')
    rank, e = len(free), len(even)
    check(rank in (3,4) and e<=2 and len(rows)==rank+e, 'dimension')
    if atlas is not None:
        record = atlas[label]
        check([int(record[k]) for k in ('c4','c6','rank')] == [c4,c6,rank], label)
        check(int(record['N']) == int(label.split('-')[1]), label)

    def f(x): return ((x+b2)*x+8*b4)*x+16*b6
    def df(x): return (3*x+2*b2)*x+8*b4
    def point(P):
        A,B,C = P
        check(all(type(z) is int for z in P) and C>0 and gcd(A,C)==gcd(B,C)==1, 'point form')
        check(B*B == A**3 + b2*A*A*C**2 + 8*b4*A*C**4 + 16*b6*C**6, 'curve membership')

    for P in free:
        point(P)
    columns = list(free)
    for n,A,B,C in even:
        point((A,B,C))
        check(n in (2,4) and (B==0)==(n==2), 'even order')
        if n == 4:
            x,y = Q(A,C*C), Q(B,C**3)
            m = df(x)/(2*y)
            u = m*m-b2-2*x
            check(m*(x-u)-y==0 and f(u)==0, 'order four')
        columns.append((A,B,C))

    # The monic cubic bounds rational two-torsion by its distinct roots at q.
    squares(q)
    check(delta % q and sum(f(x)%q == 0 for x in range(q)) == 2**e-1, 'torsion bound')
    matrix = []
    exceptional = infinity = 0
    for p,t,bits in rows:
        sq = squares(p)
        check(type(t) is int and 0 <= t < p and delta % p and not f(t)%p and df(t)%p, 'good root')
        check(isinstance(bits,str) and len(bits)==len(columns), 'character length')
        values = ''
        for A,B,C in columns:
            if C % p == 0:
                value = 1
                infinity += 1
            else:
                x = A*pow(C,-2,p) % p
                value = (x-t) % p
                if value == 0:
                    check(B % p == 0, 'exceptional y')
                    value = df(t) % p
                    exceptional += 1
            check(value != 0, 'zero character input')
            values += '0' if value in sq else '1'
        check(values==bits, 'character bits')
        matrix.append(int(bits,2))

    # Independent rank tests by elimination and by determinant expansion.
    pivots = {}
    for v in matrix:
        while v and v.bit_length() in pivots:
            v ^= pivots[v.bit_length()]
        check(v, 'binary row dependence')
        pivots[v.bit_length()] = v
    parity = sum(all(rows[i][2][j]=='1' for i,j in enumerate(perm))
                 for perm in permutations(range(len(columns)))) % 2
    check(parity == 1, 'binary determinant')
    return rank,e,max([q]+[v[0] for v in rows]),infinity,exceptional


def reject(item, path, value):
    damaged = deepcopy(item)
    cell = damaged
    for pos in path[:-1]:
        cell = cell[pos]
    cell[path[-1]] = value
    try:
        verify(damaged)
    except ValueError:
        return
    raise ValueError('negative test accepted')


def main():
    check(hashlib.sha256(DATA.read_bytes()).hexdigest() ==
          'ac149ae3b427190e4813ae91982cbb8b05d8199dc192b443b4101d42a984ecd0', 'witness digest')
    atlas = None
    if INDEX.exists():
        check(hashlib.sha256(INDEX.read_bytes()).hexdigest() ==
              '0adf3f002103d64f90795e174ef1065ef2ca17ba8b156fe0c3469a5a60f005de','atlas digest')
        with INDEX.open(encoding='ascii', newline='') as f:
            atlas = {r['id']:r for r in csv.DictReader(f) if r['source']!='V01'}
    seen = set()
    stats = Counter()
    counts = Counter()
    maximum = 0
    tests = 0
    with DATA.open(encoding='ascii') as f:
        for line in f:
            item = json.loads(line)
            label = item[0]
            check(label not in seen,label)
            seen.add(label)
            try:
                r,e,p,inf,special = verify(item,atlas)
            except ValueError as exc:
                raise ValueError(label+' '+str(exc)) from exc
            stats[r,e] += 1
            counts.update(free=r,even=e,rows=r+e,infinity=inf,exceptional=special)
            maximum = max(maximum,p)
            if label=='EI-842776-01':
                reject(item,[7,0,2],'011')
                reject(item,[7,1,1],0)
                reject(item,[6],5)
                reject(item,[7,0],item[7][1])
                reject(item,[4,0,0],item[4][0][0]+1)
                reject(item,[7,0,0],9)
                tests += 6
            if item[5] and item[5][0][0]==4:
                reject(item,[5,0,0],2)
                tests += 1
    if atlas is not None:
        check(seen==atlas.keys(),'atlas coverage')
        print('PASS. All labels, coefficients c4 and c6, and column counts match the atlas.')
    else:
        print('Standalone mode. The optional atlas comparison was skipped.')
    check(stats=={(3,0):12295,(3,1):1814,(3,2):44,(4,0):20}, 'distribution')
    check((len(seen),counts['free'],counts['even'],counts['rows'],maximum,tests) ==
          (14173,42539,1902,44441,107,11), 'totals')
    print('PASS. 14,173 models, 42,539 free columns, 1,902 even-order columns, 44,441 binary rows.')
    print('Largest prime',maximum,'infinity inputs',counts['infinity'],'exceptional inputs',counts['exceptional'])
    print('PASS. Altered witnesses rejected',tests)
    print('Scope. Rank lower bounds and saturation at two for the displayed tuples modulo torsion.')


if __name__ == '__main__':
    main()
