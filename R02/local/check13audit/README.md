# Independent finite audit at 13

**Toni Mladenovski and Mihail Mladenski · Supporting computational supplement**

This check recomputes the raw division-polynomial products for both field witnesses on Y² = X³ + 16. It checks the finite projections and character labels. The comparison between projected units and ideal class groups requires a separate argument.

| Index | Prime | Projection | Three residues |
|---:|---:|---:|---|
| 2 | 5796998707501 | 606617991739 | 1, 1, 2923639631535 |
| 3 | 6679634581621 | 2161907020758 | 1, 1, 1090345736075 |

Each projection is a 13²-th power in the corresponding residue field and fails the 13³-th power test. This uses divisibility of q−1 by 13³ and the nonidentity third value.

## Reproduction

Run with standard Python 3 and a C++17 compiler supporting unsigned 128-bit products.

    python3 -I -B ward.py > newpoly.txt
    cmp newpoly.txt poly.txt
    g++ -O3 -std=c++17 -Wall -Wextra verify13.cpp -o run13
    ./run13 < newpoly.txt > new13.txt
    cmp new13.txt checked13.txt

The file ward.py uses Ward’s fixed-step relation

    D(n+2) D(n−2) = D(n+1) D(n−1) D(2)² − D(3) D(n)².

For even indices it removes the factor 2Y. Thus the first product on the right acquires the factor (4X³ + 64)² for odd n, and no factor for even n. Integer polynomial division has zero remainder at every step, and the final polynomial of degree 144 has leading coefficient 17 and support on multiples of three. The coefficient file uses ascending powers of X³.

A breadth-first traversal multiplies six prime generators in the primary Eisenstein ray group modulo 3465. The six twist phases are computed and verified from the square of the cubic residue of 3465 at the respective primes. Every edge has consistent phase. The traversal covers all 933120 residues prime to the modulus, as checked against a separate norm test. This method avoids reusing the primary program's local cubic exponent formulas.

Trial division verifies primality of q. The checks verify that P and [ω]P generate the full 3465-torsion, including the reduction at 3, by independence after multiplication by 3465/r for each prime divisor r. The additional nonidentity point T is killed by 13 and satisfies [ω]T = [3]T. Each grid row starts by forming P + b[ω]P and stepping by [3]P. For each eligible point the program takes 12 consecutive translates by T. They receive labels v × 3^e modulo 13 for v from 1 to 12 and twist phase e. Every label occurs 933120 times. The computation uses the ordinary Euclidean algorithm for field inverses and constructs the exponent for each label by lifting its inverse residue twice by the thirteenth power. It checks each lifted weight is a twelfth root of unity modulo 13³ with the required residue.

The last three columns of each summary row are the projection raised to (q−1)/13, (q−1)/169 and (q−1)/2197. The logs also record all 24 label products.
