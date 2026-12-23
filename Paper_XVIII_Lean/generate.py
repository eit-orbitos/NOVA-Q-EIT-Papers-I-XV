"""Turn the pinned normalized rows into closed Lean statements, without native_decide."""
import hashlib
from pathlib import Path
import sys

pin = "808555cb0b14c3745e8a83061fcbba9a4abe6a7bb902a966c8bdcbace8ad87fb"
data = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(data).hexdigest() != pin:
    raise SystemExit("wrong normalized row stream")
rows = [tuple(map(int, s.split())) for s in data.splitlines()]
if len(rows) != 12676 or any(len(r) != 4 for r in rows):
    raise SystemExit("wrong input layout")
size = 64
counts = []
lines = ["namespace PaperXVIII", "set_option maxRecDepth 8192", "set_option maxHeartbeats 2000000"]
for start in range(0, len(rows), size):
    batch = rows[start:start+size]
    totals = [sum(row[-1] == t for row in batch) for t in (1, 2, 3)]
    counts.append(totals)
    name = f"chunk{len(counts):03}"
    lines.append(f"theorem {name} : batchOK [")
    lines.append(",\n".join("  (" + ", ".join(map(str, r)) + ")" for r in batch))
    lines.append("  ] " + " ".join(map(str, totals)) + " = true := by decide +kernel")
    if len(counts) == 1:
        lines.append("#print axioms chunk001")
if [sum(t) for t in zip(*counts)] != [12195, 433, 48]:
    raise SystemExit("unexpected totals")
lines.append("theorem countCheck :")
for j, expected in enumerate((12195, 433, 48)):
    terms = ", ".join(str(x[j]) for x in counts)
    lines.append(f"  ([{terms}] : List Nat).sum = {expected} ∧")
lines.append("  12195 + 433 = 12628 ∧ 12628 + 48 = 12676 := by decide +kernel")
lines.extend(["#print axioms countCheck", "#print axioms " + name, "end PaperXVIII", ""])
source = Path(__file__).with_name("Certificates.lean").read_text()
Path(sys.argv[2]).write_text(source + "\n" + "\n".join(lines))
print(f"Generated {len(counts)} batches covering {len(rows)} rows")
