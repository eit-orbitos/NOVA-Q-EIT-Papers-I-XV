# Two independent bounds for 234446.a1

**Companion to Paper XVI • 21 December 2026**

For \(E:y^2+xy=x^3-x^2-79x+289\), the calculations below establish

\[
\operatorname{rank} E(\mathbb Q)\ge4,\qquad
\operatorname{ord}_{s=1} L(E,s)\le4.
\]

They use classical modularity and no BSD hypothesis. **The two inequalities alone do not establish equality.** Invoking the external rank equality in [Family 386](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/docs/386.md) makes both ranks 4, hence \(L''(E,1)=0\) and \(L^{(4)}(E,1)\ne0\). That implication is a corollary of the external result. [Sutherland’s check log](https://math.mit.edu/~drew/openai-bsd/) documents the Lean verification. This note contains no Lean replay or determination of the order of the Tate–Shafarevich group.

Run **python3 -I -B rank4.py** from the directory containing this note. The script uses only integers and rational arithmetic from the Python standard library. It checks the finite parts of the argument. The mathematical implications below are supplied in prose.

## 1. Conductor and sign

The invariants are \(c_4=3801\), \(c_6=-232605\), and
\(\Delta=(c_4^3-c_6^2)/1728=4\cdot117223\), with 117223 prime.
The integral model is minimal since all discriminant valuations are below 12.
Both bad primes have multiplicative reduction since \(c_4\) is a unit there.
Thus \(N=2\cdot117223=234446\).

At a singular point \((x_0,y_0)\) the quadratic term in increments \(U,V\) is
\(V^2+UV+(1-3x_0)U^2\). Testing the slopes \(V/U\) gives the following data.

| Prime | Singular point | Slopes in the residue field | Reduction | \(a_p\) | Local root number |
|---|---|---|---|---:|---:|
| 2 | (0,1) | none | nonsplit | −1 | +1 |
| 117223 | (7592,113427) | 16587, 100635 | split | +1 | −1 |

The archimedean factor is −1. The global sign is therefore +1.

## 2. A rank lower bound from four characters

Put \(Y=y+x/2\), so \(Y^2=f(x)=x^3-3x^2/4-79x+289\).
The polynomial \(4f\) reduces to \(x^3-x+1\) modulo 3 and has no root there.
Any rational root has denominator dividing 4, so \(E(\mathbb Q)[2]=0\).

Take the four [LMFDB points](https://www.lmfdb.org/EllipticCurve/Q/234446/a/1) in the order
\((6,-1),(4,3),(5,-2),(8,7)\). At a good odd prime \(q\) and a root \(a\) of \(f\) modulo \(q\), reduce a point and take the square class of \(x-a\) in \(\mathbb F_q^\times\), using \(f'(a)\) at \((a,0)\) in the \(Y\) model and 1 at infinity.

This is a homomorphism. For a nonvertical line \(Y=mx+b\), evaluate the monic cubic \(f(x)-(mx+b)^2\) at \(a\). The product of its three intersection factors \(x_i-a\), counted with multiplicity, is \((ma+b)^2\). If the line passes through \((a,0)\), differentiation shows the other two factors multiply to \(f'(a)\ne0\), making the adjusted product a square. Vertical lines give identical classes for opposite points. The chord and tangent law and good reduction now give a character on \(E(\mathbb Q)/2E(\mathbb Q)\).

With rows \((q,a)=(23,19),(29,1),(13,7),(59,36)\), encoding squares by 0 and nonsquares by 1 gives the identity matrix of size four. Thus the mod-2 quotient has dimension at least four. By the Mordell–Weil theorem and the absence of rational 2-torsion its dimension equals the rank.

## 3. An analytic upper bound by an explicit positive integral

Use \(\lambda=2\pi/\sqrt{N}\), \(\Lambda(s)=\lambda^{-s}\Gamma(s)L(E,s)\), and \(g(t)=\sum_{n\ge1}a_ne^{-\lambda nt}\).
By modularity the Mellin integral for \(\Lambda\) splits at 1. The sign +1 gives \(g(1/t)=t^2g(t)\), hence

\[
\Lambda(s)=\int_1^\infty g(t)(t^{s-1}+t^{1-s})\,dt,\qquad
I=\tfrac12\Lambda^{(4)}(1)=\int_1^\infty g(t)\log^4(t)\,dt.
\]

Exponential decay permits differentiation. At good odd primes the script computes
\(a_p=-\sum_{x\bmod p}(\frac{4f(x)}p)\) by counting squares.
It uses \(a_1=1\), multiplicativity and the Euler recurrence
\(a_{p^{k+1}}=a_pa_{p^k}-p\,a_{p^{k-1}}\) at good primes and \(a_{p^k}=a_p^k\) at bad primes. Hasse's bound gives roots of \(X^2-a_pX+p\) of modulus \(\sqrt p\) at good primes, hence \(|a_n|\le d(n)\sqrt n\le2n\), pairing divisors around \(\sqrt n\).

### Finite sum

Keep \(n\le400\) and \(1\le t\le T=(21/20)^{166}\). On each interval \([r^j,r^{j+1}]\), with \(r=21/20\), \(0\le j<166\), the scaled logarithm \(\log(t)/\log(r)\) lies between \(j\) and \(j+1\). From \(3.14<\pi<22/7\) we get \(0.0129<\lambda<0.013\).
For \(M=2^{16}\), the bounds

\[
(1-0.013r^{j+1}/M)^M\le e^{-\lambda t}\le(1+0.0129r^j/M)^{-M}
\]

follow from \(1+u\le e^u\), with positive bases. At scale \(Q=10^{20}\), the script rounds the two bases outwards, then squares 16 times with outward rounding. Repeated multiplication gives bounds for the \(n\)-th power. For positive coefficients it multiplies lower endpoints for the interval width, scaled logarithm to the fourth power and exponential. For negative coefficients it uses upper endpoints. With one factor of \(Q\) from the width and one from the exponential, the resulting integer sum is

\[
S=5851850456083294174332336125085023108396781387579.
\]

Thus \(I_{\rm trunc}\ge S\log^4(r)/Q^2\ge S/(21^4Q^2)>3008\), since \(\log(r)\ge1/21\).

### Omitted regions

For \(t\ge1\), \(\log^4(t)/t\le(4/e)^4<5\). Since \(\lambda>1/80\), integrating \(10nt e^{-nt/80}\) bounds the absolute tail for \(n\ge401\) by

\[
10\sum_{n\ge401} e^{-n/80}(80+6400/n)<778.
\]

Here \(e^5>100\) and \((1-e^{-1/80})^{-1}\le81\). For \(t>T>3200\) and \(n\le400\), extending the majorant to all positive integers gives an absolute bound
\(10(3200\cdot80+6400)e^{-40}/(1-e^{-40})<1\).

Consequently \(I>3008-778-1=2229\), and **\(\Lambda^{(4)}(1)>4458\)**. The completion factor is holomorphic and nonzero at 1, so the analytic order is at most four. This estimate concerns the completed function. It leaves open the vanishing of its second derivative without additional input.

## Mathematical references

- A. V. Sutherland, [Modular forms and L-functions](https://math.mit.edu/classes/18.783/2025/LectureNotes24.pdf), MIT 18.783, Lecture 24, for the modularity theorem, Euler factors and functional equation.
- T. Dokchitser and V. Dokchitser, [Root numbers and parity of ranks of elliptic curves](https://arxiv.org/abs/0906.1815), for the semistable local root number rule.
- [LMFDB 234446.a1](https://www.lmfdb.org/EllipticCurve/Q/234446/a/1) for the choice of curve and points. All point substitutions and local tests used above are repeated by the script.
