# The exact class group test at 11 for the specialization at t = 2

Toni Mladenovski and Mihail Mladenski · Technical note · 21 December 2026

Let \(F/\mathbf Q\) be \(y^2=x^3+N^2\), with \(N=13860\), conductor \(36\,018\,675\). Put
\[
V=F[11],\quad L=\mathbf Q(V),\quad G=\operatorname{Gal}(L/\mathbf Q),\quad W=\operatorname{Cl}(L)/11\operatorname{Cl}(L).
\]
All dimensions below are over \(\mathbf F_{11}\) unless specified. The algebraic rank three is the input from Papers VII and IX. All uses of Sha refer to the algebraic Tate–Shafarevich group. The proof does not assume its finiteness.

**Claim for review.** The subgroup of the 11-Selmer group whose localization at 11 is zero satisfies
\[
\operatorname{Sel}_{11}^{0}(F/\mathbf Q)\simeq
\operatorname{Hom}_{\mathbf F_{11}[G]}(W,V),\qquad
\dim\operatorname{Hom}_{\mathbf F_{11}[G]}(W,V)
=2+\dim\Sha(F/\mathbf Q)[11].
\]
The exact value of the multiplicity on the left remains to be computed. In particular, this note establishes no upper bound of two for that multiplicity.

## 1. Local groups

The substitution \(x=4u,\ y=8v+N\) gives \(v^2+(N/4)v=u^3\). Its discriminant is \(-27(N/4)^4\), so only 3, 5, 7 and 11 need separate analysis. At each such prime \(q\) the original short model is minimal since the discriminant valuation is less than twelve. The smooth locus of the reduced cubic \(y^2=x^3\) is additive under \(t=x/y\), extended by zero at infinity. Write \(F_0\) for smooth reduction and \(F_1\) for the formal kernel.

Here \([F(\mathbf Q_q):F_0]=3\) can be checked directly. The point \(T=(0,N)\) has order three and singular reduction. For an integral point with singular reduction and nonzero \(x\), write \(e=v_q(N)\), either one or two. Then \(v_q(x)\ge e\), as \(e=2\) and \(v_q(x)=1\) would give an odd valuation of \(y^2\). Thus \(y/N\equiv s\bmod q\) for \(s=\pm1\). The slope \((y+sN)/x\) in subtracting \(sT\) has valuation \(e-v_q(x)\le0\). The new abscissa is a unit or has negative valuation. The difference has smooth reduction in either case. The cases \(x=0\) give \(\pm T\), and nonintegral points reduce to infinity. This proves the index statement.

For \(q=3,5,7\), multiplication by 11 is bijective on the formal kernel and on both finite quotients of orders \(q\) and 3. Hence \(F(\mathbf Q_q)[11]=F(\mathbf Q_q)/11=0\). For \(q=11\) put \(\pi^3=11\). The substitution \(x=\pi^2 X,\ y=\pi^3Y\) gives good reduction of \(Y^2=X^3+(N/11)^2\). There are 12 points on the reduction over \(\mathbf F_{11}\), by bijectivity of cubing. The formal kernel over the extension is free of 11-torsion since \(e=3<11-1\). Thus \(F(\mathbf Q_{11})[11]=0\). The formal logarithm identifies \(F_1(\mathbf Q_{11})\) with \(11\mathbf Z_{11}\). Using this subgroup of finite index and the absence of 11-torsion gives \(\dim F(\mathbf Q_{11})/11=1\). Indeed, the kernel and cokernel of multiplication by 11 on the finite quotient have equal cardinalities.

## 2. The localization matrix and strict rational classes

Take \(P_1=(-495,8415), P_2=(-440,10340), P_3=(-360,12060)\). Define
\[
\lambda(P)=3^{-1}t(\overline{3P})\in\mathbf F_{11}.
\]
This is an additive map factoring through \(F(\mathbf Q_{11})/11\). The reductions of the three triples are \((5,9),(1,1),(4,3)\), respectively. The row of \(t(\overline{3P})\) is \((3,1,5)\) and the normalized row of \(\lambda\) is \((1,4,9)\). This proves surjectivity already on rational points.

There is a short independent check of mod-11 independence. Each auxiliary prime \(q\) below satisfies \(q\equiv2\pmod3\), so \(\#F(\mathbf F_q)=q+1\). Multiplication after reduction by \(m=(q+1)/11\) kills \(11F(\mathbf Q)\).

| q | \(mP_1\) | \(mP_2\) | \(mP_3\) |
|---:|---|---|---|
| 16631 | (15690,4019) | O | O |
| 51941 | O | (49393,44105) | O |
| 7457 | O | O | (3013,6105) |

The three nonzero entries have order eleven. The classes of the three points are therefore independent. With the rank-three input and absence of rational 11-torsion they form a basis of \(F(\mathbf Q)/11\). The two strict rational classes have coefficient rows \((-4,1,0),(-9,0,1)\). The Kummer exact sequence identifies the quotient of the full Selmer group by the three-dimensional rational image with \(\Sha(F/\mathbf Q)[11]\). Surjectivity of the rational localization means each such coset has a strict representative. Thus the strict Selmer group has dimension \(2+\dim\Sha(F/\mathbf Q)[11]\).

## 3. Passage to an unramified class group

Write \(k=\mathbf Q(\omega)\), \(\omega^2+\omega+1=0\). The order-three automorphism \((x,y)\mapsto(\omega x,y)\) makes \(V\) a line over \(\mathbf F_{121}\), since the polynomial of \(\omega\) is irreducible modulo 11. Galois over \(k\) acts linearly on this line. Complex conjugation \(c\) acts semilinearly, conjugating scalars to their eleventh powers. Thus \(|G|\) divides 240. At 13 the trace of arithmetic Frobenius is \(-7\) from the point count 21. The polynomial \(X^2+7X+13\) is irreducible modulo 11 and its roots have order 120. Since 13 splits in \(k\), an arithmetic Frobenius \(g\) at 13 generates the full scalar group. Consequently \(G=\langle g\rangle\rtimes\langle c\rangle\), with \(cgc=g^{11}\).

The order of \(G\) is prime to 11. Inflation–restriction therefore identifies \(H^1(\mathbf Q,V)\) with equivariant continuous homomorphisms from the absolute Galois group of \(L\) into \(V\). At each finite place, vanishing of the restriction to inertia over \(L\) is equivalent to vanishing of the inertia class over \(\mathbf Q\). This follows by inflation–restriction for the inertia groups, whose relative quotient has order prime to 11.

At a good prime \(q\ne11\) the local Kummer image equals the unramified subgroup. Indeed division by 11 on the good model is étale, so local points become divisible over the maximal unramified extension. The two groups have equal dimensions by finite reduction and the Frobenius description of unramified cohomology. In general
\[
H^1_{\rm ur}(\mathbf Q_q,V)=V^{I_q}/(\operatorname{Frob}_q-1)V^{I_q},
\quad \dim H^1_{\rm ur}(\mathbf Q_q,V)=\dim V^{G_q}.
\]
At 3, 5, 7 and 11 the dimension on the right is zero by §1. This agrees with the Kummer condition at the first three places and with the strict zero condition at 11. Real-place cohomology in degree one vanishes since 11 is odd. Global class field theory now identifies these everywhere unramified homomorphisms with \(\operatorname{Hom}_G(W,V)\). The use of the ordinary class group is valid since the target has odd order.

## 4. Exact smaller-field test

Choose a nonzero \(T_0\in V^c\). Such points exist since \(c\) has eigenvalues 1 and \(-1\) by the Weil pairing. The scalar group acts simply transitively on nonzero points, so \(K=\mathbf Q(T_0)=L^{\langle c\rangle}\) has degree 120. Ideal extension identifies \(\operatorname{Cl}(K)/11\) with \(W^c\). The two norm–extension composites are multiplication by two and \(1+c\), respectively.

The operators \(A=g+g^{11}\) and \(B=g^{12}\) commute with \(c\), hence preserve \(W^c\). Here \(g\) acts on classes of \(L\). It need not preserve \(K\). On the smaller group the two operators can equivalently be applied by ideal extension, application of \(g\) or \(g^{12}\), and norm, with a factor \(1/2\) for \(B\).

The following is an exact test on that smaller group:
\[
\boxed{\dim\Sha(F/\mathbf Q)[11]
=\dim\big(\ker(A+7)\cap\ker(B-13)\;\text{on } W^c\big)-2.}
\]
To see it, work first on \(W\). The joint eigenspace is \(W_0=\ker(g^2+7g+13)\), since \(g^2-Ag+B=0\) and the roots of that irreducible quadratic have trace \(-7\) and norm 13 modulo 11. As \(g^{120}=1\), the action is semisimple. The other constituents contribute no map to \(V\). The space \(W_0\) is a vector space over \(\mathbf F_{121}=\mathbf F_{11}[g|_{V}]\) with semilinear involution \(c\). Multiplication by a nonzero trace-zero scalar exchanges its plus and minus eigenspaces. A basis of \(W_0^c\) over \(\mathbf F_{11}\) therefore forms a basis of \(W_0\) over \(\mathbf F_{121}\). An equivariant map to \(V\) is specified by the images of these basis vectors in the one-dimensional \(V^c\), proving the formula.

**Remaining computation.** Certify that this joint eigenspace has dimension at most two. A sufficient, stronger condition would be \(v_{11}(h_K)\le2\). Neither bound has been assumed or established. Once the eigenspace dimension is two the full 11-primary part vanishes, as any nonzero element of 11-power order yields one of order 11. The degree-three isogenies in Paper VII transfer that conclusion to the companion curve whenever the bound is proved.

## Verification and dependencies

Use Python 3.11 or later in this directory.

    python3 -I -B check11.py | cmp - check11.json

The script checks the point computations and the finite-field representation data. The group-theoretic and arithmetic arguments use the Kummer exact sequence, standard facts on reduction and formal groups, the Weil pairing, inflation–restriction and the unramified Artin reciprocity isomorphism. See J. H. Silverman, *The Arithmetic of Elliptic Curves*, 2nd ed., Chapters III, IV, VII and X, and J. S. Milne, [Class Field Theory](https://www.jmilne.org/math/CourseNotes/CFT.pdf). The rank input and the deductions in this note remain subject to review.
