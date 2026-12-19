# Symmetry argument and what a proof does and does not cover

This page is meant to be read on its own, together with `README.md` (the facts and the encoding) and `encode_orbit_matrix.py` (the formula generator). It explains why an UNSAT answer for the generated formulas is a statement about all orbit matrices, and which parts of that statement a DRAT proof does not check.

## 1. What is being decided

For a given number T of triangle orbits, let Sol(T) be the set of all 33 x 33 matrices M with entries in {0,1,2}, symmetric, diagonal 2 on T orbits and 0 on the other 33 - T, row sums 14, and M^2 + M = 12 I + 6 J. Relabelling the orbits by a permutation g gives the matrix gM with (gM)[r][c] = M[g(r)][g(c)], which is again in Sol(T). Claim to establish: Sol(T) is empty. (The README shows that any fixed-point-free order-3 automorphism of an srg(99,14,1,2) yields a member of Sol(T) for its T.)

## 2. Steps that lose no solution

**A. Triangle orbits first.** Every M in Sol(T) has a relabelling in which orbits 0..T-1 are the triangle orbits. Nothing is lost; the diagonal becomes fixed.

**B. One layout per cycle type.** For M in Sol(T) the entries equal to 2 form a 2-regular simple graph G2 on the non-triangle orbits (README facts 4 and 6). Such a graph is a disjoint union of cycles of length >= 3, and by fact 6 none of length 4. Two such graphs with the same multiset of cycle lengths are isomorphic, so the non-triangle orbits can be relabelled so that G2 is the fixed layout L(c): the cycles of a non-increasing list c laid out consecutively on labels T, T+1, ..., each as base, base+1, ..., base+len-1 closed up. So M can be brought to a matrix whose 2-pattern is exactly L(c). Let F(T,c) be the set of members of Sol(T) with that exact 2-pattern. Then Sol(T) is empty if and only if F(T,c) is empty for every list c of cycle lengths >= 3, none equal to 4, summing to 33 - T. For T = 27 that is c = (6) and c = (3,3). A list containing a 4 is refuted by the formula itself (contradictory unit clauses); the README has the one-line reason.

After A and B the formula for (T, c) has one Boolean variable per unknown 0/1 entry and nothing else free except auxiliary variables that are defined by equivalences. Running with `nosym` formulas needs only A and B.

## 3. The one step that needs an argument: lex-leader clauses

The labels still can be permuted by the group H(T,c) = S_T x Aut(L(c)) (any permutation of the triangle orbits; any automorphism of the cycle layout on the rest). H acts on F(T,c): it keeps the diagonal and the pattern of 2s, and keeps all equations. Fix an order on the matrix entries, namely the upper triangle read row by row, and write v(M) for the resulting vector over {0,1,2}. Compare vectors lexicographically.

**Claim.** Let G be any set of elements of H (it does not have to generate H). If F(T,c) is nonempty, it contains a matrix M* with v(M*) <=_lex v(gM*) for every g in G.

**Proof.** Take any M in F(T,c) and let M* be a member of its H-orbit with the lexicographically smallest v (the orbit is finite). For g in G, gM* is in the same orbit, so v(M*) <= v(gM*). M* is in F(T,c) because H preserves it. QED.

So adding the clauses "v(M) <= v(gM) for g in G" to the formula for F(T,c) cannot turn a satisfiable formula into an unsatisfiable one. The generated formulas use G = the adjacent transpositions (i, i+1) of the triangle orbits, the rotation and the reflection of each cycle of L(c), and the swap of two adjacent cycles of equal length. The code asserts that each of these preserves the layout and the triangle block, i.e. lies in H.

**How the clauses encode it.** Let a_1, b_1, a_2, b_2, ... be the pairs (entry of M, entry of gM) taken in vector order, skipping positions where the two entries are the same variable or the same fixed value (a fixed 2 maps to a fixed 2, because g preserves the layout). With e_0 true the clauses are, for each i: (not e_{i-1}, not a_i, b_i); (not e_{i-1}, a_i, b_i, e_i); (not e_{i-1}, not a_i, not b_i, e_i). If v(M) <= v(gM), setting e_i = e_{i-1} and (a_i = b_i) satisfies them. Conversely, e_i is forced true while the prefix is equal, so the first clause forces a_i <= b_i at the first difference, which is lexicographic <=. The e variables are therefore free helpers and no solution is lost or invented. The script `encode_orbit_matrix.py --selftest` checks this equivalence on random matrices, and that a local lexicographic minimum under G satisfies the clauses.

**What is not broken.** H is not removed completely; the solver may still meet several relabelled copies of a solution. That costs time, not correctness.

## 4. What a DRAT proof covers

A DRAT proof that a given CNF is unsatisfiable is checked by drat-trim: every lemma is implied (RUP or RAT) by the clauses before it, and the empty clause is derived. That establishes exactly one thing: the file with the stated SHA-256 has no satisfying assignment.

It does not cover, and a reader should check separately:

1. **That the CNF means what we say.** The direction "every true orbit matrix satisfies the formula" is the one an UNSAT depends on. It rests on reading `build()` against README facts 1 to 8 (about 60 lines), and is tested by: the encoder accepting the true orbit matrices of the 9-vertex Paley graph and of the 243-vertex graph, exhaustive agreement with brute-force enumeration for 3 <= m <= 5, and the pinned positive controls when run. The other direction ("a satisfying assignment is a real matrix") is covered by `rebuild_check.py`, which rebuilds the matrix from any SAT answer and checks it with integer arithmetic.
2. **Section 2 and Section 3** (completeness of the cycle-type lists and the lex-leader claim). These are the arguments above, not checked by the proof.
3. **README facts 7 and 8** (T is 6 or 27). Paper arguments.
4. That the formula file that was solved is the one generated: compare the SHA-256 in the manifest, and regenerate it with `make_controls.py`.
5. The correctness of the proof checker and of the DIMACS reader.

## 5. Replaying

1. Generate: `python make_controls.py OUTDIR small t27` (and `big0`, `big1` for the 243-vertex controls). Compare hashes with the manifest.
2. Controls first: every formula marked SAT must be found satisfiable and its answer must pass `rebuild_check.py`; every formula marked UNSAT must be found unsatisfiable, with a proof that drat-trim accepts.
3. T = 27: the formulas `t27_c6_sym` and `t27_c3-3_sym` (and the `nosym` pair, which needs only Sections 2 A and B). Both UNSAT with verified proofs, plus the arguments in Sections 2 and 3, shows that no srg(99,14,1,2) has a fixed-point-free automorphism of order 3 with 27 triangle orbits.
4. A SAT answer for any T = 27 formula would only be a candidate orbit matrix: run `rebuild_check.py` on it; the lift to the 99-vertex graph is a separate stage.
