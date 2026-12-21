# A degree-24 class number calculation at the prime 5

Toni Mladenovski and Mihail Mladenski · Supplement for the specialization at t = 2 · 21 December 2026

This computer-assisted argument concerns a single curve and a single prime. Independent review of the deduction and of the numerical software is still appropriate.

## The quantity needed

Let $F:Y^2=X^3+13860^2$, $V=F[5]$, $L=\mathbf Q(V)$, $T$ any nonzero point of $V$, $K=\mathbf Q(T)$ and $J=\mathbf Q(Y(T))$. Write $h$ for an ordinary ideal class number. The goal here is

$$v_5(h_K)=2.$$

The proof uses a quotient of two Dedekind zeta functions, class number formulas and an explicit unit subgroup. It does not use the rank, a value of the Hasse–Weil L-function of $F$, BSD, the generalized Riemann hypothesis or a conjectural class group computation.

## 1. Fields and action

The generator $Y(T)/X(T)$ is defined because points at $X=0$ have order three. Eliminate $X$ from the fifth division polynomial and $X^3+13860^2-y^2X^2$. The irreducible degree-24 factor has degree equal to the whole resultant. Thus the 24 nonzero points are conjugate and this generator already gives $K$. For $Y(T)$ replace $y^2X^2$ by $y^2$. The resultant is a constant times the cube of the irreducible degree-eight factor, since every orbit under $X\mapsto\zeta_3 X$ has three elements. The calculations in units5.py verify the factors, irreducibility and exact changes of primitive element. The maximal orders give

| Field | Signature | Absolute discriminant |
|---|---:|---:|
| $K$ | $(4,10)$ | $3^{46}5^{23}7^{16}11^{16}$ |
| $J$ | $(4,2)$ | $3^6 5^7$ |

The automorphism $(X,Y)\mapsto(\zeta_3 X,Y)$ has minimal polynomial $Z^2+Z+1$ on $V$, irreducible modulo five. This makes $V$ a one-dimensional space over $\mathbf F_{25}$. The coordinates of a point and its transform show that $M=\mathbf Q(\zeta_3)$ lies in $L$. Over $M$ the action commutes with this automorphism and hence acts by scalars in $C=\mathbf F_{25}^{\times}$. Complex conjugation $c$ acts semilinearly, with field automorphism $a\mapsto a^5$. It has a nonzero fixed vector by the determinant on the Weil pairing and $c^2=1$. Choose $T$ on this fixed line, allowed by transitivity. Its orbit under the whole group equals its orbit over $M$, forcing all 24 scalars to occur. Thus $G=\operatorname{Gal}(L/\mathbf Q)=C\rtimes\langle c\rangle$, with $K=L^{\langle c\rangle}$ and $J=L^{C_3\rtimes\langle c\rangle}$, where $C_3$ has order three.

## 2. The zeta quotient

Choose a generator $g=2+u$ of $C$ with $u^2=2$. Set $\chi(g)=\exp(2\pi i/24)$. Identify $V$ with $\mathbf F_{25}$ in a basis fixed by $c$. The permutation representation for $K$ restricted to $C$ is the regular representation, and the one for $J$ removes all characters nontrivial on $C_3$. Complex conjugation pairs exponents $k$ and $5k$ modulo 24. Thus the difference of the permutation representations is the direct sum of the following eight induced representations, each once:

$$\rho_k=\operatorname{Ind}_C^G\chi^k,\quad k\in\{1,2,4,7,8,13,14,19\}.$$

Here none of these exponents is a multiple of three. By Artin formalism the quotient $\zeta_K/\zeta_J$ is the product of their eight L-functions. Each equals a nontrivial finite-order Hecke L-function over the imaginary quadratic field $M$ by induction and abelian reciprocity.

The product of conductors is $D_K/D_J=3^{40}5^{16}7^{16}11^{16}$. At $5,7,11$ ramification is tame as $|G|=48$. The conductor exponents are at most two each, forcing all to equal two. At $3$ the exponent sum 40 exceeds the tame maximum 16, so a positive ramification group is nontrivial. Every nontrivial positive ramification group is the unique $C_3$. It has no invariants on any $\rho_k$. Hence inertia and each higher ramification group give identical codimensions for all eight representations, forcing exponent five. All eight conductors are therefore

$$A=3^5 5^2 7^2 11^2=36018675.$$

At those four bad primes inertia invariants vanish, and the Euler factors are one. Other primes are unramified in the representations by the conductor identity.

## 3. Exact coefficients and analytic enclosures

For unramified split primes $q\equiv 1\pmod3$, Frobenius is scalar over $\mathbf F_{25}$. Its two eigenvalues as an $\mathbf F_5$-linear map are $g^i,g^{5i}$, determined up to exchange by $X^2-a_q X+q$ modulo 5, with $a_q=q+1-\#F(\mathbf F_q)$. Thus the coefficient at $q^v$ of the k-th L-function is

$$\sum_{j=0}^v\exp(2\pi i\,ki(j+5(v-j))/24).$$

For inert primes $q\equiv2\pmod3$, Frobenius lies in the other coset. Its square is scalar $-q$ modulo five since its determinant is $q$ and its trace is zero. The Euler denominator is $1-\chi^k(-q)X^2$. This includes $q=2$, where the integral model $y^2+3465y=x^3$ from $X=4x$, $Y=8y+13860$ has good reduction. The code multiplies these local coefficients and stores the exponents before summing, giving exact root-of-unity expressions. Their absolute values are bounded by the divisor count and hence by the index $n$.

Write $b=2\pi/\sqrt A$, $L_k(s)=\sum a_n n^{-s}$ for one of these eight factors and $f(t)=\sum a_n\exp(-bnt)$. Complex conjugation has eigenvalues $1,-1$ on $\rho_k$. The completed function up to a constant is $b^{-s}\Gamma(s)L_k(s)$. Its functional equation and Mellin inversion give

$$f(t)=W t^{-1}\overline{f(1/t)}.$$

Indeed shift the inverse Mellin integral across the strip and substitute $1-s$. The Hecke completion is entire because the character is nontrivial. The gamma factor gives vertical decay against the standard polynomial bounds in fixed strips. The computation checks $|f(1)|>0$ for every factor, so $W=f(1)/\overline{f(1)}$. Splitting the integral at 1 gives

$$L_k(1)=\sum_{n\ge1}\frac{a_n}{n}e^{-bn}+bW\sum_{n\ge1}\overline{a_n} E_1(bn),\qquad E_1(x)=\int_x^\infty e^{-v}\,dv/v.$$

With $r=e^{-b}$ and $m=240000$ each of the three tails, including the factor $b$ for the last series, is bounded by

$$\sum_{n>m}nr^n = r^{m+1}\frac{m+1-mr}{(1-r)^2}<10^{-95}.$$

This follows from $E_1(x)\le e^{-x}/x$ for $x>0$. The code adds outward errors to each real and imaginary component before division by the conjugate theta value. At 392 bits Arb returns the eight-factor product

$$1.5818894804468747523744988461609191087852615143384926400066357417289601660531030005757314\ \pm 3.53\times10^{-89}.$$

## 4. Controlling the unknown unit index

The two files units8.json and units24.json give exact polynomials in ascending order. For the degree-eight field the checker certifies the PARI class and unit groups using bnfcertify with its full default check, finds $h_J=1$ and verifies unimodularity of the five given units in a certified basis. For $K$ it uses only explicit elements. It checks integrality in a maximal order and norm $\pm1$ independently of a class group calculation for $K$.

Let $U$ be generated by the thirteen specified units and $-1$. Both fields have exactly two roots of unity since they have real places. The logarithmic determinants use one weight per real embedding and two per complex pair, omitting one coordinate. Certified polynomial roots and 4000-bit Arb arithmetic give

$$R_J\simeq 5.73476282291010014,\qquad R_U\simeq 2.79370834225668202\times10^{22}.$$

The determinants are nonzero. Write $I=[\mathcal O_K^\times:U]$, so $R_U=I R_K$. For each of the 13 selected simple roots of the defining polynomial modulo 271 and 631, reduce the units at that degree-one prime. Raise each reduction to the power $(q-1)/5$ and identify its value among the five powers of the specified generator of the fifth roots of unity. These 13 rows have rank 13 modulo five by elimination. Each reduction kills fifth powers. The unit images are therefore independent in $\mathcal O_K^\times/(\mathcal O_K^\times)^5$ and $5\nmid I$.

For clarity, an elementary bound suffices for the remaining index. If every weighted logarithm of a nontorsion unit $v$ has magnitude below $1/100$, then

$$1\le |\mathrm{Norm}(v^2-1)|\le(e^{0.02}-1)^4(e^{0.02}+1)^{20}<0.021^4\,2.021^{20}<1,$$

a contradiction. The four real embeddings give the small factors. The fourteen weighted logarithms sum to zero, so after deleting one coordinate the sup norm of each nonzero log vector is at least $1/1300$. Cubes of side $1/1300$ centered on lattice points have disjoint interiors. Thus $R_K\ge1300^{-13}$ and $I<3\times10^{22}\cdot1300^{13}<10^{64}$.

## 5. Integer separation

For a field with $(r_1,r_2)$ the residue of the Dedekind zeta function at 1 is $2^{r_1}(2\pi)^{r_2}hR/(w\sqrt D)$. Dividing the two residues and using $D_K/D_J=A^8$ gives

$$\frac{h_K}{I}=\frac{R_J}{R_U}\,b^{-8}\prod_k L_k(1).$$

The replay gives $|h_K/I-225|<10^{-80}$. The integer $h_K-225I$ has absolute value less than $10^{-16}$, so it is zero. Since $5\nmid I$, we obtain $v_5(h_K)=v_5(225)=2$. This determines the required 5-adic valuation even if $I>1$. The class number $h_K=225$ itself would need the further condition $I=1$.

## Sources for the standard inputs

- D. Prasad and C. S. Yogananda, [A Report on Artin’s holomorphy conjecture](https://www.math.iitb.ac.in/~dprasad/artin.pdf), §§3.1–3.3, for Artin formalism, conductors, induction and functional equations.
- J. Milne, [Algebraic number theory](https://www.jmilne.org/math/CourseNotes/ANT.pdf), units, regulators, and class number formulas.
- [PARI/GP reference, general number fields](https://pari.math.u-bordeaux.fr/dochtml/html/General_number_fields.html), in particular nfinit, bnfinit, bnfcertify, and bnfisunit.
- [FLINT documentation](https://flintlib.org/doc/), ball arithmetic and root isolation.
