# Odd-prime saturation of the marked tuples

This independent check uses exact rational group operations and point counts at good reduction. It runs locally, separately from SageMath or PARI/GP. The original ordered inputs are in `../cases.json`. The audit covers all 53 odd primes p with 3 ≤ p ≤ 251, on the six Atlas models and one external control.

| Reported N | Original at 3 | Exact 3-part of index | Replacement of the first point in the enlarged tuple |
|---|---|---:|---|
| 382623908456 | FAIL | 3 | (82, −278) |
| 536670340706 | FAIL | 3 | (64, 88) |
| 814434447535 | FAIL | 3 | (121, 197) |
| 858426129202 | FAIL | 9 | (154, −558), then (168, −226) |
| 896913586322 | PASS | 1 | Unchanged |
| 898281620938 | PASS | 1 | Unchanged |
| 249649566346838 | PASS | 1 | Unchanged outside control |

Every original passes each tested p ≥ 5. Original model-prime tests give 367 full ranks and four exact failures. Each of the four final enlarged tuples passes at all 53 tested primes, for a further 212 full ranks. The corresponding proposed enlarged groups have the same rational span as the originals. The recorded index is relative to the saturation within that span, regardless of any ambient rank upper bound. Primes above 251 remain outside this check. The factors alone do not certify full generation or exact ambient ranks.

## Exact counterexamples

In source point order each row gives coefficients of a sum equal to three times Q. The final line uses Q from the preceding line in position one. Coordinates use the original Weierstrass models.

| Reported N | Q | Coefficients |
|---|---|---|
| 382623908456 | (82, −278) | 1, −1, 1, 1, −1, 1, 0 |
| 536670340706 | (64, 88) | 1, 0, 1, 1, −1, −1, 1 |
| 814434447535 | (121, 197) | 1, −1, −1, 1, −1, −1, 1 |
| 858426129202 | (154, −558) | 1, −1, 1, 1, 1, −1, 1 |
| 858426129202 | (168, −226) | 1, 1, −1, 1, 1, 0, 0 |

The first coefficient is 1, so replacing the first point by Q preserves the old group inside the new one. Independence gives exactly a factor of 3 at each step. The last 3-saturation test in each chain proves there is no further power of 3 in the saturation index. Consequently, in the same height convention, the Gram determinants of the four enlarged tuples equal the original subgroup determinants divided respectively by 9, 9, 9 and 81. These are subgroup determinants. Other basis-dependent data require fresh calculation.

## Verification logic

For each model we count points directly at good primes q. The gcd of q times the group size over the selected torsion witnesses is 1. A prime dividing the rational torsion order must divide each such product by injectivity of reduction on torsion of order prime to q. Hence all seven rational torsion groups are trivial.

For each tested p take auxiliary good primes q different from p with reduction order h divisible by p exactly once. The map obtained by reduction followed by multiplication by h/p is a group homomorphism whose image lies in a cyclic group of order p. Each row records q, h, a zero-based column index i and coefficients v. The verifier checks that the image of the anchor point i is nonzero, has order p, and that each other image equals its claimed multiple of this anchor. This proves that the recorded row vanishes on combinations divisible by p. Full matrix rank over the field of p elements forces every coefficient of such a combination to be divisible by p. With torsion absent, that proves p-saturation. It also implies independence by cancelling a common power of p in any hypothetical nonzero relation.

An incomplete row rank alone would be inconclusive. Here the four deficient matrices have rank six and explicit rational tripling identities prove the failures. The verifier checks all five identities on the original equations, independently of the generation method. It rejects 26 mutations covering false image coordinates, false cardinalities, deficient matrices and negated candidate division points.

## Replay

From this directory use a fresh copy to preserve the recorded outputs.

```sh
python3 -IB verify.py >verify.log
```

The verifier requires only the Python standard library. It uses the original equation and cardinalities computed by the quadratic discriminant at every x. It verifies the input fingerprint, the rows in `witnesses.json`, the initial division points in `division.json` and the remaining chains and new rows in `enlargements.json`. The result is `results.json`. An exit code of zero confirms all stated findings, including the four failures.

Optional regeneration uses NumPy and python-flint. It transforms the curves to monic cubics, searches for independent witnesses, then obtains exact rational candidates from the tripling equation.

```sh
python3 -B generate.py >generate.log
python3 -B divide.py >divide.log
python3 -IB verify.py >verify.log
```

The word “unresolved” in the generation log describes the finite row search before exact division. The five tripling equations resolve all four of those cases. The original tuples and source archive have not been edited.
