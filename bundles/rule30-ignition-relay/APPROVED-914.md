# Rule 30 · Approved revision of #914

The [maintainer approved this revision](https://github.com/WolframInstitute/Rule30PrizeKit/pull/914#pullrequestreview-6562284103) on 30 December 2026. [Commit `98bc54fe`](https://github.com/WolframInstitute/Rule30PrizeKit/commit/98bc54fe0f4982bf92919b6cc1eece93e28bb537) updates `Rule30IgnitionRelay` in place. The [earlier record](RECORD.md#historical-checker-evidence) preserves the separate `Rule30ReturnRelay` version.

For any starting row with a leftmost black cell, [`no_eventual_word`](https://github.com/WolframInstitute/Rule30PrizeKit/blob/98bc54fe0f4982bf92919b6cc1eece93e28bb537/lean/Ruliology/CellularAutomata/Rule30IgnitionRelay.lean#L773-L778) excludes eventual repetition in any column of `0110000`, followed by at least [`gap f`](https://github.com/WolframInstitute/Rule30PrizeKit/blob/98bc54fe0f4982bf92919b6cc1eece93e28bb537/lean/Ruliology/CellularAutomata/Rule30IgnitionRelay.lean#L748-L751) extra zeros and any fixed word of length `f`. At 27 free bits, 52 extra zeros suffice. The theorem allows isolated occurrences and makes no optimality claim.

[PR #914](https://github.com/WolframInstitute/Rule30PrizeKit/pull/914) reports 12 checked public theorem statements and 275 replayed constants. The [historical receipt](return-check.json) covers only `6d3bac9d`. This page pins the approved source and supplies a separate rebuild procedure.

## Check the approved source

From the root of a clean Rule30PrizeKit checkout, use a separate working tree with LF line endings. The SHA-256 check covers the module only.

```sh
set -eu
revision=98bc54fe0f4982bf92919b6cc1eece93e28bb537
git fetch --no-tags https://github.com/WolframInstitute/Rule30PrizeKit.git "$revision"
git -c core.autocrlf=false worktree add --detach ../approved-914 "$revision"
cd ../approved-914
test "$(git rev-parse HEAD)" = "$revision"
printf '%s  %s\n' 1da5fd3fc06d2936f69fd38982f1f224e53234b8bf85d596af5a31f8aea4443c \
  lean/Ruliology/CellularAutomata/Rule30IgnitionRelay.lean | sha256sum -c -
```

## Rebuild with Lean 4.35.0

Use the same checkout with the [pinned toolchain](https://github.com/WolframInstitute/Rule30PrizeKit/blob/98bc54fe0f4982bf92919b6cc1eece93e28bb537/lean-toolchain) and [partial checker](https://github.com/WolframInstitute/Rule30PrizeKit/blob/98bc54fe0f4982bf92919b6cc1eece93e28bb537/Check.lean).

```sh
cd lean
module=Ruliology.CellularAutomata.Rule30IgnitionRelay
lake build "$module"
lake env leanchecker -v "$module"
set --
for name in pulseAt lane_of_cost transfer guard_step asymmetric ignition short_read \
            gap_27 excludeClock no_eventual_word no_padding_suffix011 no_word
do
  set -- "$@" --headline "$module.$name"
done
lake env lean -j1 -s 65536 --run ../Check.lean "$module" --claim partial "$@"
```
