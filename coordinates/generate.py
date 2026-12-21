"""Rebuild the public Paper X and Paper XV tables. Python 3.11+ standard library."""
import argparse
import csv
import io
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT.parent / "atlas" / "Atlas_V02_index.csv"
getcontext().prec = 120
ZERO, ONE, EPS = D(0), D(1), D("1e-80")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, path.name)
    return list(csv.DictReader(io.StringIO(raw.decode("ascii"))))


# Paper XV, using its original five rows and rounding convention.
def as_decimal(x):
    return D(x.numerator) / D(x.denominator)


def num(x):
    """Render at 48 significant digits for reproducible archival tables."""
    return format(x, '.47E') if x else '0'


def invariants(row):
    # All five integral models have y^2+y = x^3+a2*x^2+a4*x+a6.
    a, b, c = (int(row[k]) for k in ('a2', 'a4', 'a6'))
    b2, b4, b6 = 4*a, 2*b, 1+4*c
    b8 = a*b6-b*b
    disc = -b2*b2*b8 - 8*b4**3 - 27*b6**2 + 9*b2*b4*b6
    require(disc % 5 != 0, 'Need good reduction at 5')
    j = Q((b2*b2 - 24*b4)**3, disc)
    count = 1 + sum((y*y+y-x**3-a*x*x-b*x-c) % 5 == 0
                    for x in range(5) for y in range(5))
    return j, 6-count


def arithmetic(r):
    o, reg, lead = (Q(r[k]) for k in ('omega', 'regulator', 'leading'))
    t = int(r['torsion'])
    factors = list(map(int, r['local_factors'].split('|')))
    require(min(o, reg, lead, t, *factors) > 0, 'All logarithms need positive inputs')
    T = prod(factors)
    F = o * reg * T / t**2
    ratio = lead / F
    h = as_decimal(F).ln()
    ell = as_decimal(lead).ln()
    delta = as_decimal(ratio).ln()
    terms = [as_decimal(o).ln(), as_decimal(reg).ln(), D(T).ln(), -2*D(t).ln()]
    require(abs(sum(terms)-h) < EPS and abs(ell-h-delta) < EPS, 'Logarithmic decomposition')
    j, a5 = invariants(r)
    x = as_decimal(abs(j))
    f = [(1 if j >= 0 else -1) * (x + (1+x*x).sqrt()).ln(),
         D(r['rank']), D(a5), D(r['N']).ln(), terms[0], h]
    out = dict(label=r['label'], rank=r['rank'], j=str(j), trace5=a5,
               omega=r['omega'], regulator=r['regulator'], T=T, torsion=t, leading=r['leading'],
               log_omega=num(terms[0]), log_reg=num(terms[1]), log_T=num(terms[2]),
               minus_2_log_t=num(terms[3]), H=num(h), L=num(ell), delta=num(delta),
               ratio=num(as_decimal(ratio)), ratio_fraction=str(ratio), cost=num(delta**2))
    return out, f, delta**2


def audit(table):
    old = rows('submitted.csv')
    require(tuple(r['label'] for r in old) == LABELS, 'Attachment order')
    cells, errors = [], []
    for r, s in zip(table, old, strict=True):
        for k in ('rank', 'log_omega', 'log_reg', 'log_T', 'H', 'L', 'ratio'):
            places = 0 if k in ('rank', 'ratio') else 4
            rendered = format(D(r[k]), f'.{places}f')
            verdict = 'MATCH' if D(rendered) == D(s[k]) else 'CHANGE'
            cells.append(dict(label=r['label'], field=k, received=s[k],
                              recomputed=rendered, status=verdict))
        errors.append(abs(Q(r['ratio_fraction']) - Q(s['ratio'])))
    changed = [(x['label'], x['field']) for x in cells if x['status'] == 'CHANGE']
    require(len(cells) == 35 and changed == [
        ('11.a2', 'log_omega'), ('11.a2', 'H'), ('11.a2', 'L'),
        ('389.a1', 'H'), ('389.a1', 'L')], 'Audit regression')
    return cells, num(as_decimal(max(errors)))


def normalize(x):
    total = sum(x)
    require(total > 0 and min(x) >= 0, 'Probability normalization')
    return [t/total for t in x]


def kernel(features):
    columns = list(zip(*features))
    scale = [(min(c), max(c)-min(c)) for c in columns]
    scaled = [[(x-low)/width if width else ZERO for x, (low, width) in zip(row, scale)]
              for row in features]
    rho = [sum((-sum((x-y)**2 for x, y in zip(a, b))/2).exp()
               for b in scaled) for a in scaled]
    return scaled, rho


def six():
    inputs = read(ROOT/'inputs_6d.csv', '8552463dacfe00f9c5a0430d20d94b0dc127a80a1cc4026be0d3a34ed92c9891')
    rows, vectors, _ = zip(*(arithmetic(r) for r in inputs))
    scaled, rho = kernel(vectors)
    prior = normalize([ONE/t for t in rho])
    require(len(rows)==5, 'five examples')
    names = ('asinh_j','rank','trace5','log_N','log_omega','H')
    for r, xs, d, p in zip(rows, scaled, rho, prior):
        r.update(rho=num(d), prior=num(p))
        r.update({'scaled_'+k:num(v) for k,v in zip(names,xs)})
    f = io.StringIO()
    w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    data = f.getvalue().encode('ascii')
    require(sha256(data).hexdigest() == '1d8ef81bc358aac32f8b7f7674e8ae3fc13c58dc5df8c5567a75551d5158a651', 'Paper XV Table 2')
    return data


# Paper X. Binary symmetric channel and optimal classification risk.
@lru_cache(None)
def h(z):
    if not z or z == 1:
        return ZERO
    x = as_decimal(z)
    return -(x*x.ln()+(1-x)*(1-x).ln())/D(2).ln()


@lru_cache(None)
def bits(e, q):
    x = h(e+(1-2*e)*q)-h(e)
    return format(x,'.18f') if x else '0'


@lru_cache(None)
def gain(e, counts):
    a, b = e.as_integer_ratio()
    c = counts
    prior = max(c[0]+c[2], c[1]+c[3])
    post = sum(max((b-a)*c[2*m+i]+a*c[2*(1-m)+i] for i in (0,1)) for m in (0,1))
    return Q(post-prior*b, b*sum(c))


def five(index):
    rows = read(index,'0adf3f002103d64f90795e174ef1065ef2ca17ba8b156fe0c3469a5a60f005de')
    require(len(rows)==len({r['id'] for r in rows})==23661, 'IDs')
    groups=defaultdict(list)
    for r in rows:
        groups[r['N']].append(r)
        c4,c6=int(r['c4']),int(r['c6'])
        require(Q(r['j'])==Q(1728*c4**3,c4**3-c6**2), 'j')
        require(int(r['tag3'])==abs(c4+c6)//17%8 and int(r['sign_bit'])==int(c4+c6>0),'tags')
    require(len(groups)==20568, 'conductors')
    freq={}
    for n,g in groups.items():
        last=max(r['class_key'] for r in g)
        low=min(int(r['a_p']) for r in g)
        for r in g:
            require(int(r['signal'])==int(int(r['a_p'])==low), 'signal')
            r['A']=int(r['class_key']==last)
            r['B']=int(r['member']=='2')
            r['C']=1-r['A']
        k=sum(int(r['signal']) for r in g)
        freq[n]=Q(min(k,len(g)-k),len(g))
    f = io.StringIO()
    w = csv.writer(f, lineterminator='\n')
    w.writerow('id,N,noise_eps,task,j,rank_recorded,p,a_p,signal,target,minority_frequency,info_bits,omega_exact,tag3,sign_bit'.split(','))
    total=number=0
    for noise in ('0.0','0.1','0.25','0.5'):
        e=Q(noise)
        for task in 'ABC':
            counts=Counter()
            tagged,visible=set(),set()
            for n,g in groups.items():
                c=[0]*4
                for r in g:
                    c[2*int(r['signal'])+r[task]]+=1
                omega=gain(e,tuple(c))
                q=freq[n]
                info=bits(e,q)
                for r in g:
                    key=(r['j'],r['rank'],r['a_p'],q if 2*e<1 else 0,omega)
                    counts[key]+=1
                    tagged.add((key,r['tag3']))
                    visible.add((key,n,r['sign_bit']))
                    w.writerow([r['id'],n,noise,task,r['j'],r['rank'],r['p'],r['a_p'],
                                r['signal'],r[task],q,info,omega,r['tag3'],r['sign_bit']])
                    number+=1
            pairs=sum(v*(v-1)//2 for v in counts.values())
            require(len(tagged)==len(visible)==23661 and max(counts.values())==8,'tag coverage')
            require(pairs==(36 if 2*e==1 else 35),'collision count')
            total+=pairs
    require(number==283932 and total==423,'scenario totals')
    return f.getvalue().encode('ascii')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--index',type=Path,default=INDEX)
    cli.add_argument('--out',type=Path,help='Create a new directory instead of checking the bundled CSV files.')
    args=cli.parse_args()
    outputs={'coordinates_6d.csv':six(),'coordinates_5d.csv':five(args.index)}
    if args.out:
        args.out.mkdir(parents=True,exist_ok=False)
    for name,data in outputs.items():
        if args.out:
            (args.out/name).write_bytes(data)
        else:
            import gzip
            if name == 'coordinates_5d.csv':
                with gzip.open(ROOT / (name+'.gz'), 'rb') as inp:
                    stored = inp.read(len(data)+1)
            else:
                stored = (ROOT/name).read_bytes()
            require(stored==data,name+' mismatch')
        print(sha256(data).hexdigest(),name)
    print('PASS. 283,932 5D records across twelve scenarios, 423 pair occurrences before tagging, zero after tagging, five Paper XV examples.')
