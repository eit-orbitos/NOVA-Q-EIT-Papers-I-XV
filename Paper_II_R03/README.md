# Auditing Rank and Leading-Coefficient Evidence for Elliptic Curves of Conductor Below 1,000,000

Toni Mladenovski and Mihail Mladenski · NOVA Q / EIT · Paper II · R03 · 21 December 2026

[Read the paper](Paper_II_R03_N1M.pdf) · [Citation](CITATION.bib) · [CC BY-NC-ND 4.0](LICENSE.txt)

Toni Mladenovski and Mihail Mladenski (2026). *Auditing Rank and Leading-Coefficient Evidence for Elliptic Curves of Conductor Below 1,000,000*. NOVA Q / EIT Research Series, Paper II, R03. Zenodo. https://doi.org/10.5281/zenodo.25303922 

## What changed

The census still covers all recorded ranks only below 500,000. The high-rank audit adds 14,173 selected models to the 9,488-model baseline. The upper interval has partial coverage. A model ID, conductor, shared j-invariant and recorded isogeny class are different keys. The exact Q-isomorphism check rejects all 40 candidate pairs with equal j. Among 22,049 recorded classes, 525 have members on both sides of the invariant cuts.

## Geometric representation and publication history

On 21 December 2026, **Toni Mladenovski and Mihail Mladenski** published the [Mladenovski–Mladenski 5D Mordell–Weil Energy-Information Atlas V0.2](https://doi.org/10.5281/zenodo.25510928) and the [series dataset](https://doi.org/10.5281/zenodo.25505520). The atlas gives each of the 23,661 selected elliptic curve models a point in a five-dimensional coordinate space for each of 12 scenarios. The sample covers 22,049 recorded isogeny classes with conductor $N < 1{,}000{,}000$. Coverage from 500,000 to 1,000,000 is partial.

For each scenario the coordinates are the $j$-invariant, recorded rank, Frobenius trace at the selected good prime, mutual information in bits and reduction in classification error. The last two depend on the scenario and the conductor group. Four noise levels and three tasks yield [283,932 coordinate records](../coordinates/README.md). Different models can share coordinates. The [separate 6D example](https://doi.org/10.5281/zenodo.25532555) covers five curves.

**Prior work reviewed on 22 December 2026.** Curves and generators appear in earlier public resources, including [Cremona’s tables](https://johncremona.github.io/ecdata/), the [LMFDB](https://www.lmfdb.org/EllipticCurve/Q/Completeness) and [Rubinstein’s tables](https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/index.html). [He, Lee, Oliver and Pozdnyakov](https://arxiv.org/abs/2204.10140) also studied rank and Frobenius traces. A search of public records and literature, including DataCite and arXiv, found no publication predating 21 December 2026 that combined this same model selection, five coordinate definitions and twelve scenarios. This finding is limited to the sources reviewed. It establishes no priority for the underlying curves, their geometry or the individual invariants.

## Reproduction

This directory contains the public PDF, results, scripts, row-level checks, and the previous Paper II archive. To rerun the offline audit, first put [02_MW_Atlas_V02_Certificates.zip](https://zenodo.org/records/25507859/files/02_MW_Atlas_V02_Certificates.zip?download=1) in source/ without extracting it. It is the unchanged dataset already released with the series. Its SHA-256 must equal `9b3734ac9729a43783fb158ec034fbaaa0521372845dde4515241117eff7068e`. The script validates that digest before processing.

From this folder run

    python3 -I -B tools/audit.py

Python 3.11+ uses the standard library offline. The script verifies the two input ZIP hashes, replays the supplied atlas, coordinate and witness checks, recomputes the selection counts, compares two external control records and tests rational duplicates. It compares seven result files byte for byte, normalizing line endings. Use --out NEW_DIRECTORY to produce separate outputs.

For the independent all-rank census replay, obtain the 50 files from the pinned allcurves tree below, keeping original line endings. Extract source/02_MW_Atlas_V02_Certificates.zip in a temporary directory. Run Node.js 18 or newer with paths to the external files and the extracted index.

    node tools/replay_allcurves.cjs /path/to/ecdata/allcurves /path/to/atlas/Atlas_V02_index.csv

The 118,184,327 bytes of external allcurves records are not bundled. tools/allcurves_50.csv gives Git IDs, SHA-256 and the 50 per-shard results. For each rank, aggregate the models_r and classes_r columns. The V8 replay used the same inspectShard code on all 50 downloaded shards. The Node.js parser was tested on the first shard. The comparison used a shared source lineage.

## Inputs and terms

- Paper II R02-A2 in source/02_Paper_II_R02_A2_ND1.zip is the historical manuscript and metadata, including a separate 234446.a1 addendum. Its PDF is also in the public series. The current revision is described in this directory.
- The Atlas V0.2 archive includes the model tables, points, coordinate data, verifiers and ecdata license. See https://doi.org/10.5281/zenodo.25507859 and https://doi.org/10.5281/zenodo.25510928.
- Original ecdata source https://github.com/JohnCremona/ecdata/tree/a86863f0b7e10496cc45169a3c0b8ff3d55d298a/allcurves and atlas snapshot 6fedd3ab463a70e52061ebc0b04832ad19fd2e01 share Git tree 2ab5fe8bc9b78a5c7ec3d9060a3dc74b771ad037.
- source/controls.csv records two LMFDB comparisons with the source URLs. These are decimal cross-checks. They give no rigorous analytic error bound.
- Source SHA-256 values are pinned in tools/audit.py and SHA256SUMS.txt. Inputs retain their original terms. The old Paper II and Atlas distribution notice is CC BY-NC-ND 4.0 for the authors' contributions. See LICENSE.txt for the terms for this edition.

## Results and limits

- results/model_audit.csv records invariants and quotient diagnostics. The index d is blank in the baseline. results/coverage.csv gives class set intersections, distinct conductors and maximum discrepancies. The column within_cuts tests both Rubinstein bounds.
- results/same_j_pairs.csv lists all 40 exact power tests. results/control_checks.csv compares six numerical fields. The three text logs record the fresh source verifications.
- Integrity, original atlas replay, point witness replay, coordinate reconstruction, comparison and duplicate tests passed. All 11 supplied negative witness tests rejected corruptions. No new independent L-function evaluation, complete upper-range census, general proof of analytic rank, or all-prime saturation is claimed.
