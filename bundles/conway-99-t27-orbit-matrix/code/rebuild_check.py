#!/usr/bin/env python3
"""Rebuild the orbit matrix from a solver's SAT answer and check it independently.

Usage: python rebuild_check.py MANIFEST.json NAME SOLVER_OUTPUT
SOLVER_OUTPUT is the solver's text output ('v' lines of literals, 's SATISFIABLE').
The matrix is rebuilt from the entry variables only (variables 1..entry_variables)
and checked with plain integer arithmetic: symmetry, diagonal, row sums, M^2 + M =
(k-2) I + 6 J, 2-regularity and absence of 4-cycles among the 2s, and the number of
triangle orbits. Prints PASS or FAIL for each check. A passing SAT is only a
candidate orbit matrix; it is not a graph.
"""
import json
import sys

import encode_orbit_matrix as E


def main():
    man = {e["name"]: e for e in json.load(open(sys.argv[1]))}
    e = man[sys.argv[2]]
    m, k, T, cyc = e["m"], e["k"], e["T"], e["cycles"]
    vals = {}
    sat = False
    for line in open(sys.argv[3]):
        if line.startswith("s "):
            sat = "UNSAT" not in line and "SATISFIABLE" in line
        elif line.startswith("v "):
            for t in line.split()[1:]:
                x = int(t)
                if x:
                    vals[abs(x)] = x > 0
    print("solver says satisfiable:", sat)
    if not sat:
        sys.exit(1)
    md = E.Model(m, k, T, cyc)
    nv = 0
    for P in range(m):
        for Q in range(P + 1, m):
            if frozenset((P, Q)) not in md.two:
                nv += 1
                md.var[(P, Q)] = nv
    assert nv == e["entry_variables"], "entry variable count differs from manifest"
    M = [[0] * m for _ in range(m)]
    for P in range(m):
        M[P][P] = md.diag(P)
    for ed in md.two:
        a, b = sorted(ed)
        M[a][b] = M[b][a] = 2
    for (a, b), v in md.var.items():
        if v not in vals:
            print("FAIL entry variable %d not assigned" % v)
            sys.exit(1)
        M[a][b] = M[b][a] = int(vals[v])
    ok = True

    def chk(name, c):
        nonlocal ok
        print(("PASS " if c else "FAIL ") + name)
        ok &= bool(c)
    chk("symmetric", all(M[i][j] == M[j][i] for i in range(m) for j in range(m)))
    chk("entries in 0..2, diagonal 0 or 2",
        all(0 <= M[i][j] <= 2 for i in range(m) for j in range(m)) and all(M[i][i] in (0, 2) for i in range(m)))
    chk("row sums = %d" % k, all(sum(r) == k for r in M))
    chk("M^2 + M = %dI + 6J" % (k - 2), E.direct_check(M, k))
    tri = [i for i in range(m) if M[i][i] == 2]
    non = [i for i in range(m) if M[i][i] == 0]
    chk("triangle orbits T = %d" % T, len(tri) == T)
    deg = {i: [j for j in non if M[i][j] == 2] for i in non}
    chk("2s are 2-regular on the non-triangle orbits and never touch a triangle orbit",
        all(len(v) == 2 for v in deg.values()) and
        all(M[i][j] != 2 for i in tri for j in range(m) if j != i))
    c4 = any(len(set(deg[a]) & set(deg[b])) >= 2 for a in non for b in non if a < b)
    chk("no 4-cycle among the 2s", not c4)
    print("RESULT:", "candidate orbit matrix passes all checks" if ok else "FAILED")
    if ok:
        print("MATRIX_ROWS:")
        for r in M:
            print("".join(map(str, r)))
    sys.exit(0 if ok else 1)


main()
