# An elliptic-unit bound on the relevant class component at 11

Toni Mladenovski and Mihail Mladenski · Supporting supplement · 21 December 2026

The argument concerns $F:Y^2=X^3+13860^2$. Set $M=\mathbf Q(\omega)$ with $\omega^2+\omega+1=0$, $\mathcal O=\mathbf Z[\omega]$, $f=3465$, $\mathfrak m=f\mathcal O$, $R=M(\mathfrak m)$ the ray class field, and $L=M(F[11])$. Use arithmetic Frobenius throughout. The prime 11 is inert in $M$. The assertion below needs a nontrivial reduction from the separate finite-field computation. This note explains the criterion, the precise character and the mathematical justification of that computation.

## 1. The ray character

The field $M$ has class number one. Each ideal coprime to $3$ has a unique generator $\alpha=a+b\omega$ congruent to 1 modulo $3\mathcal O$, because the six roots of unity reduce bijectively onto $(\mathcal O/3)^\times$. Such primary residues relatively prime to $f$, modulo $f$, form the ray group with

$$|\operatorname{Gal}(R/M)|=9\cdot24\cdot36\cdot120=933120.$$

Let $A:Y^2=X^3+16$, equivalently $y^2+y=x^3$ by $X=4x, Y=8y+4$. Its full 3-torsion is rational over $M$ since the latter model has third division polynomial $3x(x^3+1)$. The action $[\omega](X,Y)=(\omega X,Y)$ has differential $\omega$. The CM Frobenius at a prime ideal $\mathfrak r$ of good reduction away from 3 is the primary generator of $\mathfrak r$. Indeed Frobenius commutes with all CM endomorphisms, belongs to their rational centralizer $M$ in the endomorphism algebra of the reduction, and is integral, hence lies in $\mathcal O$. Its norm is the size of the residue field and its differential vanishes, so it generates $\mathfrak r$. Its action on the 3-torsion fixes the unit ambiguity. Inert rational primes give the generator $-r$.

Choose $\lambda^3=f$. The isomorphism $(X,Y)\mapsto(\lambda^2 X,\lambda^3Y)$ carries $A$ to $F$. Consequently on the one-dimensional $\mathbf F_{121}=\mathcal O/11$ space $V=F[11]$, the character of $\mathfrak r=(\alpha)$, for $\mathfrak r\nmid f$, is

$$\theta(\mathfrak r)=(\alpha\bmod 11)\left(\frac{f}{\mathfrak r}\right)_3^2.$$

Here the cubic symbol is defined by reduction of a cube root of unity to $f^{(N\mathfrak r-1)/3}$. The first factor has conductor dividing $33\mathcal O$. The Kummer extension $M(\sqrt[3]{f})/M$ is unramified outside $f$. At 5, 7 and 11 its ramification is tame. At 3 every element of $1+9\mathcal O_{M,3}$ is a cube, as the local logarithm maps this subgroup into $9\mathcal O_{M,3}$ and division by 3 leaves $3\mathcal O_{M,3}$ in the domain of the exponential. Thus the local norm group contains $1+9\mathcal O_{M,3}$. By local reciprocity the conductor divides $f\mathcal O$, giving $L\subset R$.

For $s=5,11$, define $d_s$ modulo three by $\alpha^{(s^2-1)/3}=\omega^{d_s}\bmod s$. For $s=7$ add the exponents of $(a+tb)^2=t^{d_{7,t}}\bmod7$ for $t=2,4$ to get $d_7$. The computation uses

$$\theta(\alpha)=(\alpha\bmod11)\omega^{b/3-d_5-d_7-d_{11}}.$$

This is a homomorphism on primary residues. In particular $b/3\bmod3$ is additive under multiplication because both first coordinates are $1\bmod3$ and both second coordinates are divisible by 3. The script **check_character.py** verifies the displayed rule from the preceding Frobenius formula on the seven prime generators listed in **check_character.log**. The successive relative orders $120,12,12,3,2,3,3$ give all 933120 residues. The image contains an element of order 120. This proves the character formula on every ray class without a choice of sign in a reciprocity convention. Write $C=\operatorname{Gal}(L/M)=\mathbf F_{121}^\times$ with this identification.

## 2. The exact group of elliptic units

Take the auxiliary ideal $\mathfrak a=13\mathcal O$, coprime to $6\mathfrak m$. For a lattice $\Lambda$ uniformizing $A$ with $X=\wp_\Lambda$, write $T$ for any primitive $\mathcal O/f$-generator of $A[f]$. Robert's elliptic function is

$$\Psi(T)=\delta(\Lambda,13^{-1}\Lambda)
 \prod_{S\in(A[13]\setminus\{0\})/\{\pm1\}}(X(T)-X(S))^{-1}.$$

The normalization satisfies $\delta^{12}=\Delta(\Lambda)^{169}/\Delta(13^{-1}\Lambda)$. The division polynomial $D_{13}(X)$ has leading coefficient 13 and the 84 roots above, so

$$\Psi(T)^{12}=\Delta(\Lambda)^{168}/D_{13}(X(T))^{12}.$$

Only ratios of the constant are needed. The homothety property identifies the value at a primitive generator with a conjugate of $\Psi(1;\mathfrak m,\mathfrak a^{-1}\mathfrak m)$. Robert reciprocity gives $\Psi(T)^{\sigma_\alpha}=\Psi([\alpha]T)$ for arithmetic Artin $\sigma_\alpha$. The element is in $R$ and is a unit since $\mathfrak m$ has at least two prime ideal divisors. See [Oukhaba and Viguié, §3, equations (1), (3) and (5)](https://arxiv.org/pdf/1311.3565) and [Viguié, §3 and Definition 2](https://jtnb.centre-mersenne.org/item/10.5802/jtnb.808.pdf).

Write $v=N_{R/L}\Psi(T)$. The conjugate ratios $v^{\tau-1}$, $\tau\in C$, belong to the elliptic units $C_L$ used in Rubin's theorem. This is precisely the norm-of-Robert-values construction in [Oukhaba and Viguié, §4 and Remark 4.3](https://arxiv.org/pdf/1102.0903). There is no extra power of $f$ in this construction. The possible 11-factor in the alternative Robert–Ramachandra invariant normalization must not be inserted.

## 3. An irreducible 11-adic component

Let $\mathcal D=\mathbf Z_{11}[\omega]$ be the unramified quadratic ring and $\eta$ the Teichmüller lift of $\theta$. The idempotent for the pair $\eta,\eta^{11}$ is

$$e=\frac1{120}\sum_{t\in C}
 \operatorname{Tr}_{\mathcal D/\mathbf Z_{11}}\big(\eta(t)^{-1}\big)t.$$

Then $e\mathbf Z_{11}[C]\simeq\mathcal D$. Put $U=e(\mathcal O_L^\times\otimes\mathbf Z_{11})$ and $B=e(C_L\otimes\mathbf Z_{11})$. The roots of unity have zero image in $U$. Indeed their 11-primary part contributes the mod-11 cyclotomic character $t\mapsto t^{12}$ of order ten, distinct from both characters of order 120. The extension degree excludes primitive $11^2$-th roots. Dirichlet's unit theorem gives the regular representation minus the trivial representation over characteristic zero, since the complex places over a fixed embedding of $M$ are permuted regularly by $C$. Thus $U$ is torsion-free of rank one over the discrete valuation ring $\mathcal D$.

Rubin's finite abelian Gras theorem gives

$$[U:B]=|e(\operatorname{Cl}(L)\otimes\mathbf Z_{11})|.$$

The applicable result is [Rubin, Invent. Math. 103 (1991), Theorem 3.3](https://doi.org/10.1007/BF01239508), as summarized in [Oukhaba and Viguié, introduction and Remark 4.3](https://arxiv.org/pdf/1102.0903). The Hilbert class field $H$ of $M$ equals $M$, and $11\nmid w_H[L:M]=6\cdot120$. The roots-of-unity hypothesis uses $H$, not $L$. The extra theorem in the latter article for primes dividing $w_M$ is unnecessary here.

Since $\eta$ is nontrivial modulo 11, choose $\tau$ with $\theta(\tau)\ne1$. The element $\tau-1$ acts by a unit of $\mathcal D$ on $U$. Thus $e(v\otimes 1)\in B$ already follows from $v^{\tau-1}\in C_L$. Showing $e(v\otimes1)\notin 11^3 U$ implies $B=11^a U$ with $a\le2$, so the class component has $\mathcal D$-length at most two. Its reduction modulo 11, or its subgroup killed by 11, has dimension at most two over $\mathbf F_{121}$. The order bound over $\mathbf Z_{11}$ is $11^4$, not $11^2$.

## 4. Verifiable reduction

Let $q$ split completely in $R$ with $q\equiv1\bmod1331$ and $q\nmid6f\cdot13$. A prime generator congruent to 1 modulo $f$ certifies the splitting. At such a prime the choice of primitive $T$ can be made after reduction, since prime-to-$q$ torsion specializes isomorphically over algebraic closures. Fix the embedding sending $\omega$ to the chosen cube root in the residue field. For each ray representative use the weight

$$w(\alpha)=\operatorname{Tr}(\eta(\theta(\alpha))^{-1})\pmod{1331}.$$

Here $\eta$ on a residue denotes its Teichmüller representative. For any lift $s$ of the nonzero residue, $s^{121^2}$ is that representative modulo $11^3$. In the basis $1,\omega$ the trace of $x+y\omega$ is $2x-y$. The sum of weights is zero modulo 1331. Form

$$Y=\prod_{\alpha}D_{13}(X([\alpha]T))^{w(\alpha)}\in\mathbf F_q^\times.$$

The homomorphism from global units to $\mu_{1331}(\mathbf F_q)$ given by reduction and raising to $(q-1)/1331$ extends to their 11-adic tensor product. Under this map $120\,e(v\otimes1)$ has image $Y^{-(q-1)/1331}$. In fact the weight is constant on every fiber of the ray map to $C$. Summing over each fiber gives the norm to $L$, and the constant in the twelfth-power formula cancels. The factor 12 is invertible on $\mu_{1331}$. This reasoning requires only a norm of units, with no inference from a raw class number of $R$.

For the division-polynomial convention above the two reductions reported in the adjoining computation are

| $q$ | $Y^{(q-1)/11}$ | $Y^{(q-1)/121}$ | $Y^{(q-1)/1331}$ |
|---:|---:|---:|---:|
| 24216746401 | 1 | 1 | 12705700927 |
| 28971211501 | 1 | 1 | 4248643083 |

Either final entry different from one certifies that $e(v\otimes1)$ is outside $11^3 U$. The first two entries alone give no global divisibility result.

## 5. Consequence for the Selmer bound

Complex conjugation acts on $C$ by $t\mapsto t^{11}$. A $G=\operatorname{Gal}(L/\mathbf Q)$-equivariant homomorphism from $V$ to $\operatorname{Cl}(L)[11]$ takes values in the component just bounded. The $C$-equivariant Hom-space has dimension at most two over $\mathbf F_{121}$. Complex conjugation acts semilinearly there, so the invariant subspace has dimension at most two over $\mathbf F_{11}$.

Restriction, the Weil pairing and Kummer theory inject the Selmer group into $\operatorname{Hom}_G(V,L^\times/L^{\times11})$. Here $11\nmid|G|$. Outside 11 the valuations of the resulting classes vanish modulo 11 by unramifiedness at good primes and the additive reduction with component groups of order prime to 11 at the other bad primes. At 11, inertia acts nontrivially through the scalars since its determinant is the cyclotomic character. Any nonidentity scalar fixes no vector in $V$. Evaluation of the valuation at one prime therefore gives zero, since inertia fixes that prime. The subgroup of classes with all valuations divisible by 11 is an extension of $\operatorname{Cl}(L)[11]$ by the unit classes. The unit classes contribute at most one dimension over $\mathbf F_{11}$ by the same rank-one argument and semilinear invariants. This yields $\dim_{\mathbf F_{11}}\operatorname{Sel}_{11}(F/\mathbf Q)\le3$.

With the independently established rank three, the Kummer exact sequence gives equality and $\Sha(F/\mathbf Q)[11^\infty]=0$. The degree-three isogenies transport this conclusion to the paired curve. No claim about other primes follows from this test.
