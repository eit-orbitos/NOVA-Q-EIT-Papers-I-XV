"""Pure integer and rational verification of Paper XXX (R01) energy records.
Run from any location with Python 3.12. No numerical library or network required.
The input is an archived XXIV interval grid. No zero ordinates are recomputed.
"""
from pathlib import Path
from fractions import Fraction
from collections import defaultdict
from itertools import pairwise
from hashlib import sha256
import sys, csv, json, platform, math
if not __debug__: raise SystemExit("Assertions must be active")
here=Path(__file__).resolve().parent
dest=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here/'rerun'
dest.mkdir(parents=True,exist_ok=False)
base=here.parent.parent
pin='af4c795f7818c41c9ac8693ca3fb8e067a3b8e19987e5a53c856402089386d94'
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def hashfile(p):return sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def report(name,o):
    (dest/name).write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
D=2**45
F=10**72
# For a/D = g, x = g/4 and exp(-2g) = exp(-x)^8.
# Adjacent exact Taylor partial sums at degrees 46,47 bracket exp(-x) on 0<x<1.
def energy(a):
    b=4*D
    assert 0<a<b
    num=den=power=1
    for k in range(1,47):
        power*=-a
        num=num*(b*k)+power
        den*=b*k
    assert 0<num<den
    hi=(num*F+den-1)//den
    num=num*(b*47)-power*a
    den*=b*47
    lo=(num*F)//den
    assert 0<lo<hi<F
    # Outward rounding to F^-1 after taking the eighth power.
    d=4*F**7
    return F//2+lo**8//d,F//2+(hi**8+d-1)//d
def ball(s):
    assert s[0]=='[' and s[-1]==']'
    m,r=map(Fraction,s[1:-1].split(' +/- '))
    assert 0<r<1
    return m-r,m+r
def contained(v,s):
    a,b=ball(s)
    return a.numerator*F<=v[0]*a.denominator and b.numerator*F>=v[1]*b.denominator
def fixed(n):
    s=str(abs(n)).zfill(73)
    return ('-' if n<0 else '')+s[:-72]+'.'+s[-72:]
def qend(e,q):
    # Floor of scaled endpoint plus 1/2, proved by integer inequalities.
    a,b=e;k=1<<q
    candidate=(a*k*2+F)//(2*F)
    assert (2*candidate-1)*F < 2*k*a <= 2*k*b < (2*candidate+1)*F
    return candidate
gfile=base/'XXIV/outputs/grid.csv'
efile=base/'XXX/data/energy.csv'
sfile=base/'XXX/data/resolution.json'
afile=base/'XXX/data/audit.json'
bfile=base/'XXX/data/bindings.json'
assert hashfile(gfile)==pin==load(bfile)['XXIV/outputs/grid.csv']
grid=rows(gfile)
assert len(grid)==9999
bounds={}
for r in grid:
    n=int(r['n']);assert n not in bounds
    c,d=int(r['y0_num']),int(r['y1_num'])
    a,b=int(r['gap_lower_num']),int(r['gap_upper_num'])
    assert a==5*(d-c-2) and b==5*(d-c+2) and 0<a<b<4*D
    bounds[n]=(a,b)
assert sorted(bounds)==list(range(1,10000))
# Compute ALL 19,998 independent endpoints before consulting the energy records.
E={n:(energy(b),energy(a)) for n,(a,b) in bounds.items()}
assert all(lo[1]<hi[0] for lo,hi in E.values())
stored=rows(efile)
ids=[int(r['index']) for r in stored]
by_energy=sorted(E,key=lambda j:E[j][0][0],reverse=True)
assert ids==by_energy
fail=[]
for r,i in zip(stored,ids):
    assert [int(r['lo_num']),int(r['hi_num'])]==list(bounds[i])
    for k,label in enumerate(('low_energy','high_energy')):
        if not contained(E[i][k],r[label]):fail.append((i,label))
assert not fail,fail[:10]
gaps=[];dist=[]
for i,j in pairwise(ids):
    gaps.append((bounds[j][0]-bounds[i][1],i,j))
    l,h=E[i][0];a,b=E[j][1]
    dist.append((l-b,h-a,i,j))
gaps.sort();dist.sort()
assert 0<gaps[0][0]<gaps[1][0]
assert 0<dist[0][0]<=dist[0][1]<dist[1][0]
assert dist[1][1]<dist[2][0]
assert dist[0][2:]==gaps[0][1:]
assert (dist[0][0]<<43)>F   # All q >= 43 separate, independent of rounding phase.
# Quantize whole closed intervals. For claims above 42, the uniform separation
# argument also works. q=42 requires a bin-specific test.
summary=[]; collisions={};bins={}
for q in range(57):
    b={i:(qend(lo,q),qend(hi,q)) for i,(lo,hi) in E.items()}
    ordered=sorted(b,key=lambda i:(b[i],i))
    assert all(b[i][0]<=b[j][0] and b[i][1]<=b[j][1] for i,j in pairwise(ordered))
    col=[(i,j,b[i][0],b[j][1]) for i,j in pairwise(ids) if b[i][0]<=b[j][1]]
    if 39<=q<=43:collisions[q]=col
    summary.append(dict(bits=q,ambiguous_neighbors=len(col),split_intervals=sum(c!=d for c,d in b.values())))
    if q in (41,42):bins[q]=b
assert summary==load(sfile)
assert all(s['ambiguous_neighbors'] for s in summary[:42])
assert all(not s['ambiguous_neighbors'] for s in summary[42:])
assert all(d-c in (0,1) for c,d in bins[42].values())
# Independent reverse lookup using a code->set relation rather than a rank permutation.
def decode_map(q):
    rev=defaultdict(set)
    for i,(start,end) in bins[q].items():
        for code in range(start,end+1):rev[code].add(i)
    return rev
r41=decode_map(41);r42=decode_map(42)
assert all(len(a)==1 for a in r42.values())
assert len(r42)==9999+summary[42]['split_intervals']
pairs41=sorted([sorted(a) for a in r41.values() if len(a)>1])
assert len(pairs41)==2
assert all(len(v)==2 for v in pairs41)
# s=-1 is assigned bit 0, s=+1 bit 1. Sign convention is arbitrary but fixed.
observed=set();serial_to_readings=defaultdict(set)
for code,S in r42.items():
    n,=S
    for sign in (-1,1):
        bit=int(sign==1)
        obs=(code,sign)
        assert obs not in observed
        observed.add(obs)
        label=2*(n-1)+bit
        serial_to_readings[label].add(obs)
        assert 1+(label>>1)==n and 2*(label&1)-1==sign
assert set(serial_to_readings)==set(range(19998))
assert sum(len(v)==2 for v in serial_to_readings.values())==340
assert all(len(v)<=2 for v in serial_to_readings.values())
# A joint measurement (rounded energy and exact sign) can tolerate some
# uniform additive error in the energy. Compute the first collision radius
# over ALL neighboring pairs by optimally placing a shared bin.
def tolerance(i,j):
    # Higher interval begins at A, lower interval ends at B. A>B.
    # A shared bin centered on z/2^42 and of halfwidth 2^-43 becomes
    # attainable at the infimum max(A-center-halfwidth,center-B-halfwidth).
    k=1<<42
    A=E[i][0];B=E[j][1]
    def at(z):
        return (max(2*k*A[0]-(2*z+1)*F,(2*z-1)*F-2*k*B[1]),
                max(2*k*A[1]-(2*z+1)*F,(2*z-1)*F-2*k*B[0]))
    # The minimizing z is within one integer of the scaled midpoint.
    zlo=(k*(A[0]+B[0]))//(2*F)
    zhi=(k*(A[1]+B[1]))//(2*F)
    vals=[at(z) for z in range(zlo,zhi+2)]
    return min(x[0] for x in vals),min(x[1] for x in vals),i,j
eps=sorted(tolerance(i,j) for i,j in pairwise(ids))
assert 0<eps[0][0]<=eps[0][1]<eps[1][0]
eps_lo=eps[0][0]//(1<<43)
eps_hi=(eps[0][1]+(1<<43)-1)//(1<<43)
# Validate one strictly smaller tolerance by direct interval expansion.
test_eps=10**(len(str(eps_lo))-1)
if test_eps>=eps_lo:test_eps//=10
assert 0<test_eps<eps_lo
def disjoint(err):
    return all(((E[i][0][0]-err)*(1<<43)+F)//(2*F)>
               ((E[j][1][1]+err)*(1<<43)+F)//(2*F) for i,j in pairwise(ids))
assert disjoint(test_eps)
assert not disjoint(eps_hi+1)
audit=load(afile)
assert audit['indices']==list(dist[0][2:]) and audit['min_gap_units']==gaps[0][0]
assert audit['denominator']==D and audit['marked']==len(serial_to_readings)
assert audit['first_resolution']==42 and audit['rows']==len(E)
assert contained(dist[0][:2],audit['energy_clearance'])
def sep(v):return {'pair':v[2:],'lower':fixed(v[0]),'upper':fixed(v[1])}
output=dict(status='PASS_SCOPED',python=platform.python_version(),algorithm='exact alternating Taylor 46/47 on g/4 followed by eighth power with outward integer rounding',
  fixed_denominator=str(F),inputs_sha256={str(p.relative_to(base)):hashfile(p) for p in [gfile,efile,sfile,afile,bfile]},
  script_sha256=hashfile(Path(__file__)),rows=len(E),energy_endpoints_contained_in_stored_balls=2*len(E),
  max_endpoint_width=fixed(max(b-a for row in E.values() for a,b in row)),
  gap_denominator=D,min_gap_units=gaps[0],second_gap_units=gaps[1],
  minimum_energy_separation=sep(dist[0]),second_energy_separation=sep(dist[1]),
  resolution_rows_matched=len(summary),collisions_39_to_43=collisions,
  ambiguous_index_sets_at_41=pairs41,reachable_bins_at_42=len(r42),distinct_bin_sign_readings=len(observed),
  logical_signed_labels=len(serial_to_readings),labels_with_two_readings=340,
  all_q_ge_43_from_clearance=True,
  uniform_additive_error_at_42=dict(critical_infimum_lower=fixed(eps_lo),critical_infimum_upper=fixed(eps_hi),
      limiting_pair=eps[0][2:],strictly_safe_test_value=fixed(test_eps),exact_sign_required=True),
  scope='Conditional on supplied XXIV gap intervals. Physical observations and zero isolation not evaluated.')
report('independent.json',output)
with (dest/'codes.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['index','low_41','high_41','low_42','high_42','label_minus','label_plus'])
    for n in sorted(E):w.writerow([n,*bins[41][n],*bins[42][n],2*n-2,2*n-1])
print(json.dumps(output,indent=2))
