/- False control for 11x22: the extra 1 creates a K_(3,3); the negation is accepted. -/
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


def c11x22 : List (List Bool) :=
  [[true, true, true, true, true, false, false, true, false, false, false, true, false, true, true, false, true, true, true, false, false, false],
  [false, true, true, true, false, true, false, false, true, false, false, false, true, false, true, true, false, true, true, true, false, false],
  [false, false, true, true, true, false, true, false, false, true, false, false, false, true, false, true, true, false, true, true, true, false],
  [false, false, false, true, true, true, false, true, false, false, true, false, false, false, true, false, true, true, false, true, true, true],
  [true, false, false, false, true, true, true, false, true, false, false, true, false, false, false, true, false, true, true, false, true, true],
  [false, true, false, false, false, true, true, true, false, true, false, true, true, false, false, false, true, false, true, true, false, true],
  [false, false, true, false, false, false, true, true, true, false, true, true, true, true, false, false, false, true, false, true, true, false],
  [true, false, false, true, false, false, false, true, true, true, false, false, true, true, true, false, false, false, true, false, true, true],
  [false, true, false, false, true, false, false, false, true, true, true, true, false, true, true, true, false, false, false, true, false, true],
  [true, false, true, false, false, true, false, false, false, true, true, true, true, false, true, true, true, false, false, false, true, false],
  [true, true, false, true, false, false, true, false, false, false, true, false, true, true, false, true, true, true, false, false, false, true]]

/-- control: one extra 1 was added; the control is not K33-free -/
theorem control_not_free_11x22 : ¬ K33Free c11x22 11 22 := by decide +kernel

#print axioms control_not_free_11x22

end Zar
