# From a finite list of primes to an all-prime index

**Scope.** The result concerns the primitive closure of each marked subgroup of the free Mordell-Weil group. It becomes a statement about the entire free group once a separate rank upper bound agrees with the tuple length. The finite-prime checks alone would leave every larger prime unresolved. The explicit index bound below closes that gap.

The metric convention is the full logarithmic x-height used in the original Atlas. The height is the squared norm. A convention using half this height would also have to rescale every Gram determinant by the corresponding power of two.

## Reproduction and dependencies

Verify the package manifest and rerun odd/verify.py from its own directory. The pinned files cases.json and r1_summary.csv are included in the parent directory. Then run `python3 -B index_bound.py` in this directory. The script uses the Python standard library and exact integers and fractions. The two inputs from the prior audit are hash-pinned. The script reads the newly verified finite-prime records from ../odd/results.json. Their local scope remains unchanged. The index conclusion here depends on those separately verified records, the exact enlargement identities, and the prior Gram and 2-saturation results.

Each odd-index enlargement preserves 2-saturation. Indeed the map from the old lattice modulo 2 to the enlarged lattice modulo 2 is an isomorphism since the change of basis has odd determinant. The exact index of the marked subgroup H in the chosen enlargement H* is d. This follows at each step from 3Q = P₁ + Σ cᵢPᵢ and independence. Thus det(H*) = det(H)/d².

## One-step inequality at every rational point

Use standard Weierstrass quantities B = b₂, C = b₄, D = b₆, J = b₈, with 4J = BD − C². For a primitive pair (X,Z) with x = X/Z let M = max(|X|,|Z|). The duplication law is represented by quartics

    F = X⁴ − C X² Z² − 2D X Z³ − J Z⁴
    G = 4 X³ Z + B X² Z² + 2C X Z³ + D Z⁴.

Write g for the positive gcd of their values. For each model the saved integer identities express RZ⁷ and RX⁷ as integer cubic multiples of F and G added together. They are checked by direct multiplication. Each coefficient vector lists the cubic multiplying F followed by the cubic multiplying G, in increasing degree of X. Consequently g divides R since X and Z are coprime.

An odd prime p with valuation one in the Weierstrass discriminant Δ cannot divide g. To see this, suppose it did. Then Z is a unit at p since F(X,0) = X⁴. Put t = X/Z and f(t) = G(t,1). The curve equation gives f(t) = (2y + a₁t + a₃)². As p divides f(t), the valuation is at least two. The identity

    f′(t)² = 16F(t,1) + (32t + 4B) f(t)

forces p to divide f′(t). In the translated polynomial f(t+u), the constant coefficient lies in p² and the linear one lies in p. The cubic discriminant formula then shows that its discriminant is divisible by p². Translation preserves this discriminant, which equals 16Δ, a contradiction. The script removes only checked odd primes of this kind from R, leaving a universal divisor bound G₀ for g.

For the real place, two unit charts cover every (X,Z) after scaling by either X or Z. The exact dyadic cover in real_covers.json checks that max(|F|,|G|) ≥ M⁴ / 2ᵏ. Its first chart uses (t,1) and the second uses (1,t). Each leaf [a,c,b,label] represents a/b ≤ t ≤ c/b with b positive. Integer interval Horner evaluation certifies the indicated polynomial alone has absolute value at least 2⁻ᵏ throughout that leaf. The recursion starts at [−1,1] in each chart and splits each unresolved interval into its two closed halves.

With K = 2ᵏ G₀ and h(P) = log M this proves

    h(2P) ≥ 4h(P) − log K.

At infinity, represented by (1,0), the same inequality holds with height zero. Iterating and passing to the canonical height Hₓ(P) = lim 4⁻ⁿ h(2ⁿP) yields

    Hₓ(P) ≥ h(P) − (log K)/3.

## Exhaustive low-height search

Choose T = 6 for the seven-point sets and T = 16 for the control. Any affine point with Hₓ(P) ≤ log T must have M³ ≤ K T³. Every corresponding coprime pair with Z > 0 was tested. Such an x occurs on the curve exactly when G(X,Z) is a nonnegative integer square, since f(X/Z) = G(X,Z)/Z⁴. Both signs have the same x-coordinate and all future doubled x-coordinates are identical.

For every candidate the program doubles the primitive pair exactly until the maximum coordinate Mⱼ of 2ʲP satisfies

    Mⱼ³ > K T^(3 × 4ʲ).

The previous inequality applied to 2ʲP now proves Hₓ(P) > log T. Each record [X,Z,j,Mⱼ] is saved in bound_results.json. The largest j required was 3. All inequalities are strict. In particular, there are no affine torsion points. For use without real arithmetic, log 2 > 2/3 + 2/81 and log 3 > 1 + 1/12 follow from the first two terms of the positive series for 2 atanh(1/3) and 2 atanh(1/2) respectively. Therefore log 6 > 7/4 and log 16 > 11/4.

## Lattice index and completeness

Let L be the intersection of the free Mordell-Weil group with the rational span of H, a lattice of rank r. Set I = [L : H*]. Nonzero points in L have squared norm greater than m, where m = 7/4 or 11/4 as above. Balls of radius √m/2 around lattice points have disjoint interiors. Equivalently the projection of such an open ball to the quotient by L is injective. Its volume cannot exceed a fundamental covolume. This is the ball case of Minkowski's bound.

    vol(Bᵣ) m^(r/2) / 2ʳ ≤ covol(L) = √det(H*) / I
    I² ≤ 4ʳ det(H*) / (vol(Bᵣ)² mʳ).

We use vol(B₇) = 16π³/105 and vol(B₈) = π⁴/24, substituting 3 for π to get strict rational lower bounds. Only the upper endpoints of the R1 subgroup determinants enter. Each resulting maximum index is the floor of a square root computed with integer arithmetic.

| Reported N | d | Maximum M searched | Affine x candidates | Max. doublings | Bound on I | Odd primes needed |
|---:|---:|---:|---:|---:|---:|---:|
| 382623908456 | 3 | 30 | 8 | 1 | 96 | 23 |
| 536670340706 | 3 | 120 | 28 | 1 | 119 | 29 |
| 814434447535 | 3 | 353 | 49 | 2 | 106 | 26 |
| 858426129202 | 9 | 653 | 56 | 3 | 98 | 24 |
| 896913586322 | 1 | 83 | 19 | 1 | 91 | 23 |
| 898281620938 | 1 | 265 | 51 | 2 | 91 | 23 |
| 249649566346838 (control) | 1 | 147 | 16 | 1 | 86 | 22 |

A prime dividing I would yield an element of order that prime in L/H*, contradicting saturation at that prime. Every odd prime up to the applicable bound is covered by a full-rank finite certificate for H*. Together with 2-saturation, this forces I = 1. Thus the original indices [L : H] are exactly 3, 3, 3, 9, 1, 1 and 1. Only after applying the separate rank calculation may one identify L with the ambient free group and call det(H*) the regulator in the stated height convention.

## Mathematical background

- J. S. Müller and M. Stoll, [Computing Canonical Heights on Elliptic Curves in Quasi-Linear Time](https://arxiv.org/abs/1509.08748), for duplication on the Kummer line and canonical heights.
- [MIT lecture notes on lattices](https://math.mit.edu/~shor/lecture_notes.pdf), for Minkowski's convex-body theorem. The volume argument needed here is given above.
