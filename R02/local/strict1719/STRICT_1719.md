# Strict comparison at 17 and 19 for the specialization at t = 2

Toni Mladenovski and Mihail Mladenski · Supporting technical appendix · 21 December 2026

Let \(F:y^2=x^3+13860^2\), with rational points \(P_1=(-495,8415)\), \(P_2=(-440,10340)\), \(P_3=(-360,12060)\). Use the rank-three result of Papers VII and IX. Write \(M=\mathbf Q(\omega)\), where \(\omega^2+\omega+1=0\) acts by \((x,y)\mapsto(\omega x,y)\).

## Local data

For a good prime \(p\) in the table put \(n=\#F(\mathbf F_p)\). Since \(p\nmid n\), there is no local rational \(p\)-torsion and the quotient by \(p\) is one-dimensional by the formal logarithm. The parameter \(z=-x/y\), zero at infinity, is additive modulo \(p^2\) on the formal kernel. Use \(z(nP)/(pn)\bmod p\) as local coordinate.

| p | Trace | n | Row of \(z(nP_i)/p\) | Normalized row | Auxiliary primes in point order |
|---:|---:|---:|---|---|---|
| 17 | 0 | 18 | (3,6,1) | (3,6,1) | 15809, 78233, 42737 |
| 19 | −7 | 27 | (15,5,16) | (9,3,2) | 42407, 6269, 98837 |

Each rational localization is onto. At auxiliary prime \(q\equiv2\pmod3\) the reduced group has order \(q+1\). Multiplication by \((q+1)/p\) after reduction kills \(pF(\mathbf Q)\), leaving exactly the indicated point nonzero. The three points are independent modulo \(p\), so the strict rational kernel has dimension two in each case.

## Residual characters

Let \(V=F[p]\), \(L=\mathbf Q(V)\), \(G=\mathrm{Gal}(L/\mathbf Q)\), \(D=\mathrm{Gal}(L/M)\). CM places \(D\) inside the Cartan, with conjugation acting nontrivially. Thus \(M\subset L\) and \(p\nmid |G|\). The character conventions use arithmetic Frobenius.

- **17, inert.** The trace at 31 is −7. The roots of \(X^2+7X+31\) modulo 17 have order 288. Since 31 splits in \(M\), this gives \(D=\mathbf F_{289}^{\times}\). Put \(K=L\) and use either constituent \(\chi\) on \(V\otimes\mathbf F_{289}\). They are exchanged by the seventeenth power. The action on \(\mu_{17}\) is \(\chi^{18}\), distinct from both.
- **19, split.** Take \(\mathfrak p=(19,\omega-7)\), \(K=M(F[\mathfrak p])\), with character \(\chi\) on that line. At the prime above 163 with \(\omega\equiv104\), Frobenius has trace 8 and norm 163. The ordinary reduction has maximal CM order. Of the two candidates \(11+14\omega\) and \(-3-14\omega\), only the first has zero differential at that prime. Its values at \(\omega=7,11\) modulo 19 are 14 and 13, respectively, each of order 18. Thus \([K:M]=18\). The cyclotomic value 163 modulo 19 has order three, so \(K\ne M(\mu_{19})\) and \(\mu_{19}\not\subset K\).

## Exact test

Set \(\Delta=\mathrm{Gal}(K/M)\) and \(k=\mathbf F_{289}\) or \(\mathbf F_{19}\), respectively. Use \(e_\chi=|\Delta|^{-1}\sum_{d\in\Delta}\chi(d)^{-1}d\) for the natural left action on ideals. Then
\[
2+\dim_{\mathbf F_p}\Sha(F/\mathbf Q)[p]
=\dim_k e_\chi\big(k\otimes_{\mathbf Z}\operatorname{Cl}(K)\big).
\]

Indeed, the strict condition of zero localization at \(p\) agrees with the unramified subgroup since \(V^{G_p}=0\). At 3, 5, 7 and 11 the component and smooth reduction groups have orders three and the residue characteristic, and the kernel is pro-residue-characteristic. Both local conditions vanish. At other good places distinct from \(p\) the Kummer image equals the unramified subgroup by étale division and finite reduction. Inflation–restriction and unramified class field theory give the strict group as \(\mathrm{Hom}_G(\operatorname{Cl}(L)/p,V)\). After extension to \(k\), the representation is induced from \(\chi\) inflated to \(D\). Frobenius reciprocity followed by norm–extension for \(L/K\) gives the right-hand dimension. The strict rational kernel accounts for two dimensions by surjectivity and the Kummer exact sequence.

An upper bound of two for the length of the Teichmüller character component over \(W(k)\), the unramified coefficient ring, suffices. At 17 this means length over a quadratic unramified ring, with no extra factor of two on the right above. The target unit component is free of rank one by the character of the Dirichlet unit lattice and the roots-of-unity checks. Rubin's prime-to-degree Gras comparison applies to the prescribed elliptic units since \(p\nmid 6[K:M]\). The unit index bound requires separate evidence.

Run **python3 -I -B check1719.py | cmp - check1719.json** using Python 3.11 or later. The script verifies the arithmetic and character data. The strict comparison uses the same standard theorems as the appendices at 11 and 13.
