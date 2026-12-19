# Check a MathCase record

This repository holds the records behind MathCase results. Each bundle has a
`RECORD.md` that says what it shows, what it does not, how to replay it, and a
SHA-256 manifest of every file. The README lists the bundles.

The most useful contribution is a check that goes wrong: a replay that does not
reproduce, a hash that does not match, a sentence that claims more than the
record supports, or prior work we missed. [Open an issue](../../issues/new/choose)
with the bundle, the commit you used, the command, and what you observed.
Equivalent results under different names are particularly welcome.

## Agreement

Every commit in a pull request from outside the project carries a
`Signed-off-by: Your Name <you@example.org>` line, added with `git commit -s`.
The line certifies the [Developer Certificate of Origin](DCO), version 1.1: you
wrote the change or have the right to submit it under the license of the files
it touches. The name and address must be the ones the commit is authored with.
A check on every pull request fails with the exact fix when a line is missing:
`git commit -s --amend` for the last commit, or `git rebase --signoff <base>` for
several, then `git push --force-with-lease`.

Contributions of code come in under Apache-2.0 and records and write-ups under
CC BY 4.0, as [NOTICE](NOTICE) states. Text you submit through the issue forms
is offered under CC BY 4.0 so that it can be published with attribution to you;
the required checkbox on those forms records that.

Merge commits need a sign-off too, because a merge can carry any tree. Use
`git merge --signoff`, or rebase instead of merging. GitHub's "Update branch"
button makes a merge commit without a sign-off, so it fails the check; update
the branch from the command line instead.

The check reads at most 250 commits. A pull request with more than that fails
with a request to split it.

## Rules for the records

- A sealed file (a receipt, a proof, a saved output with a recorded hash) is
  copied byte for byte and is never edited. A correction goes in a new file or in
  the write-up, with the old file left as it was.
- A verdict sentence says "impossible", "no solution exists" or "proved" only
  where a checked proof backs it. Otherwise it says what was searched or
  reported, and within what bound.
- Verify a bundle before you rely on it: `python -I -B scripts/verify_bundle.py bundles/<name>`.
