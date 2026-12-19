# A source-only audit of a Lean formalization of Beal's conjecture (openai/math, commit d8a83e95f278)

**Result: a static reading, not a proof check.** Nothing was compiled or run from the audited tree. The audit read 935 files of a public Lean repository at one commit and reports what the source text says: the final statement matches the public formal statement, no banned construct appears, and the proof is large and uses heavy kernel computation. It does **not** say the proof compiles, and it does **not** say the proof is correct.

## What this does and does not show

- **It shows, from reading source text only:**
  - All 935 held files match the commit by git blob hash (935 match, 0 differ, 0 extra).
  - The final statement `BealConjecture.beal_conjecture` is word for word the formal-conjectures definition, and the Fermat's Last Theorem statement is Mathlib's own `FermatLastTheorem`.
  - Zero hits for `axiom`, `admit`, `native_decide`, `Lean.ofReduceBool`, `Lean.trustCompiler`, `unsafe`, `implemented_by`, `extern`, `csimp`, `#eval`, `run_cmd`, `initialize`, `macro_rules` and `bv_decide` in the 927 module files. Two `sorry` appear, in the two comparator placeholder files.
  - `decide +kernel` is used (22 uses outside comments in 13 modules), which makes the Lean kernel evaluate large Boolean checks. It is heavy machine computation, not a trusted compiler.
- **It does not show:**
  - That the proof compiles, builds on any toolchain, or has standard axioms. That needs a build and `#print axioms`, and was not done.
  - That the proof is correct in any sense beyond what a kernel check would give if it were run.
  - That the Lean proof follows the paper's proof. The repository's own scope document says the Lean proof differs from the proof in the first paper, and the paper's 2^57 exhaustive search has no counterpart in the Lean tree.
  - Anything about the build system. The `lakefile.lean` runs code (`run_cmd`, `unsafe`, `IO.Process.output` calls to `git`, a `post_update` hook) and pins about 30 outside dependencies. These and the `patches/` folder were read only partly or not at all.
  - Anything about the other papers in the same release.
- **Held tree is a slice.** 935 of a much larger repository (the remote `lean/OAI/NumberTheory` folder alone has 43,467 files). The slice is the closure the audit needed, and the audit says so.

## What was re-run for this bundle, and what was not

Re-run on 19 December 2026, in a temporary folder, with standard-library Python only (no network, no Lean):

| Check | Command | Result |
|---|---|---|
| File identity: 935 files, 8,727,606 bytes, every SHA-256 as listed in `held-files.tsv`; the listing itself hashes to `ea037a16dd86c7cc77d8e62f3e013b02580299ea9e735105fbaf6bed302a0dd1` | `python replay.py manifest --tree DIR` | PASS |
| Token counts (banned list all zero; `sorry` 2; `opaque` 2; `partial` 3; `elab` 11 in 9 modules; `macro` 2; `syntax` 3; `elab_rules` 1; `set_option` 529 in 507 modules; `decide +kernel` 22 in 13 modules) | `python replay.py scan --tree DIR` | PASS |
| Declaration and reference graph: 19,211 declarations, 67,063 edges, 925 module files | `python replay.py graph --tree DIR` | PASS |

**Not re-run for this bundle** ("last run on 18 December 2026, not re-run for this bundle"): the reached-set figures in the follow-up section of `AUDIT.md` (6,966 declarations in 645 modules reachable from `OAI.NumberTheory.Beal.conjecture`; 83 Transcendence, 26 ExtendedRiemannHypothesis and 5 ABC modules reached; the chains into each folder), the trivial-discharge scan of the reached declarations, the comparison of the Beal statement with the formal-conjectures file and with Mathlib at the pinned commits (read from GitHub), and the figures taken from the public check page.

**One count differs from the text of the audit.** The audit text gives 24 `decide +kernel` in 13 modules. That is the raw text count. Two of the 24 sit inside comments of one module (`Verify.lean`, a docstring and a doc comment), so the scanner that ignores comments counts 22. Both numbers are for the same 13 modules. The audit text is kept as written.

## Identity of what was audited

- Repository `openai/math` (GitHub), commit `d8a83e95f2784780115951f4e26343f0de305676`. Toolchain `leanprover/lean4:v4.34.1`; Mathlib pinned at `d13f23b723b8a846827a245b89c10fc7d3f11612`. Licence of the audited repository: Apache License 2.0.
- Statement files, SHA-256: `lean/OAI/NumberTheory/Beal/GCD.lean` `5ff7f5bae21d21035c3fda6a10a76537ebd52ea9e91850ccfb8e4648b80db8a6`; `lean/OAI/NumberTheory/Beal/FermatLastTheorem.lean` `a16fd15e2d91c16e2546414430338c4306667befee169656d136a1920ea4f0fb`.
- **The audited files are not included here.** A reader who wants to replay clones the repository at that commit and points `--tree` at it. `replay.py manifest` ignores files outside the list, so a full clone is fine.

## Files

- `AUDIT.md`: the written audit of 18 December 2026, as a derived view. Four small edits were made for this record: a local folder path, two mentions of where the scan scripts were kept, and the heading of the closing kernel-fix note (which no longer names an author). Nothing else was changed. First-person wording ("I read", "I counted") is the audit's own and is kept.
- `held-files.tsv`: path and SHA-256 of each of the 935 files (LF line ends, sorted by path).
- `scan_lean.py`: token counter that ignores comments, strings and character literals.
- `walk_refs.py`, `stripmod.py`: declaration and reference graph (name resolution by text, no Lean parser).
- `replay.py`: the three checks above.
- `SHA256SUMS`: hash of every file in this folder.

## Method and limits, in one paragraph

Token counts and the reference graph come from stripped text, not from the Lean parser. A name walk misses references that go through instances, notation, macros, `simp` sets and search-based tactics, so the reached set can be too small as well as too large. The step-to-module map between the paper and the Lean tree is by names and docstrings, not by reading proofs. The audit makes no claim about how long any step takes to check.

## Replay

Python 3.9 or later; standard library only; nothing is downloaded or built.

```
git -c core.autocrlf=false clone https://github.com/openai/math.git DIR
git -C DIR checkout d8a83e95f2784780115951f4e26343f0de305676
python -I -B replay.py manifest --tree DIR
python -I -B replay.py scan --tree DIR
python -I -B replay.py graph --tree DIR
```

The clone must keep the files byte for byte: with Git's default `core.autocrlf=true` on Windows every file would differ, which is why the clone line sets it to false. Each prints PASS or FAIL lines and ends with `REPLAY_OK` or `REPLAY_FAILED`. The three take under a minute in total.
