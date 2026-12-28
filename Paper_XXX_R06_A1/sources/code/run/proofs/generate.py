"""Emit the finite Lean proof object from the unmodified Paper XXX code table."""
import csv
import hashlib
import io
from pathlib import Path
import sys


PIN = "6678ab6593e38538cf2938a3e71ef29d521b903af7c008d9cab9cc013bf57d52"


def emit(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != PIN:
        raise ValueError("unexpected codes.csv digest")
    rows = [(int(r["index"]), int(r["low_42"]), int(r["high_42"]))
            for r in csv.DictReader(io.StringIO(data.decode("ascii")))]
    if [r[0] for r in rows] != list(range(1, 10000)):
        raise ValueError("unexpected index set")
    rows.sort(key=lambda r: (r[1], r[2], r[0]))
    print("import Bins\nnamespace Nova.Bins\nset_option maxRecDepth 4096")
    print("set_option maxHeartbeats 2000000")
    print("-- Input codes.csv SHA-256", PIN)
    chunks = []
    floor = 0
    for i in range(0, len(rows), 96):
        sub = rows[i:i+96]
        top = sub[-1][2]+1
        name = f"block{i}"
        print(f"def {name} : List Row := [")
        print(",\n".join(f"  ⟨{n}, {a}, {b}⟩" for n, a, b in sub)+"]")
        print(f"theorem {name}_checked : Verified {floor} {top} {len(sub)} {name} :=")
        print("  ⟨by decide +kernel, by decide +kernel⟩")
        chunks.append((name, floor, top, len(sub)))
        floor = top
    level = 0
    while len(chunks) > 1:
        merged = []
        for i in range(0, len(chunks)-1, 2):
            a, low, _, m = chunks[i]
            b, _, top, n = chunks[i+1]
            name = f"level{level}_{i}"
            print(f"def {name} : List Row := {a} ++ {b}")
            print(f"theorem {name}_checked : Verified {low} {top} {m+n} {name} :=")
            print(f"  join {a}_checked {b}_checked")
            merged.append((name, low, top, m+n))
        if len(chunks) % 2:
            merged.append(chunks[-1])
        chunks = merged
        level += 1
    name = chunks[0][0]
    print(f"def table42 : List Row := {name}")
    print("""theorem certificate42 :
    table42.length = 9999 ∧ (∀ r ∈ table42, r.lo ≤ r.hi) ∧
    table42.Pairwise (fun r s => r.hi < s.lo) ∧ UniqueReadings table42 :=""")
    print(f"  certify {name}_checked")
    print("end Nova.Bins\n#print axioms Nova.Bins.certificate42")


if __name__ == "__main__":
    emit(Path(sys.argv[1]))
