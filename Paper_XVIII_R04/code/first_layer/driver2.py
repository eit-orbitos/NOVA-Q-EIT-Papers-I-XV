"""n = 2 test from streamed period sums (an_stream output).

Usage: python3 -I driver2.py MODEL_INDEX P S_p.bin S_p2.bin S_p3.bin OUT.json [PILOT_CSV]
Same normalization as R03 layer.py: val = 4 (Re d_j + sign Re d_k) / Omega_full,
k = -(N j)^{-1} mod q, tail bound 4 z^{qM} z/(1-z). The streamed sums enter as
arb balls with radius (2M+64) 2^-63 sum|terms|. Gates: unique integer rounding,
symmetry, Hecke relations between levels p, p^2, p^3, theta_2 in I^m mod p^2,
and the level p/p^2 digest against the published pilot grid.
"""
import csv, hashlib, json, math, os, sys, time
from array import array
from flint import arb, acb, ctx, fmpz_poly
from cypari import pari

ctx.prec = 144
TAILGATE = os.environ.get('TAILGATE', '0.01')  # sanity limit; rigour comes from the ball + unique rounding
STATS = {}
i, p = int(sys.argv[1]), int(sys.argv[2]); fp, fp2, fp3, out = sys.argv[3:7]
pilot = sys.argv[7] if len(sys.argv) > 7 else None
row = json.load(open(os.environ.get('MODELS', 'data/models.json')))[i]
N, m = row['N'], row['rank']; sign = (-1)**m; M = math.ceil(3.82*math.sqrt(N))
e = pari.ellinit(row['ainvs']); ap = int(pari.ellap(e, p)); D = int(e[11])
a1, a2, a3, a4, a6 = row['ainvs']; b2 = a1*a1 + 4*a2; b4 = a1*a3 + 2*a4; b6 = a3*a3 + 4*a6
roots = sorted([z.real for z, t in fmpz_poly([16*b6, 8*b4, b2, 1]).complex_roots() if z.imag.is_zero()])
if D > 0:
    ra, rb, rc = roots; omega = 4*arb.pi() / (rc - ra).sqrt().agm((rc - rb).sqrt())
else:
    ra, = roots; B = b2 + 3*ra; C0 = (3*ra*ra + 2*b2*ra + 8*b4).sqrt()
    omega = 2*arb.pi() / C0.sqrt().agm((2*C0 + B).sqrt() / 2)

def symbols(path, q):
    t0 = time.time()
    raw = array('d'); raw.frombytes(open(path, 'rb').read()); assert len(raw) == 3*q, (path, len(raw), q)
    z = (-2*arb.pi()/q/arb(N).sqrt()).exp(); zz = z**q
    k = (2*M + 64) * 2.0**-63 * 1.0001
    v = [arb(raw[3*t]) + arb(raw[3*t + 1]) + arb(0, k*raw[3*t + 2] + 2.0**-900) for t in range(q)]
    d = acb.dft(v); err = 4 * zz**M * z / (1 - z)
    assert err < arb(TAILGATE), ('tail gate', err)
    ans = {}; rmax = 0.0
    for j in range(1, q):
        if j % p == 0: continue
        kk = (-pow(N*j, -1, q)) % q
        val = 4 * (d[j].real + sign*d[kk].real + arb(0, err)) / omega
        rmax = max(rmax, float(val.rad()))
        a = val.unique_fmpz(); assert a is not None, ('rounding gate', q, j, val)
        ans[j] = int(a)
    assert all(ans[j] == ans[q - j] for j in ans), 'symmetry gate'
    STATS[q] = dict(tail_bound=float(err.upper()), max_ball_radius=rmax)
    print('level q=%d: %d symbols in %.1fs, tail bound %.3g, max radius %.3g' % (q, len(ans), time.time() - t0, float(err.upper()), rmax), flush=True)
    return ans

u, v2 = symbols(fp, p), symbols(fp2, p*p)
assert sum(u.values()) == 0
assert all(sum(v2[j + p*k] for k in range(p)) == ap*u[j] for j in u), 'Hecke gate p -> p^2'
digest = hashlib.sha256(','.join(map(str, [*u.values(), *v2.values()])).encode()).hexdigest()
match = None
if pilot:
    for r in csv.DictReader(open(pilot)):
        if r['label'] == row['label'] and int(r['p']) == p: match = (r['grid_sha256'] == digest)
print('pilot grid digest match (levels p, p^2):', match, flush=True)
co1 = [0]*(m + 1)
for j, val in v2.items():
    h = (-((pow(j, p - 1, p*p) - 1)//p)) % p
    for k in range(m + 1): co1[k] += val*math.comb(h, k)
co1 = [x*pow(4, -1, p) % p for x in co1]
assert not any(co1[:-1])
v3 = symbols(fp3, p**3)
assert all(sum(v3[j + p*p*k] for k in range(p)) == ap*v2[j] - u[j % p] for j in v2), 'Hecke gate p^2 -> p^3'
q3, P2 = p**3, p*p; tab = {pow(1 + p, t, q3): t for t in range(P2)}
co2 = [0]*(m + 1)
for j, val in v3.items():
    h = (-tab[pow(j, p - 1, q3)]) % P2
    for k in range(m + 1): co2[k] += val*math.comb(h, k)
co2 = [x*pow(4, -1, P2) % P2 for x in co2]
assert not any(co2[:-1]), ('I^m gate mod p^2', co2)
assert co2[m] % p == ap*co1[m] % p, 'layer relation gate'
b = co2[m]
res = dict(label=row['label'], N=N, m=m, p=p, ap=ap, M=M, n1_b=co1[m], pilot_grid_digest_match=match,
           n2_b_mod_p2=b, v_p_b=(None if b == 0 else (1 if b % p == 0 else 0)),
           status='PASS_n2' if b else 'FAIL_n2',
           conclusion='Sha[p^inf]=0 (v_p(#Sha[p^inf]) <= 1 and the order is a square)' if b else 'inconclusive at n=2',
           level3_sha256=hashlib.sha256(','.join(map(str, v3.values())).encode()).hexdigest(),
           method='streamed a_n (Fl_elltrace + multiplicativity), 80-bit residue sums, arb DFT',
           tail_gate=TAILGATE, level_stats={str(k): v for k, v in STATS.items()})
json.dump(res, open(out, 'w'), indent=1); print(json.dumps(res))
