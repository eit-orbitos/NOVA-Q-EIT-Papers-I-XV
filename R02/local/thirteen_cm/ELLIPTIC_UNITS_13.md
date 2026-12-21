# The split prime 13 and a single CM character

Toni Mladenovski and Mihail Mladenski · Supporting supplement · 21 December 2026

This is a companion to the 11-adic elliptic-unit calculation. The curve under test is $F:Y^2=X^3+13860^2$. Products are evaluated on the auxiliary model $A:Y^2=X^3+16$. The two roles matter because the twist changes the character used for projection.

## 1. Which character to project

Write $M=\mathbf Q(\omega)$, $\omega^2+\omega+1=0$, $\mathcal O=\mathbf Z[\omega]$, $f=3465$ and $\mathfrak p=(13,\omega-3)$. The conjugate prime sends $\omega$ to 9. As before $[\omega](X,Y)=(\omega X,Y)$. Put

$$\mathfrak m=f\mathcal O\cdot\mathfrak p,\quad R=M(\mathfrak m),\quad L_1=M(F[\mathfrak p]),\quad L=M(F[13]).$$

The primary residues $a+b\omega\bmod f$ have $a\equiv1$, $b\equiv0\bmod3$ and norm prime to $f$. An additional CRT coordinate $v\in\mathbf F_{13}^\times$ specifies the residue at $\mathfrak p$. These data give $933120\cdot12=11197440$ ray classes modulo $\mathfrak m$, each exactly once. The coordinate $v$ varies independently of $a,b$. The complex multiplication character on $V_1=F[\mathfrak p]$ is

$$\theta_1(a,b,v)=v\,3^e\pmod{13},\qquad e=b/3-d_5-d_7-d_{11}\pmod3.$$

Indeed, for a primary generator $\alpha$ away from $13f$, the arithmetic Frobenius on $A$ is multiplication by $\alpha$. The cubic twist by $\lambda^3=f$, with coordinate map $(X,Y)\mapsto(\lambda^2X,\lambda^3Y)$, multiplies this by $(f/\alpha)_3^2=\omega^e$. The companion character check at 11 verifies precisely this cubic exponent on a generating set for the whole group of primary residues modulo $f$. In that verification the factors $\alpha\bmod11$ cancel, and reduction is injective on $\mu_3$. In particular, the generators there of norm 13 are only used to check the cubic symbol of the conductor-$f$ part, where it is defined. They are never Frobenius operators on the full 13-torsion in this argument. The same cubic identity therefore applies here. This proves $L_1\subset R$.

For $L$ use the modulus $13f\mathcal O$. The second character is $\theta_2=v'9^e$ with the independent CRT residue $v'$ at the conjugate prime. Taking $a+b\omega=1\bmod f$ shows that both characters together surject onto

$$C=\operatorname{Gal}(L/M)\simeq\mathbf F_{13}^\times\times\mathbf F_{13}^\times.$$

The $\mathbf F_{13}$-representation $V=F[13]$ restricts to $V_1\oplus V_2$, with these two distinct characters. Complex conjugation exchanges the lines. The full Galois group $G=\operatorname{Gal}(L/\mathbf Q)$ has order 288, prime to 13. Thus a $G$-equivariant map out of $V$ is determined by its restriction to $V_1$.

## 2. The one-dimensional integral calculation

The group $C_1=\operatorname{Gal}(L_1/M)$ is cyclic of order 12. Let $\eta$ be the Teichmüller lift of its tautological character and let

$$e_1=12^{-1}\sum_{t\in C_1}\eta(t)^{-1}t\in\mathbf Z_{13}[C_1].$$

The module $U=e_1(\mathbf Z_{13}\otimes\mathcal O_{L_1}^\times)$ is free of rank one over $\mathbf Z_{13}$. Dirichlet's theorem gives regular minus trivial over characteristic zero, since the complex places of $L_1$ above a fixed embedding of $M$ form a free transitive set. Roots of unity at 13 do not contribute. In $L$ the cyclotomic character is the determinant $\theta_1\theta_2$ by the Weil pairing. Its restriction to the kernel of $\theta_1$ is nontrivial. Hence $L_1$ does not even contain $\mu_{13}$, although $L$ does.

Apply Rubin's finite Gras theorem to $L_1/M$. The Hilbert class field of $M$ is $M$ and $13\nmid6\cdot12$. Write $B$ for the projection of the elliptic units in the same tensor product. Then

$$[U:B]=\#e_1(\mathbf Z_{13}\otimes\operatorname{Cl}(L_1)).$$

Use the auxiliary ideal $17\mathcal O$, coprime to $6\mathfrak m$, and any primitive $\mathcal O/\mathfrak m$-generator $T$ of $A[\mathfrak m]$. Let $z=N_{R/L_1}\Psi(T)$, where $\Psi$ is Robert's function for this auxiliary ideal. The modulus has multiple prime factors, so its value is a unit. Conjugate ratios of $z$ are elliptic units by the Robert construction. Taking a $\tau$ with $\theta_1(\tau)\ne1$ makes $\tau-1$ invertible on $U$, giving $e_1(z\otimes1)\in B$. The use of norms here passes from the ray field to the cyclic subfield on which Gras is applied.

## 3. A verifiable residue

On $A$ the division polynomial $D_{17}$ has leading coefficient 17 and its 144 roots are the abscissas of nonzero 17-torsion points modulo sign. Exactly as for the other auxiliary ideal in the companion proof, the product formula yields

$$\Psi(T)^{12}=\frac{\Delta(\Lambda)^{288}}{D_{17}(X(T))^{12}}.$$

For a ray representative $\alpha$, the conjugate value is evaluated at $[\alpha]T$. The weights are $w(t)=\eta(t)^{-1}\bmod13^3$. They are the unique twelfth roots of unity modulo $2197$ congruent to $t^{-1}$ modulo 13. Equivalently $w(t)=t^{13^2\cdot11}\bmod2197$. Their sum over all classes is zero modulo 2197. Form the product

$$Y=\prod_{(a,b,v)}D_{17}(X([a]P+[b][\omega]P+[v]S))^{w(\theta_1(a,b,v))}.$$

Here $P$ is a primitive $\mathcal O/f$-generator and $S$ is a nonzero point of order 13 satisfying $[\omega]S=[3]S$. Then $T=P+S$ generates $A[\mathfrak m]$ by CRT. A point of order 13 without the eigenline check would be insufficient. The selected auxiliary primes are of good reduction and coprime to $13\cdot17\cdot f$, so the torsion witnesses lift after choosing an embedding. For each prime $q$ in the table, $\pi=a_0+b_0\omega$ has norm $q$, is congruent to 1 modulo $13f$, and induces the chosen root of unity in the residue field. Hence $q$ splits completely in $R$.

| $q$ | $(a_0,b_0)$ | $Y\bmod q$ | $Y^{(q-1)/2197}\bmod q$ |
|---:|---|---:|---:|
| 5796998707501 | (−2567564, −2207205) | 606617991739 | 2923639631535 |
| 6679634581621 | (−2972969, −1261260) | 2161907020758 | 1090345736075 |

At each prime the final entry has exact order 13. Both $Y^{(q-1)/13}$ and $Y^{(q-1)/169}$ are 1. Under the map from units to the group of 2197-th roots of unity defined by reduction and the power $(q-1)/2197$, the image of $12e_1(z\otimes1)$ is the inverse of the last entry. Indeed the constant in the normalized Robert function cancels, the power 12 is invertible on this finite group, and summation over each fiber of $\theta_1$ gives the norm. Exponents may be taken modulo 2197 in the image. As this map kills $13^3U$, either nontrivial entry suffices to show that $B$ contains an element outside $13^3 U$. It follows that

$$\operatorname{length}_{\mathbf Z_{13}}e_1(\mathbf Z_{13}\otimes\operatorname{Cl}(L_1))\le2.$$

## 4. Transfer and local conditions

Extension of ideals and the norm identify the 13-primary class group of $L_1$ with the subgroup fixed by $\operatorname{Gal}(L/L_1)$ in the 13-primary class group of $L$. The two composites are multiplication by 12 on the lower group and the sum of the twelve automorphisms on the upper group. On invariants both act by 12, a unit. The same argument applies to units tensored with $\mathbf Z_{13}$. Consequently the $\theta_1$-part of $\operatorname{Cl}(L)[13]$ has dimension at most two over $\mathbf F_{13}$ and the $\theta_1$-part of the units modulo thirteenth powers has dimension one.

Restriction, the Weil pairing and Kummer theory inject the 13-Selmer group over $\mathbf Q$ into $\operatorname{Hom}_G(V,L^\times/L^{\times13})$. At good primes away from 13 the classes are unramified and their valuations vanish modulo 13. At 3, 5, 7 and 11 the curve has additive reduction with component group of order prime to 13, so the local Kummer quotient is zero.

At 13 use the full decomposition group. The curve has good reduction and $\#F(\mathbf F_{13})=21$ by direct counting. The kernel of reduction on $F(\mathbf Q_{13})$ has no 13-torsion by the formal logarithm on $13\mathbf Z_{13}$. Thus $F(\mathbf Q_{13})[13]=0$. For a decomposition group $D$ above 13 this says $V^D=0$. Since $13\nmid|D|$, averaging gives $(V^*)^D=0$. The valuation at this prime, composed with any equivariant map, is a $D$-invariant functional on $V$ and must vanish. Inertia alone need not suffice at this split prime.

The everywhere valuation-divisible subgroup is an extension of $\operatorname{Cl}(L)[13]$ by units modulo thirteenth powers. Restriction to $V_1$ determines a $G$-equivariant map, so the two dimensions just bounded give

$$\dim_{\mathbf F_{13}}\operatorname{Sel}_{13}(F/\mathbf Q)\le1+2=3.$$

Rank three gives equality by the Kummer sequence. It follows that $\Sha(F/\mathbf Q)[13^\infty]=0$. The paired curve has the same conclusion by the degree-three isogenies. This is a prime-specific result.

## Reproduction and references

Run **python3 -I -B check13.py** with Python 3.11 or later and a C++17 compiler supporting 128-bit integer arithmetic. Compare with **check13.json**. The verifier evaluates the polynomial pointwise using its recurrence, pairs $v$ and $-v$, and shares one inversion among the six pairs. It checks 11,197,440 terms at each prime. The curve and modulus calculations in the text remain subject to mathematical review.

- [Rubin, Inventiones Mathematicae 103 (1991), Theorem 3.3](https://doi.org/10.1007/BF01239508).
- [Oukhaba and Viguié, introduction and §4, Remark 4.3](https://arxiv.org/pdf/1102.0903), for hypotheses and the elliptic-unit groups.
- [Oukhaba and Viguié, §3, equations (1), (3) and (5)](https://arxiv.org/pdf/1311.3565), for Robert's function, homothety and reciprocity.
- [Viguié, §3 and Definition 2](https://jtnb.centre-mersenne.org/item/10.5802/jtnb.808.pdf), for unit and norm properties.
