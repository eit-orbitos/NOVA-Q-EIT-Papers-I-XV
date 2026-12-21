# First-layer Selmer bounds for eleven primes on 234446.a1

Toni Mladenovski and Mihail Mladenski · 21 December 2026 · Supporting technical supplement for review

**Scope.** For $E:y^2+xy=x^3-x^2-79x+289$ and every prime $47\le p\le97$, the checks below and the first-layer Fitting theorem give
$$
\dim_{\mathbf F_p}\operatorname{Sel}_p(E/\mathbf Q)=4,
\qquad \mathrm{Sha}(E/\mathbf Q)[p^\infty]=0.
$$
The supersingular prime 59 is included. The proof uses good reduction throughout. It says nothing about the additive primes of another curve or the complex second derivative of this curve. A [separate preprint record](https://zenodo.org/records/23933270) reports a larger finite range. The present calculation uses no result from that record and makes no priority claim.

## 1. Algebraic checks

The discriminant is $4\cdot117223$, with $117223$ prime and coprime to $c_4=3801$, which is odd. The model is minimal and semistable with $N=234446$. Its nonintegral $j$ excludes CM. Point counts give $a_2=-1$ and $a_{117223}=1$, so the latter reduction is split multiplicative. The root number is $+1$.

For each possible prime isogeny degree in [Mazur, Theorem 1](https://www.math.columbia.edu/~goldfeld/Mazur-Goldfeld1978.pdf), a good Frobenius gives an irreducible characteristic polynomial. The script tests the complete list at auxiliaries among $3,5,11$, excluding the candidate prime itself. Hence there is no prime-degree rational isogeny. There is no nonzero rational torsion, and $E$ is optimal in its isogeny class. Indeed, a minimal-degree isogeny to a distinct curve would have cyclic kernel, since a noncyclic one would contain the full torsion of some prime order and factor through multiplication by that prime. A nontrivial cyclic kernel supplies a stable subgroup of prime order.

Four independent points are $(6,-1),(4,3),(5,-2),(8,7)$. In coordinates $X=4x$, $Y=8y+4x$, we have $Y^2=g(X)=X^3-3X^2-1264X+18496$. For each pair $(\ell,b)=(13,2),(17,0),(17,8),(19,6)$, $b$ lifts to a simple root $\beta$ over $\mathbf Q_\ell$. The local descent homomorphism takes $P$ to the squareclass of $X(P)-\beta$, extended by 1 at infinity and $g'(\beta)$ at $(\beta,0)$. This follows by evaluating the cubic minus the squared line at $\beta$ for three collinear points, or differentiating at $\beta$ in the exceptional case. The four points give unit classes with quadratic character rows 0010, 1010, 0011, 1110 in the convention 1 for nonsquares. This matrix has binary rank four. Rational torsion is absent, so $r\ge4$.

For each tested $p$, the program checks $p\nmid N$ and finds a good auxiliary $\ell\ne p$ with $a_\ell^2-4\ell$ a nonsquare modulo $p$, proving irreducibility. Tate uniformization at $117223$ gives a nontrivial transvection in inertia. The Tate parameter has valuation one, its $p$th root has nonintegral valuation, and $\mu_p$ is unramified there. Irreducibility gives a conjugate with a different fixed line. Powers of these two matrices generate both elementary matrix groups in a basis of their fixed lines. The cyclotomic determinant is surjective by the Weil pairing. Thus the mod-$p$ image is full.

## 2. Modular symbols with certified rounding

Use the normalized weight-two newform for $E$ and $F(z)=2\pi i\int_{i\infty}^{z} f(w)\,dw$. Write $\Omega$ for the Néron period over both real components and $[a/q]^+=\Re F(a/q)/\Omega$. The integral Manin constant is $\pm1$ by squarefreeness and [Česnavičius, Theorem 1.2](https://arxiv.org/pdf/1703.02951). Every cusp used here has denominator coprime to $N$, so is equivalent to the rational cusp 0. Its image under the optimal parametrization sending infinity to the identity is rational torsion by Manin–Drinfeld and therefore zero. This puts $F(a/q)$ in the period lattice. Adding its conjugate gives a multiple of the real period $\Omega/2$, so $4[a/q]^+$ is integral.

For each $q=p,p^2$ and each unit $a$ modulo $q$, take $b\equiv-(Na)^{-1}\bmod q$ and $z=\exp(-2\pi/(q\sqrt N))$. The Fricke eigenvalue is $-1$. Applying the matrix with rows $((1+Nab)/q,a)$ and $(Nb,q)$ after Fricke to $b/q+i/(q\sqrt N)$ gives $a/q+i/(q\sqrt N)$. Integrating the transformed differential gives
$$
\Re F(a/q)=\sum_{k\ge1}\frac{a_k}{k}z^k
\big(\cos(2\pi ka/q)+\cos(2\pi kb/q)\big).
$$
The period is $4\pi/\operatorname{AGM}(\sqrt{c-a'},\sqrt{c-b'})$, where $a'<b'<c$ are the three roots of $g$. This follows by integrating $dX/Y$ on the infinite component with $X=c+(c-a')\cot^2\theta$ and then including the second component.

The script uses PARI 2.15.4 for the integer coefficients through 15,054,400 and independently counts points for the auxiliary and tested traces. By multiplicativity and Hasse, $|a_k|\le d(k)\sqrt k\le2k$. With $M=1600$, the combined tail after $Mq$ terms is bounded by $4z^{Mq+1}/(1-z)<0.01$. Terms in each residue bin are grouped by Horner evaluation in $z^q$ before multiplying by $z^r$, $1\le r\le q$.

For the Horner step let $Q=2^{80}$, $w=\lfloor Qz^q\rfloor$. In units of $1/Q$, both the product with $w/Q$ and each new term are rounded down. At step $j$ the exact preceding value has magnitude at most $2(j-1)$. Replacing the factor therefore costs at most $2(j-1)/Q$ in addition to the two rounding errors. The accumulated error is at most $M(M+1)/Q$ since $0<w/Q<1$. Each bin is enlarged accordingly. Arb and Acb enclose the remaining products, discrete Fourier transform, period and normalized values. The program requires a unique integer in every interval for $4[a/q]^+$ and checks symmetry and Hecke distribution.

## 3. A bound from a finite group ring

By [Kim–Kurihara, §1.2.2 and Theorem 1.14](https://arxiv.org/pdf/1804.00418), the first-layer Mazur–Tate element lies in the zeroth Fitting ideal of the dual of the classical $p^\infty$-Selmer group over the degree-$p$ cyclotomic field $\mathbf Q_1$. Here $p$ is odd and good, the image is full and $a_p=0$ at 59. At every other tested prime, $a_p\not\equiv0,1\pmod p$. This uses only the inclusion in that theorem.

In $R=\mathbf F_p[\operatorname{Gal}(\mathbf Q_1/\mathbf Q)]=\mathbf F_p[T]/(T^p)$ take $1+T$ to correspond to $1+p$. Compute
$$
\Theta=\sum_{a\in(\mathbf Z/p^2)^\times}[a/p^2]^+(1+T)^{j_a},
\qquad j_a\equiv-(a^{p-1}-1)/p\pmod p.
$$
The exponent follows by raising $a$ to the power $p-1$ and using the binomial theorem. Summing both signs instead of one representative and the choice of full versus connected period change the first-layer element by a $p$-unit. Inverting the Artin convention also preserves its $T$-order. The computed coefficients through degree three vanish. The fourth coefficients in this full-sum convention are as follows.

| $p$ | 47 | 53 | 59 | 61 | 67 | 71 | 73 | 79 | 83 | 89 | 97 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $a_p$ | −8 | −10 | 0 | −7 | −7 | −13 | −8 | 10 | −3 | −6 | 7 |
| $[T^4]\Theta$ | 10 | 9 | 22 | 15 | 43 | 26 | 20 | 53 | 36 | 70 | 85 |

There is no $p$-torsion over $\mathbf Q_1$, since any nonzero such space would have a nonzero fixed vector under its Galois $p$-group, contradicting $E(\mathbf Q)[p]=0$. Inflation–restriction and functoriality of local Kummer maps thus inject the base Selmer group into the first layer. Dualizing and reducing modulo $p$ give a surjection onto the trivial module $\mathbf F_p^d$, where $d=\dim_{\mathbf F_p}\operatorname{Sel}_{p^\infty}(E/\mathbf Q)[p]$. Zeroth Fitting ideals commute with base change and increase under quotients, so $\Theta\in\operatorname{Fitt}_R(\mathbf F_p^d)=(T^d)$. Consequently $d\le4$. The base Kummer sequence on $p$-torsion gives $d=r+\dim\mathrm{Sha}(E/\mathbf Q)[p]$, because $E(\mathbf Q)\otimes\mathbf Q_p/\mathbf Z_p$ is divisible. As $r\ge4$, this forces $r=4$ and vanishing of the $p$-primary group. The finite Kummer sequence then gives the claimed dimension.

## Reproduction

Use Python 3.12, cypari 2.5.7 and python-flint 0.9.0. Run **python3 -B extra.py** and compare standard output with **extra.json**. Progress goes to standard error. For each prime, the grid digest hashes the comma-separated integers $4[a/q]^+$ in increasing unit order, first for $q=p$ and then for $q=p^2$. The mathematical deductions and implementation remain subject to independent review. Results concern one curve and a finite range of primes.
