# Sharp index thresholds for square-order recovery from a BSD quotient

**NOVA Q / EIT • Paper XXXIV • R04 • Extended preprint**  
[Toni Mladenovski](https://orcid.org/0009-0009-8343-662X) and Mihail Mladenski, equal contributions. Independent researchers, Woodland Park, NJ 07424, USA. Corresponding author Toni Mladenovski, info@eitnetworks.org.

For an index m at least two, the distance to the nearest other positive square gives the sharp threshold e m² < D(2m − 1). We give real determinant bounds, a conditional lattice index theorem and new numerical calculations for 46 elliptic curves over the rationals.

- [Extended preprint](Paper_XXXIV_R04.pdf) with the proofs and per-curve appendices
- [LaTeX source and figures](Paper_XXXIV_R04_LaTeX.zip)
- [Online Resource 1](ESM_1.csv) with the 46 equations and Taylor coefficients. Read decimal fields as text to retain precision.
- [Online Resource 2](ESM_2.zip) with Lean proofs, numerical scripts, inputs, outputs and logs
- [SHA-256 manifest](SHA256SUMS)

## Reproducibility and scope

Verify the manifest with sha256sum -c SHA256SUMS. Extract Online Resource 2, read its README and run bash check_all.sh with the specified software. The strict Lean 4.20.0 build checked 504 named theorems across 18 modules. In the numerical tests all 46 PARI/GP results at 64 digits agreed with the Arb enclosures and all 138 altered controls were rejected. A clean replay reproduced the numerical records.

The analytic routes share exact local PARI arithmetic. The order r is supplied. The 251 lower-order enclosures all contain zero. Exact analytic vanishing, the BSD formula and finiteness of the Tate–Shafarevich group remain separate hypotheses. See Sections 9 and 10 and Appendix F for details. This preprint has not been peer reviewed.

## Rights

The preprint and its text are licensed under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). The authors’ original software is under [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/). Third-party content retains its own terms. No rights in mathematical facts are asserted.
