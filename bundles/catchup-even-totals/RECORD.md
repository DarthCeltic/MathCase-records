# Catch-Up: the even totals, N = 0 to 28 (three programs; a blind comparison only at N = 27 and 28)

**What this record is.** A confirmation, by three separately written programs, of the exact value of the game Catch-Up on {1, ..., N} for N = 0 to 28, with the sources, the result files, the hashes, and one command that checks all of it. Exact values for N = 21 to 28 were published earlier, in July 2026, in a public repository (see Prior work); this record does not claim them as new. **Independence between programs is claimed only for N = 27 and N = 28 (programs A and C, compared blind as recorded below); for N = 0 to 26 the programs agree, but no claim is made that they were written or run without knowledge of each other's or of published values.** **It is a finite computation up to N = 28. It is not a proof of anything for all N.** The conjecture that the game is a draw whenever N(N+1)/2 is even stays open; every even total tested, N = 0, 3, 4, 7, 8, 11, 12, 15, 16, 19, 20, 23, 24, 27, 28 (15 values), is a draw.

**Replay, one command** (Python 3.9 or later, standard library only):

```
python replay.py
```

It checks every file against `SHA256SUMS`, checks the clean-room program's frozen hashes, builds `TABLE.md` from the three programs' result files, and fails if any two programs that cover the same N differ in value or in the 28 entry first-pick vector. `python replay.py --solve 16` also rebuilds programs A and C from source (needs `gcc` and `go`) and re-runs them for N <= 16.

`python check_program_b.py` runs program B's own solver (`program_b_python/catch_up.py`) for N = 0 to 14 and compares value and first-pick vector with `results/b_results.jsonl`. Program B's long driver sets CPU affinity through the Windows API and is not re-run; only its solver is.

**Last run:** `replay.py`, `replay.py --solve 16` and `check_program_b.py` were run on 19 Dec 2026 (Windows 11, Python 3.11, gcc from WinLibs, Go 1.27.2) and all passed. The N = 21 to 28 runs were not re-run for this bundle; the times in section 6 are from the original runs.

## Read this first: what the checks do and do not show

* **Coverage.** Program A (C, `program_a_c/`): N = 0 to 28. Program B (Python, `program_b_python/`): N = 0 to 26. Program C (Go, `program_c_go/`): N = 0 to 28. Three-source: N = 0 to 26. Two-source: N = 27 and N = 28 (programs A and C, different state representations, written separately). No N has fewer than two.
* **Published values and the earlier repository.** The earlier public repository (Prior work, item 2) was first opened on 18 Dec 2026, the same day as the runs for N = 27 and N = 28. Whether its values (N = 21 to 28), or the paper's Table 2 (N = 3 to 20) and heuristic estimates (N = 23, 24, 27, 28), were known to the author of each program before that program's run is **not determined**, except where the hashes below fix the order of two program files.
* **Blindness.** For N up to 20 the programs are not demonstrably blind to each other's or to earlier values: program B was checked against saved values of an earlier program, and whether program A's values for N <= 20 were written before or after those were read is not determined. Blindness is recorded, with hashes and times, only for N = 27 and N = 28 (next item); for N = 21 to 26 it is not determined.
* **N = 27 and N = 28, blind in both directions.** Program C's results through N = 27 were frozen, by hash, at 13:44 on 18 Dec 2026 (`25130955e7155711cc0cbd371aef1e4770b3c836b49b934307306e93377dc5e0` over the lines N = 19..27 of `results/c_N19-28.txt`); its final file through N = 28 was written at 14:07 (`354d25f20cc777fdc845c0afe6f5656e04d65e70c251a032263d322dddbabc71`). Program A's N = 27 run started at 15:45 and the N = 28 run at 16:31 the same day; the author of program A had not read program C's files or sources (they were kept in a folder the author was told not to open), and program A's N = 27 result file (`e239c2b2eb26f966486474cc2051297b0c2c480bf7319dd1b9cead9a3674a209`) and N = 28 result file (`c0422087ce773d022361916a14185a077d03a5acae36f038fe742603d46c32e0`) were written and hashed before any comparison with program C's lines. Those two files are kept outside this record; `results/a_N27-N28.txt` repeats their result lines verbatim, and the hashes are given so that a holder of the originals can check them.
* **Same machine.** All runs of all programs were made on one machine (single thread, one Windows computer), at different times. Times and memory are for that machine only and are not part of what is checked.
* **Against the literature.** The 2015 paper's Table 2 gives exact first-player values for N = 3 to 20, and all 18 equal ours. For larger N the paper had only heuristic estimates (it states estimates at N = 23, 24, 27 and 28). The earlier public repository listed under Prior work reports exact values for N = 21 to 28; our eight values equal them (win, win, draw, draw, win, win, draw, draw). We did not download or run that repository's code, and whether it publishes first-move tables was not checked, so our first-pick vectors are compared among our three programs only.
* **Not checked.** No value has a Lean certificate; all three programs are ordinary unverified code, and a mistake common to all of them (for example a shared misreading of the rules) would not be caught by their agreement. The rules were compared with the formal evaluator by reading, not by running it (the formal evaluator is not computable). The paper's rule wording and the declaration's differ (Section 1); a reader who needs the two to define the same game should check that.

## 1. The question

**Rules, exactly.** A finite set S of positive integers; both scores start at 0. The first player removes exactly one number and the turn passes. After that players alternate; on a turn the mover removes one number at a time, adding it to their score, and must keep going while their score is strictly below the opponent's; the turn ends as soon as the mover's score is at least the opponent's. If the mover's score plus all remaining numbers is still below the opponent's, the mover loses (they take everything and stay behind). When no numbers remain the higher score wins, equal scores draw. Outcomes are quoted from the first player's view (1 win, 0 draw, -1 loss) under optimal play by both sides.

**Conjecture.** If N(N+1)/2 is even (N congruent to 0 or 3 modulo 4), the game on {1,...,N} is a draw. It is stated as an open declaration, `CatchUp.value_of_even_mul_succ_self_div_two`, in the file FormalConjectures/Paper/CatchUpConjecture.lean of the public repository google-deepmind/formal-conjectures, read at commit ab19f3554207e4f84b180ad37f8c43d42cb78236 (18 Dec 2026). The rules above were transcribed from that file's evaluator (`valueAux`, `value`), not copied; the file is not reproduced here. The game comes from Isaksen, Ismail, Brams and Nealen, "Catch-Up: A Game in Which the Lead Alternates", Game & Puzzle Design 1(2), 2015.

**Literature read (see Prior work).** The original paper is Isaksen, Ismail, Brams and Nealen, "Catch-Up: A Game in Which the Lead Alternates", Game & Puzzle Design 1(2), 2015, pp. 38-49 (open copy: MPRA Paper No. 108784, https://mpra.ub.uni-muenchen.de/108784/). We read it directly on 18 Dec 2026 (text extracted from the MPRA PDF, SHA-256 cbf8fdd73ae9c285e64f3ffb723f419a66a315dc0c95105122e6d437cacba708). In its Section 2.6 and Section 3.1 the authors state the same pattern as a conjecture they could not prove, give exact optimal-play values for N = 3..20 (its Table 2), and report that a Monte-Carlo tree search over N = 23, 24, 27 and 28 found no contradiction; that search is heuristic and is not an exact value. The paper's rule 3 is worded differently from the formal declaration's rules (the player who cannot catch up receives the remaining numbers); we implemented the declaration's wording and read the two as the same game, without proving it. An encyclopedia entry and a 2022 magazine article, also read, repeat the N = 20 frontier. Two partial results exist in the same file's repository: first-player non-loss after opening with 1 and receiving the fourth or fifth largest reply (declarations `fourth_from_top_nonloss`, `fifth_from_top_nonloss`), both recorded as solved there; they do not settle the conjecture.

*Choice made by:* the owner picked the target from a ranked list that agents produced by reading the repository; an agent transcribed the rules; a second reading compared them with the evaluator. No program.

## 2. Small cases

Values for the first player (from `results/a_N0-26.txt`, confirmed against the other programs by `replay.py`). "even" marks N(N+1)/2 even, the cases the conjecture is about.

| N | total | even total | value | | N | total | even total | value |
|---|---|---|---|---|---|---|---|---|
| 0 | 0 | yes | draw | | 14 | 105 | | loss |
| 1 | 1 | | win | | 15 | 120 | yes | draw |
| 2 | 3 | | win | | 16 | 136 | yes | draw |
| 3 | 6 | yes | draw | | 17 | 153 | | win |
| 4 | 10 | yes | draw | | 18 | 171 | | loss |
| 5 | 15 | | win | | 19 | 190 | yes | draw |
| 6 | 21 | | win | | 20 | 210 | yes | draw |
| 7 | 28 | yes | draw | | 21 | 231 | | win |
| 8 | 36 | yes | draw | | 22 | 253 | | win |
| 9 | 45 | | loss | | 23 | 276 | yes | draw |
| 10 | 55 | | loss | | 24 | 300 | yes | draw |
| 11 | 66 | yes | draw | | 25 | 325 | | win |
| 12 | 78 | yes | draw | | 26 | 351 | | win |
| 13 | 91 | | win | | | | | |

For N = 3..20 the paper's Table 2 lists the first player's value (1 win, 0 draw, -1 loss) as 0,0,1,1,0,0,-1,-1,0,0,1,-1,0,0,1,-1,0,0, and ours are identical for every one of those 18 values, so the odd totals up to 20 are also reproduced against a published table. For N = 21..26 the values agree with those published earlier in a public repository (see Prior work); no independence from those values is claimed (see the opening paragraph). Every even total from N = 0 to N = 24 is a draw.

*Choice made by:* programs computed the values; an agent chose which N to run and compared with the published frontier.

## 3. The conjecture is the published one

We did not pose it and make no claim to it. Observation only, about the odd totals: the first player wins at N = 1, 2, 5, 6, 13, 17, 21, 22, 25, 26 and loses at N = 9, 10, 14, 18. We see no pattern we trust here, and this is not evidence for any statement about all N. A second observation, equally not evidence: for the even totals N = 8, 12, 15, 16, 19, 20, 23, 24, 27, 28 every one of the N possible opening picks leads to a draw (all first-pick values are 0; N = 0 has no opening), whereas for N = 3, 4, 7, 11 some openings lose (their first-pick vectors contain -1).

*Choice made by:* an agent wrote the observations from the tables.

## 4. The attack

Exhaustive game-tree search, N by N: for each N the exact value is computed by trying every legal move with memoisation, no heuristics and no pruning that can change the value (the cuts used are exact: stop on a winning reply; the "cannot catch up" loss from the rules). This is a finite check for each N. It cannot prove the conjecture for all N, and a draw at N = 24 says nothing about N = 100.

*Choice made by:* an agent chose exhaustive search over looking for a proof, because it gives definite values and needs no proof assistant.

## 5. The three programs

| Program | Language | N covered | Idea |
|---|---|---|---|
| A, `program_a_c/catchup.c` | C | 0 to 28 | memoised minimax over (set of numbers left as a bitmask, score difference of the mover); inside a turn the difference never increases, and for a fixed set its parity is fixed, so the table is indexed by (set, half of the difference) at 2 bits per entry (unknown, loss, draw, win) |
| B, `program_b_python/catch_up.py`, `catch_up_layered.py` | Python | 0 to 26 | layered bitset solver over the same state space; stopped twice: once by a memory limit before N = 26 (estimated table 3.59 GB; the row for N = 26 follows it, with a smaller estimate of 0.80 GB and 3,639 s, consistent with the layered solver, which the file itself does not say) and then by a time limit set in advance before N = 27 (estimate 7,558 s); both stop lines are in `results/b_results.jsonl` |
| C, `program_c_go/fast/main.go` (with `naive/main.go`) | Go | 0 to 28 | state = (set left as a bitmask, deficit of the mover), 2 bits per state, memoised depth-first search with a cut at the first winning move; `naive/main.go` is plain recursion from the rules, and `test.sh` checks the two agree for N = 0..12 |

Program A also has `catchup_reference.py`, a plain recursion on both scores with no indexing, that agrees with it for N = 0..12. Three table layouts of program A (one byte per entry, compacted index, 2 bits per entry) gave identical values and first-pick vectors for every N they share.

Each program prints, for every N, the first player's value (1 win, 0 draw, -1 loss) and the vector of values of the N possible opening moves (the first-pick vector; entry k is the value if the first player opens by taking k). `replay.py` compares both.

## 6. Runs of program A at the top of the range (one machine)

| N | positions visited | table | program time | peak working set | file hash (kept outside) |
|---|---|---|---|---|---|
| 27 | 1,805,638,581 | 3,072 MB | 924.3 s (wall 925.1 s) | 3.5 GB | `e239c2b2...a209` |
| 28 | 3,748,219,074 | 6,592 MB | 1,870.9 s (wall 1,872.7 s) | 7.44 GB | `c0422087...32e0` |

Lowest free memory during the runs was 5 GB (N = 27) and 6.6 GB (N = 28). Program A's earlier timings: N = 23 about 21 to 27 s, N = 24 about 57 to 61 s (odd totals are fast because a winning reply is found early; even totals need the whole tree). Program B's wall times ran from 71 s (N = 21) to 3,639 s (N = 26). Program C's run log kept only N = 19 (1.6 s, 7 MB); its output files for N = 27 and N = 28 were written at 13:36 and 14:02. Program C's own notes estimate N = 28 at about 1 GB of table.

## 7. Result

N = 27: draw. N = 28: draw. Both are even totals, so the conjecture is not disproved at any N tested, and not proved. Every one of the 15 even totals from N = 0 to N = 28 is a draw, and the full table is `TABLE.md`. For N = 21 to 28 they agree with values published earlier (Prior work), by three programs for N = 21 to 26 and by two for N = 27 and 28; independence between programs is claimed only for N = 27 and 28, as stated at the top.

## 8. Files and hashes

`SHA256SUMS` lists every file. `results/b_results.jsonl` is program B's own report file, byte for byte as the program wrote it (CRLF line ends, 4,001 bytes, SHA-256 `f3a8f7e451804dfe48346c3494284a034207f7ae65cea3dcf515374416656dc5`); `.gitattributes` marks it not-text so a clone keeps those bytes. `program_b_python/item-6.json` is the saved output of an earlier job of program B's author (job 6, dense method, N = 0 to 20), kept as received; `replay.py` does not read it. `program_c_go/SHA256SUMS.as-received` is the list that came with program C. `replay.py` and `check_program_b.py` are the only code in this record that is not one of the three programs; it reads the result files and compares them, and re-derives nothing by hand.

## 9. Prior work

Each item was read on 18 Dec 2026.

1. R. Isaksen, M. Ismail, S. J. Brams and A. Nealen, "Catch-Up: A Game in Which the Lead Alternates", Game & Puzzle Design 1(2), 2015, pp. 38-49 (open copy: MPRA Paper No. 108784, https://mpra.ub.uni-muenchen.de/108784/). Defines the game, states the conjecture, gives exact values for N = 3 to 20 and heuristic search results for N = 23, 24, 27, 28. Our values for N = 3 to 20 equal its Table 2.
2. The public repository github.com/t1merickson/catchup-exact (MIT licence; its computation is dated 24 July 2026). It reports exact optimal-play values for N = 21 to 28: first-player win, win, draw, draw, win, win, draw, draw. Its method, as described on its page, is a bottom-up table of (N+1)*2^N two-bit cells using the fact that the mover's deficit is at most N. Our eight values are identical. We cite it only; we did not copy, download or run its code, and we did not check whether it publishes first-move tables (not compared).
3. The MathWorld entry on Catch-Up (last updated 16 Dec 2026): says minimax checking went through N = 20 and the conjecture is open.
