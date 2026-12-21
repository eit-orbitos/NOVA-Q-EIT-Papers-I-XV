# Twelve ordinary primes on 234446.a1

Toni Mladenovski and Mihail Mladenski · 21 December 2026 · Technical supplement for review

**Claim.** For the single curve $E:y^2+xy=x^3-x^2-79x+289$ and each prime $5\le p\le43$, the computation and theorems below give $\mathrm{Sha}(E/\mathbf Q)[p^\infty]=0$ and $\dim_{\mathbf F_p}\operatorname{Sel}_p(E/\mathbf Q)=4$. This extends the accompanying single-prime check. It leaves the complex order of vanishing and the primary parts outside this range unresolved by this calculation. A [separate preprint record](https://zenodo.org/records/23933270) reports a larger range. We use no result from that record and make no priority claim.

## Inputs and hypotheses

We use the algebraic checks and the modular-symbol identity of the accompanying 5-primary note, sections 1–3. They give $N=234446$, minimal discriminant $4\cdot117223$, split multiplicative reduction at $117223$, non-CM, trivial rational torsion and four independent rational points. The Manin constant of the optimal curve is $\pm1$ by [Česnavičius, Theorem 1.2](https://arxiv.org/pdf/1703.02951). With $\Omega$ taken over both real components, the plus symbols at all cusps with denominator coprime to $N$ belong to $\frac14\mathbf Z$.

Each prime tested has good ordinary reduction. For each $p$ the program finds a good auxiliary prime $\ell\ne p$ with $a_\ell^2-4\ell$ a nonsquare modulo $p$, proving residual irreducibility. At $117223$ the local Tate parameter has valuation one. Inertia fixes $\mu_p$ and acts nontrivially on a $p$th root of the parameter since its valuation is $1/p$. By Tate uniformization this supplies a nontrivial transvection. Irreducibility gives a conjugate with a different fixed line. Together their powers generate both elementary matrix groups in a basis of these lines. The determinant is cyclotomic and surjective. Hence the residual image is full, and so is the $p$-adic image by [Stein–Wuthrich, Proposition 7.2](https://wstein.org/papers/mcom2649-iwasawa-alg.pdf), hereafter SW. See also the discussion immediately following SW Theorem 7.5 for the multiplicative criterion.

## Integer modular symbols and congruences

The script uses PARI 2.15.4 to compute $2{,}588{,}600$ integer coefficients. The first 32,000 agree with the independent point-count implementation. For each required denominator $q$, set $z=\exp(-2\pi/(q\sqrt N))$. Sum the first $1400q$ terms of $a_n z^n/n$ in bins indexed by $n\bmod q$, using Horner evaluation in $z^q$. The real parts of their discrete Fourier transform give cosine sums. For each unit $a\bmod q$, add the sums for $a$ and $-(Na)^{-1}$. The Fricke identity of the single-prime note gives the numerator of $[a/q]^+$ to within $4z^{1400q+1}/(1-z)$, below $0.01$ throughout. Arb/Acb ball arithmetic encloses the period and the trigonometric sums. The script requires a unique integer in each enclosure of $4[a/q]^+$ and checks evenness and the Hecke distribution relations. The stored grid digests use comma-separated integers in increasing unit order, first $p$ then $p^2$, with a separate digest for $343$.

Write $L_p(T)=\sum c_kT^k$ in the normalization of SW §3 with generator $1+p$. At level $q=p^n$ the mass at $a$ is $\alpha^{-n}[a/q]^+-\alpha^{-n-1}[a/(q/p)]^+$ for the ordinary unit root $\alpha$. This defines an integral measure. Compute $j\bmod p^{n-1}$ from
$$
(1+p)^{(p-1)j}\equiv a^{p-1}\pmod{p^n}.
$$
For $k<p$, the polynomial $\binom jk$ has $p$-integral coefficients and is constant modulo $p^{n-1}$ within that residue class. Thus summing the masses times these binomials gives $c_k$ modulo $p^{n-1}$ directly. At $n=2$ we use $j\equiv-(a^{p-1}-1)/p\pmod p$ and $\alpha\equiv a_p\pmod p$. All coefficients through degree three vanish modulo $p$.

| $p$ | 5 | 7 | 11 | 13 | 17 | 19 | 23 | 29 | 31 | 37 | 41 | 43 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $a_p$ | −4 | −5 | −6 | −6 | −6 | −8 | −6 | −6 | −4 | −11 | −9 | −4 |
| $c_4\bmod p$ | 1 | 0 | 2 | 11 | 4 | 1 | 12 | 2 | 23 | 32 | 1 | 33 |

For $p=7$, $n=3$ gives $\alpha\equiv16\pmod{49}$ and $(c_0,\ldots,c_6)\equiv(0,0,0,0,21,7,39)\pmod{49}$. In particular $v_7(c_4)=1$ and $c_6$ is a unit.

## Why the extra digit at seven suffices

Let $X$ be the Pontryagin dual of the classical $p^\infty$-Selmer group over the cyclotomic $\mathbf Z_p$-extension. SW §6.1 and Theorem 7.3 give torsion over $\Lambda=\mathbf Z_p[[T]]$ and integral divisibility $f_X\mid L_p$. In all twelve cases a coefficient is a unit. Hence $\mu_X=0$. By the structure theorem $X$ is finitely generated over $\mathbf Z_p$. Its finite torsion subgroup is zero by [Greenberg, Proposition 4.14](https://arxiv.org/pdf/math/9809206), since $E(\mathbf Q)[p]=0$. Thus $X$ is free of finite $\mathbf Z_p$-rank $d$.

As in the single-prime note, the pro-$p$ extension acquires no $p$-power torsion. Inflation–restriction gives injection from the base Selmer group into the invariant subgroup over the tower. With $A$ the action of $T$ on $X$, duality gives surjections
$$
\mathrm{coker}(A)\twoheadrightarrow \operatorname{Sel}_{p^\infty}(E/\mathbf Q)^\vee\twoheadrightarrow \mathbf Z_p^r,\qquad r\ge4.
$$
The presentation $TI-A$ over $\Lambda$ gives $f_X=\det(TI-A)$ up to a unit. Indeed $A$ is nilpotent modulo $p$ because the cyclotomic generator acts on $X/pX$ through a finite $p$-group. So evaluating power series at $A$ converges and division by $TI-A$ gives this presentation. The cokernel inequality forces $\operatorname{rank}(A)\le d-4$. Hence $T^4$ divides $f_X$. Since $c_4\ne0$ and $f_X\mid L_p$, the coefficient of $T^4$ in the determinant is nonzero with valuation at most $v_p(c_4)$. It is the signed sum of principal minors of size $d-4$, so $\operatorname{rank}(A)=d-4$. Smith form gives
$$
\operatorname{length}_{\mathbf Z_p}\mathrm{coker}(A)_{\rm tors}
\le v_p([T^4]\det(TI-A))\le v_p(c_4).
$$
Here the ideal generated by all maximal nonzero minors contains their signed principal sum. For $d=4$ the empty minor equals one.

Both quotients in the display now have rank four. By Kummer, the dual of $\mathrm{Sha}[p^\infty]$ is the kernel of the second map. It is finite and is a quotient of the torsion subgroup of the first module, since the composite surjects onto a free module of the same rank. It vanishes immediately except possibly at seven where its order is at most seven. A finite primary part has zero intersection with the maximal divisible subgroup. Distinct primary parts pair orthogonally, so the alternating Cassels–Tate pairing restricts nondegenerately to this finite primary part. Its order is a square by [Poonen–Stoll, introduction](https://arxiv.org/pdf/math/9911267). Thus the 7-primary part also vanishes. This argument establishes the needed finiteness before using the pairing. It assumes no finiteness at other primes.

## Replay

In Python 3.12 with cypari 2.5.7 and python-flint 0.9.0, run **python3 -B ordinary.py** and compare standard output to **results.json**. The calculation needs the single-prime note for the stated algebraic and modular inputs. Mathematical deductions and implementations remain subject to review.
