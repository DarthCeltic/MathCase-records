# Rule 30 · Two white interval bounds and six companion proofs

[**MathCase**](https://github.com/DarthCeltic/MathCase) · [Wolfram Institute PR #910](https://github.com/WolframInstitute/Rule30PrizeKit/pull/910) · [Follow-up #914](https://github.com/WolframInstitute/Rule30PrizeKit/pull/914) · [Companion guide](https://github.com/DarthCeltic/rule30-switch-verified/blob/b16af772de5cd6ac67742373d51da40616dcf7dc/prizekit/README.md)

A proposed clock is a block that would repeat forever from some time onward. Consider the block `0110000`, then **s extra zeros**, then any **f bits**. The four zeros inside the trigger are already counted separately.

| Hypotheses | f | Sufficient extra zeros s | Total prescribed zeros after the two ones |
| --- | ---: | ---: | ---: |
| #914, any column of any row with a leftmost black cell | 27 | 52 | 56 |
| #914, same hypotheses | 24 | 48 | 52 |
| #914, same hypotheses | 7 | 19 | 23 |
| #910, same hypotheses | 27 | 54 | 58 |
| #910, same hypotheses | 7 | 21 | 25 |
| Single-cell start, center column, two visits | 7 | 19 | 23 |

Each row rules out eventual repetition with at least that many extra zeros. A single occurrence is allowed. These are sufficient bounds. No optimality, originality for every lemma, or solution of any Rule 30 prize problem is claimed.

## Approved follow-up

The [approved revision of #914](APPROVED-914.md) places `no_eventual_word` and `asymmetric` in `Rule30IgnitionRelay`. The source pin and rebuild commands for that revision are separate from the historical receipts below.

## Historical checker evidence

The earlier #914 revision [Rule30ReturnRelay.no_eventual_word](https://github.com/DarthCeltic/Rule30PrizeKit/blob/6d3bac9daecb285982aa2596fc9b710b18c8c119/lean/Ruliology/CellularAutomata/Rule30ReturnRelay.lean) compares successive occurrences of the trigger. In one comparison a relation between five cells survives as the interval of agreement shrinks. In the other comparison only one last reading is missing. If the six sites do not fix it, their values lock a pair early enough to recover it.

Write `C(j) = min(7j+2, floor((13j+9)/2), floor((82j+87)/13))`. The sufficient padding in both revisions of #914 is

    min(C(ceil((f+5)/4)) − 4, C(max(3,ceil((f+4)/4))) − 2).

This saves at least two extra zeros over #910 at every length and at least six for multiples of four from eight onward. Both bounds have limiting ratio 41/26. The [historical partial checker receipt](return-check.json) covers 10 public theorems and 270 replayed constants. It lists no official target and no new axioms.

[Rule30IgnitionRelay.no_eventual_word](https://github.com/DarthCeltic/Rule30PrizeKit/blob/dc92e5a110e36abbb90cbdfaf5d97b80df1d6008/lean/Ruliology/CellularAutomata/Rule30IgnitionRelay.lean) uses a bound valid for every filler length. Write `j = ceil((f+5)/4)`. The sufficient s is

    min(7j, ceil((13j+4)/2), ceil((82j+49)/13)).

Each occurrence starts the eastern neighbor black. At the preceding tick that neighbor was either black already, or white with the next pair forced into a white-black pattern five ticks into the extra zeros. The two visits may use different cases. Both give enough eastern agreement to contradict the kit’s disagreement theorem.

[Rule30TwoVisits.exclude](https://github.com/DarthCeltic/rule30-switch-verified/blob/b16af772de5cd6ac67742373d51da40616dcf7dc/prizekit/Rule30TwoVisits.lean#L158) uses the **same seven free bits** on the two visits to narrow the possible eastern strips. That calculation does not cover arbitrary filler lengths. The other five companion chapters treat a hybrid model, white runs, short seeds, discrepancies under a hypothesized period and western echoes. They include reductions, control examples and conditional statements.

## What the evidence establishes

- The [PR description](https://github.com/WolframInstitute/Rule30PrizeKit/pull/910) reports a Lean 4.35.0 partial check of nine public statements, 102 replayed constants and a separate kernel replay. The [review](https://github.com/WolframInstitute/Rule30PrizeKit/pull/910#pullrequestreview-6555714883) identifies the exact revision. The [checker receipt](ignition-check.json) records the partial check.
- [checks.json](checks.json) is an unchanged copy of the [companion receipt](https://github.com/DarthCeltic/rule30-switch-verified/blob/b16af772de5cd6ac67742373d51da40616dcf7dc/prizekit/checks.json). It records 291 theorem statements in six chapters, 1,649 replayed constants, partial checks and kernel replays passing, and no new axioms. These counts measure checked declarations, not independent discoveries.
- [sources.json](sources.json) pins the relay module, its 27 kit imports, the checker, toolchain and build description, plus the companion verifier and receipt. The 22 kit files named by the companion match those same files at the relay revision. The identity check compares bytes against the hashes, independent of local branch names. It does not check every file in a checkout or run Lean.

## Reproduce the historical identity check

From this bundle directory, with Git and Python 3.11 or later, use clean checkouts with LF endings. Keep the checkouts outside the bundle so its manifest stays valid.

```sh
work=$(mktemp -d)
git -c core.autocrlf=false clone https://github.com/DarthCeltic/Rule30PrizeKit.git "$work/relay-src"
git -C "$work/relay-src" -c core.autocrlf=false checkout --detach dc92e5a110e36abbb90cbdfaf5d97b80df1d6008
git -c core.autocrlf=false clone https://github.com/DarthCeltic/rule30-switch-verified.git "$work/companion-src"
git -C "$work/companion-src" -c core.autocrlf=false checkout --detach b16af772de5cd6ac67742373d51da40616dcf7dc
git -C "$work/relay-src" fetch --no-tags origin 6d3bac9daecb285982aa2596fc9b710b18c8c119
git -C "$work/relay-src" worktree add --detach "$work/return-src" 6d3bac9daecb285982aa2596fc9b710b18c8c119
python -I -B replay.py identity --relay "$work/relay-src" --companion "$work/companion-src" --returns "$work/return-src"
```

## Rebuild separately with Lean

For the six chapters, follow the [pinned guide](https://github.com/DarthCeltic/rule30-switch-verified/blob/b16af772de5cd6ac67742373d51da40616dcf7dc/prizekit/README.md#reproduce-the-checks). The guide uses the kit base at `f954af90b0d011dcee9c77b00eef9c0fe4dda52a`. For the relay itself, continue in the same POSIX shell with the kit’s pinned Lean installed.

```sh
cd "$work/relay-src/lean"
module=Ruliology.CellularAutomata.Rule30IgnitionRelay
lake build "$module"
lake env leanchecker -v "$module"
set --
for name in transfer gap_succ gap_27 ignition ready_after_trigger excludeClock no_eventual_word no_padding_suffix011 no_word
do
  set -- "$@" --headline "$module.$name"
done
lake env lean -j1 -s 65536 --run ../Check.lean "$module" --claim partial "$@"
```

For the archived #914 revision `6d3bac9d`, use the same shell and toolchain. For `98bc54fe`, follow the [approved revision instructions](APPROVED-914.md#rebuild-with-lean-4350).

```sh
cd "$work/return-src/lean"
module=Ruliology.CellularAutomata.Rule30ReturnRelay
lake build "$module"
lake env leanchecker -v "$module"
set --
for name in guard_step asymmetric short_read saving saving_four gap_27 excludeClock no_eventual_word no_padding_suffix011 no_word
do
  set -- "$@" --headline "$module.$name"
done
lake env lean -j1 -s 65536 --run ../Check.lean "$module" --claim partial "$@"
```

## Credit and terms

Ryan Gurganious directed this work with MathCase. OpenAI Codex wrote the Lean under his direction. The [Wolfram Institute kit](https://github.com/WolframInstitute/Rule30PrizeKit/tree/f954af90b0d011dcee9c77b00eef9c0fe4dda52a) and the [companion sources](https://github.com/DarthCeltic/rule30-switch-verified/tree/b16af772de5cd6ac67742373d51da40616dcf7dc/prizekit) remain in their own repositories. Neither pinned source tree identifies a root license. No external Lean sources are redistributed or relicensed here. The MathCase receipt and this write-up follow the [records notice](../../NOTICE).
