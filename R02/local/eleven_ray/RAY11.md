# The ray character on the 11-torsion of the specialization at t = 2

**Toni Mladenovski and Mihail Mladenski · Supporting computational supplement**

Work over $k=\mathbf Q(\omega)$, where $\omega^2+\omega+1=0$. In this file the symbol ω denotes both the chosen primitive cube root and the endomorphism $(x,y)\mapsto(\omega x,y)$. Put $d=3465=3^2\cdot5\cdot7\cdot11$ and $F:y^2=x^3+16d^2$. The prime 11 is inert in the Eisenstein ring $O=\mathbf Z[\omega]$. Thus $F[11]$ is one-dimensional over $O/11O=\mathbf F_{121}$. We label prime ideals by **arithmetic Frobenius**, acting on coordinates of the reduction by the residue-field cardinality power. Using the inverse convention inverts the entire character.

## 1. Formula for the action

Every nonzero integral ideal prime to 3 has a unique generator $A=a+b\omega\equiv1\pmod{3O}$. The ring is Euclidean and the six units map bijectively to the units of $O/3O$. For an ideal prime to d define four residues in $\mathbf Z/3\mathbf Z$ by

$$
\omega^{e_5}=A^8\bmod 5,\qquad
\omega^{e_{11}}=A^{40}\bmod 11,\qquad
t^{e_{7,t}}=(a+bt)^2\bmod7\quad(t=2,4).
$$

Then the scalar on the 11-torsion is

$$
\chi((A))=(a+b\omega)\,\omega^{b/3-e_5-e_{7,2}-e_{7,4}-e_{11}}\pmod{11}.
$$

The exponents use the same ω for both the embedding of O in the endomorphism ring and the two residue maps at 7. The terms are multiplicative, with $b/3\bmod3$ additive on generators congruent to one modulo three.

### Derivation at a split prime

At a split prime $\mathfrak q=(A)$ of norm q outside d, first use $F_0:y^2+y=x^3$, equivalently $Y^2=X^3+16$ via $X=4x,Y=8y+4$. All of its 3-torsion is defined over k. The four abscissas of the nonidentity points in the long model are $0,-1,-\omega,-\omega^2$, as follows from the division polynomial $3x(x^3+1)$. The corresponding ordinates solve $y^2+y=0$ or $y^2+y=-1$.

Arithmetic Frobenius on the reduction commutes with the automorphism of order three. To see why it belongs to k, recall that the endomorphism algebra over the algebraic closure is either an imaginary quadratic field or a quaternion algebra, and the centralizer of this quadratic subfield in either is k. Frobenius is integral and O is maximal. Its norm is q. Its differential is zero, so its scalar reduces to zero modulo the chosen prime, since the differential of the chosen ω is ω. Its ideal must be $\mathfrak q$. Acting trivially on $F_0[3]$ forces the scalar to be 1 modulo 3O. Indeed an endomorphism killing the full 3-torsion factors through multiplication by 3, and its quotient still lies in O. This selects A itself.

Choose $\delta^3=d$. The isomorphism from the short model of $F_0$ to F is $(X,Y)\mapsto(\delta^2 X,dY)$. Conjugating Frobenius by this map multiplies its scalar by the square of the cubic residue symbol, since $\delta^q/\delta=d^{(q-1)/3}$. Hence the scalar is $A(d/\mathfrak q)_3^2$.

By cubic reciprocity the symbols of 5, 7 and 11 contribute $e_5,e_{7,2}+e_{7,4},e_{11}$ to the exponent of the unsquared symbol. For the supplement write $-A=(3m-1)+3n\omega$. Then $((1-\omega)/\mathfrak q)_3=\omega^{2m}$ and $(\omega/\mathfrak q)_3=\omega^{m+n}$. As $3=-\omega^2(1-\omega)^2$, the exponent for 3 is $2(m+n)+4m\equiv-n=b/3\pmod3$. Squaring the symbol for d multiplies the contribution of 3 by four and the others by two. This proves the displayed formula.

At an inert rational prime q away from d the trace over the prime field is zero because the cube map is bijective. At 2 use the smooth model $y^2+dy=x^3$, which has three points over the field of two elements. Frobenius over the quadratic residue field is therefore the scalar $-q$. The primary generator is also $-q$. Its two inert cubic exponents are zero and its two exponents at 7 cancel. This covers every prime outside d.

## 2. Exact conductor and image

For an arbitrary generator B write $A=\varepsilon B\equiv 1\bmod3O$, $\varepsilon=s\omega^k$, $s=\pm1$. The four cubic exponents contributed by ε have sum $(8+2+2+40)k\equiv k\bmod3$, cancelling its cube-root factor. This gives the following independent local factors for B.

| Place | Local value | Image order |
|---|---|---:|
| λ = 1−ω | $s\omega^{b/3}$, with b from A | 6 |
| 5 | inverse cubic residue of B | 3 |
| 7, ω ↦ 2 | inverse cubic residue at this prime | 3 |
| 7, ω ↦ 4 | inverse cubic residue at this prime | 3 |
| 11 | $B^{-39}=B^{81}$ modulo 11 | 40 |

The first factor is defined modulo $9O=\lambda^4O$ and is nontrivial on $4-3\omega=1+3(1-\omega)$, which is 1 modulo $\lambda^3$. Its cube is the sign, determined by the class modulo λ. Each other factor is a nontrivial residue-field character. The Chinese remainder theorem permits the local factors to vary independently. Their orders give a surjection onto the 120-element multiplicative group. The conductor is exactly $dO$. In particular the conductor exponent for $\chi^j$ at λ is 4 if 3 does not divide j, 1 if j is odd and divisible by 3, and 0 if 6 divides j. At 5 and the two primes above 7 it is 1 precisely when 3 does not divide j. At 11 it is 1 precisely when 40 does not divide j. All other exponents vanish.

## 3. Six prime witnesses

The primary normalization identifies the ray group with
$C_3^2\times\mathbf F_{25}^\times\times(\mathbf F_7^\times)^2\times\mathbf F_{121}^\times$. The first factor records $((a-1)/3,b/3)\bmod3$. The group order is 933,120.

| Norm q | (a,b) | ω modulo the prime | Scalar modulo 11 |
|---:|---|---:|---|
| 13 | (1,−3) | 9 | (7,10) |
| 13 | (4,3) | 3 | (8,1) |
| 19 | (−5,−3) | 11 | (6,8) |
| 19 | (−2,3) | 7 | (9,3) |
| 43 | (1,−6) | 36 | (6,7) |
| 61 | (−5,−9) | 13 | (7,5) |

Quadratic residue tests on the four field factors give rank four modulo 2. The two primary coordinates together with four cubic tests give rank six modulo 3. At least one last component satisfies $B^{24}\ne1\bmod11$, giving rank one modulo 5. These are all the prime divisors of the group order. A proper subgroup would miss a quotient of prime order, proving that the witnesses generate. The code independently counts points on F at the six ideals and chooses the integral Frobenius root of the resulting characteristic polynomial by its zero differential. The resulting labels agree with the twist formula.

## 4. Reproduction and limits

Run **python3 -I -B ray11.py** and compare its output with **ray11.json**. The function **chi((a,b))** performs primary normalization and exponent tests. **fast((a,b))** uses four residue moduli with small precomputed local tables and returns (0,0) for nonunits. The exhaustive check verifies the agreement, determinant and conjugacy on 933,120 primary classes. Each of the 120 images occurs 7,776 times. The printed prime witnesses can be checked without any number-field software.

This identifies the Galois action. The calculation alone does not bound the relevant component of the ideal class group or prove vanishing of a Tate–Shafarevich group.

**References**

- K. Ireland and M. Rosen, *A Classical Introduction to Modern Number Theory*, chapter 9, cubic reciprocity.
- K. S. Williams, [Note on the Supplement to the Law of Cubic Reciprocity](https://people.math.carleton.ca/~williams/papers/pdf/067.pdf), Proc. Amer. Math. Soc. 47 (1975), formula (5), for the primary convention used in the supplement.
- J. H. Silverman, *The Arithmetic of Elliptic Curves*, chapters III and V, for isogenies, finite fields and Frobenius.
