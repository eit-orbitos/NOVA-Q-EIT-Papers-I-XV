# Native validation of V0.3.2

The archived run used SageMath 10.10 and standalone PARI/GP 2.17.4 in a separate temporary directory. All proof flags were enabled. No repository checkout was edited by the test. The script reads the original seven R02 tuples, replaces the first points on the four affected models and binds the resulting ordered tuples to a compact JSON SHA-256. The first line of run.txt also matches the digest computed directly from the released six bases followed by the separate control.

Each result row lists N, the mwrank upper bound, 2-Selmer dimension, Sage saturation index, GP lower and upper bounds with supplied points, GP lower and upper bounds without supplied points, and the regulator multiplied by 10^20 and rounded to the nearest integer. The group order of the torsion subgroup is one in every case. The checks cover curve membership and conductor. Sage full saturation returns index one. GP checks saturation with bound 252. Both the initial and GP-saturated height determinants agree with the Sage regulator through the recorded rounding. Sage used 256-bit regulator arithmetic and GP used 90 decimal digits. The interval certificates come from R02's Arb proof. Numeric agreement is an additional cross-check.

The first attempt stopped at a Python round call on a Sage RealNumber. The final run used the Sage .round() method, restarted all seven tests, exited with status 0 and produced empty standard error. The five file digests in remote.sha256 were observed on the host and matched after local transcription. They are reproducibility checks, without a third-party signature.

## Fresh native run

Use a SageMath Python environment with gp on PATH. From this directory run the commands below on the verified inputs. Redirect output outside the extracted package to preserve its manifest.

```sh
sha256sum -c remote.sha256
out=$(mktemp -d)
python -B -u check032.py cases.json > "$out/run.txt" 2> "$out/run.err" && test ! -s "$out/run.err" && diff -u run.txt "$out/run.txt"
```

Versions can affect the flags printed on line two. The remaining lines must agree. See ../proof/bounds/PROOF.md and ../proof/odd/ for the index bound and finite witnesses.
