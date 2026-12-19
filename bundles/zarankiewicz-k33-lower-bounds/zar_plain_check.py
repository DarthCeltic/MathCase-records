"""Plain independent check of a 0/1 matrix against the Zarankiewicz condition for K_{3,3}.

Shares no code with the generator.  Works on lists of lists of 0/1 read from a text file with one
row per line.  Two separate tests:
  (1) every choice of 3 rows: count columns where all three are 1; must be at most 2;
  (2) every choice of 3 rows and 3 columns: the 3x3 submatrix must not be all ones.
Also reports size, ones, row sums.
Usage: python zar_plain_check.py FILE ROWS COLS ONES
"""
import sys
from itertools import combinations

path, rows_expect, cols_expect, ones_expect = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
lines = [ln.strip() for ln in open(path, encoding="ascii") if ln.strip()]
M = [[int(ch) for ch in ln] for ln in lines]
ok = True
if len(M) != rows_expect or any(len(r) != cols_expect for r in M):
    print("SIZE MISMATCH", len(M), sorted({len(r) for r in M}))
    ok = False
if any(v not in (0, 1) for r in M for v in r):
    print("NON-BINARY ENTRY")
    ok = False
ones = sum(sum(r) for r in M)
print(f"file={path} rows={len(M)} cols={len(M[0])} ones={ones} expected_ones={ones_expect}")
print("row sums:", [sum(r) for r in M])
if ones != ones_expect:
    ok = False

worst = 0
bad_a = []
for a, b, c in combinations(range(len(M)), 3):
    common = [j for j in range(len(M[0])) if M[a][j] and M[b][j] and M[c][j]]
    worst = max(worst, len(common))
    if len(common) >= 3:
        bad_a.append((a, b, c, common))
print(f"(1) max columns shared by any 3 rows = {worst}; triples with 3 or more shared = {len(bad_a)}")
for t in bad_a[:5]:
    print("   rows", t[:3], "share columns", t[3])

bad_b = []
cols = range(len(M[0]))
for a, b, c in combinations(range(len(M)), 3):
    for x, y, z in combinations(cols, 3):
        if all(M[r][k] for r in (a, b, c) for k in (x, y, z)):
            bad_b.append(((a, b, c), (x, y, z)))
print(f"(2) all-ones 3x3 submatrices found = {len(bad_b)}")
for t in bad_b[:5]:
    print("   rows", t[0], "cols", t[1])

if bad_a or bad_b:
    ok = False
print("RESULT", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
