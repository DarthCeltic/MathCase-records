/* Catch-Up: exact game value of {1..N} by memoised minimax. One file, no dependencies.
 *
 * Rules (as in the formal statement; see WRITE-UP.md): scores start 0-0; the first
 * player takes exactly one number and the turn passes; afterwards a turn takes one or
 * more numbers and continues while the mover is strictly behind, ending as soon as the
 * mover's score is at least the opponent's; if the mover's score plus every remaining
 * number is still below the opponent's, the mover loses; when no numbers remain the
 * higher score wins and equal scores draw.
 *
 * State: remaining set R (bitmask) and d = (mover score) - (opponent score).
 * Within a turn d <= 0 at every call, and for a given R the parity of d is fixed
 * (d = T - sum(R) modulo 2 with T = N(N+1)/2), so the memo is indexed by
 * (R, (-d)>>1) at 2 bits per entry (0 unknown, 1 loss, 2 draw, 3 win).
 * Values are from the point of view of the player to move: 1 win, 0 draw, -1 loss.
 *
 * Usage: catchup NMIN NMAX      one output line per N:
 *   N= T= value= visited= secs= tableMB= firsts=v1,...,vN
 * value is for the first player; firsts[x] is the value of opening with x.
 * visited counts memoised positions evaluated (deterministic); secs and tableMB are
 * machine dependent. Memory: about 2^N * (T/4 + 2) / 4 bytes (N = 27: 3.3 GB).
 * Build: any C99 compiler, e.g. gcc -O2 -o catchup catchup.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
static int N, T, W;
static uint8_t *tab; static int *sumR; static long long visited;
static int8_t f(unsigned R, int d) {
    if (R == 0) return d > 0 ? 1 : (d < 0 ? -1 : 0);
    if (d + sumR[R] < 0) return -1;
    size_t idx = (size_t)R * W + ((-d) >> 1); int sh = (int)(idx & 3) * 2; uint8_t *c = &tab[idx >> 2];
    int cur = (*c >> sh) & 3; if (cur) return cur - 2;
    visited++;
    int best = -2;
    for (int x = 1; x <= N; x++) if (R >> (x - 1) & 1) {
        unsigned R2 = R & ~(1u << (x - 1)); int d2 = d + x; int v;
        if (d2 >= 0) v = -f(R2, -d2); else v = f(R2, d2);
        if (v > best) best = v; if (best == 1) break;
    }
    *c = (uint8_t)(*c | ((best + 2) << sh)); return best;
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: catchup NMIN NMAX\n"); return 2; }
    int Nmin = atoi(argv[1]), Nmax = atoi(argv[2]);
    for (N = Nmin; N <= Nmax; N++) {
        clock_t t0 = clock(); visited = 0;
        T = N * (N + 1) / 2; W = T / 4 + 2;
        unsigned full = N ? ((1u << N) - 1) : 0;
        sumR = (int *)calloc((size_t)1 << N, sizeof(int));
        for (unsigned m = 1; m < (1u << N); m++) { int low = __builtin_ctz(m); sumR[m] = sumR[m & (m - 1)] + low + 1; }
        tab = (uint8_t *)calloc((((size_t)1 << N) * W + 3) / 4, 1);
        if (!tab || !sumR) { printf("N=%d alloc failed\n", N); return 1; }
        int best = -2; if (N == 0) best = 0;
        int firsts[32];
        for (int x = 1; x <= N; x++) { int v = -f(full & ~(1u << (x - 1)), -x); firsts[x] = v; if (v > best) best = v; }
        printf("N=%d T=%d value=%d visited=%lld secs=%.1f tableMB=%zu firsts=", N, T, best, visited, (double)(clock() - t0) / CLOCKS_PER_SEC, ((((size_t)1 << N) * W + 3) / 4) >> 20);
        for (int x = 1; x <= N; x++) printf("%d%s", firsts[x], x < N ? "," : "");
        printf("\n"); fflush(stdout);
        free(tab); free(sumR);
    }
    return 0;
}
