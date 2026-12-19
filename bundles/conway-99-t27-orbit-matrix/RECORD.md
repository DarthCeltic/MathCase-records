# Orbit matrices of an order-3 automorphism of an srg(99,14,1,2): the T = 27 case

**Result: two SAT-solver refutations, each checked with a proof checker.** For the two cycle layouts of the case T = 27 (one 6-cycle; two 3-cycles), the symmetry-broken formulas are unsatisfiable. CaDiCaL 2.1.2 reports UNSATISFIABLE for each and writes a binary DRAT proof, and drat-trim reports `s VERIFIED` for each proof. **This is a statement about the formulas, not yet a theorem about the graph.** It becomes a statement about all orbit matrices only together with the paper arguments listed under "What a proof does not cover" below. It says nothing about other automorphism types, about T = 6 (the other case the argument leaves open, not part of this record), or about the existence of the graph.

**Prior work.** The existence of a strongly regular graph with parameters (99,14,1,2) is a long-standing open question, and automorphisms of such a graph have been studied for decades; we cite no particular result here and make no claim to be first. A 2026 public data record (concept DOI 10.5281/zenodo.23496194) was looked at only through its public description, read in December 2026 (the exact date was not recorded); its files were not downloaded. According to that description (one author, published 20 Oct 2026, CC BY 4.0), the T = 27 branch reduces to six CNF formulas, all unsatisfiable with verified proofs, and the record gives hashes of the formulas but not the formulas, so it could not be replayed against ours. We checked none of this. This record stands on its own formulas and does not depend on that one.

## The question

Does a strongly regular graph with parameters (99,14,1,2) admit an automorphism of order 3 that fixes no vertex? Such an automorphism has 33 vertex orbits of size 3 and gives a 33 x 33 orbit matrix M (entry M[P][Q] is the number of neighbours in orbit Q of a vertex in orbit P). M is symmetric, has row sums 14, and satisfies M^2 + M = 12 I + 6 J. T is the number of orbits P with M[P][P] = 2 ("triangle orbits"); paper arguments (code/README.md, facts 7 and 8, and code/SYMMETRY-ARGUMENT.md) show T is 6 or 27. For T = 27, the six remaining orbits carry a 2-regular graph of entries equal to 2, so the cycle layout is one 6-cycle or two 3-cycles: two cases. Each case is encoded as a CNF formula with 522 unknown 0/1 entries.

## What was run

| Formula | Variables | Clauses | Result | Solve time | Conflicts | Proof size | Proof check |
|---|---|---|---|---|---|---|---|
| `t27_c6_sym` (one 6-cycle) | 175,876 | 648,102 | UNSATISFIABLE (exit 20) | 77.1 s | 140,470 | 38,524,506 B | `s VERIFIED`, 29.1 s |
| `t27_c3-3_sym` (two 3-cycles) | 176,887 | 651,915 | UNSATISFIABLE (exit 20) | 19.1 s | 15,296 | 12,873,347 B | `s VERIFIED`, 6.2 s |

- **Solver:** CaDiCaL 2.1.2, default options, binary DRAT proof; the binary's SHA-256 is `8e92f427cfb72072fc605ec6d5f641443c35921b29c39ab2f027776cd533afce` (1,111,624 bytes). Peak memory 165 to 176 MB.
- **Proof checker:** drat-trim built from upstream commit `2e3b2dc0ecf938addbd779d42877b6ed69d9a985` (MIT licence) for Windows, executable SHA-256 `c91204d22e4fd6b70ba981a3832697bafe148171451d8d3ca928a4c1d7f6a3a3`. Before these runs it had passed its five control cases, verified a CaDiCaL binary proof of a pigeonhole formula, and the stage-1 encoder's controls had passed (58 and 82 as recorded).
- **Accepted only if:** the solver's `s` line and exit code agree, and drat-trim prints `s VERIFIED` with exit 0.
- **Not solved:** the two formulas without symmetry breaking (`t27_c6_nosym`, `t27_c3-3_nosym`) were generated and hashed but not run.
- **One machine, one run each.** Times are for that machine only.

`results/results.jsonl` is the machine-readable result (sealed; its SHA-256 is in `results/as-recorded.SHA256SUMS`), `results/*.solver.txt` the solver logs, `results/*.drat-trim.txt` the checker output, `results/formulas-manifest.json` the formula parameters.

## Files kept out of Git

Four files (74 MB) are not stored here. They are held offline and will be attached to a release of this repository; until then every one of them can be re-derived from this folder (see Replay).

| File | Bytes | SHA-256 |
|---|---|---|
| `t27_c6_sym.cnf` | 12,762,011 | `536965871ca4f07906db8e4b81ccf8a7a44a8a3772415f95d233803861e92875` |
| `t27_c6_sym.drat` | 38,524,506 | `106f034a3187d213fa3509a2426c2b5fe2d30341262fbd482d4989811b89ea73` |
| `t27_c3-3_sym.cnf` | 12,845,666 | `7f15e0cd68ef67e0f62175c35e8e052892f7b7495b3e2778e72a893c6de73abf` |
| `t27_c3-3_sym.drat` | 12,873,347 | `5d302ae57ae912af57775ba7ec17b8fd1732e7209d020f6989e8d76228d62e4a` |

The two formulas without symmetry breaking regenerate with the others and are listed in `results/formulas.SHA256SUMS`.

## What a proof does not cover

A DRAT proof shows that the file with the stated SHA-256 has no satisfying assignment. It does not show:

1. that the formula is a correct model of the facts about orbit matrices (argued in `code/SYMMETRY-ARGUMENT.md`; the encoder is about 60 lines of arithmetic and has self-tests against the orbit matrices of known graphs and against brute-force enumeration for small cases);
2. that the cycle-layout list is complete and that the lex-leader symmetry-breaking clauses lose no solution (paper arguments in the same file);
3. that T must be 6 or 27 (paper arguments; our own derivation);
4. the correctness of the solver, the proof checker or the DIMACS reader.

A reader who needs the statement for all orbit matrices must check points 1 to 3 by hand. We have not had them reviewed by a specialist.

## Replay

From this folder, with Python 3.9 or later (standard library only):

```
python replay.py regenerate
```

Regenerates the four T = 27 formulas with `code/make_controls.py` and compares their SHA-256 with `results/formulas.SHA256SUMS` (a few seconds).

```
python replay.py check-proofs --proofs DIR --drat-trim EXE
```

Regenerates the formulas, checks that the two proof files in `DIR` have the recorded hashes, and runs drat-trim (about 35 s). `EXE` is a drat-trim build from the commit above.

```
python replay.py solve --image IMAGE --drat-trim EXE
```

Solves both symmetry-broken formulas in a Docker container (`IMAGE` provides CaDiCaL 2.1.2 at `/opt/lean/bin/cadical`), then checks each new proof with drat-trim (about 2 minutes). Each prints `PASS`, and `REPLAY_OK` at the end.

**Last run:** 19 Dec 2026, all three commands, on Windows 11 with Python 3.11: `REPLAY_OK` each. The proofs produced by `solve` were verified by drat-trim; whether they are byte-identical to the recorded ones was not compared.

## Third-party material

`code/` is our own code (Apache-2.0). The CaDiCaL and drat-trim binaries are not redistributed here. drat-trim is MIT-licensed, upstream at the commit above; CaDiCaL is MIT-licensed software by A. Biere and others.
