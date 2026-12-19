"""False control: flip one 0 to 1 so that a K_{3,3} appears; report the 3 rows and 3 columns.

Chooses the first cell in row-major order whose flip creates an all-ones 3x3 submatrix, and writes
the changed matrix and a witness line.  Usage: python zar_control.py IN OUT
"""
import sys
from itertools import combinations

src, dst = sys.argv[1], sys.argv[2]
M = [[int(ch) for ch in ln.strip()] for ln in open(src) if ln.strip()]
R, C = len(M), len(M[0])
for r in range(R):
    for c in range(C):
        if M[r][c]:
            continue
        M[r][c] = 1
        hit = None
        others = [i for i in range(R) if i != r and M[i][c]]
        for a, b in combinations(others, 2):
            common = [j for j in range(C) if M[r][j] and M[a][j] and M[b][j]]
            if len(common) >= 3:
                hit = (sorted((r, a, b)), common[:3])
                break
        if hit:
            open(dst, "w", newline="\n").write("\n".join("".join(map(str, row)) for row in M) + "\n")
            print(f"flipped (row {r}, col {c}) 0->1; rows {hit[0]} and columns {hit[1]} are all ones "
                  f"(rows {hit[0]} share columns {common})")
            sys.exit(0)
        M[r][c] = 0
print("no flip creates a K33")
sys.exit(1)
