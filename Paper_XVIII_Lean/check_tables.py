"""Verify Paper XVIII R03 file integrity and internal table consistency.

Inputs are the authors' screening tables and recorded residues. This does not
recompute modular symbols or establish arithmetic hypotheses of the paper.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

MANIFEST = "e2cdfb194bc6ab57b4f5d82ca7f059c03dadc824d90fa673466f498ea5a40582"
EXPORT = "808555cb0b14c3745e8a83061fcbba9a4abe6a7bb902a966c8bdcbace8ad87fb"
PRIMES = tuple(p for p in range(5, 98) if all(p % d for d in range(2, p)))
OUTCOMES = {"certified_n1": 1, "certified_n2": 2, "obstructed": 3}


def require(test, detail):
    if not test:
        raise ValueError(detail)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(root):
    manifest = (root / "SHA256SUMS.txt").read_bytes()
    require(digest(manifest) == MANIFEST, "unexpected R03 manifest")
    entries = manifest.decode().splitlines()
    require(len(entries) == 30, "manifest length")
    for entry in entries:
        expected, name = entry.split("  ", 1)
        require(digest((root / name).read_bytes()) == expected, name)

    def table(name):
        with (root / (name + ".csv")).open(encoding="utf-8", newline="") as f:
            yield from csv.DictReader(f)

    # The pilot lists all primes. The census lists only eligible prime pairs.
    screen = {}
    census_ids = set()
    for r in table("code/first_layer/results/classes"):
        pilot = r["rank"] == "4" or r["id"] == "5077a1"
        if not pilot and int(r["N"]) > 102126:
            continue
        key = r["id"] if pilot else r["class_key"]
        if not pilot:
            census_ids.add(key)
        for p in PRIMES:
            code = r["p" + str(p)]
            require(code in {"A", "B", "F", "G"}, (key, p, code))
            if pilot or code in {"F", "G"}:
                require((key, p) not in screen, ("repeat", key, p))
                screen[key, p] = (pilot, r["N"], r["rank"], code)
    models = {r["class_key"]: r["ainvs"] for r in table("code/first_layer/results/auxiliary")
              if r["class_key"] in census_ids}
    census = list(table("data/census_cells_N_le_102126"))
    pilots = list(table("data/pilot_cells"))
    counts = [Counter(), Counter()]
    by_prime = {p: Counter() for p in PRIMES}
    exact, analytic, blocked, output = {}, {}, set(), []
    for pilot, rows in enumerate((census, pilots)):
        for r in rows:
            key = r["model" if pilot else "class_key"]
            p, ap, code = int(r["p"]), int(r["ap"]), r["code"]
            k = (key, p)
            require(screen.pop(k, None) == (pilot, r["N"], r["rank"], code), ("screen", k))
            require(pilot or models[key] == r["model"], ("model", k))
            excluded = "B" if int(r["N"]) % p == 0 else "A" if ap % p == 1 else ""
            first, second = r["b1_mod_p"], r["b2_mod_p2"]
            outcome = r["outcome"]
            counts[pilot][outcome] += 1
            if excluded:
                label = {"B": "excluded_bad", "A": "excluded_anomalous"}[excluded]
                require(pilot and code == excluded and outcome == label and
                        not (first or second or r["grid_sha256"]), ("exclusion", k))
                continue
            require(code in {"F", "G"} and re.fullmatch("[0-9a-f]{64}", r["grid_sha256"]), k)
            b1, b2 = int(first), int(second or 0)
            require(0 <= b1 < p and bool(second) == (b1 == 0), ("layer 1", k))
            require(0 <= b2 < p*p and b2 % p == 0, ("layer 2", k))
            tag = 1 if b1 else 2 if b2 else 3
            require(OUTCOMES.get(outcome) == tag, ("outcome", k))
            method = "" if b1 else "analytic" if pilot or p < 23 else "exact_eclib"
            if not pilot:
                require(r["n2_method"] == method, ("method", k))
                by_prime[p][outcome] += 1
                if method:
                    (exact if method == "exact_eclib" else analytic)[k] = r
            if tag == 3:
                blocked.add((key, r["N"], p, ap, method))
            output.append(f"{p} {b1} {b2} {tag}\n")
    require(not screen and len(census_ids) == 566, "missing screen rows")
    require(counts[0] == dict(certified_n1=11727, certified_n2=421, obstructed=47), "census")
    require(counts[1] == dict(certified_n1=468, certified_n2=12, obstructed=1,
                              excluded_bad=8, excluded_anomalous=17), "pilot")

    for r in table("data/census_by_prime"):
        p = int(r["p"])
        c = by_prime.pop(p)
        require(int(r["eligible"]) == sum(c.values()) and
                all(int(r[t]) == c[t] for t in (*OUTCOMES, "open")), ("by prime", p))
    require(not by_prime and len(blocked) == 48, "census coverage")
    for r in table("data/obstructed_pairs"):
        blocked.remove((r["model"], r["N"], int(r["p"]), int(r["ap"]), r["n2_method"]))
    require(not blocked and len(exact) == 184 and len(analytic) == 284, "pair coverage")
    for r in table("data/second_layer_exact_p_ge_23"):
        p = int(r["p"])
        k = r["class_key"], p
        c = exact.pop(k)
        require(all(r[t] == c[t] for t in ("N", "ap", "b1_mod_p", "b2_mod_p2", "outcome"))
                and r["residues_mod_p2"] == "0 0 0 " + c["b2_mod_p2"]
                and r["scale_lambda"] == "2" and r["first_layer_grid_reproduced"] == "True"
                and int(r["level_p3_symbols"]) == p*p*(p-1)
                and re.fullmatch("[0-9a-f]{64}", r["level_p3_sha256"]), ("exact", k))
    require(not exact, "missing exact pairs")
    for r in table("data/crosscheck_exact_vs_analytic"):
        k = r["class_key"], int(r["p"])
        require(analytic.pop(k)["b2_mod_p2"] == r["b2_analytic"] == r["b2_exact"]
                and r["agree"] == "True", ("cross-check", k))
    require(len(analytic) == 284 - 12, "cross-check count")
    summary = json.loads((root / "data/summary.json").read_bytes())
    for i, group in enumerate(("census", "pilot")):
        require(summary[group]["outcomes"] == counts[i], group)
    total = counts[0] + counts[1]
    require(summary["total"] == dict(eligible=len(output), obstructed=total["obstructed"],
                                    certified=total["certified_n1"] + total["certified_n2"],
                                    open=0), "totals")
    normalized = "".join(output).encode("ascii")
    require(digest(normalized) == EXPORT, "unexpected normalized row stream")
    return normalized


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path,
                        default=Path(__file__).resolve().parent.parent / "Paper_XVIII_R03")
    parser.add_argument("--export", type=Path, help="write p b1 b2 tag, one eligible pair per line")
    args = parser.parse_args()
    data = verify(args.root)
    if args.export:
        require(not args.export.resolve().is_relative_to(args.root.resolve()),
                "write the Lean input outside the R03 source directory")
        args.export.write_bytes(data)
    print("PASS R03: 30 SHA-256 entries, 12676 eligible rows, 25 pilot exclusions")
    print("PASS tables: 12195 layer 1, 433 layer 2, 48 obstructed, 184 exact, 12 cross-checks")
    print("Normalized rows SHA-256", digest(data))


if __name__ == "__main__":
    main()
