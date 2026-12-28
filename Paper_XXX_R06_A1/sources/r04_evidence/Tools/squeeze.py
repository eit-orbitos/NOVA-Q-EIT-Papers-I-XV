"""Independent integer-only audit of Paper XXX R04, pp. 38, 43–44.
Call python -B squeeze.py /path/to/run. Does not import the replay programs.
For x = 2g in (0,N), (1-x/N)^N < exp(-x) < (1+x/N)^(-N).
Use N=2^100. Bound these expressions by 100 directed squarings.
No assertion about generation of the original spectral grid is made here.
"""
from pathlib import Path
import csv, collections, hashlib, json, re, sys
if not __debug__: raise SystemExit('Do not disable assertions')
base=Path(sys.argv[1])
grid=base/'inputs/XXIV/outputs/grid.csv'
codes=base/'inputs/XXX/review/result/codes.csv'
lean=base/'proofs/Certificate.lean'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(p):
    with p.open(encoding='ascii',newline='') as fh:return list(csv.DictReader(fh))
rows=table(grid)
reference=table(codes)
assert len(rows)==len(reference)==9999
T=100
N=1<<T
D=1<<45
F=1<<192
def floor57(g):
    assert 0<2*g<D*N
    low=F*(D*N-2*g)//(D*N)
    high=-(-(F*D*N)//(D*N+2*g))
    for k in range(T):
        low=(low*low)//F
        high=-(-(high*high)//F)
    assert 0<low<=high<F
    a,b=(((2*F+y)<<57)//(4*F) for y in (low,high))
    assert a==b
    return a
def roundq(a,q):return ((a>>(56-q))+1)//2
rr=[]
for i,(g,ref) in enumerate(zip(rows,reference),start=1):
    assert i==int(g['n'])==int(ref['index'])
    a,b=int(g['gap_lower_num']),int(g['gap_upper_num'])
    assert b>a
    lo,hi=floor57(b),floor57(a)
    assert lo<=hi
    for q in [41,42]:
        for v,key in [(lo,'low'),(hi,'high')]:
            assert roundq(v,q)==int(ref[f'{key}_{q}'])
    rr.append((i,lo,hi))
triples=sorted(((i,roundq(a,42),roundq(b,42)) for i,a,b in rr),key=lambda t:(t[1],t[2],t[0]))
embedded=[tuple(map(int,match)) for match in re.findall(r'⟨(\d+), (\d+), (\d+)⟩',lean.read_text(encoding='utf-8'))]
assert embedded==triples
counts=[]
for q in range(57):
    hits=collections.defaultdict(list)
    for i,a,b in rr:
        for j in range(roundq(a,q),roundq(b,q)+1):
            hits[j].append(i)
    n=sum(len(v)>1 for v in hits.values())
    counts.append(n)
    if q==41:pairs={k:v for k,v in hits.items() if len(v)>1}
    if q==42:unique=len(hits)
assert counts.index(0)==42 and not any(counts[42:])
assert len(pairs)==2
assert unique==10169
print(json.dumps(dict(method='integer Bernoulli squeeze, t=1, registered grid, half-up',scope='grid to integer bins only',input_sha256={p.name:sha(p) for p in (grid,codes,lean)},intervals=len(rr),q41_and_q42_endpoints_compared=4*len(rr),matched_lean_literal_rows=len(embedded),colliding_bins_at_41=pairs,first_disjoint=counts.index(0),last_tested=56,no_collisions_from_first=True,split_at_42=sum(a!=b for i,a,b in triples),possible_unsigned_at_42=unique,status='PASS_SCOPED'),indent=2))
