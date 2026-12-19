# Erdős 396: a third-party Lean file compiled, its axioms printed and two bundled kernels replayed (18 December 2026)

**Result: the file compiles on Lean 4.35.0-rc2 with Mathlib 065356127b1d and no errors.** Its four named theorems and the derived public statement each depend only on `propext`, `Classical.choice` and `Quot.sound`. Both bundled second kernels replay the compiled module with no problem found.

The file is third-party and unlicensed, so it is **not included** here, and nothing from it is recorded beyond declaration names, counts and verdicts. The working folder, its logs and the hashes of the working copy were not kept. Nothing was sent to the platform the file came from.

## Which file this is, and what is not shown

- **The file:** `Main.lean`, the Lean file for Erdős problem 396 that the platform serves as a download; the copy hashed here was downloaded on 18 December 2026 at 14:56 UTC. A copy of the downloaded bytes has **SHA-256 `3ffb43a138a70350c837aa07a36173155f1967d75946cb5cda72f05aa62e2287`, 5,110,561 bytes**. The file is third-party and unlicensed and is not part of this record. A reader obtains it from the platform and checks it with `python replay.py identity --file PATH`.
- **Identity, stated plainly:** the compile reported below was done on a working copy; its full hash was not kept, because the working folder was deleted. The compiled module was the 508-import preamble followed by a body that was the downloaded file with the one edit described below (line 112560, made with `sed`). That body came from a plain `cp` of the downloaded file, made on 18 December 2026 at 15:47 UTC; at copy time only the first 16 hex digits of its SHA-256 were printed and checked, `3ffb43a138a70350`, and they match the hash above. The full hash of the copy was not recorded, so this record claims a match on those 16 hex digits only. The download address, from the download log, was `https://conjectures.io/results/ffdec10d-9647-4cb7-a69b-ace4ac5032b5/solution/download`, fetched 2026-12-18T14:56:06Z.
- **This record does not show** that the result solves Erdős problem 396, that the platform's statement was formalized as intended (the one edited line is the statement), or anything about Mathlib or the 508 imports beyond "trusted as built".
- **Not re-run for this bundle:** the compile and both kernel replays took hours and about 10 GB of memory. Last run on 18 December 2026, not re-run for this bundle. `python replay.py procedure` prints the steps.

## Environment

- **Lean:** 4.35.0-rc2, Linux release archive, commit 11acb17ec6b0. The archive's sha256 is b67d0e0ba959fc74e186f1b44aebca32d6ecb6a28f8e9a029fc4e9f73398a049.
- **Mathlib:** 065356127b1dc0016f66b7283ce0ce2c4055aa55, built from source in a Docker volume with no network ("Build completed successfully (3797 jobs)", 10,483 s).
- **Package pins:**

| Package | Pin |
|---|---|
| plausible | e5094829 |
| LeanSearchClient | 95e037bf |
| importGraph | 10930f81 |
| proofwidgets | 4c70ac05 |
| aesop | 75d936c7 |
| Qq | 786b7acd |
| batteries | ed9b316a |
| Cli | 2842b987 |

- **Sandbox:** a container with no network and a read-only root; the source is mounted read-only. The memory cap was 11 GB for the compile and 8 GB for each second kernel.

## What was changed in the file

- **One edit:** the statement line's platform macro (`fcTypeOfName%`) was replaced by the public statement of `Erdos396.erdos_396` at formal-conjectures 7d1a8c99, without its `answer(·) ↔` wrapper. That is `True ↔ ∀ k : ℕ, ∃ n : ℕ, n.descFactorial (k + 1) ∣ n.centralBinom`. A first try without the two type ascriptions failed to elaborate on that line only.
- **Imports:** the file's own import list was not usable as given. We placed 508 Mathlib and Batteries modules in front of the body: 500 chosen in advance, plus 8 found from the first compile's missing-instance and missing-field errors.
- **Nothing else** in the body was changed.

## Rounds (limit: three)

| Round | Imports | Result | Time | Container peak |
|---|---|---|---|---|
| 1 | 500 | 73 errors (67 missing instance, 4 unknown identifier, 2 invalid field), all from missing imports; the log stopped at Lean's 100-error cap | 665 s | 7.34 GB |
| 2 | 508 | full file read (error cap lifted on the command line); 0 errors in the body; 3 errors on the edited statement line (untyped binders) | 1,375 s (one thread) | 10.20 GB |
| 2, retried | 508 | **0 errors**, 71 linter warnings, no `sorry` | 783 s | 10.02 GB |

- Round 2's first attempt was stopped by the memory watchdog at 1.5 GB host free, and was rerun with the same inputs.
- The retry differed only by the two type ascriptions on the statement line, and it counts as the same round.

## Axioms (`#print axioms`, in a separate check file importing the compiled module; 42 s, peak 2.28 GB)

| Declaration | Axioms |
|---|---|
| `target` | propext, Classical.choice, Quot.sound |
| `e396_carry_all` | propext, Classical.choice, Quot.sound |
| `carry396_of_input` | propext, Classical.choice, Quot.sound |
| `carry389_of_input` | propext, Classical.choice, Quot.sound |
| `Erdos396Check.erdos_396_bare` (our own: `∀ k : ℕ, ∃ n : ℕ, descFactorial n (k + 1) ∣ centralBinom n`, proved as `target.mp trivial`) | propext, Classical.choice, Quot.sound |

## Second kernels (sandbox only; 1 hour cap in total)

| Checker | Target | Exit | Time | Peak | Output |
|---|---|---|---|---|---|
| leanchecker (bundled with 4.35.0-rc2) | E396Main, replayed against its imports | 0 | 278 s | 1.31 GB | `replaying E396Main` and nothing else |
| leanchecker-paranoid (bundled) | E396Main | 0 | 431 s | 1.23 GB | `replaying E396Main` and nothing else |

- **The check file** `E396Check` was not replayed, because it was elaborated without writing a module file. Its one theorem was checked by the main kernel during elaboration.
- **No tampered module** was replayed through the second kernels. The tamper controls below run at the check-file level.
- **The first two attempts** failed before replaying anything.
  - The first named the check file, which had no module file.
  - The second ran with the image's `LEAN_SYSROOT`, which points at Lean 4.33.1, giving "incompatible header" on `Init.olean`.
  - Both failures are our setup, not findings.
- **nanoda** was not run: it needs an export of the whole environment, Mathlib included.
- **lean4lean** was not run: it needs a lake target.

## Tamper and detection controls (18 Dec, 15:52–15:53 EST)

Run at the check-file level, against the compiled `E396Main` module in the build volume. Each control imports the compiled module.

- **Toolchain:** the same Lean 4.35.0-rc2 archive was downloaded again from the official release URL and accepted only because its sha256 matched the recorded one. It was unpacked inside the container into memory: `bin/lean` and `lib/`, with static libraries, sources, headers and clang left out. That is 2,535 MB in memory and nothing on C.
- **Lease and limits:** a lean lease; 2 CPUs and `-j2`; container peak 3.06 GB.

| Control | Statement tried | Derivation | Exit | Time | Output |
|---|---|---|---|---|---|
| shift | the bare statement with the falling factorial's length k + 2 in place of k + 1 | `target.mp trivial` | 1 | 7 s | Type mismatch at the derivation; the name is then reported as depending on `sorryAx` |
| plus one | the bare statement with the central binomial coefficient plus 1 as the divisibility target | `target.mp trivial` | 1 | 4 s | Type mismatch; `sorryAx` |
| swap | the quantifiers swapped: one n for every k | `target.mp trivial` | 1 | 5 s | Type mismatch; `sorryAx` |
| hole | a lemma of ours with no proof (`sorry`) | none | 0 | 3 s | "declaration uses sorry"; `#print axioms` shows `sorryAx` |
| real check file | as in the axiom table above | `target.mp trivial` | 0 | 6 s | the same five lines, three standard axioms each; output sha256 equal to the first run's |

- **The three must-fail files fail as required:** non-zero exit and a type mismatch at the derivation line.
  - **One difference from the plan as written:** Lean does not drop a failed theorem. It adds the name with `sorry` in place of the proof, so `#print axioms` on the bad name prints `sorryAx` rather than nothing.
  - **Why that is still strong evidence:** a failed proof shows up both as a non-zero exit and in the axiom printout.
  - **About the shift statement:** it is in fact a consequence of the theorem. It fails here only because the one-line derivation does not give it, which is what this control tests.
- **The hole control** shows that the axiom printout reports a missing proof.
- **The real check file** was re-created from its recorded content, because its original bytes had been deleted with the scratch folder. Its file hash therefore differs from the first run's. Its output is byte-identical to the first run's, so we compare outputs.
- **Incidental evidence only:** in round 2, the statement without type ascriptions also failed, at the final line, and nowhere else.

## Not checked

- **Imports trusted, not replayed:** the default second-kernel mode replays the file's own declarations against its imports. Mathlib and the packages were not replayed (`--fresh` was not used).
- **Lean, Mathlib and the 508 imports are trusted as built.**
- **No comparison** with any other copy of the file.
- **Whether the result solves the problem** is not judged here. This record shows that the file's theorems are accepted by Lean's kernel and two bundled checkers, with standard axioms only, after the one edit.

## Lean kernel soundness fix, issue 14576

- **The bug:** reported in July 2026 as leanprover/lean4 issue 14576, fixed by pull request 14577 on 28 July, with hardening in pull request 14631 on 1 August. For a nested inductive type, the kernel did not type-check the parameter arguments of the nested occurrence. An axiom-free proof of False could therefore be accepted.
- **This run:** both toolchains used here, 4.35.0-rc2 for the build and compile and 4.33.1 in the image, contain the fix, by commit ancestry. The sibling record `lean-kernel-14576-regression` shows that both reject the reproducer.
- **Older toolchains:** audit results obtained on a toolchain without the fix should not be relied on.

## Files

`RECORD.md` (this file), `replay.py` (identity check and procedure), `SHA256SUMS`.
