# The elliptic-unit upper bound at 11

Toni Mladenovski and Mihail Mladenski · Technical note · 21 December 2026

This note explains the number-theoretic implication of the division-polynomial residue test. It takes as separate inputs the identification of the ray character with the action on the 11-torsion, the finite-field computation and the strict Selmer comparison. Its conclusion is an upper bound on a single class-group component. The computations and deductions require independent review.

## 1. Fields and characters

Let \(k=\mathbf Q(\omega)\), \(\omega^2+\omega+1=0\), \(\mathcal O=\mathbf Z[\omega]\), \(m=3465=9\cdot5\cdot7\cdot11\) and \(R=k(m\mathcal O)\) the full ray class field. The Eisenstein integers have class number one. The six units give all of \((\mathcal O/3)^\times\), so each ray class has a unique representative modulo \(m\) equal to 1 modulo 3. We use arithmetic Artin symbols, sending an unramified prime to the automorphism inducing the residue field norm power. Thus
\[
D=\operatorname{Gal}(R/k)=(\mathcal O/m)^\times/\mu_6,\qquad
|D|=54\cdot24\cdot36\cdot120/6=933120.
\]
Indeed 3 ramifies, 5 and 11 are inert, and 7 splits. Although 11 divides the modulus, it occurs to the first power and **11 does not divide the degree**.

Write \(F:y^2=x^3+13860^2\), \(L=k(F[11])\) and \(G=\operatorname{Gal}(L/k)\). The ray-character check identifies L as a subfield of R and the action of D on the one-dimensional \(\mathbf F_{121}\)-space \(F[11]\) as the surjective character \(t:D\to\mathbf F_{121}^\times\) with kernel \(H=\operatorname{Gal}(R/L)\). Thus \(|H|=7776\) and \(|G|=120\). We use the same t on G. The Teichmüller lift \(\chi=[t]\) has order 120 and its 11-adic orbit is \(\{\chi,\chi^{11}\}\). Put \(A=\mathbf Z_{11}[\omega]\), the unramified quadratic integer ring. For the natural left action on ideals or units the orbit idempotent in \(\mathbf Z_{11}[G]\) is
\[
e=\frac1{120}\sum_{g\in G}\operatorname{Tr}_{A/\mathbf Z_{11}}(\chi(g)^{-1})g.
\]
The inverse belongs in the coefficient. Applying the operator to an eigenvector of character \(\chi\) gives that same vector. The orbit of the inverse character would in general select a different component. The idempotent in the larger group is obtained by replacing 120 by 933120 and summing over D.

## 2. Rubin's finite-level theorem

Put \(U_L=\mathbf Z_{11}\otimes_{\mathbf Z}\mathcal O_L^\times\), and let \(C_L\) be the 11-adic span of Rubin's elliptic units. The finite-level Gras theorem of K. Rubin, *The “main conjectures” of Iwasawa theory for imaginary quadratic fields*, Invent. Math. 103 (1991), 25–68, Theorem 3.3, gives
\[
 [eU_L:eC_L]=\#e\big(\mathbf Z_{11}\otimes_{\mathbf Z}\operatorname{Cl}(L)\big).
\]
The Hilbert class field of k is k and has six roots of unity. Both L and R contain it, are abelian over k, and their relative degrees multiplied by 6 are prime to 11. The character is nontrivial. These are the finite-level hypotheses. See [Oukhaba–Viguié, introduction and §4, Remark 4.3](https://arxiv.org/pdf/1102.0903) for the statement of Rubin's range and the precise elliptic-unit convention. Their own Theorem 1.1 treats different primes. Alternatively one can apply Rubin over R and pass to H-invariants by norm and extension, whose composites are multiplication by \(|H|\) and the H-sum. These operations are inverse on the indicated components after division by the unit \(|H|\).

The field L contains \(\mu_{11}\) by the Weil pairing. Neither L nor R contains \(\mu_{121}\), since adjoining that group over k would require degree divisible by 11. The action on \(\mu_{11}\) is the determinant \(t^{12}\) of order 10 and is killed by e. Thus the presence of roots of unity in the division field introduces no 11-torsion in \(eU_L\). By Dirichlet's unit theorem the rational character of units is regular minus trivial, since the complex places above the unique complex place of k form a free transitive G-set. Therefore \(eU_L\) has rank two over \(\mathbf Z_{11}\) and is torsion-free of rank one over \(e\mathbf Z_{11}[G]\simeq A\). In particular \(eU_L\simeq A\).

## 3. Why the ordinary division polynomial computes the required component

We use the auxiliary CM curve \(B:Y^2=X^3+16\), isomorphic to \(y^2+y=x^3\) by \(X=4x,\ Y=4(2y+1)\). The CM action is \([\omega](X,Y)=(\omega X,Y)\), agreeing with multiplication by \(\omega\) on the complex uniformizing parameter. Write \(B(\mathbf C)=\mathbf C/\Lambda\), with \(X=\wp_\Lambda(z)\), \(Y=\wp'_\Lambda(z)/2\). The CM lattice is homothetic to \(\mathcal O\). Choose an \(\mathcal O/m\)-generator P of \(B[m]\).

Let \(\Psi(P)=\psi(z;\Lambda,13^{-1}\Lambda)\) be Robert's function evaluated at P. The ideal \((13)\) has norm 169 prime to \(6m\). Use [Oukhaba–Viguié, *On the μ-invariant of Katz p-adic L functions*, equations (1), (3), (5)](https://citeseerx.ist.psu.edu/document?doi=27ddf2c1138fe012531702f637e812214f505473&repid=rep1&type=pdf). Their product, scaling and reciprocity formulas respectively give
\[
 \Psi(P)=\delta\prod_{T\in(B[13]\setminus\{O\})/\{\pm1\}}(X(P)-X(T))^{-1}
 =\frac{13\delta}{D_{13}(X(P))},\qquad
 \Psi(P)^{\sigma_{(\alpha)}}=\Psi([\alpha]P),
\]
where \(D_{13}\) is the usual degree-84 division polynomial with leading coefficient 13. The action in the second identity follows because reciprocity changes the lattices to \(\alpha^{-1}\Lambda, (13\alpha)^{-1}\Lambda\), and simultaneous scaling by \(\alpha\) restores the lattices while multiplying the argument by \(\alpha\). No inverse on the point occurs with this convention. Scaling also shows that \(\Psi(P)\) is a conjugate of \(\psi(1;m\mathcal O,13^{-1}m\mathcal O)\) in R. The polynomial is a polynomial in \(X^3\), invariant under the six units. The constant is fixed across this formula for all conjugates. Indeed \(\delta^{12}=\Delta(\Lambda)^{169}/\Delta(13^{-1}\Lambda)=\Delta(\Lambda)^{168}/13^{12}\). We will only use ratios, where even the choice of a twelfth root cancels.

For any \(s\in G\) with \(\chi(s)\ne1\), let \(u=N_{R/L}\Psi(P)\). By Rubin's convention \(u^{s-1}\) is in the group of elliptic units. This follows directly from the norm defining \(\Psi_{m\mathcal O}((13))\) and the generators in Remark 4.3 above. Since \(\chi(s)-1\) is an A-unit, the element \(e u\) in additive tensor notation belongs to \(eC_L\). Equivalently one can first apply \(s-1\) and then invert it on this component, avoiding any assumption about the unit status of an individual special value. In particular no factor divisible by 11 arising from a power of the modulus needs to be cancelled. Taking auxiliary ideal (2) directly would violate the condition on Robert's lattice index. The auxiliary ideal (13) avoids that issue.

## 4. Reduction of the projected unit

Let q denote one of the split test primes with a generator of norm q congruent to 1 modulo \(m\mathcal O\). Its ideal splits completely in R. A chosen embedding of the residue field fixes the image of \(\omega\). A generator of \(B[m]\) reduces to an \(\mathcal O/m\)-generator, since q is prime to \(6m\) and reduction on m-torsion is injective. Conversely any tested generator in \(B(\mathbf F_q)[m]\) lifts to such a generator over the algebraic closure of the local field by good reduction. Changing the generator multiplies the projected element by a character unit. The test for nonvanishing is therefore independent of this choice. The 13-division values are nonzero since the reduced generator has order m. The constants 13 and the discriminant are q-units.

For a primary representative \(a+b\omega\) of each class \(d\in D\), compute
\[
 Z_q=\prod_{d\in D}D_{13}\big(X([a+b\omega]P)\big)^{w_d},\qquad
 w_d\equiv\operatorname{Tr}_{A/\mathbf Z_{11}}([t(d)]^{-1})\pmod{11^3}.
\]
The sum of all weights is zero modulo \(11^3\) by character orthogonality. Thus the common constant \(13\delta\) contributes an \(11^3\)-th power in the residue field. In additive notation modulo \(11^3\)-th powers the product represents \(-120\,e u\) after reduction, as each fiber of \(D\to G\) performs the norm. The factor −120 is invertible modulo 11. In particular if \(e u\) lies in \(11^3eU_L\), then necessarily \(Z_q^{(q-1)/11^3}=1\) in \(\mathbf F_q^\times\). Only this implication is needed.

For implementation in \(A/11^3\), the Teichmüller unit of any lift z of the nonzero residue is \(z^{121}\) modulo \(11^3\). Indeed its principal-unit factor lies in \(1+11A\) and raising it to \(11^2\) makes it 1 modulo \(11^3\), while the Teichmüller part has order dividing 120. Raising to \(121^2\) also works. For \(r+s\omega\) the trace is \(2r-s\). The exponents \(11^j\) in the tests must divide \(q-1\).

The supplied division-13 computations give the following residues. Only the last column is required for the upper bound.

| q | \(Z_q^{(q-1)/11}\) | \(Z_q^{(q-1)/121}\) | \(Z_q^{(q-1)/1331}\) |
|---:|---:|---:|---:|
| 24,216,746,401 | 1 | 1 | 12,705,700,927 |
| 28,971,211,501 | 1 | 1 | 4,248,643,083 |

Thus \(e u\notin 11^3eU_L\). Since \(eU_L\simeq A\) and \(eC_L\) is an A-submodule, \(eC_L\) contains \(11^2 eU_L\). Rubin's formula bounds the order of the indicated class component by \(11^4\), or its A-length by two. In particular
\[
 \dim_{\mathbf F_{121}} e(\operatorname{Cl}(L)/11)\le2.
\]
The first two residue columns alone could never establish a lower bound. The independent strict rational Kummer classes provide that bound in the accompanying descent argument. The application to the Tate–Shafarevich group uses that comparison, and does not require the full class number of L.
