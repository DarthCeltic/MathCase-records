"""Check that the commits of an outside pull request carry a matching sign-off.

A commit passes when its message has a `Signed-off-by: Name <address>` line whose
name and address are those of the commit's author (the Developer Certificate of
Origin in `DCO`). The rules:

- a pull request opened by the repository owner passes without a check;
- a pull request opened by an automation account (a login ending in `[bot]`, or
  an account of type Bot) passes without a check; no single commit is ever
  skipped, so an unsigned commit that carries a bot's address inside a person's
  pull request fails;
- merge commits need a sign-off like any other, since a merge can carry any tree;
- the commits read must be all of them: the API lists at most 250 commits, so a
  pull request that declares more than 250, or one whose declared count differs
  from the number read, fails with a request to split it;
- a sign-off by someone else, such as a co-author, does not stand for the
  commit's author;
- names are compared exactly after trimming spaces, addresses without regard
  to letter case.

The workflow reads the commits from the GitHub API and passes them here as JSON:

    python -I -B scripts/check_signoff.py --commits commits.json \
        --pull-request-author LOGIN --owner LOGIN --declared-commits N

Exit status 0 when every commit passes, 1 when one does not (a message names the
commit and the fix), 2 for a usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

_SIGNOFF = re.compile(r"^Signed-off-by:[ \t]*(?P<name>[^<>\r\n]*?)[ \t]*<(?P<email>[^<>\s]+)>[ \t]*\r?$",
                      re.MULTILINE | re.IGNORECASE)

MAX_COMMITS = 250   # the most the pull request commits endpoint lists

SPLIT = ("The check can read at most %d commits of a pull request. Split the pull request into smaller ones "
         "so that every commit can be checked." % MAX_COMMITS)

FIX = ("Add the line with `git commit -s --amend` (the last commit), or for several commits "
       "`git rebase --signoff <base>`, then push again with `git push --force-with-lease`. "
       "The name and address on the line must be the ones this commit is authored with "
       "(`git log -1 --format='%an <%ae>'`).")


def _is_bot(login: str | None, kind: str | None = None) -> bool:
    """Whether an account is an automation account, by its login or its account type."""
    return (kind or "").casefold() == "bot" or (login or "").casefold().endswith("[bot]")


def signoffs(message: str) -> list[tuple[str, str]]:
    """The (name, address) pairs on `Signed-off-by:` lines in a commit message."""
    return [(m.group("name").strip(), m.group("email").strip().casefold()) for m in _SIGNOFF.finditer(message)]


def check_commit(commit: dict[str, Any]) -> str | None:
    """None when the commit passes, otherwise a sentence saying what is wrong."""
    sha = str(commit.get("sha", ""))[:12] or "(unknown commit)"
    detail = (commit.get("commit") or {})
    author = detail.get("author") or {}
    name, email = (author.get("name") or "").strip(), (author.get("email") or "").strip().casefold()
    if not name or not email:
        return f"{sha}: the commit has no author name and address to match a sign-off against."
    found = signoffs(detail.get("message") or "")
    if not found:
        return f"{sha}: no `Signed-off-by:` line. {FIX}"
    if (name, email) not in found:
        listed = ", ".join(f"{n} <{e}>" for n, e in found)
        return (f"{sha}: the sign-off ({listed}) does not match the commit's author "
                f"({name} <{email}>). {FIX}")
    return None


def check_pull_request(commits: list[dict[str, Any]], pull_request_author: str, owner: str,
                       author_kind: str | None = None, declared: int | None = None) -> list[str]:
    """Problems found in the pull request's commits; empty when it passes.

    `declared` is the number of commits the pull request says it has. When it is given, the
    commits read must be exactly that many, and no more than the API can list."""
    if pull_request_author.casefold() == owner.casefold() or _is_bot(pull_request_author, author_kind):
        return []
    problems: list[str] = []
    if declared is not None:
        if declared > MAX_COMMITS:
            problems.append(f"the pull request has {declared} commits. {SPLIT}")
        elif len(commits) != declared:
            problems.append(f"the pull request has {declared} commits but {len(commits)} were read, so some "
                            f"would go unchecked. If it has more than {MAX_COMMITS}, {SPLIT[0].lower()}{SPLIT[1:]}")
    return problems + [problem for problem in map(check_commit, commits) if problem]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--commits", type=Path, required=True, help="JSON list of commits from the pull request API")
    parser.add_argument("--pull-request-author", required=True)
    parser.add_argument("--pull-request-author-type", default=None, help="the account type, such as User or Bot")
    parser.add_argument("--owner", required=True)
    parser.add_argument("--declared-commits", type=int, required=True,
                        help="the number of commits the pull request declares (github.event.pull_request.commits)")
    args = parser.parse_args(argv)
    try:
        commits = json.loads(args.commits.read_text(encoding="utf-8"))
        if not isinstance(commits, list):
            raise ValueError("the commits file must hold a JSON list")
    except (OSError, ValueError) as exc:
        print(f"check_signoff: cannot read the commits: {exc}", file=sys.stderr)
        return 2
    problems = check_pull_request(commits, args.pull_request_author, args.owner,
                                  args.pull_request_author_type, args.declared_commits)
    for problem in problems:
        print(f"::error::{problem}")
    if problems:
        print(f"{len(problems)} of {len(commits)} commits lack a matching sign-off. "
              "See CONTRIBUTING.md, section Agreement.", file=sys.stderr)
        return 1
    print(f"Sign-off check passed for {len(commits)} commits.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
