# Appendix. A one-character class group bound at 13

Toni Mladenovski and Mihail Mladenski · Technical note · 21 December 2026

Keep \(F\), \(N\), \(P_i\) and the rank-three input from STRICT_11.md. Now put \(M=\mathbf Q(\omega)\), \(V=F[13]\), \(L=\mathbf Q(V)\), \(G=\operatorname{Gal}(L/\mathbf Q)\), \(D=\operatorname{Gal}(L/M)\). The action of \([\omega]\) is \((x,y)\mapsto(\omega x,y)\). For either prime \(\mathfrak p\mid13\) of \(M\), put
\[
K=M(F[\mathfrak p]),\qquad \Delta=\operatorname{Gal}(K/M),\qquad
\chi:\Delta\to\mathbf F_{13}^{\times}
\]
where \(\chi\) is the actual action on the line \(F[\mathfrak p]\). Class groups carry the natural left action on ideals. The precise test is
\[
\boxed{\quad 2+\dim_{\mathbf F_{13}}\Sha(F/\mathbf Q)[13]
=\dim_{\mathbf F_{13}} e_\chi(\operatorname{Cl}(K)/13),\quad
 e_\chi=\frac1{12}\sum_{\delta\in\Delta}\chi(\delta)^{-1}\delta.\quad}
\]

## Local calculation

The curve has good reduction at 13, trace \(-7\), and 21 reduced points. The formal logarithm identifies the reduction kernel with \(13\mathbf Z_{13}\). Its quotient modulo 13 has dimension one. The whole local group has the same quotient and no 13-torsion since \(13\nmid21\). An explicit coordinate on that quotient is
\[
\lambda_{13}(P)=\frac{-x(21P)}{13\cdot21\,y(21P)}\bmod13
\]
with value zero at infinity in the formal group. Indeed the parameter \(z=-x/y\) is additive modulo \(13^2\) on the formal kernel. The computed row of \(z(21P_i)/13\) is \((8,7,2)\). Thus the normalized row is \((1,9,10)\). In particular localization of the rational image is onto. Independent witnesses modulo 13 are supplied by multiplying the reductions at \(q=51869,5147,3119\) by \((q+1)/13\), respectively. Each prime is 2 modulo 3. Only the corresponding point survives at each prime. The strict rational kernel has basis \((-9,1,0),(-10,0,1)\) in these coordinates.

At \(3,5,7,11\) the local calculation of STRICT_11.md §1 gives index three for smooth reduction, additive smooth group of order \(q\), and a pro-\(q\) formal kernel. Consequently the local Kummer and unramified groups for 13 both vanish. At 13 the unramified subgroup vanishes because there is no rational local 13-torsion. The strict condition is precisely the unramified one. At the remaining places the proof of STRICT_11.md §3 applies unchanged.

## Character and class group calculation

The two primes of \(M\) over 13 correspond to \(\omega\mapsto3,9\). The corresponding CM lines in \(V\) are interchanged by complex conjugation. Hence \(M\subset L\), the order of \(G\) divides \(2\cdot12^2\), and \(V\simeq\operatorname{Ind}_D^G\chi\) with \(\chi\) inflated to \(D\). At 61, which splits in \(M\), the trace is \(-13\). The two eigenvalues modulo 13 are 2 and 11, each of order 12. Thus \(\Delta\simeq\mathbf F_{13}^{\times}\). Moreover \(\mu_{13}\) is absent from \(K\). Otherwise \(K=M(\mu_{13})\) by equality of degrees. A prime over 61 generates \(\Delta\), while its cyclotomic action \(61\equiv9\bmod13\) has order three.

For an explicit convention check, take the prime above 61 with \(\omega\equiv13\). The ordinary reduction has CM by the maximal order of \(M\). Its arithmetic Frobenius endomorphism solves \(X^2+13X+61=0\) there. The two roots are \(-4+5\omega\) and \(-9-5\omega\). The differential of the endomorphism is zero, so \(-4+5\omega\) is the correct choice. This gives 11 on the line for \(\omega\mapsto3\), and 2 on the line for \(\omega\mapsto9\). A reciprocity convention sending a prime to geometric Frobenius requires inversion in this check.

Put \(W=\operatorname{Cl}(L)/13\), \(H=\operatorname{Gal}(L/K)=\ker(\chi|_D)\). By the strict comparison, Frobenius reciprocity and norm–extension,
\[
\begin{aligned}
\operatorname{Sel}^{0}_{13}(F/\mathbf Q)
&\simeq\operatorname{Hom}_{G}(W,V)
\simeq\operatorname{Hom}_{D}(W,\mathbf F_{13}(\chi))\\
&\simeq\operatorname{Hom}_\Delta(\operatorname{Cl}(K)/13,\mathbf F_{13}(\chi)).
\end{aligned}
\]
In the last step every map factors through the \(H\)-coinvariants. Averaging identifies these with the invariants because \(13\nmid|H|\). Norm and ideal extension identify the invariants with \(\operatorname{Cl}(K)/13\). The dimension therefore equals the multiplicity of the indicated character. Subtracting the strict rational dimension two proves the boxed equality.

## Sufficient elliptic-unit certificate

Let \(\widetilde\chi\) be the Teichmüller lift of \(\chi\) and use the same idempotent convention over \(\mathbf Z_{13}\). A sufficient upper bound is
\[
\operatorname{length}_{\mathbf Z_{13}}e_{\widetilde\chi}
 (\mathbf Z_{13}\otimes\operatorname{Cl}(K))\le2.
\]
By Rubin's Gras theorem for imaginary quadratic fields the length is the 13-adic valuation of the index of the corresponding elliptic-unit lattice in the global-unit lattice. Here \(M\) has class number one, \(K/M\) is abelian, \(\chi\ne1\), and \(13\nmid w_M[K:M]=72\). These are the prime-to-degree hypotheses in K. Rubin, *The “main conjectures” of Iwasawa theory for imaginary quadratic fields* (1991), Theorem 3.3, and *More “main conjectures” for imaginary quadratic fields* (1994), Theorem 1. See also the [introduction to Oukhaba and Viguié](https://doi.org/10.4153/CMB-2011-173-1) for the applicable hypotheses and the distinction from their extra cases.

The global-unit component is a free rank-one \(\mathbf Z_{13}\)-module by Dirichlet's unit theorem and \(\mu_{13}\not\subset K\). Its rational character is the regular character minus the trivial one. Hence a single certified elliptic unit whose projected image is nonzero modulo \(13^3\) in this lattice suffices. Equivalently a homomorphism on the global-unit component into \(\mathbf Z_{13}/13^3\) taking that image to a nonzero value certifies the same upper bound. The homomorphism must be integral on the entire unit lattice, and the unit must be shown to belong to the prescribed elliptic-unit group. The local, group-theoretic and character checks alone do not supply such a unit.

Run **python3 -I -B check13.py | cmp - check13.json** with check11.py in the same directory. This checks the arithmetic used before the elliptic-unit step. An independent index certificate, if supplied, must be reviewed separately.
