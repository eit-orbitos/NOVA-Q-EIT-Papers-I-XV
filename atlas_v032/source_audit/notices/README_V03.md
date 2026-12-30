# Mordell–Weil Atlas V0.3 · Gram bounds for 23,705 selected models

Toni Mladenovski and Mihail Mladenski · NOVA Q / EIT · 27 December 2026

This companion adds the ordered rational tuples and two-sided height comparisons for 23,705 selected integral equations over Q. It retains 9,488 historical models and 14,173 additions, then adds 20 tuples of length five and 24 of length six. The conductor field obeys 0 < N ≤ 250,000,000,000. Its maximum is 33,265,115,083. This selection is incomplete. N is reported. The divisibility check alone cannot identify a conductor.

## Contents and replay

Open MW_Atlas_Gram_250B.html locally in a current web browser to filter by conductor, view the signed matrix bounds and export a selected record. The viewer needs no network access.

Use Python 3.10 or later. No network or third-party Python package is needed.

    python3 -B verify.py --jobs 4

The optional argument --export NEW.jsonl writes every computed triangular Gram box and successive threshold interval, with exact integer scales. Preserve the input point order. Read point coordinates and the interval endpoints as text. For a quick inspection, use --index 23705 to recompute just the final record. The full check regenerates the arithmetic columns, including the endpoints, from points.jsonl. SHA256SUMS covers the other files.

Each line of points.jsonl holds the label, reported conductor, Weierstrass coefficients in order a1,a2,a3,a4,a6 and an ordered list of affine point pairs. The long equation is y²+a1 xy+a3 y = x³+a2 x²+a4 x+a6. The table Gram_23705_R01.csv uses the full logarithmic x-height. The column s records tuple length. D bounds the determinant on the supplied subgroup. V bounds its s-th root. H bounds the least height permitting s independent elements of this subgroup. The cap is the illustrative value N^(1/20) inherited from Paper XXI. All displayed endpoints are rounded outwards. The two tests use exact comparisons before formatting.

All 23,705 lower Gram forms are positive definite. In every row V < H. Both scales lie below the cap in 10,315 cases and above in 3,856. The 9,534 split rows have V below the cap and H above. The data establish rank lower bounds for these marked subgroups. Upper rank, full generation, analytic rank, the leading coefficient identity and the general Birch and Swinnerton-Dyer conjecture require separate evidence.

## Sources and changes

The first cohort derives from the historical NOVA Q / EIT Mordell–Weil Atlas V0.1 and John E. Cremona’s ecdata, https://github.com/JohnCremona/ecdata/tree/6fedd3ab463a70e52061ebc0b04832ad19fd2e01 . This distribution reorganizes selected data from the authors’ working tables and recomputes new Gram bounds. The original ecdata distribution remains available at that link. Its Artistic License 2.0 is included. This is a separate project.

For the second cohort see Paper X V0.2, https://doi.org/10.5281/zenodo.25510928 and the series data, https://doi.org/10.5281/zenodo.25507859 . Input credits include Michael Rubinstein’s tables at https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/index.html . The extension uses the ordered Atlas tuples of Paper II R05-A1, https://doi.org/10.5281/zenodo.25699273 . The register of Paper XIX, https://doi.org/10.5281/zenodo.25659320 , supplies its 44 additional models. When an equation occurs twice the Atlas order is retained. The selected points may generate proper subgroups. No published V0.2 file is replaced.

## Rights and research status

Copyright © 2026 Toni Mladenovski and Mihail Mladenski. Original contributions are offered under CC BY-NC-ND 4.0, https://creativecommons.org/licenses/by-nc-nd/4.0/ . Third-party materials retain their original terms. The authors request no AI training without their written permission. This request adds no conditions to the Creative Commons license. AI-assisted tools supported implementation, checking and editing. Independent peer review remains open.

## Comparison with the earlier Atlas

Run python3 -B transitions.py to check both ordered tuples for the 23,661 earlier models. File selected.csv records the earlier selected points S and their archived subgroup determinant bounds, historically called reg_lower and reg_upper. File transitions.csv gives the integral matrices U in P = S U, where P is the list in points.jsonl. The comparison uses the exact group law and d = |det U|. The supplied determinant is d squared times the selected determinant. In 3,967 cases d exceeds one. All 71,004 point identities hold in the rational group. All 23,661 rescaled intervals lie inside the corresponding new outward bounds. The index is relative to these two spans. These tests do not assume the selected list is a basis of the full free group.
