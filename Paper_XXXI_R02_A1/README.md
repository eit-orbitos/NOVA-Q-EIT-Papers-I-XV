# Holographic Evidence Memory for the Millennium Problems

*A typed five-coordinate archive, statement fidelity, and finite cross-domain checks*

Toni Mladenovski and Mihail Mladenski · Paper XXXI · R02-A1 · 27 December 2026

[Zenodo DOI 10.5281/zenodo.25700889](https://doi.org/10.5281/zenodo.25700889) · [Preprint](Paper_XXXI_R02_A1.pdf) · [A3 poster](NOVA_Q_HSpace_R02_A1_Poster.pdf) · [GitHub](https://github.com/eit-orbitos/NOVA-Q-EIT-Papers-I-XV/tree/main/Paper_XXXI_R02_A1) · [Toni Mladenovski on ORCID](https://orcid.org/0009-0009-8343-662X)

A partial record can preserve a state while losing the question that led to it. In the worked example, the same moon glyph appears in two requests. An invalid time step prevents one from committing. The poster shows where the two histories diverge. Its QR code opens the version DOI. The printed SHA-256 identifies the deposited manuscript.

## What the tests establish

The Lean modules check reversible byte transport, query recovery, address arithmetic and abstract receipt contracts. The reader accepts one specified synthetic profile. The arithmetic results depend on supplied source intervals. These finite checks make no claim to solve a Millennium Prize Problem. Native SageMath, Magma, SafeVerify and Comparator were not used for this run. The archived Sage receipt is a check of previously generated data.

| Evidence | Source | Run output |
| --- | --- | --- |
| 15 original Lean declarations | [ProofMemory.lean](code/ProofMemory.lean) | [Axioms](logs/lean.log) |
| 10 extended Lean declarations | [AuditR02.lean](code/AuditR02.lean) | [Axioms](logs/lean_r02.log) |
| Two false propositions, both rejected | [Negative sources](source/negative/) | [Expected failures](logs/lean_negative.log) |
| 46 records at four precisions and 251 leading minors | [Baseline](code/experiments.py) and [extension](code/numeric_r02.py) | [Baseline](logs/results.json) and [extension](logs/numeric_r02.json) |
| 132 baseline controls, 30 reader, gate and address cases, 5 arithmetic cases | [Gate](code/evidence_gate.py) and [audit](code/audit_gate_r02.py) | [Gate cases](logs/gate_r02.json) and [arithmetic](logs/numeric_r02.log) |
| 106 citations, including 20 source-reported DOI identifiers | [Audit](logs/reference_audit.csv) | [Scope](logs/reference_summary.json) |

The 19 declarations with no printed axioms and six with listed standard axioms have no printed dependency on sorryAx. The two negative files must fail independently with their expected diagnostics. The 167 negative cases exclude the Lean controls. Source identity and theorem validity are separate checks.

## Reproduce

Verify the archive manifest first with `sha256sum -c SHA256SUMS.txt` from the extracted directory. Use a disposable copy for replay because the runner regenerates logs and figures. The included code is complete for Paper XXXI. The following two separately archived supplements are the inputs required by the numerical experiments. Verify their bytes, since a changed input is intentionally rejected.

| Exact input | Source | SHA-256 |
| --- | --- | --- |
| Paper_I_R05_Supplement.zip | [Paper I R05](https://doi.org/10.5281/zenodo.25699272) | `4714383238341ed8ec59701965bd4a7a092f93296059e60bb2791fc45021bd95` |
| Paper_II_R05_A1_Supplement.zip | [Paper II R05-A1](https://doi.org/10.5281/zenodo.25699273) | `dbb41ae5ab88d4c3e9a22006f8bb4b387713b905f41ccffe5a7fe77dfcaf609e` |

The recorded platform is CPython 3.12.16 on Linux x86-64, FLINT 3.6.0 and Lean 4.20.0, commit 77cfc4d1a4f6. Set the following absolute paths to local files.

```bash
python -m pip install -r requirements.txt
export LEAN=/path/to/lean-4.20.0-linux/bin/lean
export PAPER_I_SUPPLEMENT=/data/Paper_I_R05_Supplement.zip
export PAPER_II_SUPPLEMENT=/data/Paper_II_R05_A1_Supplement.zip
bash run_r02_a1.sh
```

The runner builds a clean temporary tree and enforces the archived diagnostics and byte-level output pins. A different platform can change output formatting. Inspect the diff before interpreting any mismatch. To check the positive modules alone, run `lean code/ProofMemory.lean` and `lean code/AuditR02.lean` with Lean 4.20.0.

## Rebuild the paper and poster

Use XeLaTeX with Latin Modern and DejaVu Sans Mono. Run XeLaTeX three times from the package root. The poster generator also uses Inter, Space Grotesk, Noto Sans CJK and DejaVu. Set the font paths in a working copy to match your system. A rebuilt PDF may have a different byte digest. Regenerate the poster with that exact PDF.

```bash
for pass in 1 2 3; do xelatex -halt-on-error Paper_XXXI_R02_A1.tex; done
python -m pip install -r poster-requirements.txt
python code/poster_r02_a1.py Paper_XXXI_R02_A1.pdf NOVA_Q_HSpace_R02_A1_Poster.pdf
```

The poster script verifies all 4,224 byte positions and decodes the QR code in both PDF and PNG renderings. The two historical R02 checksums in Appendix C document provenance. The earlier private manuscripts are not part of this distribution. See [terms for this edition](LICENSE.md).
