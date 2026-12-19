#!/usr/bin/env python3
"""Reference implementation of the Catch-Up value, written line by line from the
rules (no table indexing tricks), for small N only (N <= 11 in a few seconds).
Prints the same fields as catchup.c: N, T, value, firsts.
Usage: python catchup_reference.py NMIN NMAX
"""
import sys
from functools import lru_cache


def sign(x):
    return (x > 0) - (x < 0)


def solve(N):
    full = (1 << N) - 1
    total = lambda R: sum(x for x in range(1, N + 1) if R >> (x - 1) & 1)

    @lru_cache(maxsize=None)
    def aux(R, me, opp, first):
        """Outcome (1 win, 0 draw, -1 loss) for the player about to act."""
        if R == 0:
            return sign(me - opp)
        if me + total(R) < opp:
            return -1
        outs = []
        for x in range(1, N + 1):
            if not R >> (x - 1) & 1:
                continue
            R2, me2 = R & ~(1 << (x - 1)), me + x
            if first or me2 >= opp:
                outs.append(-aux(R2, opp, me2, False))   # turn passes
            else:
                outs.append(aux(R2, me2, opp, False))    # still behind: same player continues
        return max(outs)

    firsts = [-aux(full & ~(1 << (x - 1)), 0, x, False) for x in range(1, N + 1)]
    return aux(full, 0, 0, True), firsts


if __name__ == "__main__":
    for N in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        v, fs = solve(N)
        print("N=%d T=%d value=%d firsts=%s" % (N, N * (N + 1) // 2, v, ",".join(map(str, fs))))
