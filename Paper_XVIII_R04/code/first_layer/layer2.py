"""Second-layer (n = 2) test of Theorem 2 for one model and one prime.

Usage: python3 -I layer2.py WORKDIR COEFDIR MODEL_INDEX P OUTDIR

Symbols are computed at q = p, p^2, p^3 with the same fixed-point period
sums as the R03 package (bins.so), so the level-p^2 grid can be compared
byte for byte with the published first-layer digest. Every symbol must
round to a unique integer, the Hecke relations between consecutive levels
are checked exactly, and theta_2 must lie in I^m modulo p^2.
"""
import ctypes as C, hashlib, json, math, sys
from array import array
from pathlib import Path
from flint import arb, acb, ctx, fmpz_poly
from cypari import pari

ctx.prec = 160
work, coefdir, i, p, outdir = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
lib = C.CDLL(str(work / 'bins.so'))
lib.bins.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int64, C.c_void_p]
row = json.load(open(work / 'data/models.json'))[i]
N, m = row['N'], row['rank']
M = math.ceil(3.82 * math.sqrt(N))
sign = (-1) ** m
A = array('i'); A.frombytes((coefdir / f'{i}.bin').read_bytes())
q3 = p ** 3
assert len(A) > M * q3, 'coefficient file too short for level p^3'
e = pari.ellinit(row['ainvs'])
assert int(pari.ellglobalred(e)[0]) == N and int(pari.ellrootno(e)) == sign
ap = int(A[p]); assert ap == int(pari.ellap(e, p)) and N % p and ap % p not in (0, 1)
a1, a2, a3, a4, a6 = row['ainvs']; b2 = a1*a1 + 4*a2; b4 = a1*a3 + 2*a4; b6 = a3*a3 + 4*a6
D = int(e[11])
roots = sorted([z.real for z, t in fmpz_poly([16*b6, 8*b4, b2, 1]).complex_roots() if z.imag.is_zero()])
if D > 0:
    ra, rb, rc = roots; omega = 4*arb.pi() / (rc - ra).sqrt().agm((rc - rb).sqrt())
else:
    ra, = roots; B = b2 + 3*ra; C0 = (3*ra*ra + 2*b2*ra + 8*b4).sqrt()
    omega = 2*arb.pi() / C0.sqrt().agm((2*C0 + B).sqrt() / 2)

def symbols(q):
    z = (-2*arb.pi()/q/arb(N).sqrt()).exp(); zz = z**q
    w = int((zz * 2**55).floor().unique_fmpz()); b = array('d', [0]) * q
    assert lib.bins(A.buffer_info()[0], M, q, w, b.buffer_info()[0]) == 0
    rad = arb(M*(M+1)) / 2**55 + arb(1) / 2**39
    u = z; v = []
    for x in b:
        v.append(arb(x, rad) * u); u *= z
    d = acb.dft(v[-1:] + v[:-1]); err = 4 * zz**M * z / (1 - z)
    assert err < arb('0.01')
    out = {}
    for j in range(1, q):
        if j % p == 0: continue
        k = (-pow(N*j, -1, q)) % q
        val = 4 * (d[j].real + sign*d[k].real + arb(0, err)) / omega
        a = val.unique_fmpz(); assert a is not None, (q, j, val)
        out[j] = int(a)
    assert all(out[j] == out[q - j] for j in out)
    return out

u, v2, v3 = symbols(p), symbols(p*p), symbols(q3)
# Hecke relations between consecutive levels (exact integer identities)
assert sum(u.values()) == 0
assert all(sum(v2[j + p*k] for k in range(p)) == ap*u[j] for j in u)
assert all(sum(v3[j + p*p*k] for k in range(p)) == ap*v2[j] - u[j % p] for j in v2)
digest1 = hashlib.sha256(','.join(map(str, [*u.values(), *v2.values()])).encode()).hexdigest()
# first layer, package convention: h = -((j^(p-1)-1)/p) mod p
co1 = [0]*(m+1)
for j, val in v2.items():
    h = (-((pow(j, p-1, p*p) - 1)//p)) % p
    for k in range(m+1): co1[k] += val*math.comb(h, k)
co1 = [x*pow(4, -1, p) % p for x in co1]
assert not any(co1[:-1])
# second layer: h = -log_{1+p}(j^(p-1)) mod p^2, which reduces to the first-layer h mod p
P2 = p*p; table = {pow(1+p, t, q3): t for t in range(P2)}; assert len(table) == P2
co2 = [0]*(m+1)
for j, val in v3.items():
    h = (-table[pow(j, p-1, q3)]) % P2
    for k in range(m+1): co2[k] += val*math.comb(h, k)
co2 = [x*pow(4, -1, P2) % P2 for x in co2]
assert not any(co2[:-1]), ('theta_2 not in I^m mod p^2', co2)
assert co2[m] % p == ap*co1[m] % p, 'norm relation between layers fails'
b2v = co2[m]
vp = None if b2v == 0 else (1 if b2v % p == 0 else 0)
status = 'PASS_n2' if b2v else 'FAIL_n2'
res = dict(label=row['label'], N=N, m=m, p=p, ap=ap, n1_b=co1[m], n1_grid_sha256=digest1,
           n2_residues_mod_p2=co2, n2_b=b2v, v_p_b=vp, status=status,
           conclusion=('Sha[p^inf]=0 (v_p(#Sha[p^inf]) <= 1 and the order is a square)' if b2v else 'inconclusive at n=2'),
           level3_sha256=hashlib.sha256(','.join(map(str, v3.values())).encode()).hexdigest())
outdir.mkdir(exist_ok=True)
(outdir / f'{row["label"]}_p{p}.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res))
