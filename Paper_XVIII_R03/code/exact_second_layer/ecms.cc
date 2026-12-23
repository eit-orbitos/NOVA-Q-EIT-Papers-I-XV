// Exact plus modular symbols {oo, a/q} of the newform attached to an elliptic curve, via eclib.
// Usage: ecms a1 a2 a3 a4 a6 q1 [q2 ...]
// Output: header "N <conductor> sign +1", then for each q one line "q <q>" followed by
// lines "a num den" for 1 <= a < q, gcd(a, q) = 1.
#include <eclib/newforms.h>
#include <eclib/curve.h>
#include <cstdio>
#include <cstdlib>
#include <numeric>
int main(int argc, char** argv) {
  if (argc < 7) { fprintf(stderr, "usage\n"); return 2; }
  bigint a[5];
  for (int i = 0; i < 5; i++) a[i] = BIGINT(atol(argv[1 + i]));
  Curvedata CD(a[0], a[1], a[2], a[3], a[4], 0);
  CurveRed CR(CD);
  long N = I2long(getconductor(CR));
  newforms nf(N, 0);
  nf.createfromcurve(+1, CR, 500);
  if (nf.n1ds < 1) { fprintf(stderr, "no newform found\n"); return 3; }
  printf("N %ld sign +1 n1ds %ld\n", N, (long)nf.n1ds);
  for (int k = 6; k < argc; k++) {
    long q = atol(argv[k]);
    printf("q %ld\n", q);
    for (long x = 1; x < q; x++) {
      if (std::gcd(x, q) != 1) continue;
      rational r(x, q);
      rational v = nf.plus_modular_symbol(r, 0, 1);
      printf("%ld %ld %ld\n", x, num(v), den(v));
    }
  }
  return 0;
}
