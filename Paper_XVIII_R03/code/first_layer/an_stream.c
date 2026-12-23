/* Streamed period sums S_r = sum_{n<=M*q, n = r mod q} (a_n/n) z^n, z = exp(-2 pi/(q sqrt N)).
 * Usage: an_stream a1 a2 a3 a4 a6 N M q OUT [CHECK NCHECK]
 * OUT receives q records (S_hi, S_lo, A) as doubles, where S = S_hi + S_lo exactly
 * represents the 80-bit sum and A = sum of |terms| (for the rounding-error radius).
 * a_p: Fl_elltrace on y^2 = x^3 - 27 c4 x - 54 c6 for good p >= 5, PARI ellap otherwise.
 * a_n: multiplicativity, a_{l^(k+1)} = a_l a_{l^k} - l a_{l^(k-1)} at good l, a_l^k at bad l.
 * Build: gcc -O3 -march=native an_stream.c -o an_stream -lpari
 */
#include <pari/pari.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <unistd.h>

static uint64_t *bits; static uint32_t *rnk; static int32_t *apodd; static long nodd = 0, capodd = 0;
static ulong *bad; static long nbad = 0;
static GEN E;

static long ap_of(ulong p, GEN c4, GEN c6) {
  for (long i = 0; i < nbad; i++) if (bad[i] == p) { pari_sp av = avma; long t = itos(ellap(E, utoi(p))); set_avma(av); return t; }
  if (p < 5) { pari_sp av = avma; long t = itos(ellap(E, utoi(p))); set_avma(av); return t; }
  ulong a4 = Fl_neg(Fl_mul(27 % p, umodiu(c4, p), p), p);
  ulong a6 = Fl_neg(Fl_mul(54 % p, umodiu(c6, p), p), p);
  return Fl_elltrace(a4, a6, p);
}
static inline int32_t ap_lookup(uint64_t P) { /* P odd prime, present in bitmap */
  uint64_t i = P >> 1, w = i >> 6, b = i & 63;
  return apodd[rnk[w] + __builtin_popcountll(bits[w] & ((b ? (~0ULL >> (64 - b)) : 0ULL)))];
}

int main(int argc, char **argv) {
  if (argc < 10) { fprintf(stderr, "usage\n"); return 1; }
  pari_init(60000000, 0);
  long ai[5]; for (int k = 0; k < 5; k++) ai[k] = atol(argv[1 + k]);
  ulong N = strtoul(argv[6], 0, 10); long M = atol(argv[7]); uint64_t q = strtoull(argv[8], 0, 10);
  const char *out = argv[9]; const char *chk = argc > 11 ? argv[10] : NULL; long ncheck = argc > 11 ? atol(argv[11]) : 0;
  uint64_t L = (uint64_t)M * q;
  E = ellinit(mkvecn(5, stoi(ai[0]), stoi(ai[1]), stoi(ai[2]), stoi(ai[3]), stoi(ai[4])), NULL, DEFAULTPREC);
  E = gclone(E);
  if (itou(gel(ellglobalred(E), 1)) != N) { fprintf(stderr, "conductor mismatch\n"); return 2; }
  GEN c4 = gclone(ell_get_c4(E)), c6 = gclone(ell_get_c6(E));
  GEN fa = gel(factoru(N), 1); nbad = lg(fa) - 1; bad = malloc(nbad * sizeof(ulong));
  for (long i = 0; i < nbad; i++) bad[i] = fa[i + 1];
  /* small primes up to sqrt(L) */
  uint64_t R = (uint64_t)sqrtl((long double)L) + 2; char *cs = calloc(R + 1, 1); long ns = 0; uint64_t *sp = malloc(sizeof(uint64_t) * (R / 2 + 10));
  for (uint64_t i = 2; i <= R; i++) if (!cs[i]) { sp[ns++] = i; for (uint64_t j = i * i; j <= R; j += i) cs[j] = 1; }
  /* pass 1: a_p for all primes <= L, stored for odd primes in prime order, bitmap over odd numbers */
  uint64_t nw = (L >> 7) + 2; bits = calloc(nw, 8); rnk = malloc(nw * 4);
  capodd = (long)(1.3 * L / log((double)L)) + 1000; apodd = malloc(capodd * 4);
  /* checkpoint: a_p values of odd primes already computed are kept in OUT.ap (append-only, prime order) */
  char ckp[4096]; snprintf(ckp, sizeof ckp, "%s.ap", out); long nload = 0; int32_t *loaded = NULL;
  { FILE *fl = fopen(ckp, "rb"); if (fl) { fseek(fl, 0, SEEK_END); long sz = ftell(fl) / 4; rewind(fl);
      loaded = malloc((sz + 1) * 4); nload = (long)fread(loaded, 4, sz, fl); fclose(fl); }
    if (nload) { FILE *ft = fopen(ckp, "r+b"); if (ft) { fflush(ft); if (ftruncate(fileno(ft), nload * 4)) {} fclose(ft); } }
    fprintf(stderr, "checkpoint: %ld a_p values loaded\n", nload); }
  FILE *fck = fopen(ckp, "ab");
  long a2 = ap_of(2, c4, c6);
  const uint64_t SEG = 1ULL << 24; unsigned char *mark = malloc(SEG);
  for (uint64_t lo = 0; lo <= L; lo += SEG) {
    uint64_t hi = lo + SEG; if (hi > L + 1) hi = L + 1; memset(mark, 0, hi - lo);
    for (long k = 0; k < ns; k++) { uint64_t l = sp[k]; if (l * l >= hi) break;
      uint64_t s = l * l > lo ? l * l : ((lo + l - 1) / l) * l; for (uint64_t m = s; m < hi; m += l) mark[m - lo] = 1; }
    for (uint64_t n = lo | 1; n < hi; n += 2) { if (n < 3 || mark[n - lo]) continue;
      long t; if (nodd < nload) t = loaded[nodd]; else { pari_sp av = avma; t = ap_of(n, c4, c6); set_avma(av); int32_t t32 = (int32_t)t; fwrite(&t32, 4, 1, fck); }
      if (nodd >= capodd) { capodd = capodd * 5 / 4; apodd = realloc(apodd, capodd * 4); }
      apodd[nodd++] = (int32_t)t; uint64_t i = n >> 1; bits[i >> 6] |= 1ULL << (i & 63); }
    fflush(fck);
  }
  fclose(fck); free(loaded);
  uint32_t acc = 0; for (uint64_t w = 0; w < nw; w++) { rnk[w] = acc; acc += __builtin_popcountll(bits[w]); }
  fprintf(stderr, "pass1 primes<=L: %ld odd, L=%llu\n", nodd, (unsigned long long)L);
  /* prime power tables for small primes */
  long *off = malloc(sizeof(long) * (ns + 1)); long tot = 0; for (long k = 0; k < ns; k++) { off[k] = tot; tot += 66; } int64_t *apw = calloc(tot, 8);
  for (long k = 0; k < ns; k++) { uint64_t l = sp[k]; long t = (l == 2) ? a2 : ap_lookup(l); int isbad = 0;
    for (long i = 0; i < nbad; i++) if (bad[i] == l) isbad = 1;
    int64_t *T = apw + off[k]; T[0] = 1; T[1] = t;
    unsigned __int128 pw = (unsigned __int128)l * l;
    for (int e = 2; e < 66 && pw <= L; e++, pw *= l) T[e] = isbad ? T[e - 1] * t : T[e - 1] * t - (int64_t)l * T[e - 2]; }
  /* pass 2: a_n and residue sums */
  long double c = 2.0L * 3.14159265358979323846264338327950288L / ((long double)q * sqrtl((long double)N));
  long double w = expl(-c * (long double)q);
  long double *S = calloc(q, sizeof(long double)), *A = calloc(q, sizeof(long double)), *W = malloc(q * sizeof(long double));
  for (uint64_t r = 1; r < q; r++) W[r] = expl(-c * (long double)r); W[0] = w;
  uint32_t *rem = malloc(SEG * 4); int64_t *val = malloc(SEG * 8); FILE *fc = chk ? fopen(chk, "w") : NULL;
  uint64_t r = 1 % q;
  for (uint64_t lo = 1; lo <= L; lo += SEG) {
    uint64_t hi = lo + SEG; if (hi > L + 1) hi = L + 1;
    for (uint64_t n = lo; n < hi; n++) { rem[n - lo] = (uint32_t)n; val[n - lo] = 1; }
    for (long k = 0; k < ns; k++) { uint64_t l = sp[k]; if (l * l > L) break; int64_t *T = apw + off[k];
      for (uint64_t m = ((lo + l - 1) / l) * l; m < hi; m += l) { uint32_t x = rem[m - lo]; int e = 0; while (x % l == 0) { x /= l; e++; } rem[m - lo] = x; val[m - lo] *= T[e]; } }
    for (uint64_t n = lo; n < hi; n++) {
      int64_t a = val[n - lo]; uint32_t x = rem[n - lo];
      if (x > 1) a *= (x == 2 ? a2 : ap_lookup(x));
      if (fc && (long)n <= ncheck) fprintf(fc, "%lld\n", (long long)a);
      if (a) { long double t = (long double)a / (long double)n * W[r]; S[r] += t; A[r] += fabsl(t); }
      W[r] *= w; if (++r == q) r = 0;
    }
  }
  if (fc) fclose(fc);
  FILE *fo = fopen(out, "wb");
  for (uint64_t k = 0; k < q; k++) { double h = (double)S[k]; double l2 = (double)(S[k] - (long double)h); double ab = (double)A[k] * (1.0 + 1e-15); fwrite(&h, 8, 1, fo); fwrite(&l2, 8, 1, fo); fwrite(&ab, 8, 1, fo); }
  fclose(fo); remove(ckp); fprintf(stderr, "done q=%llu M=%ld\n", (unsigned long long)q, M);
  pari_close(); return 0;
}
