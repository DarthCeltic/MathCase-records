# Lean kernel regression test for issue 14576

**Result: on Lean 4.33.1 and on 4.35.0-rc2, the kernel rejects the reproducer's bad declaration.** The rejection is the kernel's own error, `(kernel) invalid projection`. The file's own "hash collision failed" check never fires. No theorem from the file is reported as axiom-free.

**No positive control.** We hold no toolchain from before the fix and download none, so the test runs on post-fix toolchains only. It shows that these kernels reject the reproducer. It does not show that the test would have caught the bug.

## Input

- **Source:** the largest Lean block in the body of the public issue `leanprover/lean4` #14576 ("Kernel accepts wrong-structure projections, allowing an axiom-free proof of False", closed), read on 18 Dec 2026. SHA-256 `f46b478f0838cd4b5a78a0e0beaa5947ef17851e24e5aa015e7e384bcdf7186a`, 2,378 bytes. (The first record of this run gave 2,375 bytes with the same hash prefix; the full hash was recomputed on 19 Dec 2026 and the byte count is 2,378.)
- **Not stored here:** the file is the issue author's text and is not copied into this record. `replay.py` fetches it from the public issue and checks the hash.
- **What the issue reports:** `lean --trust=0 Bug.lean` printed "'bad' does not depend on any axioms" and "'boom' does not depend on any axioms" on 4.34.0-nightly-2026-07-27.

## Recorded run (18 Dec 2026)

The sandbox was a local Docker image (id prefix `ec3377f34aaf`), network none, read-only root, 4 GB memory cap, with the file copied into the container's /tmp. Each toolchain was run twice, once with default trust and once with `--trust=0`. The two toolchains, as printed by `lean --version`:

- Lean (version 4.33.1, x86_64-unknown-linux-gnu, commit 819816b2e0a3bf405af45ae5c7af2491d8f5bee6, Release)
- Lean (version 4.35.0-rc2, x86_64-unknown-linux-gnu, commit 11acb17ec6b07a8f9e9173e6845197929540936b, Release)

| Toolchain | Trust | Exit | Wall | Container peak |
|---|---|---|---|---|
| 4.33.1 | default | 1 | 8.6 s | 1,490,251,776 B |
| 4.33.1 | 0 | 1 | 1.3 s | 187,195,392 B |
| 4.35.0-rc2 | default | 1 | 35.6 s | 1,708,204,032 B |
| 4.35.0-rc2 | 0 | 1 | 36.4 s | 1,706,168,320 B |

`runs.txt` has these four lines as logged (the first column is the toolchain's minor number).

All four runs printed the same five lines:

- line 57 (the `mkbug` command that submits the hand-built declarations): `error: (kernel) invalid projection` on `w.1`;
- line 58: unknown identifier `bad`, so the declaration never entered the environment;
- line 59: unknown constant `bad`, so no axioms printout for `bad`;
- `'boom' depends on axioms: [sorryAx]`. That is Lean's error-recovery marker, because `boom` failed to elaborate. It is not an axiom-free acceptance.

## Reading against the pass rule

- **Kernel rejection, not the collision check: yes.** The error is the kernel's own, and "hash collision failed" does not appear.
- **No axiom-free printout: yes.**
- **One printout does appear:** the `[sorryAx]` line above. If the rule is read as "no axioms printout at all", that line is the only departure, and it marks a failure, not an acceptance.
- **Where the kernel rejects:** at the command that adds the hand-built declarations, the one carrying the wrong-structure projection. The source's inductive types at lines 4 to 8 elaborate normally.

## Replay

```
python replay.py IMAGE
```

`IMAGE` is a Docker image whose entry point is `lean` and whose Lean is 4.33.1. The script reads the issue body from the GitHub API, checks the hash above, and runs the file twice (default trust and `--trust=0`) in a container with no network, a read-only root, 4 GB and 2 CPUs. It prints `PASS` when both runs exit non-zero with `(kernel) invalid projection` and print no axiom-free or hash-collision line.

**Last run:** 19 Dec 2026, on 4.33.1 only, in the image of the recorded run: PASS, with the same five lines. The 4.35.0-rc2 rows are the recorded run of 18 Dec; that toolchain was not re-run for this bundle.

## Lean kernel soundness fix, issue 14576

Written on 18 Dec 2026 from commit ancestry (reading only, nothing compiled).

Boundary: no toolchain older than the fix is held or downloaded, so the regression test runs on post-fix toolchains only. It can show that our kernels reject the reproducer; it cannot show that the test would have caught the bug.

A kernel soundness bug was reported in July 2026 (leanprover/lean4 issue 14576, fixed by pull request 14577 on 28 July; the hardening in pull request 14631 followed on 1 August): for a nested inductive type the kernel did not type-check the parameter arguments of the nested occurrence, so an ill-typed parameter could carry a projection with the wrong structure name and an axiom-free proof of False could be accepted. From the repository's commit ancestry, every toolchain this project uses for audits contains the fix: 4.33.1 (sandbox), 4.35.0-rc2 (build) and 4.36.0 (host). Releases 4.32.1 and earlier, and 4.33.0-rc1, do not, and are not used. Audit results obtained on a toolchain without the fix should not be relied on.

| Toolchain | Has the fix for issue 14576 | Basis |
|---|---|---|
| 4.32.1 and earlier | no | released before the issue (22 Jul); fix first appears in 4.32.2 |
| 4.32.2 (28 Jul) | yes | backport of 14577 is an ancestor of the tag |
| 4.33.0-rc1 (15 Jul) | no | predates the backport (the backport is not an ancestor) |
| 4.33.0-rc2 (3 Aug), 4.33.0 (10 Aug) | yes | backports of 14577 and 14631 are ancestors of both tags |
| 4.33.1 (21 Aug), sandbox | yes | descends from 4.33.0 |
| 4.34.0-rc1 (10 Aug), -rc2, 4.34.0, 4.34.1 | yes | the master commits of 14577 and 14631 are ancestors |
| 4.35.0-rc2 (16 Sep), build; 4.35.0 | yes | same |
| 4.36.0 (16 Nov), host | yes | same |

Basis for every row: ancestry comparisons through the public GitHub compare interface on 18 Dec 2026, and publication dates from the release list; not release notes, not a compile. How far back the bug reaches before 4.32.1 is not determined.

## Third-party material

The reproducer belongs to its issue author and is public on GitHub; it is fetched, not copied. Lean is Apache-2.0 licensed software and is not redistributed here.
