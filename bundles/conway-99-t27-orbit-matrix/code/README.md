# Orbit-matrix stage for the 99-vertex strongly regular graph (srg(99,14,1,2))

Status: facts, encoding and symmetry-breaking notes for the formula generator. Formulas are regenerated with `make_controls.py`; `SYMMETRY-ARGUMENT.md` is the standalone argument that makes an UNSAT answer a statement about all orbit matrices. Nothing in this directory runs a solver. (Sections of the original working notes about planning and about the other case T = 6 are not included in this copy.)

Question. Does a strongly regular graph with parameters (99, 14, 1, 2) admit an automorphism of order 3 that fixes no vertex? Stage 1 asks only for the 33 x 33 orbit matrix M of such an automorphism. Stage 2 (the lift to the 99-vertex graph) is not scoped here.

Files: `encode_orbit_matrix.py` writes the stage-1 formula as CNF, counts it, and checks known orbit matrices against it (no search; `--selftest`). `make_controls.py` writes the control formulas and the T = 27 formulas with a SHA-256 manifest. `rebuild_check.py` rebuilds the matrix from a solver's SAT answer and checks it by integer arithmetic. `SYMMETRY-ARGUMENT.md` is the symmetry argument.

## 1. Facts, re-derived

Let A be the adjacency matrix. For (n,k,lambda,mu) = (99,14,1,2): A^2 = kI + lambda A + mu (J - I - A), so A^2 + A = 12 I + 2 J. Let s be the automorphism, with 33 vertex orbits of size 3, and let M[P][Q] be the number of neighbours in orbit Q of a vertex of orbit P (well defined because s is an automorphism).

1. M is symmetric (edges between two orbits counted from either side), every row sums to 14, and M^2 + M = 12 I + 6 J (the quotient of J is 3J).
2. Diagonal: if v ~ s(v) then s(v) ~ s^2(v) ~ v, so a vertex has 0 or 2 neighbours in its own orbit. Call an orbit with diagonal 2 a *triangle orbit*.
3. Off-diagonal entries are at most 2: an entry 3 would make v and s(v) share three neighbours, but two vertices share exactly 2 (non-adjacent) or 1 (adjacent).
4. Diagonal of M^2 + M = 12 I + 6 J gives sum_Q M[P][Q]^2 + M[P][P] = 18. Since M^2 = M + 2 [M = 2] on entries in {0,1,2}: a triangle row has twelve off-diagonal 1s and no 2; a non-triangle row has ten 1s and exactly two 2s. By symmetry a 2 never touches a triangle orbit, so the 2s form a 2-regular simple graph G2 on the 33 - T non-triangle orbits (cycles of length >= 3).
5. Off-diagonal of the same identity: for P != Q, sum_R M[P][R] M[Q][R] = 6 - M[P][Q] (the sum includes R = P and R = Q).
6. No 4-cycle in G2. Two opposite orbits of a 4-cycle have two common G2-neighbours R with M[P][R] = M[Q][R] = 2, contributing 4 + 4 = 8 > 6. Hence at most one common G2-neighbour for any pair.
7. T. M has the eigenvalues of A that survive: 14 once, and 3 and -4 with multiplicities a and b, a + b = 32. Trace M = 2T = 14 + 3a - 4b = 110 - 7b, so b is even and T = 55 - 7(b/2) in {27, 20, 13, 6} for 0 <= T <= 33.
8. T is divisible by 3. The graph has 99*14/6 = 231 triangles; s permutes them in orbits of size 1 or 3; a triangle fixed as a set is permuted cyclically (s has no fixed vertex), i.e. it is a triangle orbit. So T = 231 mod 3 = 0, which leaves T in {6, 27}. (This is our own derivation. It agrees with the narrowing claimed in a 2026 preprint that we have not verified.)
9. Placements. A placement is the multiset of cycle lengths of G2. T = 27: 6 non-triangle orbits, cycle types {6} or {3,3}: two placements. (For completeness: T = 13 would have 28 and T = 20 six placements; both excluded by fact 8.)

Unknowns once G2 is placed: all other off-diagonal pairs are 0/1: C(33,2) - (33 - T) = 522 for T = 27.

## 2. Encoding (CNF, not pseudo-Boolean)

CNF because the proof route is DRAT (drat-trim is already held); pseudo-Boolean proofs need a different checker we do not hold.

* One variable per unknown 0/1 entry x[P][Q], P < Q (symmetry is built in by using one variable per unordered pair).
* Row constraint: exactly 12 ones (triangle row) or 10 ones (non-triangle row) among the unknown entries of the row. Cardinality by a two-directional sequential counter (s[i][j] <-> at least j of the first i inputs), capped at target + 1.
* Pair equation for P < Q: the sum over R not in {P, Q} of M[P][R] M[Q][R] equals a target that depends on M[P][Q]. A product of an unknown with an unknown is an AND variable y (y <-> a and b, three clauses); an unknown times a fixed 2 is that variable counted twice; fixed times fixed is a constant. The R = P and R = Q terms are folded into the target: 6 - (d_P + d_Q + 1) x[P][Q] when x[P][Q] is unknown (d = diagonal entry), and 6 - M[P][Q] - d_P M[Q][P] - M[P][Q] d_Q when it is the fixed 2. The unknown case is two guarded cardinality constraints, one under x = 0 and one under x = 1.
* The diagonal equation (fact 4) is not encoded separately; it is exactly the combination of the placement and the row counts.

Sizes (variables / clauses), from `--sizes`:

| case | unknown entries | AND vars | no symmetry breaking | with symmetry breaking |
|---|---|---|---|---|
| T=27, one 6-cycle | 522 | 16,002 | 173,979 / 642,411 | 175,876 / 648,102 |
| T=27, two 3-cycles | 522 | 16,002 | 174,807 / 645,675 | 176,887 / 651,915 |

Each formula is under 2.3 million literals, about 15 to 25 MB as DIMACS.

## 3. Symmetry breaking and why it is sound for an UNSAT claim

M is only defined up to relabelling the orbits (a simultaneous permutation of rows and columns). Replacing s by its inverse gives the same M. The steps, in order:

1. **Triangle orbits first.** Any M can be relabelled so the T triangle orbits come first. Complete (no solution is lost); it fixes the diagonal.
2. **One representative placement.** For each isomorphism type of G2 the non-triangle orbits are labelled so that G2 is that fixed cycle layout. Every M falls into exactly one type, so running every type covers every M. Complete.
3. **Lex-leader constraints for generators of the remaining symmetry group.** What is left is S_T on the triangle orbits times Aut(G2) on the non-triangle ones. For each of: the adjacent transpositions (i, i+1) of triangle orbits, the rotation and the reflection of each cycle, the swap of two adjacent cycles of equal length, the formula gets v(M) <=_lex v(gM), where v is the upper triangle read row by row. This is sound for any subset of the group: the lexicographically smallest member of the orbit of a solution satisfies every such constraint, so if a solution exists, one survives. It is partial (it does not remove the whole group), and sound by that argument alone.

What a DRAT proof covers: that the *given* CNF (with the lex clauses in it) is unsatisfiable. It does not cover (a) that the CNF is a correct model of facts 1-8 (argued above and tested below), nor (b) the lex-leader argument in step 3 and the completeness of steps 1 and 2 (argued on paper). Anyone replaying the proof needs those arguments as well as the formula.

Tests in `--selftest`: the lex clauses are checked against the plain definition on random matrices, and a local lex-minimum (greedy descent under the generators) always satisfies them, which is the existence argument executed. The model is checked against exhaustive enumeration of all orbit matrices up to relabelling for 3 <= m <= 5 and every row sum (the only nonempty case there is m = 3, k = 4, two classes).

## 6. What a result would mean

* UNSAT for every placement of a given T (with the argument of section 3): no srg(99,14,1,2) has a fixed-point-free automorphism of order 3 with that number of triangle orbits. It says nothing about other automorphism types, and nothing about the graph itself.
* SAT: only an orbit matrix. It needs stage 2 (choose, for each pair of orbits with M >= 1, a cyclic shift in Z_3; 198 shift variables, up to the gauge of relabelling each orbit's base vertex) and the full lambda, mu conditions on the 99 vertices.

## 7. A third-party claim, recorded and unverified

A 2026 public data record (concept DOI 10.5281/zenodo.23496194, one author, published 20 Oct 2026, CC-BY-4.0) claims that for the T = 27 branch the problem reduces to six CNF formulas, labelled B6, B7, B8, B9, B11, S10, that a SAT solver reports all six unsatisfiable, and that a proof checker verifies all six proofs. It was looked at only through its public description (read December 2026; exact date not recorded); its files were not downloaded and nothing in it was checked. As described it gives hashes of the formulas but not the formulas, no definition of the labels, no account of which cycle types are covered and no symmetry argument, so the proofs cannot be replayed.

