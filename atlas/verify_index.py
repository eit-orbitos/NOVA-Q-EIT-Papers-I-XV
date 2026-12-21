"""Recompute the finite V0.2 identifier test, using only the two public result tables."""
import csv
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = 'Atlas_V02_index.csv'
COMBINED = 'Atlas_V02_23661.csv'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name, count, digest):
    path = ROOT / name
    check(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == digest, name)
    with path.open(encoding='ascii', newline='') as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == len({r['id'] for r in rows}) == count, name + ' count')
    return {r['id']: r for r in rows}


def trace(c4, c6, p):
    # Every prime used here exceeds three. The short model has the same point count.
    A = -c4 * pow(48, -1, p)
    B = -c6 * pow(864, -1, p)
    pts = sum((y*y - x**3 - A*x - B) % p == 0 for x in range(p) for y in range(p))
    return p - pts


def gain(group, task, noise):
    # Prior and posterior counts of correct classifications under optimal decisions.
    last = max(r['class_key'] for r in group)
    counts = [[0, 0], [0, 0]]
    for r in group:
        a = r['class_key'] == last
        y = {'A': a, 'B': r['member'] == '2', 'C': not a}[task]
        counts[int(r['signal'])][y] += 1
    a, b = noise.as_integer_ratio()
    prior = max(counts[0][i] + counts[1][i] for i in (0, 1))
    post = sum(max((b-a)*counts[m][i] + a*counts[1-m][i] for i in (0, 1))
               for m in (0, 1))
    return Q(post - prior*b, len(group)*b)


def main():
    index = read(INDEX, 23661, '0adf3f002103d64f90795e174ef1065ef2ca17ba8b156fe0c3469a5a60f005de')
    joined = read(COMBINED, 23661, '8f47138f47d6a75b412384e6a0656c4090a76df9338f0af82a848f107b0cad81')
    check(index.keys() == joined.keys(), 'label set')
    check(Counter(r['source'] for r in index.values()) ==
          {'V01': 9488, 'R': 13545, 'RI': 438, 'D': 183, 'DI': 7}, 'source count')
    groups, classes, pairs = defaultdict(list), defaultdict(list), defaultdict(list)
    for k, r in index.items():
        n, c4, c6, p, ap = (int(r[s]) for s in ['N', 'c4', 'c6', 'p', 'a_p'])
        other = joined[k]
        check(r['N'] == other['N'] and r['rank'] == other['rank_recorded'], k)
        check((r['source'] == 'V01') == (other['cohort'] == 'V0.1'), k)
        delta, remainder = divmod(c4**3 - c6**2, 1728)
        check(remainder == 0 and delta != 0 and delta % n == 0, k + ' discriminant')
        j = Q(c4**3, delta)
        check(str(j) == r['j'], k + ' j')
        check(p == next(l for l in (5, 7, 11, 13, 17, 19) if delta % l), k + ' prime')
        check(ap == trace(c4, c6, p), k + ' trace')
        check(int(r['tag3']) == abs(c4+c6)//17 % 8, k + ' tag')
        check(int(r['sign_bit']) == int(c4+c6 > 0), k + ' sign')
        groups[n].append(r)
        classes[r['class_key']].append(r)
        pairs[j, ap].append(k)
    check(len(groups) == 20568 and len(classes) == 22049, 'group count')
    for key, rows in classes.items():
        check(len({(r['N'],r['rank']) for r in rows}) == 1, key)
        check(sorted(int(r['member']) for r in rows) == list(range(1, len(rows)+1)), key)
    repeated = [group for group in pairs.values() if len(group) > 1]
    check(len(pairs) == 23646 and sorted(map(len, repeated)) == [2]*8 + [8], 'base fibers')
    for labels in repeated:
        check(len({index[k]['tag3'] for k in labels}) == len(labels), labels)
        check(all(index[k]['rank'] == '3' for k in labels), labels)
    q = {}
    for n, rows in groups.items():
        minimum = min(int(r['a_p']) for r in rows)
        bits = [int(int(r['a_p']) == minimum) for r in rows]
        check(bits == [int(r['signal']) for r in rows], n)
        q[n] = Q(min(sum(bits), len(rows)-sum(bits)), len(rows))
    varying = [k for g in repeated for k in g if q[int(index[k]['N'])]]
    check(varying == ['EI-924687-02'] and q[924687] == Q(1,2), 'variable signal')
    total = 0
    for e in (Q(0), Q(1,10), Q(1,4), Q(1,2)):
        for task in 'ABC':
            half = e == Q(1,2)
            gains = {n: gain(g, task, e) for n,g in groups.items()}
            positive = 0 if half or task == 'B' else (944 if e == Q(1,4) else 946)
            check(sum(v > 0 for v in gains.values()) == positive, 'positive gains')
            check(all(v >= 0 for v in gains.values()), 'negative gain')
            # At fixed e < 1/2 the entropy difference strictly increases on 0 <= q <= 1/2.
            # At e = 1/2 all groups have information zero. No floating point key is needed.
            def key(r):
                n = int(r['N'])
                return (r['j'], r['rank'], r['a_p'], 0 if half else q[n], gains[n])
            keys = [key(r) for r in index.values()]
            counts = Counter(keys)
            collisions = sum(v*(v-1)//2 for v in counts.values())
            check(len(counts) == (23646 if half else 23647), 'vector count')
            check(max(counts.values()) == 8 and collisions == (36 if half else 35), 'pairs')
            check(len({(key(r), r['tag3']) for r in index.values()}) == 23661, 'tag pairs')
            visible = Counter((key(r),r['N']) for r in index.values())
            check(max(visible.values()) == 2 and len(visible) == 23655, 'known N')
            check(len({(key(r), r['N'], r['sign_bit']) for r in index.values()}) == 23661, 'N and sign')
            total += collisions
        print('noise',e,'tasks A, B, C, pairs per task',collisions)
    check(total == 423, 'scenario sum')
    print('PASS. 283,932 scenario records, 423 pair occurrences, zero after tagging.')


if __name__ == '__main__':
    main()
