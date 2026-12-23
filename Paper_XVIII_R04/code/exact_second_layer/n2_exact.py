"""Second layer (n = 2) for census pairs with exact modular symbols from eclib.

For each class: one eclib run (newform from the curve, sign +1) gives the exact symbols
{oo, a/q} at the levels p, p^2 and p^3 for every requested prime p. The scale factor lambda
is accepted only if lambda * (levels p and p^2) reproduces the census first-layer grid
SHA-256 exactly. Gates: integrality, symmetry, the level-p central sum, both Hecke relations
(p -> p^2 -> p^3), theta in I^m modulo p and p^2, and b2 = a_p * b1 = 0 modulo p.
Usage: python3 -I n2_exact.py CELLS.csv OPEN.csv OUT.jsonl WORKERS
"""
import csv, json, os, sys, time, math, hashlib, subprocess, resource
from fractions import Fraction
from multiprocessing import Pool
EXE = os.environ.get('ECMS', './ecms')
CANDS = (1, -1, 2, -2, 4, -4, 8, -8, Fraction(1, 2), Fraction(-1, 2), Fraction(1, 4), Fraction(-1, 4))

def digest(*grids):
    return hashlib.sha256(','.join(map(str, [x for g in grids for x in g.values()])).encode()).hexdigest()

def run_class(task):
    key, ainvs, N, m, pairs = task
    t0 = time.time()
    qs = sorted({q for p, *_ in pairs for q in (p, p*p, p**3)})
    proc = subprocess.run([EXE, *map(str, ainvs), *map(str, qs)], capture_output=True, text=True)
    t_ec = time.time() - t0
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    if proc.returncode != 0:
        return [dict(class_key=key, p=p, status='ERROR', reason='eclib exit %d %s' % (proc.returncode, proc.stderr[:80])) for p, *_ in pairs]
    lines = proc.stdout.split('\n'); hdr = lines[0].split()
    grids = {}; cur = None
    for line in lines[1:]:
        t = line.split()
        if not t: continue
        if t[0] == 'q': cur = int(t[1]); grids[cur] = {}
        else: grids[cur][int(t[0])] = Fraction(int(t[1]), int(t[2]))
    out = []
    for p, ap, target, b1_census in pairs:
        rec = dict(class_key=key, N=N, m=m, p=p, ap=ap, eclib_N=int(hdr[1]), eclib_seconds=round(t_ec, 1), max_rss_kb=rss)
        try:
            assert int(hdr[1]) == N, 'conductor gate'
            q1, q2, q3 = p, p*p, p**3
            lam = None
            for c in CANDS:
                u = {j: x * c for j, x in grids[q1].items()}; v = {j: x * c for j, x in grids[q2].items()}
                if all(x.denominator == 1 for x in (*u.values(), *v.values())):
                    u = {j: int(x) for j, x in u.items()}; v = {j: int(x) for j, x in v.items()}
                    if digest(u, v) == target: lam = c; break
            assert lam is not None, 'first-layer digest gate (no scale reproduces the census grid)'
            w = {j: x * lam for j, x in grids[q3].items()}
            assert all(x.denominator == 1 for x in w.values()), 'integrality gate'
            w = {j: int(x) for j, x in w.items()}
            assert all(w[j] == w[q3 - j] for j in w), 'symmetry gate'
            assert sum(u.values()) == 0, 'central value gate'
            assert all(sum(v[j + p*k] for k in range(p)) == ap*u[j] for j in u), 'Hecke gate p->p^2'
            assert all(sum(w[j + q2*k] for k in range(p)) == ap*v[j] - u[j % p] for j in v), 'Hecke gate p^2->p^3'
            co1 = [0]*(m+1)
            for j, val in v.items():
                h = (-((pow(j, p-1, q2) - 1)//p)) % p
                for k in range(m+1): co1[k] += val*math.comb(h, k)
            co1 = [x*pow(4, -1, p) % p for x in co1]
            assert not any(co1[:-1]), 'I^m gate n1'
            assert co1[m] == int(b1_census) % p, 'b1 agrees with the census'
            table = {pow(1+p, t, q3): t for t in range(q2)}; assert len(table) == q2
            co2 = [0]*(m+1)
            for j, val in w.items():
                h = (-table[pow(j, p-1, q3)]) % q2
                for k in range(m+1): co2[k] += val*math.comb(h, k)
            co2 = [x*pow(4, -1, q2) % q2 for x in co2]
            assert not any(co2[:-1]), 'I^m gate n2'
            assert co2[m] % p == ap*co1[m] % p, 'norm relation gate'
            rec.update(lambda_=str(lam), b1=co1[m], n2_residues_mod_p2=co2, b2=co2[m],
                       v_p_b2=(None if co2[m] == 0 else (1 if co2[m] % p == 0 else 0)),
                       status=('PASS_n2' if co2[m] else 'FAIL_n2'), grid_digest_match=True,
                       level3_sha256=hashlib.sha256(','.join(map(str, w.values())).encode()).hexdigest(),
                       n_level3=len(w), seconds=round(time.time() - t0, 1))
        except Exception as ex:
            rec.update(status='ERROR', reason=repr(ex)[:160])
        out.append(rec)
    return out

if __name__ == '__main__':
    cells, opn, outp, workers = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    C = {(r['class_key'], r['p']): r for r in csv.DictReader(open(cells))}
    tasks = {}
    for r in csv.DictReader(open(opn)):
        c = C[(r['model'], r['p'])]
        tasks.setdefault(r['model'], dict(ainvs=json.loads(c['model']), N=int(c['N']), m=int(c['rank']), pairs=[]))
        tasks[r['model']]['pairs'].append((int(r['p']), int(c['ap']), c['grid_sha256'], c['b1_mod_p']))
    done = set()
    try:
        for line in open(outp): done.add(json.loads(line)['class_key'])
    except FileNotFoundError: pass
    todo = sorted(((k, t['ainvs'], t['N'], t['m'], t['pairs']) for k, t in tasks.items() if k not in done), key=lambda x: -x[2])
    print('classes', len(tasks), 'done', len(done), 'todo', len(todo), flush=True)
    with Pool(workers, maxtasksperchild=1) as pool, open(outp, 'a') as fh:
        for recs in pool.imap_unordered(run_class, todo):
            for rec in recs: fh.write(json.dumps(rec) + '\n')
            fh.flush()
            print(time.strftime('%H:%M:%S'), ' | '.join('%s p=%d %s%s' % (r['class_key'], r['p'], r['status'], '' if r['status'] != 'ERROR' else ' ' + r.get('reason', '')) for r in recs), flush=True)
