# Mordell–Weil Atlas V0.3.2

**Data dictionary**  
Toni Mladenovski and Mihail Mladenski · NOVA Q / EIT

## Reading the tables

Use UTF-8 and preserve row and point order. Treat interval endpoints as decimal strings, point coordinates as rational strings and scaled integers as arbitrary-precision integers. Every interval includes both endpoints. Retain exact inputs when computing comparisons.

| Path | Contents |
|---|---|
| `tables/points_23711.jsonl` | One record per model in Atlas order |
| `tables/Gram_23711.csv` | The same models and order with updated subgroup measurements |
| `tables/six_additions.csv` | Six exact algebraic ranks, indices, regulators and all corresponding Gram table fields |
| `tables/six_bases.json` | Ordered array of the six complete basis records from R02 |
| `tables/six_certificates.jsonl` | Six compact certificates for the current bases, each keyed by `id` |
| `control/outside_control.json` | A single rank-eight record, copied byte for byte from R02 |
| `control/outside_rank8.csv` | Measurements for that record in the same format as the six-row table |
| `control/outside_rank8.json` | That record under `input` and its compact certificate under `certificate` |
| `metadata.json` | Counts, exact rank updates, checksums for all eight data files, source pins and historical prefix lengths |

Each point record is `[id,N,[a1,a2,a3,a4,a6],[[x1,y1],…]]` on the equation
\(y^2+a_1xy+a_3y=x^3+a_2x^2+a_4x+a_6\).
The key `id` uniquely identifies a model. Join `tables/six_additions.csv` to `tables/Gram_23711.csv` on `id` to read the six exact rank updates. A missing match leaves the earlier rank status unchanged. The two full tables preserve the first 23,705 V0.3 records byte for byte. These rows retain their original interpretation. The control stays outside all Atlas totals.

## Interpreting a row

The field `s` is the number of points. `N_reported` preserves the historical conductor column name. The six updated models and control have independently checked conductors. The Atlas selects 23,711 models with \(0<N<900\,000\,000\,000\). The selection makes no claim of completeness.

Using the full logarithmic x-height convention, the pairs of columns ending in `_lo` and `_hi` enclose the quantities below.

| Quantity | Interpretation |
|---|---|
| D | Gram determinant on the specified subgroup |
| V | The positive s-th root of D |
| H | Least height threshold allowing s independent subgroup points |
| cap | Descriptive reference \(N^{1/20}\) |

The column `V_lt_H` records strict separation. The columns `V_vs_cap` and `H_vs_cap` locate each quantity relative to the reference. Across the Atlas both fall below it for 10,320 models, 9,535 satisfy V < cap < H and both exceed it for 3,856. The corresponding counts among the six exact rank-seven models are 5, 1 and 0. Only R7-536670340706 remains split.

The enriched CSV files record `algebraic_rank` on the basis of equal `rank_lower`, `mwrank_upper` and `GP_upper`. The 2-Selmer dimension and torsion order are stated separately. The seven full bases have final index 1 and trivial torsion. Their regulator bounds equal the current D bounds. For the earlier 23,705 records, D retains the source subgroup meaning and the tuple length gives a lower bound on rank.

The correction flag `basis_changed` is 1 exactly when the first point was replaced. The other points retain their order. For original subgroup index d the field `divisor` equals d². Dividing the original determinant by that quantity gives the full regulator. Updated bounds use the tighter R02 measurements for all six rows and the external control. Historical classifications refer to the preceding tuples.

## Reading a certificate

The fields `entries` and `scale` encode the row-wise lower triangle of the symmetric Gram matrix. Divide both integers in each pair by the scale. The vectors `successive_lower` and `successive_upper` share the denominator `successive_scale` and their last components enclose H. The rational strings in `regulator_exact_bounds` describe exact endpoints of a bounding interval. Each `tripling_steps` element contains a point Q and coefficients c for the identity \(3Q=\sum_i c_i P_i\). Replace the first point with Q before the next step. For R7-858426129202 this entails two divisions by three.

For the mod-2 witnesses put \(X=4x\), \(Y=8y+4a_1x+4a_3\) and write \(Y^2=f(X)\). Each character triple contains a good prime p, a simple root t of f modulo p and a bit mask of nonsquares among \(X_i-t\). The first point corresponds to the least significant bit. At t use the derivative and at infinity use the trivial class. The root-free prime is in `odd_order_prime`. The odd-prime list and index bound summarize the R02 proof. For detailed witnesses consult the R02 evidence in `proof/`, especially `two/`, `odd/`, `bounds/`, `corrected/` and `remote/`. These finite and descent results address algebraic ranks for the specified curves. Analytic ranks and the general BSD identity remain beyond their scope.

## Source pins

The SHA-256 values in `source_sha256` identify the historical source archives. The distribution contains the verification inputs and results as individual files. See README.md for replay instructions. The primary data tables are byte-identical to the V0.3.2 source tables.
