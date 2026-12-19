"""Write the Lean files for the two matrices and the false controls from the text matrices.

Core Lean only.  Structural recursion only.  No native_decide.
Usage: python zar_make_lean.py INDIR OUTDIR
"""
import sys
from pathlib import Path

indir, outdir = Path(sys.argv[1]), Path(sys.argv[2])
outdir.mkdir(parents=True, exist_ok=True)

PRELUDE = """\
/-! Zarankiewicz K_{3,3}-freeness check, core Lean only.

A matrix is a list of rows, each row a list of Bool.  `K33Free m R W` says: for any three
different rows (indices a < b < c < R), at most 2 of the first W columns have a 1 in all three
rows.  That is the same as having no 3 rows and 3 columns that are all ones.
All functions use structural recursion so that the kernel can evaluate them directly. -/

namespace Zar

def nth {α : Type} (d : α) : List α → Nat → α
  | [], _ => d
  | x :: _, 0 => x
  | _ :: xs, n + 1 => nth d xs n

def rowOnes : List Bool → Nat
  | [] => 0
  | b :: bs => (if b then 1 else 0) + rowOnes bs

def ones : List (List Bool) → Nat
  | [] => 0
  | r :: rs => rowOnes r + ones rs

def allLen (w : Nat) : List (List Bool) → Bool
  | [] => true
  | r :: rs => (r.length == w) && allLen w rs

/-- number of columns j < w where rows a, b, c of m all have a 1 -/
def shared (m : List (List Bool)) (a b c : Nat) : Nat → Nat
  | 0 => 0
  | j + 1 =>
    shared m a b c j +
      (if nth false (nth [] m a) j && nth false (nth [] m b) j && nth false (nth [] m c) j
       then 1 else 0)

/-- any three different rows share at most two of the first w columns -/
def K33Free (m : List (List Bool)) (R W : Nat) : Prop :=
  ∀ c, c < R → ∀ b, b < c → ∀ a, a < b → shared m a b c W ≤ 2

instance (m : List (List Bool)) (R W : Nat) : Decidable (K33Free m R W) := by
  unfold K33Free; infer_instance

/-- the whole statement: size R x W, exactly N ones, and K33Free -/
def Good (m : List (List Bool)) (R W N : Nat) : Prop :=
  m.length = R ∧ allLen W m = true ∧ ones m = N ∧ K33Free m R W

instance (m : List (List Bool)) (R W N : Nat) : Decidable (Good m R W N) := by
  unfold Good; infer_instance

"""


def lean_matrix(name, path):
    rows = [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]
    body = ",\n  ".join("[" + ", ".join("true" if ch == "1" else "false" for ch in r) + "]"
                        for r in rows)
    return f"def {name} : List (List Bool) :=\n  [{body}]\n", len(rows), len(rows[0])


def write(fname, header, body):
    (outdir / fname).write_text(header + PRELUDE + body + "\nend Zar\n", encoding="utf-8", newline="\n")


for tag, R, W, N, ctlN in (("11x22", 11, 22, 121, 122), ("11x21", 11, 21, 116, 117)):
    mdef, r, w = lean_matrix(f"m{tag}", indir / f"m{tag}.txt")
    assert (r, w) == (R, W)
    thm = f"""
{mdef}
/-- the matrix has {R} rows, {W} columns, {N} ones, and no 3 rows share 3 columns -/
theorem good_{tag} : Good m{tag} {R} {W} {N} := by decide +kernel

#print axioms good_{tag}
"""
    write(f"Zar_{tag}.lean", f"/- Z({R},{W};3,3) >= {N}: witness matrix {tag}. -/\n", thm)

    cdef, r, w = lean_matrix(f"c{tag}", indir / f"ctl{tag}.txt")
    # (a) the negation is provable: the control is NOT K33-free
    neg = f"""
{cdef}
/-- control: one extra 1 was added; the control is not K33-free -/
theorem control_not_free_{tag} : ¬ K33Free c{tag} {R} {W} := by decide +kernel

#print axioms control_not_free_{tag}
"""
    write(f"Zar_{tag}_control_negation.lean",
          f"/- False control for {tag}: the extra 1 creates a K_(3,3); the negation is accepted. -/\n", neg)
    # (b) the same positive theorem on the control must be rejected
    pos = f"""
{cdef}
/-- SAME statement as the real theorem, on the matrix with one extra 1: expected to FAIL -/
theorem control_good_{tag} : Good c{tag} {R} {W} {ctlN} := by decide +kernel
"""
    write(f"Zar_{tag}_control_must_fail.lean",
          f"/- False control for {tag}: this file is EXPECTED TO FAIL to compile. -/\n", pos)
print("written")
