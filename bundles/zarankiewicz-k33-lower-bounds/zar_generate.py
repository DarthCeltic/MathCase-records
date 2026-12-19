"""Generate two K_{3,3}-free 0/1 matrices from the printed method of arXiv 2605.01120 v3.

Written for this check from the paper's description of the method.  It does not reuse the
paper's code.

  Z(11,22): circulant blocks (the paper's Algorithm 3, pp. 10-11).  Enumerate pairs of shift sets
            (S1, S2) inside Z_11 and keep the pairs that pass the printed validity rule.
  Z(11,21): seed matrix printed in Algorithm 2 (pp. 8-10), then remove a few ones, refill
            greedily, and swap moves (remove one, add two), staying K_{3,3}-free.

Rows are stored as Python ints (bit c set means column c holds a 1).
Usage: python zar_generate.py OUTDIR
"""
import itertools
import json
import random
import sys
import time
from pathlib import Path

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- Z(11,22) circulant
P = 11
PAIRS = [(d1, d2) for d1 in range(1, P) for d2 in range(d1 + 1, P)]  # 45 pairs


def triple_counts(shift_mask):
    """For one shift set S (as a bit mask on Z_11): list over PAIRS of |S & (S+d1) & (S+d2)|."""
    def rot(m, d):
        d %= P
        return ((m << d) | (m >> (P - d))) & ((1 << P) - 1)
    return tuple((shift_mask & rot(shift_mask, d1) & rot(shift_mask, d2)).bit_count()
                 for d1, d2 in PAIRS)


counts = {m: triple_counts(m) for m in range(1 << P)}
size = {m: m.bit_count() for m in range(1 << P)}
# group masks by size, keep those whose own counts are already all <= 2
ok_by_size = {s: [m for m in range(1 << P) if size[m] == s and max(counts[m]) <= 2]
              for s in range(P + 1)}

found = {}  # total shift-set size -> list of (S1, S2)
t0 = time.time()
for total in (12, 11, 10):
    sols = []
    for s1 in range(0, P + 1):
        s2 = total - s1
        if s2 < s1 or s2 > P:
            continue
        for m1 in ok_by_size.get(s1, []):
            c1 = counts[m1]
            for m2 in ok_by_size.get(s2, []):
                c2 = counts[m2]
                if all(a + b <= 2 for a, b in zip(c1, c2)):
                    sols.append((m1, m2))
    found[total] = sols
    if total == 11 and sols:
        pass

def mask_to_list(m):
    return [i for i in range(P) if m >> i & 1]

summary22 = {
    "rule": "for all 1<=d1<d2<=10: |S1 & (S1+d1) & (S1+d2)| + |S2 & (S2+d1) & (S2+d2)| <= 2",
    "pairs_checked_sizes": "all (S1,S2) with |S1|+|S2| = total, |S1|<=|S2|",
    "solutions_total_12": len(found[12]),
    "solutions_total_11": len(found[11]),
    "solutions_total_10": len(found[10]),
    "seconds": round(time.time() - t0, 1),
}
print(json.dumps(summary22))

if not found[11]:
    print("NO circulant pair with total 11; stopping for Z(11,22)")
    chosen = None
else:
    # choose the first pair with |S1|+|S2| = 11 in sorted order, deterministic
    m1, m2 = sorted(found[11])[0]
    chosen = (mask_to_list(m1), mask_to_list(m2))
    rows = []
    for i in range(P):
        row = ["0"] * 22
        for j in range(P):
            if (j - i) % P in chosen[0]:
                row[j] = "1"
            if (j - i) % P in chosen[1]:
                row[P + j] = "1"
        rows.append("".join(row))
    (OUT / "m11x22.txt").write_text("\n".join(rows) + "\n", newline="\n")
    summary22["chosen_S1"], summary22["chosen_S2"] = chosen
    summary22["ones"] = sum(r.count("1") for r in rows)
    # list a few more so the choice is visible
    summary22["first_five_pairs_total_11"] = [
        [mask_to_list(a), mask_to_list(b)] for a, b in sorted(found[11])[:5]]

# ---------------------------------------------------------------- Z(11,21) local search
SEED_PRINTED = """
[1,1,1,1,1,1,0,0,0,1,0,0,1,0,0,0,0,0,1,1,0],
[1,0,0,0,1,1,0,0,1,0,1,1,0,1,0,1,0,0,0,1,1],
[1,0,0,0,1,0,1,0,0,1,1,1,1,0,1,0,1,1,0,0,0],
[1,0,0,1,0,1,0,1,0,1,0,0,0,1,1,1,1,0,1,0,0],
[1,0,1,0,0,0,1,1,0,0,1,0,1,1,0,0,0,1,1,1,1],
[0,1,0,0,0,1,0,1,1,1,0,1,1,0,0,0,1,1,0,1,0],
[0,1,1,0,0,0,1,0,1,1,1,1,0,1,1,1,0,0,1,0,0],
[0,1,0,1,0,0,1,1,0,0,0,1,0,0,0,1,1,0,1,1,1],
[0,1,0,1,1,0,1,0,1,0,0,0,1,1,1,0,1,0,0,0,1],
[0,1,1,0,1,1,0,1,0,0,1,0,0,0,1,1,0,1,0,0,1],
[0,0,1,1,1,0,1,0,1,1,0,0,0,0,0,1,0,1,0,1,0],
"""
SEED = ["".join(ch for ch in line if ch in "01") for line in SEED_PRINTED.strip().splitlines()]
R, C = 11, 21
FULL = (1 << C) - 1


def seed_rows():
    rows = []
    for line in SEED:
        assert len(line) == C, line
        rows.append(sum(1 << c for c, ch in enumerate(line) if ch == "1"))
    return rows


def valid_all(G):
    for a, b, c in itertools.combinations(range(R), 3):
        if (G[a] & G[b] & G[c]).bit_count() >= 3:
            return False
    return True


def can_add(G, r, c):
    """True if setting G[r][c] = 1 keeps every 3 rows sharing at most 2 columns."""
    if G[r] >> c & 1:
        return False
    cand = [i for i in range(R) if i != r and G[i] >> c & 1]
    newrow = G[r] | (1 << c)
    for i, j in itertools.combinations(cand, 2):
        if (newrow & G[i] & G[j]).bit_count() >= 3:
            return False
    return True


def total(G):
    return sum(x.bit_count() for x in G)


def refill(G, rng):
    cells = [(i, j) for i in range(R) for j in range(C) if not G[i] >> j & 1]
    rng.shuffle(cells)
    for i, j in cells:
        if can_add(G, i, j):
            G[i] |= 1 << j


def swap_phase(G, rng, max_passes=200):
    for _ in range(max_passes):
        improved = False
        ones = [(i, j) for i in range(R) for j in range(C) if G[i] >> j & 1]
        rng.shuffle(ones)
        for oi, oj in ones:
            if not G[oi] >> oj & 1:
                continue
            G[oi] &= ~(1 << oj)
            zeros = [(i, j) for i in range(R) for j in range(C)
                     if not G[i] >> j & 1 and (i, j) != (oi, oj)]
            rng.shuffle(zeros)
            added = []
            for i, j in zeros:
                if can_add(G, i, j):
                    G[i] |= 1 << j
                    added.append((i, j))
                    if len(added) >= 2:
                        break
            if len(added) >= 2:
                improved = True
            else:
                for i, j in added:
                    G[i] &= ~(1 << j)
                G[oi] |= 1 << oj
        if not improved:
            break


base = seed_rows()
info21 = {"seed_ones": total(base), "seed_valid": valid_all(base)}
best, best_n, found_seed = None, 0, None
t1 = time.time()
LIMIT_SECONDS = 1500
for seed in range(2000):
    rng = random.Random(seed * 53 + 17)
    G = list(base)
    ones = [(i, j) for i in range(R) for j in range(C) if G[i] >> j & 1]
    rng.shuffle(ones)
    k = rng.randint(3, 11)
    for i, j in ones[:k]:
        G[i] &= ~(1 << j)
    refill(G, rng)
    swap_phase(G, rng)
    refill(G, rng)
    n = total(G)
    if n > best_n and valid_all(G):
        best, best_n, found_seed = list(G), n, seed
    if best_n >= 116 or time.time() - t1 > LIMIT_SECONDS:
        break
info21.update({"best_ones": best_n, "rng_seed_index": found_seed,
               "seeds_tried": seed + 1, "seconds": round(time.time() - t1, 1),
               "rng": "random.Random(seed*53+17), remove 3..11 ones, refill, swap(remove 1, add 2), refill"})
print(json.dumps(info21))
if best is not None and best_n >= 116:
    rows = ["".join("1" if g >> c & 1 else "0" for c in range(C)) for g in best]
    (OUT / "m11x21.txt").write_text("\n".join(rows) + "\n", newline="\n")

(OUT / "generator-log.json").write_text(
    json.dumps({"z_11_22": summary22, "z_11_21": info21}, indent=1) + "\n", newline="\n")
