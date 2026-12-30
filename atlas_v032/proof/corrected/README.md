# Geometry of the enlarged marked subgroups

The four revised point lists are separate from the original data. No full-generation assumption enters this calculation. The unchanged last three lists include the outside eight-point control.

## Reproduction

Run from the directory containing this note, with the original seven inputs at `../cases.json`.

```sh
python3 -IB gram.py > gram.log
python3 -B direct.py > direct.log
```

The rational calculation uses only the Python standard library. The direct run used python-flint 0.9.0 and FLINT 3.6.0. The files source_arb_deeper.json and source_arb_heights.py are byte copies from logs/arb_deeper.json and scripts/arb_heights.py in the prior audit ZIP with SHA-256 1c8ba7160683675ffb3d0752d14321424fc8b3208c93cb5502a0634a0aa49670. Each input is pinned by SHA-256 in the scripts.

## Exact transformations

Columns represent points. At each step the first point is replaced by Q with 3Q = sum cᵢ Pᵢ and c₁ = 1. The long Weierstrass group law verifies the five equalities, including the composed relation for the fourth curve. With d the enlargement index, the new tuple equals the old tuple times T/d. The integer matrix T has columns t, d e₂, …, d eₙ with t₁ = 1. The listed integral inverse is the inverse of T/d. Thus the absolute determinant of the coordinate map is 1/d. The Gram determinant is divided by d². Here d is 3, 3, 3, 9, 1, 1, 1 in input order. These indices compare the two marked subgroups only.

The R1 Arb intervals use the full logarithmic x-height. Intersecting the sum and difference polarization enclosures entrywise gives the initial Gram box. Exact signed interval combinations enclose every entry of the transformed matrix. In gram.json, packed_lower_triangle uses lower triangular row order and both integer endpoints are divided by packed_scale. For a second, matrix-order enclosure, multiply the initial endpoints by their common denominator, add them to form M, and let ρ be the maximum row sum of their differences. M ± ρI, divided by twice the initial denominator, enclose the Gram form in positive semidefinite order. Apply congruence by T/d to both forms. The script checks the reverse congruence and determinant relation on both endpoints, then intersects that determinant enclosure with the rescaled prior Arb determinant.

Each form is factored exactly over the rationals into UᵀDU with positive diagonal D and unit upper triangular U. Each enumeration includes one representative per nonzero antipodal pair up to the largest diagonal entry of the input form. This budget includes all coordinate unit vectors. Recursing from the last coordinate to the first permits integer square-root bounds with no numerical pruning. Sorted vector costs and fraction-free linear elimination yield successive height thresholds. The last threshold is H and V is the dimension-th root of the determinant. Outward decimal rounding and comparisons with N^(1/20) use integer powers. N is the reported conductor in the source table.

The deeper direct run recomputes the heights directly from the final rational point lists using 36 doubling steps and 4,096-bit Arb arithmetic. It verifies strict containment of both polarizations in the transformed Gram intervals and of each determinant in the intersection from the rational approach. Its 204 shifted intervals are intentional negative controls. See direct.json for exact integer bounds and scales.

## Interpretation

For the six additions, two below, three split and one above in the original data become five below and one split for the enlarged subgroups. The sole split is R7-536670340706. The outside control remains below. In all seven cases V < H. No conclusion about an untested prime, the full ambient group or the BSD identity follows from these geometric comparisons.
