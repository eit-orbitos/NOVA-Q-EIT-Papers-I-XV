# Paper XVIII R03 · Lean check R01

**Result — PASS for the stated scope.** GitHub Codespaces ran Lean 4.20.0 on the [verification branch at 2fa6cc7ff198](https://github.com/eit-orbitos/NOVA-Q-EIT-Papers-I-XV/commit/2fa6cc7ff1985df84e93b4a1288a1a7e9853e844). The branch adds a Codespace startup command to [the checked sources](https://github.com/eit-orbitos/NOVA-Q-EIT-Papers-I-XV/tree/1f9e9d57887fc9233305f4b53ddbc0593fe7e9bf/Paper_XVIII_Lean).

Toni Mladenovski and Mihail Mladenski are the authors of the [R03 preprint](../Paper_XVIII_R03/Paper_XVIII_R03.pdf). The check uses the archived residues and compares them with the recorded decisions.

| Check | Outcome |
|---|---|
| R03 input integrity | All 30 entries in the original manifest matched |
| Census and pilot | 12,195 eligible census rows and 481 eligible pilot rows. The pilot also has 25 excluded rows. |
| Recorded outcomes | 12,195 at layer 1, 433 at layer 2 and 48 obstructed |
| Table cross-checks | 184 exact-layer records and 12 comparisons checked against the stored tables |
| Lean | 8 conditional implications, 6 negative examples and 199 batches covering 12,676 rows |
| Local comparison | The exported rows and generated Lean file both matched the SHA-256 values reported by Codespaces |

The count of eligible census rows and the count of first-layer successes happen to be equal. The latter includes both census and pilot rows.

## Reading the result

The 12,628 recorded successes and 48 obstructions describe this finite method on the supplied inputs. An obstruction does not establish that the corresponding group is nontrivial. The hypotheses of the number-theoretic results are inputs to the formal implications. Lean did not derive the Fitting-ideal theorem, the norm relation or the pairing theorem, recompute modular symbols, or prove the general BSD conjecture.

The Python checks bind the tables and their translation to fixed digests. Lean checks the individual classifications, batch counts and totals by kernel reduction. The printed axiom reports for the finite batches are samples from the first and last batch. The script also prints the axiom dependencies of the general implications and the count check.

## Codespaces output

Transcription of the completed LEAN-RESULT.txt displayed in the Codespace. The temporary directory has been abbreviated. The SHA-256 values above the compiler version refer to the exported rows and generated Lean input respectively.

```text
Revision: 2fa6cc7ff1985df84e93b4a1288a1a7e9853e844
Fetching lean-4.20.0-linux.tar.zst
/tmp/<temporary>/lean-4.20.0-linux.tar.zst: OK
PASS R03: 30 SHA-256 entries, 12676 eligible rows, 25 pilot exclusions
PASS tables: 12195 layer 1, 433 layer 2, 48 obstructed, 184 exact, 12 cross-checks
Normalized rows SHA-256 808555cb0b14c3745e8a83061fcbba9a4abe6a7bb902a966c8bdcbace8ad87fb
Generated 199 batches covering 12676 rows
Lean input SHA256 969c9f06b4f8180b6e6185966c06731946d774202bbf47615c485f17697d71bb
Lean (version 4.20.0, x86_64-unknown-linux-gnu, commit 77cfc4d1a4f6, Release)
'PaperXVIII.rankEquality' depends on axioms: [propext, Classical.choice, Quot.sound]
'PaperXVIII.shortBound' depends on axioms: [propext, Quot.sound]
'PaperXVIII.firstBound' depends on axioms: [propext, Quot.sound]
'PaperXVIII.firstCongruence' depends on axioms: [propext]
'PaperXVIII.persistence' depends on axioms: [propext]
'PaperXVIII.obstruction' depends on axioms: [propext, Classical.choice, Quot.sound]
'PaperXVIII.rankThree' depends on axioms: [propext, Classical.choice, Quot.sound]
'PaperXVIII.rankFour' depends on axioms: [propext, Classical.choice, Quot.sound]
'PaperXVIII.rejectBadRows' does not depend on any axioms
'PaperXVIII.chunk001' does not depend on any axioms
'PaperXVIII.countCheck' does not depend on any axioms
'PaperXVIII.chunk199' does not depend on any axioms
PASS LEAN R03 | 8 conditional results | 6 rejection examples | 199 batches | 12676 recorded rows
Layer 1: 12195, layer 2: 433, obstructed: 48. No modular symbols recomputed.
LEAN_EXIT=0
```

For a fresh run, see [the verification instructions](README.md).
