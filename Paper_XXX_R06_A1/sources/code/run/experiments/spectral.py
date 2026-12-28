"""Paper XXX, sections 5 to 7. Recompute zeros, spectrum and decoder.

Run python -B spectral.py INPUT_ROOT NEW_OUTPUT_DIR [--workers 4].
Append --reuse-zeros PATH only to recheck a previously recorded fresh.tsv.
The new and archived zero calculations both use FLINT. They are distinct runs,
not independent software libraries. The determinant check uses the displayed
matrix directly. The older grid is consulted only after a fresh root enclosure.
"""
import argparse
import csv
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
import shutil

import flint
from flint import arb, arb_mat, ctx
from indexed import BITS, TOTAL, regenerate

PINS = {
    "XXIII/data/zeros512.tsv": "dac47cf12f9fbd2b07c92781237c6c15e093b8665eedde7ba826131171e70280",
    "XXIV/outputs/grid.csv": "af4c795f7818c41c9ac8693ca3fb8e067a3b8e19987e5a53c856402089386d94",
    "XXX/data/energy.csv": "0aff6e40dd7e68994df34dc2a2e69caf72348693b7f886b84e88f16a7afe0c92",
    "XXX/data/resolution.json": "9ea7cef02f65d1b7b35f917899de82fc493ff1c211289236e9c099cc7dba9de4",
}
QMAX = 56
A = 1 << 160
D = 1 << 45
EYE = arb_mat([[int(i == j) for j in range(4)] for i in range(4)])


def check(ok, where):
    if not ok:
        raise ArithmeticError(f"unverified at {where}")


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def strict_inside(value, printed):
    # Test the visible decimal endpoints, without enlarging the archive radius.
    mid, rad = map(arb, printed[1:-1].split(" +/- "))
    return mid - rad < value < mid + rad


def ordinates(old, new):
    out = []
    with old.open() as a, new.open() as b:
        for n, (original, fresh) in enumerate(zip(a, b, strict=True), 1):
            i, ref = original.strip().split("\t")
            j, val = fresh.strip().split("\t")
            z = arb(val)
            check(int(i) == int(j) == n and z > 0 and z.rel_accuracy_bits() > 610, n)
            check(strict_inside(z, ref), ("ordinate", n))
            check(not out or out[-1] < z, ("order", n))
            out.append(z)
    check(len(out) == TOTAL, "number of zeros")
    return out


def root_centres(coupling, n):
    # The matrix is D + xR. Propose two small roots from the diagonal by
    # Newton iteration. No correctness assumption on the proposals is needed.
    x = coupling / 10
    mat = arb_mat([[0, 10*x, 3*x, 0],
                   [10*x, arb(17)/20, 7*x, 2*x],
                   [3*x, 7*x, arb(27)/20, 8*x],
                   [0, 2*x, 8*x, arb(21)/10]])
    pol = mat.charpoly()
    der = pol.derivative()
    centres = []
    for y in [arb(0), arb(17)/20]:
        for _ in range(8):
            y = (y - pol(y)/der(y)).mid()
        centres.append(int((A*y).floor().unique_fmpz()))
    a, b = centres
    # Four disjoint sign-changing brackets for a degree-four determinant
    # leave exactly one root in each, in increasing order.
    points = [arb(k)/A for k in [a-1, a+1, b-1, b+1]] + [arb(17)/10, arb(23)/10]
    check(all(l < r for l, r in pairwise(points)), ("test order", n))
    for y, sign in zip(points, (1, -1, -1, 1, -1, 1), strict=True):
        check(sign * (mat - EYE*y).det() > 0, ("determinant", n, y))
    return a, b


def energy(g):
    return arb(1)/2 + (-2*g).exp()/4


def floor57(e):
    # A single rigorous floor at 57 bits fixes half-up rounding at every
    # precision 0 through 56 by dropping low bits after adding the half unit.
    v = (e * (1 << (QMAX+1))).floor().unique_fmpz()
    check(v is not None, "energy floor")
    return int(v)


def quantize(x, q):
    return (x + (1 << (QMAX-q))) >> (QMAX + 1 - q)


def sweep(rows):
    counts = []
    pairs_at_41 = []
    for q in range(QMAX+1):
        last = None
        overlaps = split = 0
        for n, lo, hi in rows:
            left, right = quantize(lo, q), quantize(hi, q)
            split += (left != right)
            if last is not None and last[1] <= right:
                overlaps += 1
                if q == 41:
                    pairs_at_41.append([last[0], n, right])
            last = n, left
        counts.append(dict(bits=q, ambiguous_neighbors=overlaps, split_intervals=split))
    first = next(r["bits"] for r in counts if r["ambiguous_neighbors"] == 0)
    return dict(first_disjoint=first, intersections_41=pairs_at_41,
                multibin_42=counts[42]["split_intervals"], scan=counts)


def read_rows(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def audit(root, out):
    ctx.prec = 768
    zeros = ordinates(root/"XXIII/data/zeros512.tsv", out/"fresh.tsv")
    ctx.prec = 320
    tau = arb.pi()*2
    grid = read_rows(root/"XXIV/outputs/grid.csv")
    energies = read_rows(root/"XXX/data/energy.csv")
    check(len(grid) == len(energies) == TOTAL-1, "rows")
    novel = {}
    with (out/"refined.csv").open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["index", "lambda1_num", "lambda2_num", "low_floor57", "high_floor57",
                    "bin41", "bin42"])
        for i, (l, r) in enumerate(pairwise(zeros), 1):
            spacing = (r-l)/tau * (l/tau).log()
            coupling = arb(3)/(50*(1+spacing**6))
            check(spacing > 0 and 0 < coupling < arb(3)/50, ("coupling", i))
            a, b = root_centres(coupling, i)
            row = grid[i-1]
            c, d = int(row["y0_num"]), int(row["y1_num"])
            g0, g1 = int(row["gap_lower_num"]), int(row["gap_upper_num"])
            check(int(row["n"]) == i and (g0, g1) == (5*(d-c-2), 5*(d-c+2)), ("grid", i))
            check(all(abs(t - k*(A >> 44))+1 < (A >> 44)
                      for t, k in [(a,c), (b,d)]), ("root containment", i))
            lo, hi = arb(5*(b-a-2))/(2*A), arb(5*(b-a+2))/(2*A)
            check(arb(g0)/D < lo < hi < arb(g1)/D, ("gap containment", i))
            low, high = floor57(energy(hi)), floor57(energy(lo))
            check(low == high, ("narrowed floor", i))
            w.writerow([i, a, b, low, high, quantize(low,41), quantize(low,42)])
            novel[i] = (low, high)
    published, refined = [], []
    clearance, previous, seen = None, None, set()
    for info in energies:
        n = int(info["index"])
        check(n in novel and n not in seen, ("index", n))
        seen.add(n)
        a, b = int(info["lo_num"]), int(info["hi_num"])
        row = grid[n-1]
        check([a,b] == [int(row["gap_lower_num"]), int(row["gap_upper_num"])], ("join", n))
        low, high = energy(arb(b)/D), energy(arb(a)/D)
        check(strict_inside(low, info["low_energy"]) and strict_inside(high, info["high_energy"]),
              ("archive energy", n))
        if previous:
            prev_id, prev_gap, prev_low = previous
            check(prev_gap < a and prev_low - high > arb(1)/(1<<43), ("clearance", n))
            candidate = (a-prev_gap, prev_id, n)
            clearance = min(clearance, candidate) if clearance is not None else candidate
        previous = n, b, low
        check(floor57(low) <= novel[n][0] <= novel[n][1] <= floor57(high), ("refined bin", n))
        published.append((n, floor57(low), floor57(high)))
        refined.append((n, *novel[n]))
    broad = sweep(published)
    narrow = sweep(refined)
    check(broad["scan"] == json.loads((root/"XXX/data/resolution.json").read_text()), "57 rows")
    check(clearance == (850, 6934, 4150), "nearest pair")
    check(broad["first_disjoint"] == 42 and broad["multibin_42"] == 170, "paper thresholds")
    check(all(not r["ambiguous_neighbors"] for r in broad["scan"][42:]), "higher resolutions")
    return dict(status="PASS_SCOPED", indexed_zeros=len(zeros), regenerated_precision=BITS,
                python_flint=flint.__version__, flint=flint.__FLINT_VERSION__,
                containment_precision=768, matrix_and_energy_precision=ctx.prec,
                determinant_signs_per_matrix=6, matrices=len(grid), root_brackets_checked=2*len(grid),
                root_centres_denominator=str(A), root_radius_numerator=1,
                gap_denominator=D, closest_gap_units_and_indices=clearance,
                all_broad_energy_clearances_gt_2pow_minus43=True,
                energy_endpoints_strictly_enclosed=2*len(grid),
                recorded=broad, refined=narrow, inputs_sha256=PINS,
                files_sha256={p:digest(out/p) for p in ["fresh.tsv","refined.csv"]})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("--workers", type=int, default=4)
    cli.add_argument("--reuse-zeros", type=Path)
    args = cli.parse_args()
    for name, pin in PINS.items():
        check(digest(args.root/name) == pin, ("input digest", name))
    args.out.mkdir(parents=True, exist_ok=False)
    if args.reuse_zeros:
        shutil.copyfile(args.reuse_zeros, args.out/"fresh.tsv")
        print("Using supplied zero enclosures. No new zero run in this invocation.")
    else:
        regenerate(args.out/"fresh.tsv", args.workers)
        print("Completed fresh 640-bit FLINT zero run.")
    result = audit(args.root, args.out)
    (args.out/"summary.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    for key in ["recorded", "refined"]:
        print(key, {k:v for k,v in result[key].items() if k != "scan"})
    print(result["status"])


if __name__ == "__main__":
    main()
