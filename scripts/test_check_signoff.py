from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_signoff  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_signoff.py"


def commit(message: str, name: str = "Ada Example", email: str = "ada@example.org", *, parents: int = 1,
           login: str | None = "ada-example", kind: str = "User", sha: str = "0123456789abcdef") -> dict:
    return {
        "sha": sha,
        "parents": [{"sha": "p%d" % i} for i in range(parents)],
        "author": None if login is None else {"login": login, "type": kind},
        "commit": {"message": message, "author": {"name": name, "email": email}},
    }


SIGNED = "Fix a typo\n\nSigned-off-by: Ada Example <ada@example.org>\n"


class SignoffTests(unittest.TestCase):
    def problems(self, commits, author="ada-example", owner="repo-owner", kind=None, declared="all"):
        declared = len(commits) if declared == "all" else declared
        return check_signoff.check_pull_request(commits, author, owner, kind, declared)

    def test_a_matching_sign_off_passes(self):
        self.assertEqual(self.problems([commit(SIGNED)]), [])

    def test_a_missing_line_fails_and_the_message_names_the_fix(self):
        problems = self.problems([commit("Fix a typo\n")])
        self.assertEqual(len(problems), 1)
        self.assertIn("no `Signed-off-by:` line", problems[0])
        self.assertIn("git commit -s --amend", problems[0])
        self.assertIn("git rebase --signoff", problems[0])

    def test_a_sign_off_with_another_name_fails(self):
        problems = self.problems([commit("Fix\n\nSigned-off-by: Someone Else <ada@example.org>\n")])
        self.assertEqual(len(problems), 1)
        self.assertIn("does not match the commit's author", problems[0])

    def test_a_sign_off_with_another_address_fails(self):
        self.assertEqual(len(self.problems([commit("Fix\n\nSigned-off-by: Ada Example <other@example.org>\n")])), 1)

    def test_the_address_is_compared_without_regard_to_letter_case(self):
        self.assertEqual(self.problems([commit("Fix\n\nSigned-off-by: Ada Example <ADA@Example.ORG>\n")]), [])

    def test_the_name_is_compared_exactly(self):
        self.assertEqual(len(self.problems([commit("Fix\n\nSigned-off-by: ada example <ada@example.org>\n")])), 1)

    def test_the_line_must_start_a_line_and_carry_an_address(self):
        for message in ("Fix\n\nnot Signed-off-by: Ada Example <ada@example.org>\n",
                        "Fix\n\nSigned-off-by: Ada Example\n",
                        "Fix\n\nSigned-off-by: Ada Example ada@example.org\n"):
            with self.subTest(message=message):
                self.assertEqual(len(self.problems([commit(message)])), 1)

    def test_a_co_authored_commit_needs_the_authors_own_sign_off(self):
        by_co_author_only = ("Fix\n\nCo-authored-by: Bob Other <bob@example.org>\n"
                             "Signed-off-by: Bob Other <bob@example.org>\n")
        self.assertEqual(len(self.problems([commit(by_co_author_only)])), 1)
        both = by_co_author_only + "Signed-off-by: Ada Example <ada@example.org>\n"
        self.assertEqual(self.problems([commit(both)]), [])

    def test_an_unsigned_merge_commit_fails_and_a_signed_one_passes(self):
        unsigned = commit("Merge branch 'main' into topic\n", parents=2)
        problems = self.problems([unsigned])
        self.assertEqual(len(problems), 1)
        self.assertIn("no `Signed-off-by:` line", problems[0])
        signed = commit("Merge branch 'main' into topic\n\nSigned-off-by: Ada Example <ada@example.org>\n", parents=2)
        self.assertEqual(self.problems([signed]), [])

    def test_an_unsigned_commit_with_a_bots_address_inside_a_persons_pull_request_fails(self):
        bot = commit("Bump a dependency\n", name="dependabot[bot]", email="1+dependabot[bot]@users.noreply.github.com",
                     login="dependabot[bot]", kind="Bot")
        problems = self.problems([bot, commit(SIGNED)])
        self.assertEqual(len(problems), 1)
        self.assertIn("no `Signed-off-by:` line", problems[0])
        by_type = commit("Update\n", name="some-app", email="app@users.noreply.github.com", login="some-app", kind="Bot")
        self.assertEqual(len(self.problems([by_type])), 1)

    def test_a_bots_commit_with_its_own_sign_off_passes_in_a_persons_pull_request(self):
        bot = commit("Bump\n\nSigned-off-by: dependabot[bot] <1+dependabot[bot]@users.noreply.github.com>\n",
                     name="dependabot[bot]", email="1+dependabot[bot]@users.noreply.github.com",
                     login="dependabot[bot]", kind="Bot")
        self.assertEqual(self.problems([bot]), [])

    def test_the_count_read_must_equal_the_count_declared(self):
        commits = [commit(SIGNED, sha=str(i) * 12) for i in range(2)]
        problems = self.problems(commits, declared=3)
        self.assertEqual(len(problems), 1)
        self.assertIn("3 commits but 2 were read", problems[0])
        self.assertEqual(self.problems(commits, declared=2), [])
        self.assertEqual(len(self.problems(commits, declared=1)), 1)

    def test_more_than_250_commits_fail_with_a_request_to_split(self):
        delivered = [commit(SIGNED, sha="%012d" % i) for i in range(250)]
        problems = self.problems(delivered, declared=251)
        self.assertEqual(len(problems), 1)
        self.assertIn("251 commits", problems[0])
        self.assertIn("Split the pull request", problems[0])
        self.assertEqual(self.problems(delivered, declared=250), [])

    def test_the_count_is_not_checked_for_a_pull_request_that_needs_no_check(self):
        self.assertEqual(self.problems([], author="repo-owner", declared=400), [])
        self.assertEqual(self.problems([], author="dependabot[bot]", declared=400), [])

    def test_a_pull_request_opened_by_a_bot_is_skipped(self):
        unsigned = commit("Bump a dependency\n")
        self.assertEqual(self.problems([unsigned], author="dependabot[bot]"), [])
        self.assertEqual(self.problems([unsigned], author="some-app", kind="Bot"), [])

    def test_a_pull_request_by_the_repository_owner_passes_without_sign_offs(self):
        self.assertEqual(self.problems([commit("No line at all\n")], author="Repo-Owner"), [])

    def test_one_unsigned_commit_among_signed_ones_fails_and_is_named(self):
        problems = self.problems([commit(SIGNED, sha="aaaaaaaaaaaa1"), commit("Second\n", sha="bbbbbbbbbbbb2"),
                                  commit(SIGNED, sha="cccccccccccc3")])
        self.assertEqual(len(problems), 1)
        self.assertTrue(problems[0].startswith("bbbbbbbbbbbb"))

    def test_a_commit_whose_address_matches_no_account_is_still_checked(self):
        self.assertEqual(len(self.problems([commit("Fix\n", login=None)])), 1)
        self.assertEqual(self.problems([commit(SIGNED, login=None)]), [])

    def test_a_commit_with_no_author_details_fails_closed(self):
        broken = commit(SIGNED)
        broken["commit"]["author"] = {}
        self.assertEqual(len(self.problems([broken])), 1)

    def test_windows_line_ends_in_a_message_still_match(self):
        self.assertEqual(self.problems([commit("Fix\r\n\r\nSigned-off-by: Ada Example <ada@example.org>\r\n")]), [])


class CommandLineTests(unittest.TestCase):
    def run_script(self, commits, *extra, declared=None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "commits.json"
            path.write_text(json.dumps(commits), encoding="utf-8")
            return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--commits", str(path),
                                   "--pull-request-author", "ada-example", "--owner", "repo-owner",
                                   "--declared-commits", str(len(commits) if declared is None else declared), *extra],
                                  capture_output=True, text=True)

    def test_exit_status_zero_for_a_signed_pull_request(self):
        done = self.run_script([commit(SIGNED)])
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_exit_status_one_and_an_error_annotation_for_an_unsigned_one(self):
        done = self.run_script([commit("Fix\n")])
        self.assertEqual(done.returncode, 1)
        self.assertIn("::error::", done.stdout)
        self.assertIn("CONTRIBUTING.md", done.stderr)

    def test_a_declared_count_that_differs_fails_on_the_command_line(self):
        done = self.run_script([commit(SIGNED)], declared=2)
        self.assertEqual(done.returncode, 1)
        self.assertIn("1 were read", done.stdout)

    def test_a_commits_file_that_is_not_a_list_is_a_usage_error(self):
        done = self.run_script({"message": "Not Found"})
        self.assertEqual(done.returncode, 2)


class RepositoryFilesTests(unittest.TestCase):
    def test_the_dco_text_is_the_published_version_1_1(self):
        text = (ROOT / "DCO").read_bytes().decode("ascii")
        self.assertTrue(text.startswith("Developer Certificate of Origin\nVersion 1.1\n"))
        for clause in ("(a) The contribution was created in whole or in part by me",
                       "(b) The contribution is based upon previous work",
                       "(c) The contribution was provided directly to me",
                       "(d) I understand and agree that this project and the contribution"):
            self.assertIn(clause, text)
        self.assertNotIn("\r", text)

    def test_the_workflow_runs_on_pull_request_only_and_reads_without_checking_out_the_change(self):
        workflow = (ROOT / ".github" / "workflows" / "sign-off.yml").read_text(encoding="utf-8")
        self.assertIn("pull_request:", workflow)
        self.assertNotIn("pull_request_target", workflow)
        self.assertNotIn("actions/checkout", workflow)
        self.assertIn("contents: read", workflow)
        self.assertNotIn("write", workflow.split("permissions:", 1)[1].split("jobs:", 1)[0])

    def test_the_workflow_passes_the_declared_count_and_the_author_type(self):
        workflow = (ROOT / ".github" / "workflows" / "sign-off.yml").read_text(encoding="utf-8")
        self.assertIn("github.event.pull_request.commits", workflow)
        self.assertIn("--declared-commits", workflow)
        self.assertIn("github.event.pull_request.user.type", workflow)

    def test_contributing_states_the_licences_as_notice_does_and_the_merge_rule(self):
        text = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        agreement = text.split("## Agreement", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Contributions of code come in under Apache-2.0 and records and write-ups under\nCC BY 4.0, as [NOTICE](NOTICE) states", agreement)
        self.assertIn("git merge --signoff", agreement)
        self.assertIn("Update branch", agreement)

    def test_the_templates_ask_for_the_agreement(self):
        template = (ROOT / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
        self.assertIn("Signed-off-by", template)
        for name in ("review-a-record.yml", "report-a-replay.yml"):
            form = (ROOT / ".github" / "ISSUE_TEMPLATE" / name).read_text(encoding="utf-8")
            self.assertIn("type: checkboxes", form, name)
            self.assertIn("required: true", form.split("type: checkboxes", 1)[1], name)
            self.assertIn("I offer the text of this report under CC BY 4.0, so that it can be published with attribution to me.", form, name)


if __name__ == "__main__":
    unittest.main()
