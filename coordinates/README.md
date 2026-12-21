# Five-dimensional scenarios and six-dimensional examples

Toni Mladenovski and Mihail Mladenski · NOVA Q / EIT

## Verify or regenerate

Use Python 3.11 or later in this directory. The script uses the standard library and the adjacent atlas index. The first command reconstructs both tables in memory and checks every byte. The second independently verifies the model invariants, traces and scenario counts.

    python3 -I -B generate.py
    python3 -I -B ../atlas/verify_index.py

To create fresh CSV files, choose a directory that does not exist.

    python3 -I -B generate.py --out ../recreated

The optional --index argument selects another copy of Atlas_V02_index.csv with the same SHA-256. Preserve IDs and fractions as text when importing into spreadsheets. All CSV files include a header.

## Paper X · coordinates_5d.csv.gz

GitHub distributes the five-dimensional table with gzip compression. The bundled verifier decompresses it in memory. The uncompressed file has SHA-256 `3efb89fef92ccb25ba85ed2e91b6d8d9a0078b7e6a7bf8ea8717cac19a464000`.

Each of 23,661 model IDs occurs under four noise probabilities and three tasks. The 283,932 records have the unique key (id, noise_eps, task). The five coordinates are j, rank_recorded, a_p, info_bits and omega_exact. The remaining columns supply context and auxiliary identification.

| Field | Interpretation |
|---|---|
| id, N | Atlas label and conductor. Join by id to the atlas tables. |
| noise_eps, task | Flip probability 0, 0.1, 0.25 or 0.5 and task A, B or C. |
| j, rank_recorded | Exact rational j-invariant and rank recorded in the source. |
| p, a_p | Least good prime at least five and its Frobenius trace. |
| signal | One for a minimum trace in the conductor group, including ties. |
| target | A selects the lexicographically last class, B selects member two, and C complements A. |
| minority_frequency | Exact frequency q of the less common binary signal value, under the uniform distribution on models at N. |
| info_bits | Mutual information of the signal and its noisy message, rounded to 18 decimal places. Zero is written as 0. |
| omega_exact | Exact reduction in optimal binary classification error, written as a reduced fraction or integer. |
| tag3, sign_bit | Three-bit integer floor(abs(c4+c6)/17) mod 8 and the indicator that c4+c6 is positive. |

At flip probability e, information equals h₂(e + (1−2e)q) − h₂(e), where h₂ is binary entropy in bits. The gain uses the best prior classification and the best separate choice at each message value. Both coordinates describe a conductor group in a specified scenario. The normalized information coordinate has no physical energy calibration.

The comparison uses exact q for information equality at fixed e below one half, where the entropy expression is strictly increasing in q. At half noise information is zero. Within each task there are 35 colliding unordered pairs below half noise and 36 at half noise, for 423 occurrences across scenarios. Adding tag3 removes all such collisions. If N is included, sign_bit suffices. The tags were evaluated on this catalogue and carry no general uniqueness guarantee.

## Paper XV · coordinates_6d.csv

This is the five-curve worked example in Section 7, Table 2. Its own inputs, including the LMFDB source links, appear in inputs_6d.csv. The six columns beginning with scaled_ are the min–max scaled values of asinh(j), displayed rank, a₅, ln N, ln Ω and H. Their extrema and densities depend on these five rows alone. No other models are assigned 6D vectors here.

The symbol Ω in this table denotes the real period over all components. The 5D variable omega_exact denotes a decision gain. With regulator R, Tamagawa product T, torsion order t and displayed leading coefficient a, the calculations use F = ΩRT/t², H = ln F, L = ln a, delta = ln(a/F) and cost = delta². The field ratio_fraction is exact for the supplied decimal strings. The logarithms use 120 working decimal digits and typically display 48 significant digits. This preserves reproducibility at the original input precision. The density rho sums exp(−distance²/2) in the scaled space including the self term. The prior normalizes reciprocal densities to sum to one. A ratio near an integer cannot certify the corresponding algebraic group order.

## Sources and terms

The 5D table is derived from the accompanying atlas. See [atlas documentation](../atlas/README.md) for source selection and [John Cremona’s ecdata license](../atlas/ecdata-LICENSE.txt). Sources include [ecdata](https://github.com/JohnCremona/ecdata/tree/6fedd3ab463a70e52061ebc0b04832ad19fd2e01) and [Michael Rubinstein’s tables](https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/index.html). For the five worked examples see the cited [LMFDB](https://www.lmfdb.org/EllipticCurve/Q/) records and [reliability notes](https://www.lmfdb.org/EllipticCurve/Q/Reliability).

The authors offer the original manuscripts, documentation, data and verification software in this edition under CC BY-NC-ND 4.0. Earlier license grants remain in effect. Third-party materials retain their own terms. See [licensing terms](../LICENSE.txt).
