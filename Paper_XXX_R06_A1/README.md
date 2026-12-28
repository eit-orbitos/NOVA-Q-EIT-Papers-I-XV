# NOVA-Q OS and the seven Millennium Problems

**Paper XXX · R06-A1 · Toni Mladenovski and Mihail Mladenski**  
27 December 2026 · Independent research, New Jersey, USA

[Read the paper](Paper_XXX_R06_A1_Final.pdf) · [Download the code and proofs](Paper_XXX_R06_A1_Code_Proofs.zip) · [SHA-256 checksums](Paper_XXX_R06_A1_SHA256SUMS.txt) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25701806)

## Which measurements preserve an index?

On a fixed grid of 9,999 consecutive zeta-zero gaps, the energy measurement separates the indices at 42 fractional bits. Four rows exhibit collisions at all lower nonnegative integer precisions. Recovering the extra sign needs an oriented flux. The 15-bit address and the 15-fractional-bit memory update concern different operations.

The paper identifies the required interval and admissibility hypotheses. The finite model makes no claim to solve any open Millennium Problem.

## Inspect and reproduce

- [Instructions and scope](sources/README.md)
- [Complete computational experiment](sources/code/run/) and [Lean certificate](sources/code/run/proofs/)
- [Witness.lean](sources/extra/Witness.lean) and [Threshold.lean](sources/extra/Threshold.lean)
- [Numerical comparison](sources/r04_evidence/Comparison/result.json) and [Lean results](sources/r05_evidence/comparison.json)
- [LaTeX source](sources/manuscript/main.tex) and [102 references](sources/Paper_XXX_R06_A1_References.csv)

Run the following inside the extracted ZIP or the sources directory. The first command checks the recorded runs, the second recompiles the Lean 4.20.0 proofs and the third repeats the full numerical experiment with Arb. See the source README for dependencies.

```sh
python -B verify.py
python -B verify.py --extra
python -B verify.py --full
```

## Citation and rights

Mladenovski, T. and Mladenski, M. (2026). *NOVA-Q OS and the seven Millennium Problems*. R06-A1. Zenodo. [10.5281/zenodo.25701806](https://doi.org/10.5281/zenodo.25701806).

[Earlier version](https://doi.org/10.5281/zenodo.25694182) · [Paper XXXI](https://doi.org/10.5281/zenodo.25700889) · [Toni Mladenovski on ORCID](https://orcid.org/0009-0009-8343-662X)

The manuscript and original figures use CC BY-NC-ND 4.0. The authors’ original software uses PolyForm Noncommercial 1.0.0. See [licence terms](LICENSE.md).
