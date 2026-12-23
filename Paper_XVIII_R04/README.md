# Finite certificates and their limits for p-primary Tate–Shafarevich groups of rank three and four elliptic curves

Toni Mladenovski and Mihail Mladenski
NOVA Q / EIT · Paper XVIII · Preprint R04 · 9 pages · 22 December 2026 · not yet independently reviewed

For an elliptic curve over the rationals and a prime p ≥ 5 satisfying standard hypotheses, a Fitting-ideal theorem of Kim and Kurihara turns one exactly computed coefficient of a Mazur–Tate element into a bound for the p-primary part of the Tate–Shafarevich group. With the Cassels–Tate pairing, a first-layer coefficient prime to p, or a second-layer coefficient of valuation one, proves that this part is trivial. A norm relation shows that a pair failing at the first layer is decided at the second. Across all 567 atlas classes with conductor at most 102,126 and the 21 rank-four models, at every eligible prime from 5 to 97, all 12,676 eligible curve–prime pairs are decided: 12,628 are certified and 48 are provably out of reach of the method. The paper also states what finite computation cannot give, including the Birch and Swinnerton-Dyer formula in rank two and higher.

[Read the preprint](Paper_XVIII_R04.pdf) · [LaTeX source](Paper_XVIII_R04.tex) · [Rights and permissions](LICENSE.txt) · [Citation](CITATION.bib)

## What changed in R04

R04 corrects Proposition 2.5(ii) and its proof. If b₁ = 0 and b₂ = 0, every applicable layer of Theorem 2.1 has exponent at least 2, so the method never proves that the p-primary part vanishes. R03 also stated that the order is then 1 or p². That needs a layer with bₙ ≠ 0 and v_p(bₙ) equal to 2 or 3: Theorem 2.1 gives s ≤ 3 for the valuation s of the order, and the Cassels–Tate pairing makes s even, so s is 0 or 2. A zero coefficient does not meet the hypothesis of Theorem 2.1, and an exponent of 4 or more also allows p⁴. The status paragraph and the version line are updated. No computed result, table or count changed. The 48 out-of-reach pairs are the same.

`lean/Correction_2_5.lean` checks the corrected valuation logic in Lean 4.20.0 without Mathlib. It shows that the R03 wording does not follow (an exponent of 4 allows the even value 4), that no layer gives a valuation of at most 1, and that an exponent v gives the bound p² exactly when v ≤ 3. Under Lemma 2.4 this means v = 2 or v = 3. The arithmetic inputs remain those of the paper. Run `bash lean/check.sh` with Lean 4.20.0 installed. In GitHub Codespaces, `bash lean/codespace.sh` fetches a digest-pinned Lean 4.20.0 into a temporary folder and runs the same check.

## What changed in R03

R03 adds every program and input to `code/`, so each step can be rerun from this package alone: the screening, first-layer and analytic second-layer programs of the Paper XVII R03 archive and its Batch 01 and Batch 03 supplements, with the atlas index and screening tables they read, and the exact second layer. No result changed. Rerunning the first two census classes from this package reproduces all 44 of their cells.

## What changed in R02

R01 left 184 census pairs at primes from 23 to 97 waiting for the second layer. R02 decides all of them with exact modular symbols from Cremona's eclib: 181 are certified and 3 are out of reach. In every one of these pairs, twice the exact symbols reproduce the census first-layer grids at p and p² byte for byte. On 12 pairs that the analytic method had already decided, the exact method gives the same coefficient. No eligible pair remains open.

## Files

- `Paper_XVIII_R04.pdf` and `Paper_XVIII_R04.tex`: the preprint (pdfLaTeX; `latexmk -pdf Paper_XVIII_R04.tex`).
- `lean/`: Lean 4.20.0 check of the corrected Proposition 2.5(ii): `Correction_2_5.lean`, `check.sh`, `codespace.sh` and `lean-toolchain`.
- `data/census_cells_N_le_102126.csv`: one row per eligible pair of the 566 census classes, with the method used at the second layer.
- `data/pilot_cells.csv`: all 506 pairs of the 22 pilot models.
- `data/second_layer_exact_p_ge_23.csv`: the 184 exact second-layer records, with residues and SHA-256 digests of the level-p³ grids.
- `data/crosscheck_exact_vs_analytic.csv`: the 12 pairs computed by both methods.
- `data/census_by_prime.csv`, `data/obstructed_pairs.csv` and `data/summary.json`: Table 2, Appendix A and Table 1.
- `code/first_layer/`: screening (`screen.py`), the pilot first layer (`coeff.py`, `layer.py`, `bins.cpp`), the census runner with the analytic second layer at p ≤ 19 (`batch_n1.py`), the pilot second layer (`layer2.py`; `an_stream.c`, `ap_range.c` and `driver2.py` for p ≥ 41), and their inputs in `data/` and `results/`.
- `code/exact_second_layer/`: `ecms.cc` and `n2_exact.py`.

## Reproducing the computations

Use Python 3.12 with `cypari==2.5.7` and `python-flint==0.9.0`. On Ubuntu 24.04 also install `libpari-dev`, `libec-dev`, `libntl-dev` and `libgmp-dev`.

First layer and analytic second layer for the census (run inside `code/first_layer/`):

    g++ -std=c++17 -O3 -shared -fPIC bins.cpp -o bins.so
    python3 -I batch_n1.py . SHARD NSHARDS OUT.csv [MAXCLASSES]

Classes are taken in order of conductor, without the 22 pilot models, and split round robin into `NSHARDS` shards. Compare `grid_sha256`, `b` and `n2_b` in `OUT.csv` with `data/census_cells_N_le_102126.csv`.

Exact second layer (run inside `code/exact_second_layer/`):

    g++ -O2 -std=c++17 ecms.cc -o ecms -lec -lntl -lgmp
    ECMS=./ecms python3 -I n2_exact.py ../../data/census_cells_N_le_102126.csv OPEN.csv OUT.jsonl 2

where `OPEN.csv` lists the pairs with columns `model,N,p,ap`. Compare `b2` and `level3_sha256` with `data/second_layer_exact_p_ge_23.csv`.

The pilot first layer uses `coeff.py` and `layer.py` as in the Paper XVII R03 archive (`python3 -I coeff.py INDEX 97 WORK` then `python3 -I layer.py INDEX 97 WORK results`).

## Inputs the results rely on

- Kim and Kurihara, Int. Math. Res. Not. 2021, Theorem 1.14, used as in Paper XVII R03.
- For non-semistable conductors, the integrality of the analytic first-layer symbols uses the preprint of Chi, Liu and Nie, arXiv:2610.25672v2, which the authors have not independently checked.

## Rights

**[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)** applies to the authors' original contributions, including the programs in `code/`. Credit the authors and share only unadapted copies for noncommercial purposes. Third-party software, including eclib, PARI/GP and Arb, remains under its own license. See LICENSE.txt.

Run `sha256sum -c SHA256SUMS.txt` from this folder to check the files.
