# NOVA-Q OS and the seven Millennium Problems

**Paper XXX · R06-A1 · 27 December 2026**  
Toni Mladenovski and Mihail Mladenski · Independent research, New Jersey, USA

[Read the paper](Paper_XXX_R06_A1_Final.pdf) · [Zenodo DOI 10.5281/zenodo.25701806](https://doi.org/10.5281/zenodo.25701806) · [Source directory](https://github.com/eit-orbitos/NOVA-Q-EIT-Papers-I-XV/tree/main/Paper_XXX_R06_A1) · [Reference table](Paper_XXX_R06_A1_References.csv)

## What the experiment measures

Can a measurement recover a spectral index and an additional sign after a sequence of mathematical transformations? On a fixed grid of 9,999 consecutive zeta-zero gaps, nearest rounding of the specified energy at time one separates the indices at 42 fractional bits. Four rows suffice to exhibit a collision at each lower nonnegative integer precision. The sign requires an oriented flux. A 15-bit address for 19,998 states and a 15-fractional-bit memory update answer different questions.

The lower bound requires the four witness readings to be admissible. The upper bound requires all admitted readings to lie within their respective certified rows. The Lean proofs check finite relations under these hypotheses. The comparison on two hosts uses the same Lean and FLINT implementations. The experiment establishes no solution of an open Millennium Problem and makes no claim of experimental validation of a device.

## Reproduce the results

Extract the code and proofs ZIP from the DOI record or use this complete directory. Work from the directory containing this README. Keep new outputs and virtual environments outside the directory. Run Python with assertions enabled.

```sh
sha256sum -c SHA256SUMS
python -B verify.py
python -B verify.py --extra
python -B verify.py --full
```

1. The default command uses the standard library. It checks the inventory, code and input hashes, the two sets of host results, and the PDF and listing identities.
2. The extra mode requires Lean 4.20.0 (commit 77cfc4d1a4f6) on PATH. It builds both proof paths, checks the two expected rejections and recompiles the printed modules.
3. The full mode repeats the experiment with 512- and 640-bit tables, 46 checks at 1024 bits and two independent integer audits. Use CPython 3.12.16 on Linux x86-64 with a python alias, python-flint 0.9.0 (FLINT 3.6.0), SymPy 1.14.0 and mpmath 1.3.0. Install the pinned dependencies from code/run/requirements.txt in a separate environment. The two-worker setting applies to the 640-bit stage. These commands do not start a Codespace.

## Files and evidence

| Path | Contents |
| --- | --- |
| code/run/ | Computational inputs, Lean proofs and certificate, Python experiments, numerical tables and replay driver. |
| extra/ | Witness.lean, Threshold.lean and the original proof verifier. See pages 48–49 and 54–57. |
| r04_evidence/ | Separate local and Codespaces transcripts, mpmath sample, control tests and integer checkers. The default local run used four workers at 640 bits. The two-worker local transcript matches the remote transcript exactly. |
| r05_evidence/ | Two clean Lean paths, nine direct outputs per host, the decoder examples and rejection controls. The official transcripts agree across 29 lines. |
| results/ | Numerical replay, comparison data, printed-listing checks and the PDF audit. |
| manuscript/ | Complete LaTeX source, figure generators, six vector figures and the proof-listing generator. |
| tools/ | PDF, figure and listing checks. |

The scientific inputs, proof sources, numerical outputs and manuscript are preserved. The public comparison scripts read the included files directly. Packaging scripts and manifests were adapted to omit machine identifiers, setup diagnostics, transfer archives, earlier PDFs and internal notes. Historical development labels in the preserved sources and simulated decisions belong to the earlier experiments. The six background documents described in Section 12 are outside this distribution. The numerical inputs used here are included.

## Check the manuscript

The PDF audit uses PyMuPDF 1.26.6. Figure regeneration uses NumPy 2.3.5 and Matplotlib 3.10.8. The PDF rebuild uses Tectonic 0.17.0 with its TeX bundle and DejaVu fonts. It compares text, link targets, outline and all 62 rendered pages.

```sh
python -B tools/audit_pdf.py
python -B tools/check_listings.py
python -B tools/rebuild_figures.py
python -B tools/rebuild_pdf.py
```

## Citation and rights

Toni Mladenovski and Mihail Mladenski (2026). *NOVA-Q OS and the seven Millennium Problems*. Paper XXX, R06-A1. Zenodo. [10.5281/zenodo.25701806](https://doi.org/10.5281/zenodo.25701806).

[Earlier version R03](https://doi.org/10.5281/zenodo.25694182) · [Companion paper XXXI](https://doi.org/10.5281/zenodo.25700889) · [Corresponding author on ORCID](https://orcid.org/0009-0009-8343-662X)

The manuscript and original figures use CC BY-NC-ND 4.0. The authors’ original software uses PolyForm Noncommercial 1.0.0. See [licence terms](LICENSE.md).
