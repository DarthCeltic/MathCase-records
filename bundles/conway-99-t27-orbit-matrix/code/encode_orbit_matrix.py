#!/usr/bin/env python3
"""Stage-1 orbit-matrix CNF encoder for strongly regular graphs with
lambda = 1, mu = 2 and a fixed-point-free automorphism of order 3.

This file ENCODES and CHECKS ONLY. It contains no solver call. It writes a
DIMACS CNF on request, counts variables and clauses, and can evaluate a known
orbit matrix against the formula (forward evaluation of the definitional
variables, no search).

Setting. G is srg(n, k, 1, 2), n = 3m, with an automorphism s of order 3 and no
fixed vertex, so the vertices fall into m orbits of size 3. The orbit matrix M
(m x m) has M[P][Q] = number of neighbours in orbit Q of a vertex in orbit P.
Derived facts (each re-derived in the README):
  * M is symmetric, row sums are k;
  * M^2 + M = (k-2) I + 6 J;
  * diagonal entries are 2 (triangle orbit) or 0;
  * off-diagonal entries are in {0,1,2};
  * a triangle-orbit row has k-2 ones and no 2; a non-triangle row has two 2s
    and k-4 ones, and the 2s form a 2-regular simple graph on the non-triangle
    orbits (cycles of length >= 3, and no cycle of length 4);
  * for P != Q:  sum_R M[P][R] M[Q][R] = 6 - M[P][Q].
Orbits are labelled with the T triangle orbits first, then the non-triangle
orbits laid out cycle by cycle, so a "placement" is the list of cycle lengths.

Usage:
  python encode_orbit_matrix.py --sizes               size table for the real case
  python encode_orbit_matrix.py --selftest            all built-in checks
  python encode_orbit_matrix.py --m 33 --k 14 --T 27 --cycles 6 [--nosym] --dimacs out.cnf
"""
import argparse
import itertools
import sys


# ---------------------------------------------------------------- CNF store
def neg(x):
    if x is True:
        return False
    if x is False:
        return True
    return -x


class CNF:
    def __init__(self):
        self.nv = 0
        self.clauses = []
        self.defs = []          # definitional variables, in creation order
        self.kinds = {}         # variable counts by kind

    def new(self, kind):
        self.nv += 1
        self.kinds[kind] = self.kinds.get(kind, 0) + 1
        return self.nv

    def add(self, items):
        """Add a clause; items may contain True/False constants."""
        out = []
        for x in items:
            if x is True:
                return
            if x is False:
                continue
            out.append(x)
        self.clauses.append(tuple(out))


def counter(cnf, lits, cap):
    """Two-directional sequential counter. Returns S with S[j] meaning
    'at least j of lits are true' for j = 0..cap (entries may be True/False/int)."""
    prev = [True] + [False] * cap
    for a in lits:
        cur = [True] + [None] * cap
        for j in range(1, cap + 1):
            pj, pj1 = prev[j], prev[j - 1]
            if pj is True:
                cur[j] = True
            elif pj is False and pj1 is False:
                cur[j] = False
            elif pj is False and pj1 is True:
                cur[j] = a
            elif pj1 is False:
                cur[j] = pj
            else:
                s = cnf.new("counter")
                cnf.add([neg(pj), s])
                cnf.add([neg(pj1), -a, s])
                cnf.add([-s, pj, pj1])
                cnf.add([-s, pj, a])
                cnf.defs.append(("orand", s, pj, pj1, a))
                cur[j] = s
        prev = cur
    return prev


def exactly(cnf, lits, t, guard=None):
    """Sum of lits == t. If guard (a literal) is given, only when guard is true."""
    g = [] if guard is None else [-guard]
    if t < 0 or t > len(lits):
        cnf.add(g + [])           # impossible: empty clause (or ~guard)
        return
    S = counter(cnf, lits, t + 1)
    cnf.add(g + [S[t]])
    cnf.add(g + [neg(S[t + 1])])


# ---------------------------------------------------------------- the model
class Model:
    def __init__(self, m, k, T, cycles):
        assert sum(cycles) == m - T and all(c >= 3 for c in cycles)
        self.m, self.k, self.T, self.cycles = m, k, T, list(cycles)
        self.two = set()
        self.cyc = []
        b = T
        for L in cycles:
            self.cyc.append((b, L))
            for i in range(L):
                self.two.add(frozenset((b + i, b + (i + 1) % L)))
            b += L
        self.var = {}

    def diag(self, P):
        return 2 if P < self.T else 0

    def entry(self, P, Q):
        """('c', value) for a fixed entry, ('v', var) for an unknown 0/1 entry."""
        if P == Q:
            return ("c", self.diag(P))
        if frozenset((P, Q)) in self.two:
            return ("c", 2)
        a, b = (P, Q) if P < Q else (Q, P)
        return ("v", self.var[(a, b)])

    def generators(self):
        """Permutations of orbit labels that preserve the placement."""
        m, T = self.m, self.T
        gens = []
        for i in range(T - 1):
            p = list(range(m))
            p[i], p[i + 1] = i + 1, i
            gens.append(p)
        for (b, L) in self.cyc:
            p = list(range(m))
            for i in range(L):
                p[b + i] = b + (i + 1) % L
            gens.append(p)
            p = list(range(m))
            for i in range(L):
                p[b + i] = b + (-i) % L
            gens.append(p)
        for (c1, c2) in zip(self.cyc, self.cyc[1:]):
            if c1[1] == c2[1]:
                p = list(range(m))
                for i in range(c1[1]):
                    p[c1[0] + i], p[c2[0] + i] = c2[0] + i, c1[0] + i
                gens.append(p)
        for p in gens:
            for e in self.two:
                assert frozenset(p[x] for x in e) in self.two
            assert all((p[x] < T) == (x < T) for x in range(m))
        return gens


def build(m, k, T, cycles, sym=True, eqs=True, cnf=None):
    md = Model(m, k, T, cycles)
    cnf = CNF() if cnf is None else cnf
    # primary variables: one per unknown 0/1 off-diagonal entry
    for P in range(m):
        for Q in range(P + 1, m):
            if frozenset((P, Q)) not in md.two:
                md.var[(P, Q)] = cnf.new("entry")
    and_var = {}

    def AND(R, P, Q, a, b):
        key = (R, P, Q)
        if key not in and_var:
            y = cnf.new("and")
            cnf.add([-y, a])
            cnf.add([-y, b])
            cnf.add([y, -a, -b])
            cnf.defs.append(("and", y, a, b))
            and_var[key] = y
        return and_var[key]

    # row sums: exactly k-2 ones (triangle row) or k-4 ones (non-triangle row)
    for P in range(m if eqs else 0):
        lits = [md.entry(P, Q)[1] for Q in range(m) if Q != P and md.entry(P, Q)[0] == "v"]
        exactly(cnf, lits, k - 2 if P < T else k - 4)

    # pair equations: sum_R M[P][R] M[Q][R] = 6 - M[P][Q]
    for P in range(m if eqs else 0):
        for Q in range(P + 1, m):
            C = 0
            terms = []
            for R in range(m):
                if R == P or R == Q:
                    continue
                ea, eb = md.entry(P, R), md.entry(Q, R)
                if ea[0] == "c" and eb[0] == "c":
                    C += ea[1] * eb[1]
                elif ea[0] == "c":
                    terms += [eb[1]] * ea[1]
                elif eb[0] == "c":
                    terms += [ea[1]] * eb[1]
                else:
                    terms.append(AND(R, P, Q, ea[1], eb[1]))
            ePQ = md.entry(P, Q)
            dP, dQ = md.diag(P), md.diag(Q)
            if ePQ[0] == "c":
                tgt = 6 - C - (dP * 2 + 2 * dQ) - 2
                exactly(cnf, terms, tgt)
            else:
                x = ePQ[1]
                exactly(cnf, terms, 6 - C, guard=-x)               # x = 0
                exactly(cnf, terms, 6 - C - (dP + dQ + 1), guard=x)  # x = 1

    if sym:
        for p in md.generators():
            lex_leader(cnf, md, p)
    return md, cnf


def lex_leader(cnf, md, perm):
    """Constraint v(M) <=_lex v(M permuted by perm), v = upper triangle row-major."""
    chain = True
    for r in range(md.m):
        for c in range(r + 1, md.m):
            a = md.entry(r, c)
            r2, c2 = sorted((perm[r], perm[c]))
            b = md.entry(r2, c2)
            if a == b:
                continue
            assert a[0] == "v" and b[0] == "v"
            av, bv = a[1], b[1]
            cnf.add([neg(chain), -av, bv])
            e = cnf.new("lex")
            cnf.add([neg(chain), av, bv, e])
            cnf.add([neg(chain), -av, -bv, e])
            cnf.defs.append(("lexe", e, chain, av, bv))
            chain = e


# ---------------------------------------------------------------- evaluation
def evaluate(md, cnf, M):
    """Forward-evaluate the definitional variables for the orbit matrix M
    (a full matrix in this model's labelling) and test every clause.
    Returns (ok, reason). No search."""
    m = md.m
    val = {}
    for P in range(m):
        for Q in range(P + 1, m):
            e = md.entry(P, Q)
            if e[0] == "c":
                if M[P][Q] != e[1]:
                    return False, "fixed entry differs at (%d,%d)" % (P, Q)
            else:
                if M[P][Q] not in (0, 1):
                    return False, "entry (%d,%d) not 0/1" % (P, Q)
                val[e[1]] = bool(M[P][Q])
    for P in range(m):
        if M[P][P] != md.diag(P):
            return False, "diagonal differs"

    def v(x):
        if x is True or x is False:
            return x
        return val[x] if x > 0 else (not val[-x])

    for d in cnf.defs:
        if d[0] == "and":
            val[d[1]] = v(d[2]) and v(d[3])
        elif d[0] == "orand":
            val[d[1]] = v(d[2]) or (v(d[3]) and v(d[4]))
        else:
            val[d[1]] = v(d[2]) and (v(d[3]) == v(d[4]))
    for i, cl in enumerate(cnf.clauses):
        if not any(v(x) for x in cl):
            return False, "clause %d violated" % i
    return True, "all %d clauses satisfied" % len(cnf.clauses)


def direct_check(M, k):
    """Independent integer check of the orbit-matrix equations."""
    m = len(M)
    for P in range(m):
        for Q in range(m):
            if M[P][Q] != M[Q][P]:
                return False
        if sum(M[P]) != k:
            return False
    for P in range(m):
        for Q in range(m):
            s = sum(M[P][R] * M[R][Q] for R in range(m)) + M[P][Q]
            if s != ((k - 2) if P == Q else 0) + 6:
                return False
    return True


# ---------------------------------------------------------------- placements
def partitions(n, minpart=3, banned=(4,), maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield []
        return
    for p in range(min(n, maxpart), minpart - 1, -1):
        if p in banned:
            continue
        for rest in partitions(n - p, minpart, banned, p):
            yield [p] + rest


def relabel(M):
    """Put a valid orbit matrix into model labelling; return (M2, T, cycles)."""
    m = len(M)
    tri = [P for P in range(m) if M[P][P] == 2]
    non = [P for P in range(m) if M[P][P] == 0]
    nxt = {P: [Q for Q in non if M[P][Q] == 2] for P in non}
    seen, order, cycles = set(), [], []
    for s in non:
        if s in seen:
            continue
        cyc, prev, cur = [s], None, s
        seen.add(s)
        while True:
            cand = [q for q in nxt[cur] if q != prev]
            nx = cand[0]
            if nx == s:
                break
            if nx in seen:
                break
            cyc.append(nx)
            seen.add(nx)
            prev, cur = cur, nx
        order += cyc
        cycles.append(len(cyc))
    perm = tri + order
    M2 = [[M[perm[i]][perm[j]] for j in range(m)] for i in range(m)]
    return M2, len(tri), cycles


# ---------------------------------------------------------------- test graphs
def golay_syndromes():
    g = [2, 0, 1, 2, 1, 1]       # x^5 + x^4 + 2x^3 + x^2 + 2, low to high degree
    assert g[5] == 1

    def mulx(p):                  # multiply by x modulo g over F_3, p has 5 coeffs
        top = p[4]
        q = [0] + p[:4]
        return [(q[i] - top * g[i]) % 3 for i in range(5)]
    cur = [1, 0, 0, 0, 0]
    out = []
    for i in range(11):
        out.append(tuple(cur))
        cur = mulx(cur)
    assert tuple(cur) == (1, 0, 0, 0, 0), "g does not divide x^11 - 1"
    return out


def connection_set(dim):
    if dim == 2:   # Paley graph on F_9 = F_3[i]: nonzero squares +-1, +-i
        return {(1, 0), (2, 0), (0, 1), (0, 2)}
    S = set()
    for s in golay_syndromes():
        S.add(s)
        S.add(tuple((-x) % 3 for x in s))
    return S


def srg_params(dim, S):
    V = list(itertools.product(range(3), repeat=dim))
    add = lambda a, b: tuple((x + y) % 3 for x, y in zip(a, b))
    zero = (0,) * dim
    ks = {len(S)}
    lam, mu = set(), set()
    for u in V:
        if u == zero:
            continue
        common = sum(1 for s in S if add(u, tuple((-x) % 3 for x in s)) in S)
        (lam if u in S else mu).add(common)
    return len(S), lam, mu


def quotient(dim, S, v):
    V = list(itertools.product(range(3), repeat=dim))
    add = lambda a, b: tuple((x + y) % 3 for x, y in zip(a, b))
    orbs, oid = [], {}
    for u in V:
        if u in oid:
            continue
        o = [u, add(u, v), add(add(u, v), v)]
        for w in o:
            oid[w] = len(orbs)
        orbs.append(o)
    m = len(orbs)
    M = [[0] * m for _ in range(m)]
    for P, o in enumerate(orbs):
        u = o[0]
        for s in S:
            M[P][oid[add(u, s)]] += 1
    return M


# ---------------------------------------------------------------- reports
def stats(md, cnf):
    n_lits = sum(len(c) for c in cnf.clauses)
    return "vars=%d clauses=%d literals=%d kinds=%s" % (
        cnf.nv, len(cnf.clauses), n_lits, dict(sorted(cnf.kinds.items())))


def write_dimacs(cnf, path):
    with open(path, "w") as f:
        f.write("p cnf %d %d\n" % (cnf.nv, len(cnf.clauses)))
        for c in cnf.clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


def cmd_sizes():
    print("real case m=33 k=14 (orbit matrix of srg(99,14,1,2), fixed-point-free order 3)")
    for T, cyc in ((27, [6]), (27, [3, 3])):
        for sym in (False, True):
            md, cnf = build(33, 14, T, cyc, sym)
            print("T=%d cycles=%s sym=%s: unknown_entries=%d  %s" % (
                T, cyc, sym, len(md.var), stats(md, cnf)))
    for T in (27, 20, 13):
        n = 33 - T
        print("T=%d: 2-regular placements on %d points: all(parts>=3)=%d  no-4-cycle=%d" % (
            T, n, sum(1 for _ in partitions(n, 3, ())), sum(1 for _ in partitions(n))))


def brute(m):
    """All symmetric matrices, diag in {0,2}, off-diag in {0,1,2}, that satisfy the
    orbit-matrix equations for their own row sum k (tiny m). Returns {k: classes}."""
    pairs = [(i, j) for i in range(m) for j in range(i + 1, m)]
    perms = list(itertools.permutations(range(m)))
    found = {}
    for diag in itertools.product((0, 2), repeat=m):
        for off in itertools.product((0, 1, 2), repeat=len(pairs)):
            M = [[0] * m for _ in range(m)]
            for i in range(m):
                M[i][i] = diag[i]
            for (i, j), x in zip(pairs, off):
                M[i][j] = M[j][i] = x
            k = sum(M[0])
            if any(sum(r) != k for r in M):
                continue
            if direct_check(M, k):
                c = min(tuple(tuple(M[p[i]][p[j]] for j in range(m)) for i in range(m))
                        for p in perms)
                found.setdefault(k, set()).add(c)
    return found


def vec(md, M):
    return [M[r][c] for r in range(md.m) for c in range(r + 1, md.m)]


def apply_perm(M, p):
    m = len(M)
    return [[M[p[i]][p[j]] for j in range(m)] for i in range(m)]


def descend(md, M):
    """Greedy descent to a local lex-minimum under the placement generators.
    A local minimum satisfies v(M) <= v(gM) for every generator g."""
    gens = md.generators()
    while True:
        for p in gens:
            M2 = apply_perm(M, p)
            if vec(md, M2) < vec(md, M):
                M = M2
                break
        else:
            return M


def random_fill(md, rng):
    m = md.m
    M = [[0] * m for _ in range(m)]
    for i in range(m):
        M[i][i] = md.diag(i)
    for e in md.two:
        a, b = sorted(e)
        M[a][b] = M[b][a] = 2
    for (a, b) in md.var:
        M[a][b] = M[b][a] = rng.randint(0, 1)
    return M


def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + name)
        ok &= bool(cond)

    # 1. test graphs are what they claim
    for dim in (2, 5):
        S = connection_set(dim)
        kk, lam, mu = srg_params(dim, S)
        check("connection set dim %d is srg(%d,%d,%s,%s)" % (dim, 3 ** dim, kk, lam, mu),
              lam == {1} and mu == {2})
    # 2. quotient matrices satisfy the derived equations; encoder accepts them
    for dim in (2, 5):
        S = connection_set(dim)
        k = len(S)
        vs = [v for v in itertools.product(range(3), repeat=dim) if any(v)]
        tested = set()
        for v in vs:
            kind = v in S
            if kind in tested:
                continue
            tested.add(kind)
            M = quotient(dim, S, v)
            check("dim %d translate by %s (in S=%s): equations hold" % (dim, v, kind),
                  direct_check(M, k))
            M2, T, cyc = relabel(M)
            for sym in (False,):
                md, cnf = build(len(M2), k, T, cyc, sym)
                okk, why = evaluate(md, cnf, M2)
                check("dim %d in_S=%s T=%d cycles=%s sym=%s: encoder accepts the known matrix (%s)" % (
                    dim, kind, T, cyc if len(cyc) < 6 else "%d cycles" % len(cyc), sym, why), okk)
            # a mutated matrix must be rejected by direct check and by encoder
            m_ = len(M2)
            P, Q = 0, m_ - 1
            for (a, b) in ((0, 1), (0, m_ - 1), (1, m_ - 1)):
                if M2[a][b] in (0, 1) and a != b:
                    M3 = [r[:] for r in M2]
                    M3[a][b] = M3[b][a] = 1 - M3[a][b]
                    md, cnf = build(m_, k, T, cyc, False)
                    okk, _ = evaluate(md, cnf, M3)
                    check("dim %d mutated entry (%d,%d) rejected by direct check and encoder" % (dim, a, b),
                          (not direct_check(M3, k)) and (not okk))
                    break
    # 2b. lexicographic symmetry-breaking clauses: encoding equals the definition,
    #     and a local lex-minimum always satisfies them (so one rep per orbit survives)
    import random
    rng = random.Random(12345)
    for (m_, T_, cyc_) in ((9, 3, [6]), (12, 4, [3, 5]), (14, 2, [3, 3, 6]), (13, 5, [4, 4])):
        md, cnfL = build(m_, 6, T_, cyc_, True, eqs=False)
        gens = md.generators()
        agree = True
        kept = True
        n_sat = 0
        for _ in range(60):
            M = random_fill(md, rng)
            want = all(vec(md, M) <= vec(md, apply_perm(M, p)) for p in gens)
            got = evaluate(md, cnfL, M)[0]
            agree &= (want == got)
            n_sat += want
            Md = descend(md, M)
            kept &= evaluate(md, cnfL, Md)[0]
        check("lex clauses m=%d T=%d cycles=%s: clauses == definition on 60 random matrices "
              "(%d satisfy), local minima always satisfy" % (m_, T_, cyc_, n_sat), agree and kept)
    # 2c. negative control that needs no search: a 4-cycle of 2s forces opposite
    #     orbits to have inner product >= 8 > 6, so the formula holds the unit
    #     clauses x and not-x for the pair of opposite orbits
    md, c4 = build(33, 14, 6, [4, 23], False)
    units = {x[0] for x in c4.clauses if len(x) == 1}
    inv = {v: kk for kk, v in md.var.items()}
    pairs = sorted(inv[v] for v in units if v > 0 and -v in units)
    check("4-cycle placement: contradictory unit clauses on orbit pairs %s" % pairs,
          pairs == [(6, 8), (7, 9)])
    # 3. exhaustive agreement with brute force on tiny cases
    for m in (3, 4, 5):
        bfall = brute(m)
        for k in range(2, 2 * m + 1):
            bf = bfall.get(k, set())
            model_classes = set()
            allsym_ok = True
            perms = list(itertools.permutations(range(m)))
            for T in range(0, m + 1):
                for cyc in partitions(m - T, 3, ()):
                    # note: 4-cycles allowed here, brute force must reject them by itself
                    md, cnf0 = build(m, k, T, cyc, False)
                    _, cnfS = build(m, k, T, cyc, True)
                    vars_ = sorted(md.var.items())
                    sols = []
                    for bits in itertools.product((0, 1), repeat=len(vars_)):
                        M = [[0] * m for _ in range(m)]
                        for i in range(m):
                            M[i][i] = md.diag(i)
                        for e in md.two:
                            a, b = sorted(e)
                            M[a][b] = M[b][a] = 2
                        for ((a, b), _v), x in zip(vars_, bits):
                            M[a][b] = M[b][a] = x
                        okk, _ = evaluate(md, cnf0, M)
                        if okk:
                            if not direct_check(M, k):
                                allsym_ok = False
                            sols.append(M)
                    classes = {}
                    for M in sols:
                        c = min(tuple(tuple(M[p[i]][p[j]] for j in range(m)) for i in range(m))
                                for p in perms)
                        classes.setdefault(c, []).append(M)
                    for c, reps in classes.items():
                        model_classes.add(c)
                        # soundness of symmetry breaking: some labelled representative survives
                        # (within this placement's own labelled solutions)
                        mdS, cnfS = build(m, k, T, cyc, True)
                        if not any(evaluate(mdS, cnfS, M)[0] for M in reps):
                            allsym_ok = False
            check("m=%d k=%d: model solutions = brute-force solutions up to relabelling (%d classes), "
                  "symmetry breaking keeps one rep per class" % (m, k, len(model_classes)),
                  (model_classes == bf) and allsym_ok)
    print("ALL PASS" if ok else "SOME FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--m", type=int)
    ap.add_argument("--k", type=int)
    ap.add_argument("--T", type=int)
    ap.add_argument("--cycles", type=int, nargs="*", default=[])
    ap.add_argument("--nosym", action="store_true")
    ap.add_argument("--dimacs")
    a = ap.parse_args()
    if a.sizes:
        cmd_sizes()
    elif a.selftest:
        sys.exit(0 if selftest() else 1)
    elif a.m is not None:
        md, cnf = build(a.m, a.k, a.T, a.cycles, not a.nosym)
        print(stats(md, cnf))
        if a.dimacs:
            write_dimacs(cnf, a.dimacs)
            print("wrote", a.dimacs)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
