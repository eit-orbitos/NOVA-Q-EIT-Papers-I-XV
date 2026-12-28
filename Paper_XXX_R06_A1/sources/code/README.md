# Finite reconstruction experiment

Computational core of Paper XXX R06-A1. The scientific files in run/ and the transcript are identical to the R04 computation. The licence statement is in ../LICENSE.md.

## Reproduce the recorded run

Use a clean directory on Linux x86-64. The recorded runtime is CPython 3.12.16 with the packages in run/requirements.txt, FLINT 3.6.0 and Lean 4.20.0 (commit 77cfc4d1a4f6). Lean uses Std only. No Mathlib download is required. Install dependencies in a separate environment before replay. Put the Lean executable on PATH. Python assertions must be enabled.

```sh
sha256sum -c SHA256SUMS
cd run
python -B replay.py
```

The runner checks the exact run manifest, creates temporary working copies, regenerates all three zero lists, compares the selected output files byte for byte and compiles the Lean proofs. On success its last line includes “PASS_SCOPED full finite replay”. Exit status for the recorded run was 0. The separate two-row negative test must exit 1 because the shared endpoint makes its scan false. The driver checks that diagnostic. The complete transcript is full_replay.log. Keep new logs outside run/ to avoid introducing an unlisted file.

To use existing zero tables, run `python -B replay.py --reuse-zeros` from run/. This mode reports all skipped zero regeneration. Both modes rebuild the remaining numerical and proof stages. New precision tests use the same FLINT runtime on one machine. Neither mode constitutes a second-host replication.

## Files and interpretation

| Location relative to run/ | What is checked |
| --- | --- |
| inputs/XXIII | Two supplied models and point lists. The program verifies the rational map and height separation, 164 pairs of traces, 10,000 indexed ordinates and 46 selected higher-precision zeros. The conductor is supplied. |
| inputs/XXIV/outputs/grid.csv | Original row numbers, gap numerators and root centers. The two gap columns use denominator 2^45. The approximate display columns do not certify the roots. |
| inputs/XXVII | Explicit rectangular restriction used for the signed period. |
| inputs/XXIX | Direct history reconstruction and a second propagation of rational state multiplicities. |
| inputs/XXX | Original interval, energy and phase records, independent rational and symbolic checks, sphere and common-table verification. |
| experiments/ | Fresh 640-bit zeros, 320-bit determinant checks, exact sensitivity controls and the Lean versus rational reading comparison. |
| proofs/ | Theorem sources, executable reading test, CSV generator, 9,999-row kernel certificate and a deliberately false two-row test stored as text. |
| results/ | Computed reference files for the temporal, sensitivity and refined spectral calculations. |

The legacy bindings.json is retained because the unmodified rational checker pins it and reads the historic grid digest. It is a list of earlier hashes, not a list of files required for R04. The reduced working inputs are listed in subset_inputs.json and all current files in SHA256SUMS. The input records were restricted to the two relevant marks. The private historical registry, project specifications and unrelated research archives are excluded. The standalone scripts omit historical inventory checks, source-document hash checks and cross-paper metadata assertions outside this experiment. The private archive replay retained those checks. Equivalent mathematical outputs are compared to the original records. The labels and old energy intervals are unchanged.

## Limits

The 42-bit assertion concerns half-up rounding at t = 1 on the registered grid. At the same precision the original table admits 170 split rows. The narrower table has none. The 15-bit address and 15 fractional bits in the linked memory update have different meanings. The certificate proves a property of the emitted integer triples. Python handles CSV conversion and the numerical libraries handle input enclosures. The direction theorem and memory result are stated in Feedback.lean and Quantized.lean.

The synthetic report suite tests a review rule. Its mock identities do not provide real approval. This is a finite mathematical model. It establishes no solution of an open Millennium Problem, independent certification of every upstream result, physical implementation or measured intelligence. The code has no publication step.

