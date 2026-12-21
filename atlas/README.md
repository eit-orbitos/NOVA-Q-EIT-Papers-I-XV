# Mladenovski–Mladenski 5D Atlas V0.2

Toni Mladenovski and Mihail Mladenski · Research dataset for Papers II, X and XI

This dataset compares two numerical estimates of a normalized Taylor coefficient for 23,661 labeled elliptic curve models over the rationals. It also tests how many additional bits distinguish models that share five recorded coordinates. The catalogue contains 23,640 models of recorded rank three and 21 of recorded rank four. The extension is a selection and gives a lower count for the defined population, subject to those classifications. Completeness up to conductor one million is unproved.

## Run the checks

With Python 3.11 or later, run the following from the dataset directory. The scripts use only the standard library, require no network access and write no output files.

    python3 -I -B verify.py

This command checks the eight named files in SHA256SUMS.txt and runs both verification stages. A nonzero exit indicates a failed check. Run the second stage alone with the following command.

    python3 -I -B verify_index.py

The first stage checks the two disjoint cohorts, row joins, numerical columns, determinant scaling, outward rounding and counts. The second recomputes j-invariants, traces by finite-field point counting, label tags, task gains and collisions. The checks use supplied conductors, class assignments, ranks, derivatives and height data. They do not perform descent, prove saturation, evaluate the L-functions afresh or audit the independent validity of those inputs.

## Numerical results

| Cohort | Models | Largest observed deviation from 1 in A | Largest observed deviation from 1 in B |
|---|---:|---:|---:|
| V0.1, N below 500,000 | 9,488 | 1.9462 × 10⁻¹⁶ | 1.9458 × 10⁻¹⁶ |
| Additions, 500,000 ≤ N < 1,000,000 | 14,173 | 1.0968 × 10⁻³⁴ | 8.6149 × 10⁻²⁰ |

The published precision varies across rows. Read labels as text, j as an exact fraction and all decimal values as strings or arbitrary-precision numbers. Spreadsheet conversion to binary floating point can erase the reported differences.

The quotient at recorded rank r is the derivative of order r at 1 divided by r!, multiplied by the square of the torsion order, and divided by the product of the real period over all components, the Tamagawa product and the height determinant. Identifying the Taylor coefficient as the leading term requires an argument for its order of vanishing.

Both calculations used PARI 2.15.4 through cypari 2.5.7. A used ellanalyticrank with 35 requested decimal digits and threshold 10⁻¹⁶. B used lfun at the recorded order with 20 requested digits. Both use the recorded regulator for V0.1. On the additions, A uses the corrected determinant computed in PARI and B uses the midpoint of the stored Arb determinant bounds. The calculations share software and data. Observed differences provide no rigorous bound on the analytic error.

All 14,173 sensitivity intervals for the quotient include one. Only the determinant varies. The verification recomputes the endpoints with exact fractions of the printed factors and rounds outwards at 40 decimal places. The verifier reconstructs the addition ratios using the printed period and local factors. The two separately rounded PARI normalizers allow absolute comparison tolerances of 10⁻³⁰ for A and 10⁻¹⁹ for B. These tolerances apply to the internal reconstruction only. The original 9,488 rows have no such intervals. Numerical agreement neither establishes the Birch and Swinnerton-Dyer conjecture nor determines the order of the Tate–Shafarevich group.

## Tables

- **Atlas_V02_23661.csv** joins all models by id. N is the conductor. rank_recorded identifies the stated rank. cohort and determinant_source give the method context. ratio_analyticrank and ratio_lfun hold methods A and B. The index, determinant endpoints and containment flag are blank where no extension calculation applies.
- **Atlas_V02_14173.csv** gives the detailed additions. The index d describes the original span inside the corrected span. In 3,967 rows d exceeds one. Multiplying ratio_before by d squared gives ratio up to rounding. No second correction is needed. reg_lower and reg_upper bound the corrected determinant and pari_det is the A estimate. ratio_low, ratio_high, sensitivity_width and conditioning_contains_one concern the quotient. derivative, leading, rank_numeric, tamagawa_product, torsion and omega_all are A inputs or outputs. constant_fixed_order and ratio_check are B outputs. relative_coefficient_gap compares the two Taylor coefficients. nearest_square is diagnostic.
- **Atlas_V01_components.csv** supplies the printed regulator, root number, local product, torsion order and the period and derivative from each numerical route. These fields reproduce both early-cohort ratios.
- **Atlas_V02_index.csv** contains the derived invariants c4, c6, j, the least good prime p ≥ 5, its trace a_p, the source code, recorded class and member, the signal and two tags. Labels beginning with EI are local model identifiers. The index omits upstream point lists and original table rows.

## The finite identification test

For a uniform choice within a conductor group, signal equals one at every minimum trace, including ties. The signal passes through a binary channel with flip probability 0, 0.1, 0.25 or 0.5. Task A tests membership in the lexicographically last class, B tests whether the member index equals two, and C complements A. Each scenario compares the five fields j, recorded rank, a_p, mutual information in bits and reduction in optimal classification error. Neither conductor nor prime is part of that comparison.

At fixed noise below one half, information increases strictly with the smaller signal frequency on the interval from zero through one half. That frequency therefore gives an exact equality key. At half noise all information is zero. The risk calculation uses rational probabilities.

There are 35 colliding unordered pairs per task below half noise and 36 at half noise. The twelve scenarios have 283,932 row occurrences and 423 pair occurrences. The tag floor(|c4 + c6| / 17) modulo 8 distinguishes all models within each scenario. One group of eight shows that three fixed additional bits are necessary. When the conductor is visible, six pairs remain and the bit indicating c4 + c6 > 0 separates each pair. The divisor 17 was chosen on this sample. Other catalogues need their own tests.

## Sources and preparation

The V01 cohort uses John E. Cremona’s [ecdata](https://github.com/JohnCremona/ecdata/tree/6fedd3ab463a70e52061ebc0b04832ad19fd2e01) at the linked revision. Its Artistic License 2.0 is preserved verbatim in ecdata-LICENSE.txt. This distinct atlas selects the high-rank cohort, computes additional invariants and numerical comparisons and reorganizes the data into four tables. It installs nothing and leaves the upstream dataset untouched.

The extension follows the source precedence of Paper X. R denotes 13,545 models from Michael Rubinstein’s [Elliptic curves by rank](https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/index.html). RI denotes 438 additional isogenous models. D denotes 183 models from further 2-descent and DI denotes seven additional isogenous models from that search. The source census has discriminant and invariant selection limits. The numerical comparison tables and tags are derived research outputs. No upstream download or generator table is bundled.

During preparation both result tables were matched byte for byte to their archived numerical outputs and restored copies. The component table projects and joins the two early-cohort calculations. The index uses the integral models in the two cohorts to calculate c4 and c6, checked against the stored labels, j values, traces and tags. A separate preparation check compared the original records in twelve scenarios with the recalculated fields. Only the derived summary data needed for the offline checks are included here.

The license file applies to ecdata. Third-party contributions retain their own terms. See the distribution’s top-level license for the authors’ contributions.
