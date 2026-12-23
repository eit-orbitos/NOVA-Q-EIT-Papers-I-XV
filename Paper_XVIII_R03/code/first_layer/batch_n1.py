"""Resumable first-layer (n = 1) batch for the remaining eligible atlas cells.

Usage: python3 -I batch_n1.py WORKDIR SHARD NSHARDS OUT.csv [MAXCLASSES]

WORKDIR is an extracted R03 review archive with bins.so built
(g++ -std=c++17 -O3 -shared -fPIC bins.cpp -o bins.so).
Classes are those of results/classes.csv outside the 22 pilot models,
sorted by conductor and dealt round-robin to NSHARDS shards. Eligible
cells are the G and F codes of the R03 screen. The symbol computation is
the R03 fixed-point period sum (same constants and rounding gates as
layer.py), so grid digests are comparable with the pilot. Every cell
that fails a gate is written as ERROR with the reason; nothing is skipped
silently. Rows already in OUT.csv are not recomputed.
"""
import csv, ctypes as C, hashlib, json, math, sys, time, traceback
from array import array
from pathlib import Path
from flint import arb, acb, ctx, fmpz_poly
from cypari import pari

ctx.prec = 144
pari.allocatemem(2**27, int(2.6*2**30), silent=True)  # set once; PARI grows the stack on demand
work, shard, nsh, out = Path(sys.argv[1]).resolve(), int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
maxc = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9
lib = C.CDLL(str(work / 'bins.so'))
lib.bins.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int64, C.c_void_p]
P = [n for n in range(5, 98) if all(n % j for j in range(2, math.isqrt(n) + 1))]
pilot = {json.load(open(work / 'data/models.json'))[i]['label'] for i in range(22)}
index = {r['id']: r for r in csv.DictReader(open(work / 'data/Atlas_V02_index.csv'))}
pilot_classes = {index[l]['class_key'] for l in pilot}
aux = {r['class_key']: r for r in csv.DictReader(open(work / 'results/auxiliary.csv'))}
classes = [r for r in csv.DictReader(open(work / 'results/classes.csv')) if r['class_key'] not in pilot_classes]
classes = [r for r in classes if any(r['p%d' % p] in ('G', 'F') for p in P)]
classes.sort(key=lambda r: (int(r['N']), r['class_key']))
mine = classes[shard::nsh][:maxc]
done = set()
if out.exists():
    done = {r['class_key'] for r in csv.DictReader(open(out))}
fields = ['class_key', 'model', 'N', 'm', 'p', 'ap', 'code', 'status', 'b', 'residues', 'grid_sha256', 'period_basis', 'n2_status', 'n2_b', 'seconds']
fh = open(out, 'a', newline=''); w = csv.writer(fh)
if out.stat().st_size == 0:
    w.writerow(fields)

def omega_of(ainvs):
    a1, a2, a3, a4, a6 = ainvs; b2 = a1*a1 + 4*a2; b4 = a1*a3 + 2*a4; b6 = a3*a3 + 4*a6
    D = int(pari.ellinit(ainvs)[11])
    roots = sorted([z.real for z, t in fmpz_poly([16*b6, 8*b4, b2, 1]).complex_roots() if z.imag.is_zero()])
    if D > 0:
        a, b, c = roots; return 4*arb.pi() / (c - a).sqrt().agm((c - b).sqrt())
    a, = roots; B = b2 + 3*a; C0 = (3*a*a + 2*b2*a + 8*b4).sqrt()
    return 2*arb.pi() / C0.sqrt().agm((2*C0 + B).sqrt() / 2)

def symbols(A, M, N, sign, omega, p, q):
    z = (-2*arb.pi()/q/arb(N).sqrt()).exp(); zz = z**q
    wv = int((zz * 2**55).floor().unique_fmpz()); b = array('d', [0]) * q
    assert lib.bins(A.buffer_info()[0], M, q, wv, b.buffer_info()[0]) == 0, 'bins gate'
    rad = arb(M*(M+1)) / 2**55 + arb(1) / 2**39
    u = z; v = []
    for x in b:
        v.append(arb(x, rad) * u); u *= z
    d = acb.dft(v[-1:] + v[:-1]); err = 4 * zz**M * z / (1 - z)
    assert err < arb('0.01'), 'tail gate'
    ans = {}
    for j in range(1, q):
        if j % p == 0: continue
        k = (-pow(N*j, -1, q)) % q
        val = 4 * (d[j].real + sign*d[k].real + arb(0, err)) / omega
        a = val.unique_fmpz()
        if a is None: raise ArithmeticError('rounding gate')
        ans[j] = int(a)
    assert all(ans[j] == ans[q - j] for j in ans), 'symmetry gate'
    return ans

def run_class(r):
    key = r['class_key']; out_rows = []
    t0 = time.time(); N = int(r['N']); m = int(r['rank']); sign = (-1)**m
    cells = [(p, r['p%d' % p]) for p in P if r['p%d' % p] in ('G', 'F')]
    basis = 'semistable' if all(int(e) == 1 for e in pari.factor(N)[1]) else 'CLN'
    try:
        ainvs = json.loads(aux[key]['ainvs'])
        e = pari.ellinit(ainvs)
        assert int(pari.ellglobalred(e)[0]) == N and int(pari.ellrootno(e)) == sign, 'model gate'
        M = math.ceil(3.82*math.sqrt(N)); limit = max(p for p, _ in cells); L = M*limit*limit + 1
        vec = pari.ellan(e, L)
        A = array('i', [0]); [A.extend(map(int, vec[k:min(L, k + 200000)])) for k in range(0, L, 200000)]
        del vec
        members = [ainvs] + [list(map(int, pari('ellminimalmodel(ellinit(%s))' % x)[:5])) for x in pari.ellisomat(e, 0, 1)[0]]
        omegas = {}
    except Exception as ex:
        for p, code in cells:
            out_rows.append([key, '', N, m, p, '', code, 'ERROR', '', repr(ex)[:60], '', basis, '', '', ''])
        return out_rows, '%s ERROR setup %r' % (key, ex)
    rows = []
    for p, code in cells:
        t = int(A[p])
        try:
            assert N % p and t % p not in (0, 1) or (t == 0 and N % p), 'eligibility gate'
            for model in members:
                key2 = str(model)
                if key2 not in omegas: omegas[key2] = omega_of(model)
                try:
                    u = symbols(A, M, N, sign, omegas[key2], p, p)
                    v = symbols(A, M, N, sign, omegas[key2], p, p*p)
                    break
                except ArithmeticError:
                    continue
            else:
                raise ArithmeticError('rounding gate for every member')
            assert sum(u.values()) == 0, 'central value gate'
            assert all(sum(v[j + p*k] for k in range(p)) == t*u[j] for j in u), 'Hecke gate'
            co = [0]*(m + 1)
            for j, val in v.items():
                h = (-((pow(j, p - 1, p*p) - 1)//p)) % p
                for k in range(m + 1): co[k] += val*math.comb(h, k)
            co = [x*pow(4, -1, p) % p for x in co]
            assert not any(co[:-1]), 'I^m gate'
            dig = hashlib.sha256(','.join(map(str, [*u.values(), *v.values()])).encode()).hexdigest()
            n2s, n2b = '', ''
            if not co[m] and p**3 <= 9409 and len(A) > M*p**3:
                q3, P2 = p**3, p*p
                v3 = symbols(A, M, N, sign, omegas[key2], p, q3)
                assert all(sum(v3[j + P2*k] for k in range(p)) == t*v[j] - u[j % p] for j in v), 'Hecke gate n2'
                tab = {pow(1 + p, s_, q3): s_ for s_ in range(P2)}
                c2 = [0]*(m + 1)
                for j, val in v3.items():
                    h = (-tab[pow(j, p - 1, q3)]) % P2
                    for k in range(m + 1): c2[k] += val*math.comb(h, k)
                c2 = [x*pow(4, -1, P2) % P2 for x in c2]
                assert not any(c2[:-1]) and c2[m] % p == 0, 'I^m gate n2'
                n2s, n2b = ('PASS_n2' if c2[m] else 'FAIL_n2'), c2[m]
            rows.append([key, key2, N, m, p, t, code, 'PASS' if co[m] else 'FAIL', co[m], ' '.join(map(str, co)), dig, basis, n2s, n2b])
        except Exception as ex:
            rows.append([key, '', N, m, p, t, code, 'ERROR', '', str(ex)[:60], '', basis, '', ''])
    sec = round(time.time() - t0, 2)
    return [x + [sec] for x in rows], '%s %d %d %d %d %s' % (key, N, sum(x[7] == 'PASS' for x in rows), sum(x[7] == 'FAIL' for x in rows), sum(x[7] == 'ERROR' for x in rows), sec)

if __name__ == '__main__':
    import multiprocessing as mp
    ctxp = mp.get_context('fork')
    with ctxp.Pool(1, maxtasksperchild=1) as pool:   # fresh process per class: PARI memory is returned
        for r in mine:
            if r['class_key'] in done: continue
            rows_, msg = pool.apply(run_class, (r,))
            for x in rows_: w.writerow(x)
            fh.flush(); print(msg, flush=True)
