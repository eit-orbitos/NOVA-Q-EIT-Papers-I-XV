# A cyclotomic calculation for 234446.a1 at 5

Toni Mladenovski and Mihail Mladenski · Technical supplement · 21 December 2026

**Claim for review.** Let \(E/\mathbf Q\) have equation \(y^2+xy=x^3-x^2-79x+289\). The computations below and the named theorems give
\[
\dim_{\mathbf F_5}\operatorname{Sel}^{(5)}(E/\mathbf Q)=4,
\qquad \Sha(E/\mathbf Q)[5^\infty]=0.
\]
The argument uses the ordinary cyclotomic Selmer group. The congruence concerns a 5-adic power series. It leaves the second derivative of the complex L-function unresolved. No form of the BSD conjecture is an input.

A [2026 preprint by D. Bhattacharjee](https://doi.org/10.5281/zenodo.23933270) reports vanishing for this pair among many others. This calculation was derived and run separately. It makes no priority claim. Its deductions and implementation await independent review.

## 1. Algebraic inputs

Direct computation gives \(c_4=3801\) and \(\Delta=4\cdot117223\), with \(117223\) prime and \(\gcd(c_4,\Delta)=1\). The equation is minimal, with multiplicative reduction at both bad primes and conductor \(N=234446\). Its nonintegral j-invariant excludes complex multiplication. Counting projective points at the two bad primes gives local coefficients \(a_2=-1\) and \(a_{117223}=1\). Hence the global sign is \((-1)(-a_2)(-a_{117223})=+1\). Elsewhere the curve has good reduction.

For every possible rational prime isogeny degree in [Mazur, Theorem 1](https://www.math.columbia.edu/~goldfeld/Mazur-Goldfeld1978.pdf) the program exhibits a good Frobenius at a different prime with irreducible characteristic polynomial modulo that degree. The pairs, grouped by the auxiliary prime, are

| Auxiliary prime | Trace | Excluded prime degrees |
|---:|---:|---|
| 3 | −3 | 2, 5, 11, 17 |
| 5 | −4 | 3, 7, 19, 43, 67, 163 |
| 11 | −6 | 13, 37 |

Indeed a rational cyclic isogeny would give an invariant line. This also rules out nontrivial rational torsion. A minimal-degree isogeny from this curve to a different member of its rational isogeny class would have cyclic kernel, since otherwise it factors through multiplication by a prime. A nontrivial cyclic kernel would contain a rationally stable subgroup of prime order. Consequently this is the optimal curve in its class.

The four points \((6,-1),(4,3),(5,-2),(8,7)\) are independent. Here are details requiring only the lower bound. Put \(X=4x,Y=8y+4x\), so \(Y^2=g(X)=X^3-3X^2-1264X+18496\). For a simple root \(b\) modulo an odd auxiliary prime \(l\), Hensel lift it to \(\beta\in\mathbf Z_l\). The map \(P\mapsto X(P)-\beta\) modulo squares is a group homomorphism, with value 1 at infinity and \(g'(\beta)\) at \((\beta,0)\). This follows by evaluating the monic cubic minus the squared line at \(\beta\) for three collinear points. If the line goes through \((\beta,0)\), differentiate there to obtain the exceptional value. A vertical line gives equal squareclasses twice. At the four pairs \((l,b)=(13,2),(17,0),(17,8),(19,6)\) the four point images are units, and their quadratic characters give the rows 0010, 1010, 0011, 1110, coding a nonsquare by 1. The matrix has rank four modulo 2. Since there is no rational torsion, the rational rank is at least four.

## 2. The residual image and the anomalous prime

We have \(\#E(\mathbf F_5)=10\) and \(a_5=-4\). Reduction at 5 is good ordinary and anomalous. The unit root \(\alpha\) of \(u^2+4u+5\) is 1 modulo 5. The multiplier \((1-\alpha^{-1})^2\) has valuation two, so we never cancel it as a unit.

The residual representation is irreducible by the witness at 3 above. At 71 the point count is 85 and the trace is −13. Frobenius therefore has characteristic polynomial \((u-1)^2\) modulo 5 and cannot be the identity, since that would force 25 to divide 85. Thus it gives a nonidentity transvection. A conjugate has a distinct fixed line by irreducibility. In the basis of these two lines the two transvections and their powers give the upper and lower elementary matrices, generating \(\mathrm{SL}_2(\mathbf F_5)\). The determinant is the surjective cyclotomic character by the Weil pairing. Hence the mod-5 image is full and the 5-adic image is full by [Stein–Wuthrich, Proposition 7.2](https://wstein.org/papers/mcom2649-iwasawa-alg.pdf), abbreviated SW.

## 3. Exactness of the four modular symbols

Let \(f\) be the weight-two newform of E, \(F(z)=2\pi i\int_{i\infty}^z f(w)\,dw\), \(\Omega=\int_{E(\mathbf R)}|\omega_E|\) over both real components and \([r]^+=\Re F(r)/\Omega\), as in SW §3. By modularity and optimality we may use the modular parametrization taking infinity to the origin. Its Manin constant is a unit up to sign over the integers by squarefreeness and [Česnavičius, Theorems 1.2 and 2.13](https://arxiv.org/pdf/1703.02951). Every reduced cusp \(a/q\) with \(\gcd(q,N)=1\) is equivalent to the rational cusp 0. The Manin–Drinfeld theorem gives a torsion image, necessarily zero. Thus \(F(a/q)\) is in the period lattice. Adding its conjugate gives a real period, an integral multiple of \(\Omega/2\). In particular \(4[a/q]^+\in\mathbf Z\) for these cusps, including every 5-power denominator. This supplies a discrete grid independently of all numerical enclosures.

Set \(b\equiv-(Na)^{-1}\pmod q\), \(u=(1+Nab)/q\), and \(M=\left(\begin{smallmatrix}u&a\\Nb&q\end{smallmatrix}\right)\in\Gamma_0(N)\). The Fricke eigenvalue is −1 since the root number is +1. Writing \(W_N z=-1/(Nz)\), pullback of the differential gives \(F(MW_Nz)=F(a/q)-F(z)\). Substitution of \(z=b/q+i/(q\sqrt N)\) yields
\[
\Re F(a/q)=\sum_{n\ge1}\frac{a_n}{n}z_q^n
\left(\cos(2\pi na/q)+\cos(2\pi nb/q)\right),
\qquad z_q=e^{-2\pi/(q\sqrt{N})}.
\]

The program counts points and applies the Euler recurrences through \(K=32000\). Hasse and multiplicativity give \(|a_n|\le d(n)\sqrt n\le2n\), with \(d(n)\) the divisor count. The two-ray tail is bounded by \(4z_q^{K+1}/(1-z_q)\). The full real period is \(4\pi/\operatorname{AGM}(\sqrt{c-a},\sqrt{c-b})\), where \(a<b<c\) are the roots of g, using the substitution \(X=c+(c-a)\cot^2\theta\) on the infinite component and the [AGM identity](https://dlmf.nist.gov/19.8). Indeed the invariant differential becomes \(dX/Y\). The two components contribute equally.

All arithmetic uses integers and rational numbers with intervals rounded outwards as needed on the grid \(10^{-24}\mathbf Z\). Machin's formula for π uses adjacent alternating partial sums. Bisection encloses the three roots and integer square roots enclose each AGM step. Adjacent Taylor polynomials bound the exponential near zero and cosine on the folded interval from 0 to π. The first omitted cosine terms are already decreasing in magnitude. Each resulting interval for a symbol contains exactly one quarter-integer.

| Cusp | Containing interval, widened for display | Exact value |
|---|---|---:|
| 3/5 | [−4.00001, −3.99999] | −4 |
| 4/5 | [3.99999, 4.00001] | 4 |
| 3/25 | [3.99984, 4.00016] | 4 |
| 4/25 | [−3.50016, −3.49984] | −7/2 |

## 4. Unit coefficient on the cyclotomic branch

Choose the generator with cyclotomic character 6. In SW §3, equation (3.1), the coefficient of \(T^4\) is obtained by integrating \(\binom{j(x)}4\), where \(j(x)=\log_5\langle x\rangle/\log_5 6\). The ordinary measure
\[
\mu_\alpha(a+5^k\mathbf Z_5)=\alpha^{-k}[a/5^k]^+-\alpha^{-k-1}[a/5^{k-1}]^+
\]
is integral on every such class by the quarter-integer result. Modulo 5 the binomial is 1 on \(j\equiv4\pmod5\) and 0 elsewhere since \(4!\) is invertible. The Teichmüller units modulo 25 are \(\{1,7,18,24\}\). Multiplication by \(6^4\) gives \(\{3,4,21,22\}=\{\pm3,\pm4\}\). Hence periodicity, evenness, and \(\alpha\equiv1\pmod5\) give
\[
[T^4]L_5(E,T)\equiv2\big([3/25]^++[4/25]^+-[3/5]^+-[4/5]^+\big)=1\pmod5.
\]
This uses reduction of an integral measure, so it entails no uncontrolled truncation of a 5-adic series.

## 5. Descent to the rational field

Let \(X\) be the Pontryagin dual of the classical \(5^\infty\)-Selmer group over the cyclotomic \(\mathbf Z_5\)-extension \(\mathbf Q_\infty\), and let \(\Lambda=\mathbf Z_5[[T]]\). Kato's torsion and integral divisibility theorems, in SW §6.1 and Theorem 7.3, apply by good ordinary reduction and the full 5-adic image. Thus X is finitely generated torsion over Λ with characteristic series dividing \(L_5(E,T)\) in Λ. A unit fourth coefficient gives μ zero and λ at most four for this series, hence also for X.

By [Greenberg, Proposition 4.14](https://arxiv.org/pdf/math/9809206), cotorsion and \(E(\mathbf Q)[5]=0\) exclude nonzero finite Λ-submodules of X by duality. The structure theorem for finitely generated torsion Λ-modules with μ zero makes X finitely generated over \(\mathbf Z_5\) of rank λ. Its finite torsion subgroup must therefore vanish. In particular X is free over \(\mathbf Z_5\) of rank at most four.

There is no nonzero 5-torsion over \(\mathbf Q_\infty\). Otherwise the nonzero space of such points would admit a nonzero fixed vector under a finite 5-group, contradicting the base-field calculation. Thus all 5-power torsion over this extension vanishes. Inflation–restriction gives injectivity on global first cohomology with \(E[5^\infty]\) coefficients. Local Kummer conditions are preserved by restriction, so the base-field Selmer group injects into the infinite-layer Selmer group. This step requires no surjectivity of a local or global control map, even at the anomalous prime.

Dualizing and using Kummer gives surjections
\[
X\twoheadrightarrow \operatorname{Sel}_{5^\infty}(E/\mathbf Q)^\vee
\twoheadrightarrow (E(\mathbf Q)\otimes\mathbf Q_5/\mathbf Z_5)^\vee\simeq\mathbf Z_5^r .
\]
The lower bound \(r\ge4\) forces equality throughout and the composite is an isomorphism between free modules of rank four. The kernel of the second map, \(\Sha(E/\mathbf Q)[5^\infty]^\vee\), is zero. The finite-level Kummer sequence now gives the asserted 5-Selmer dimension. The result addresses one prime on one curve.

## Replay and scope

From this directory run **python3 -I -B p5.py** using standard Python 3.11 or newer and compare stdout with **p5.json**. A separate PARI 2.15.4 run of ellan on this model matched the SHA-256 in the JSON for the comma-separated integer coefficients from 1 through 32,000. Python verifies the finite inputs. Applying modularity, Manin–Drinfeld, the cited theorems and the deductions above requires mathematical review. The complex analytic rank, the other prime components and the general BSD problem are outside this conclusion.
