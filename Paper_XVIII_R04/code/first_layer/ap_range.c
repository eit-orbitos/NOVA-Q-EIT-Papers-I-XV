/* a_p for the odd primes in [LO, HI), in increasing order, as int32 (same rule as an_stream pass 1).
 * Usage: ap_range a1 a2 a3 a4 a6 N LO HI OUT   (LO, HI multiples of 2^24; resumable: OUT is appended)
 * Concatenating the an_stream checkpoint for primes < LO with OUT reproduces the full table.
 * Build: gcc -O3 -march=native ap_range.c -o ap_range -lpari -lm
 */
#include <pari/pari.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static GEN E; static ulong *bad; static long nbad;
static long ap_of(ulong p, GEN c4, GEN c6) {
  for (long i = 0; i < nbad; i++) if (bad[i] == p) { pari_sp av = avma; long t = itos(ellap(E, utoi(p))); set_avma(av); return t; }
  if (p < 5) { pari_sp av = avma; long t = itos(ellap(E, utoi(p))); set_avma(av); return t; }
  ulong a4 = Fl_neg(Fl_mul(27 % p, umodiu(c4, p), p), p), a6 = Fl_neg(Fl_mul(54 % p, umodiu(c6, p), p), p);
  return Fl_elltrace(a4, a6, p);
}
int main(int argc, char **argv) {
  pari_init(60000000, 0);
  long ai[5]; for (int k = 0; k < 5; k++) ai[k] = atol(argv[1 + k]);
  ulong N = strtoul(argv[6], 0, 10); uint64_t LO = strtoull(argv[7], 0, 10), HI = strtoull(argv[8], 0, 10); const char *out = argv[9];
  E = gclone(ellinit(mkvecn(5, stoi(ai[0]), stoi(ai[1]), stoi(ai[2]), stoi(ai[3]), stoi(ai[4])), NULL, DEFAULTPREC));
  if (itou(gel(ellglobalred(E), 1)) != N) { fprintf(stderr, "conductor mismatch\n"); return 2; }
  GEN c4 = gclone(ell_get_c4(E)), c6 = gclone(ell_get_c6(E));
  GEN fa = gel(factoru(N), 1); nbad = lg(fa) - 1; bad = malloc(nbad * sizeof(ulong)); for (long i = 0; i < nbad; i++) bad[i] = fa[i + 1];
  uint64_t R = (uint64_t)sqrtl((long double)HI) + 2; char *cs = calloc(R + 1, 1); long ns = 0; uint64_t *sp = malloc(sizeof(uint64_t) * (R / 2 + 10));
  for (uint64_t i = 2; i <= R; i++) if (!cs[i]) { sp[ns++] = i; for (uint64_t j = i * i; j <= R; j += i) cs[j] = 1; }
  /* resume: count values already in OUT, skip that many primes */
  long have = 0; { FILE *f = fopen(out, "rb"); if (f) { fseek(f, 0, SEEK_END); have = ftell(f) / 4; fclose(f); } }
  { FILE *f = fopen(out, "r+b"); if (f) { if (ftruncate(fileno(f), have * 4)) {} fclose(f); } }
  FILE *fo = fopen(out, "ab"); long idx = 0;
  const uint64_t SEG = 1ULL << 24; unsigned char *mark = malloc(SEG);
  for (uint64_t lo = LO; lo < HI; lo += SEG) {
    uint64_t hi = lo + SEG; memset(mark, 0, SEG);
    for (long k = 0; k < ns; k++) { uint64_t l = sp[k]; if (l * l >= hi) break;
      uint64_t s = l * l > lo ? l * l : ((lo + l - 1) / l) * l; for (uint64_t m = s; m < hi; m += l) mark[m - lo] = 1; }
    for (uint64_t n = lo | 1; n < hi; n += 2) { if (n < 3 || mark[n - lo]) continue;
      if (idx++ < have) continue;
      pari_sp av = avma; int32_t t = (int32_t)ap_of(n, c4, c6); set_avma(av); fwrite(&t, 4, 1, fo); }
    fflush(fo);
  }
  fclose(fo); fprintf(stderr, "ap_range done: %ld odd primes in [%llu,%llu)\n", idx, (unsigned long long)LO, (unsigned long long)HI);
  return 0;
}
