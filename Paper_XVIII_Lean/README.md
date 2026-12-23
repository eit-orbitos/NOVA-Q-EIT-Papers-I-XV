# Paper XVIII R03 · Lean verification

This companion checks selected implications and the published tables of [Toni Mladenovski and Mihail Mladenski](../Paper_XVIII_R03/README.md). It keeps the [original preprint](../papers/18_Paper_XVIII_R03.pdf) and [R03 archive](../downloads/Paper_XVIII_R03.zip) intact. See [license and attribution](../Paper_XVIII_R03/LICENSE.txt).

## Run from the repository root

On an x86-64 Linux Codespace, use the command below. It downloads the official Lean 4.20.0 release to a temporary directory, checks its SHA-256 digest and removes the directory on exit. Python 3.9+ is required. No Mathlib installation is needed.

```bash
bash Paper_XVIII_Lean/codespace.sh
```

With Lean 4.20.0 on your path, run `bash Paper_XVIII_Lean/check.sh` offline. For the table audit and input generation alone, append `--prepare`. Only the full run can print `PASS LEAN R03`.

## Checks and boundaries

- [Certificates.lean](Certificates.lean) proves the rank and valuation implications given the bounds and evenness in the paper, propagation of divisibility given the reduced recurrence, and the two parity arguments given the low-order implication and derivative bounds. Six negative examples check the treatment of invalid rows.
- [check_tables.py](check_tables.py) verifies the 30 original SHA-256 entries, matches the census and pilot rows to the screening tables, and checks the per-prime totals, 48 obstructed pairs, 184 exact-layer records and 12 cross-checks. It exports 12,676 eligible rows in source order. The four columns are the prime, first residue, second residue and recorded tag. A first-layer success has zero as a placeholder for the unused residue. Tags 1, 2 and 3 denote first-layer success, second-layer success and obstruction.
- [generate.py](generate.py) pins the normalized file by SHA-256 and emits 199 batches of closed propositions. Lean checks every tag and each batch count by kernel reduction, then checks the sums of those counts. The CSV parser, row selection, file digest comparisons and translation into Lean are outside the kernel.
- The arithmetic hypotheses, modular-symbol calculations, norm relation, pairing theorem, analytic enclosures and general BSD conjecture remain outside these proofs. The check uses the supplied tables. It does not provide an independent recomputation of their residues.
