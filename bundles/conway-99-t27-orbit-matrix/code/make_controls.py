#!/usr/bin/env python3
"""Write the stage-1 control formulas and the two T = 27 formulas as DIMACS files,
with a SHA-256 manifest. Generation only; no solver is invoked.

Usage:  python make_controls.py OUTDIR GROUP [GROUP ...]
Groups: small   9-vertex positive controls, tamper, 4-cycle and tiny negative controls
        t27     the two T = 27 placements (6-cycle, two 3-cycles), with and without
                symmetry breaking
        big0    243-vertex graph, all orbits triangle orbits: pinned positive + tamper
        big1    243-vertex graph, no triangle orbits (27 three-cycles): pinned positive + tamper
Each group appends to OUTDIR/manifest.json (and SHA256SUMS) as it goes.
"""
import hashlib
import itertools
import json
import os
import sys

import encode_orbit_matrix as E


def emit(outdir, name, md, cnf, expect, note, extra_units=(), meta_extra=None):
    clauses = cnf.clauses + [(u,) for u in extra_units]
    path = os.path.join(outdir, name + ".cnf")
    h = hashlib.sha256()
    n = 0
    with open(path, "wb") as f:
        def w(b):
            nonlocal n
            h.update(b)
            f.write(b)
            n += len(b)
        w(("p cnf %d %d\n" % (cnf.nv, len(clauses))).encode())
        buf = []
        for c in clauses:
            buf.append(" ".join(map(str, c)) + " 0\n" if c else "0\n")
            if len(buf) >= 50000:
                w("".join(buf).encode())
                buf = []
        w("".join(buf).encode())
    ent = {
        "name": name, "file": name + ".cnf", "sha256": h.hexdigest(), "bytes": n,
        "m": md.m, "k": md.k, "T": md.T, "cycles": md.cycles,
        "variables": cnf.nv, "clauses": len(clauses),
        "entry_variables": len(md.var), "pinned_units": len(extra_units),
        "expect": expect, "note": note,
    }
    if not md.var and expect == "SAT":
        ent["counts_as_control"] = False
        ent["note"] += " (empty formula: it carries no information and is not counted as a control)"
    else:
        ent["counts_as_control"] = expect in ("SAT", "UNSAT")
    ent["variant"] = "full"
    if meta_extra:
        ent.update(meta_extra)
    mpath = os.path.join(outdir, "manifest.json")
    man = json.load(open(mpath)) if os.path.exists(mpath) else []
    man = [e for e in man if e["name"] != name] + [ent]
    json.dump(man, open(mpath, "w"), indent=1)
    with open(os.path.join(outdir, "SHA256SUMS"), "w", newline="\n") as f:
        for e in sorted(man, key=lambda e: e["name"]):
            f.write("%s  %s\n" % (e["sha256"], e["file"]))
    print("%-44s vars=%-9d clauses=%-9d %6.1f MB expect=%s" % (
        name, cnf.nv, len(clauses), n / 1e6, expect))
    return ent


def pins(md, M, free_rows=(), flip=None):
    """Unit clauses fixing every unknown entry to the known matrix M, except entries
    touching free_rows; if flip=(a,b), that pinned entry is set the wrong way."""
    units = []
    for (a, b), var in sorted(md.var.items()):
        if a in free_rows or b in free_rows:
            continue
        val = M[a][b] == 1
        if flip == (a, b):
            val = not val
        units.append(var if val else -var)
    return units


def known(dim, in_S):
    S = E.connection_set(dim)
    for v in itertools.product(range(3), repeat=dim):
        if any(v) and (v in S) == in_S:
            M = E.quotient(dim, S, v)
            M2, T, cyc = E.relabel(M)
            return M2, len(S), T, cyc


def group_small(out):
    for in_S, tag in ((True, "t3"), (False, "t0")):
        M, k, T, cyc = known(2, in_S)
        for sym in (False, True):
            md, cnf = E.build(len(M), k, T, cyc, sym)
            emit(out, "pos9_%s_%s" % (tag, "sym" if sym else "nosym"), md, cnf, "SAT",
                 "orbit matrix of the 9-vertex graph (9,4,1,2): %d triangle orbits" % T)
            if md.var:
                a, b = sorted(md.var)[0]
                md2, cnf2 = E.build(len(M), k, T, cyc, sym)
                emit(out, "tamper9_%s_%s" % (tag, "sym" if sym else "nosym"), md2, cnf2, "UNSAT",
                     "known matrix pinned with entry (%d,%d) flipped" % (a, b),
                     extra_units=pins(md2, M, (), flip=(a, b)))
    md, cnf = E.build(33, 14, 6, [4, 23], False)
    emit(out, "neg_4cycle_nosym", md, cnf, "UNSAT",
         "4-cycle of 2s: contradictory unit clauses on orbit pairs (6,8) and (7,9)")
    md, cnf = E.build(33, 14, 6, [4, 23], True)
    emit(out, "neg_4cycle_sym", md, cnf, "UNSAT", "as above, with lex clauses")
    for m in (3, 4, 5):
        for k in range(2, 2 * m + 1):
            if m == 3 and k == 4:
                continue
            for T in range(m + 1):
                for cyc in E.partitions(m - T, 3, ()):
                    for sym in (False, True):
                        md, cnf = E.build(m, k, T, cyc, sym)
                        name = "tiny_m%d_k%d_T%d_c%s_%s" % (m, k, T, "-".join(map(str, cyc)) or "0",
                                                           "sym" if sym else "nosym")
                        emit(out, name, md, cnf, "UNSAT",
                             "no orbit matrix exists (exhaustive enumeration, m<=5)")


def group_t27(out):
    for cyc in ([6], [3, 3]):
        for sym in (True, False):
            md, cnf = E.build(33, 14, 27, cyc, sym)
            emit(out, "t27_c%s_%s" % ("-".join(map(str, cyc)), "sym" if sym else "nosym"),
                 md, cnf, "unknown", "T=27, cycles %s, symmetry breaking %s" % (cyc, sym))


class _NoDefs:
    def append(self, x):
        pass


class StreamCNF(E.CNF):
    """CNF that writes each clause to a file as it is made (large formulas)."""

    def __init__(self, f):
        super().__init__()
        self.f = f
        self.n = 0
        self.defs = _NoDefs()
        self.buf = []

    def add(self, items):
        out = []
        for x in items:
            if x is True:
                return
            if x is False:
                continue
            out.append(x)
        self.n += 1
        self.buf.append((" ".join(map(str, out)) + " 0\n") if out else "0\n")
        if len(self.buf) >= 50000:
            self.flush()

    def flush(self):
        self.f.write("".join(self.buf).encode())
        self.buf = []


def emit_stream(out, name, build_args, units_fn, expect, note, meta_extra=None):
    """Build a large formula straight to disk (no clause list in memory), append the
    unit clauses, then fix the header (fixed-width counts) and hash the file."""
    path = os.path.join(out, name + ".cnf")
    with open(path, "wb") as f:
        head = ("p cnf %-12d %-12d\n" % (0, 0)).encode()
        f.write(head)
        cnf = StreamCNF(f)
        md, cnf = E.build(*build_args, cnf=cnf)
        units = units_fn(md)
        for u in units:
            cnf.add([u])
        cnf.flush()
        nv, ncl = cnf.nv, cnf.n
        f.seek(0)
        f.write(("p cnf %-12d %-12d\n" % (nv, ncl)).encode())
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""):
            h.update(blk)
    ent = {
        "name": name, "file": name + ".cnf", "sha256": h.hexdigest(), "bytes": os.path.getsize(path),
        "m": md.m, "k": md.k, "T": md.T, "cycles": md.cycles, "variables": nv, "clauses": ncl,
        "entry_variables": len(md.var), "pinned_units": len(units), "expect": expect, "note": note,
        "counts_as_control": True, "variant": "full",
    }
    if meta_extra:
        ent.update(meta_extra)
    mpath = os.path.join(out, "manifest.json")
    man = json.load(open(mpath)) if os.path.exists(mpath) else []
    man = [e for e in man if e["name"] != name] + [ent]
    json.dump(man, open(mpath, "w"), indent=1)
    with open(os.path.join(out, "SHA256SUMS"), "w", newline="\n") as f:
        for e in sorted(man, key=lambda e: e["name"]):
            f.write("%s  %s\n" % (e["sha256"], e["file"]))
    print("%-44s vars=%-9d clauses=%-9d %6.1f MB expect=%s" % (name, nv, ncl, ent["bytes"] / 1e6, expect))


def group_big(out, in_S):
    M, k, T, cyc = known(5, in_S)
    tag = "big%d" % (0 if in_S else 1)
    free = (0, 1, 2)
    mdp = E.Model(len(M), k, T, cyc)
    nv = 0
    for P in range(mdp.m):
        for Q in range(P + 1, mdp.m):
            if frozenset((P, Q)) not in mdp.two:
                nv += 1
                mdp.var[(P, Q)] = nv
    a, b = next((a, b) for (a, b) in sorted(mdp.var) if a > 2 and M[a][b] in (0, 1) and a + 3 < b)
    args = (len(M), k, T, cyc, False)
    emit_stream(out, tag + "_pinned", args, lambda md: pins(md, M, free), "SAT",
                "orbit matrix of the 243-vertex graph (243,22,1,2), all entries pinned except those touching orbits 0,1,2")
    emit_stream(out, tag + "_tamper", args, lambda md: pins(md, M, free, flip=(a, b)), "UNSAT",
                "as %s_pinned with the pinned entry (%d,%d) flipped" % (tag, a, b), meta_extra={"flipped": [a, b]})


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for g in sys.argv[2:]:
        {"small": group_small, "t27": group_t27,
         "big0": lambda o: group_big(o, True), "big1": lambda o: group_big(o, False)}[g](out)
