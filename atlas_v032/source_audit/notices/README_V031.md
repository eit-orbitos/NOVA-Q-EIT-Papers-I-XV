# Mordell–Weil Atlas V0.3.1

This incremental dataset has 23,711 selected integral models with reported conductor 0 < N < 900,000,000,000. It preserves the 23,705 rows of [V0.3](https://doi.org/10.5281/zenodo.25701841) and adds six previously known seven-point examples. The largest included N is 898,281,620,938. The separate eight-point control has N = 249,649,566,346,838 and is excluded from the count.

## Reproduce

Use CPython 3.11 or later. On GitHub, obtain the unchanged Atlas_V03_Gram_250B.zip from the atlas_v03 directory of this repository or from V0.3 on Zenodo. The new Zenodo package includes that archive. In a fresh directory run

    python3 -B atlas_v031.py Atlas_V03_Gram_250B.zip regenerated

The builder checks the SHA-256 of the original archive and all nine manifest entries before loading its arithmetic routines. It checks every old ID, reported N and tuple length against the original table, then recomputes the seven additional examples. Compare regenerated with tables in the full deposit. For a fresh replay of the 23,705 historical calculations extract the old archive separately and run python3 -B verify.py --jobs 4 and python3 -B transitions.py there. The historical HTML viewer covers V0.3 only.

## Interpretation

The table counts 23,640 triples, 21 quadruples, 20 quintuples, 24 sextuples and six septuples. This is a selection, not an exhaustive search. The inputs come from Michael Rubinstein’s University of Waterloo [rank 7](https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/records/rank_7.html) and [rank 8](https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/records/rank_8.html) smallest-conductor tables, rows 1–6 and 1 respectively, accessed 29 December 2026. Exact ranks and conductors are attributed to those tables. The arithmetic checks only a necessary divisibility condition on N.

The CSV columns follow V0.3. D encloses the determinant for the supplied subgroup, V encloses its s-th root and H encloses the last successive height threshold. All seven examples satisfy V < H. In the six additions both quantities fall below N^(1/20) twice, straddle it three times and both exceed it once. These comparisons are descriptive.

For each new example the certificate lists lower-triangular Gram intervals in row order, divided by scale. For the independent finite check, use X = 4x and Y = 8y + 4a1 x + 4a3. Each triple [p,t,mask] encodes a character on the reduced curve Y² = f(X) at a simple root t. Bit i (starting at zero) records nonsquareness of X_i − t, using f′(t) at the root and the trivial class at infinity. The standard 2-descent character kills doubles. The prime with a root-free cubic gives odd reduction order, excluding rational 2-torsion. Full binary column rank therefore implies independence and saturation at 2 modulo torsion. The builder also rejects a duplicated point in each of seven controls.

These finite certificates give rank lower bounds. They leave upper bounds, odd-prime saturation, analytic ranks and the general BSD identity open in this replay. No Lean verification is claimed. Reproducing an example in dimension eight does not establish induction on rank.

The V0.3 archive remains intact with its original attribution and licensing. Original contributions follow CC BY-NC-ND 4.0. Third-party terms remain unchanged. The authors request no AI training without written permission. AI assisted with software, documentation and testing.
