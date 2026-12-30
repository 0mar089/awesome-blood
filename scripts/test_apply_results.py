#!/usr/bin/env python3
"""Runs apply_results.py on small lists in a temporary folder."""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import apply_results

HEAD = "section\trepo\tpackage\tstatus\tcommit\tdescription\n"
OLD, NEW = "1" * 12, "2" * 12


def line(repo, status="pass", package=".", commit=OLD):
    return f"Learning\t{repo}\t{package}\t{status}\t{commit}\tShows one thing to learn.\n"


class ApplyResults(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        patch = mock.patch.object(apply_results, "ROOT", self.tmp)
        patch.start()
        self.addCleanup(patch.stop)

    def apply(self, results, version="0.0.26", now=None, tried=None, unanswered=()):
        """Apply results (repo to status) for the list that was tried to the list as it is now."""
        tried = tried or [line(repo) for repo in results]
        (self.tmp / "tried.tsv").write_text(HEAD + "".join(tried))
        (self.tmp / "projects.tsv").write_text(HEAD + "".join(tried if now is None else now))
        (self.tmp / "checked.json").write_text(json.dumps({"blood": "0.0.26", "date": "2026-12-01", "unanswered": list(unanswered)}))
        no_commit = {"clone-failed"}
        (self.tmp / "results").write_text("".join(f"{repo} {'-' if s in no_commit else NEW} {s}\n" for repo, s in results.items()))
        out = io.StringIO()
        argv = ["apply_results.py", str(self.tmp / "results"), version, "2026-12-08", str(self.tmp / "tried.tsv")]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            apply_results.main()
        rows = [r.split("\t") for r in (self.tmp / "projects.tsv").read_text().splitlines()[1:]]
        self.rows = {r[1]: (r[3], r[4]) for r in rows}
        self.info = json.loads((self.tmp / "checked.json").read_text())
        return out.getvalue()

    def test_nothing_new_changes_nothing(self):
        self.assertEqual("", self.apply({"a/one": "pass"}))
        self.assertEqual({"a/one": ("pass", OLD)}, self.rows)
        self.assertEqual("2026-12-01", self.info["date"])

    def test_a_new_result_is_recorded(self):
        said = self.apply({"a/one": "older", **{f"a/p{n}": "pass" for n in range(4)}})
        self.assertIn("| [a/one](https://github.com/a/one) | ✅ passes | 🕰️ doesn't pass |", said)
        self.assertNotIn("Needs a review", said)
        self.assertEqual(("older", NEW), self.rows["a/one"])

    def test_many_failures_ask_for_a_review(self):
        self.assertIn("Needs a review: 2 of the 4", self.apply({"a/one": "older", "a/two": "older", "a/three": "pass", "a/four": "pass"}))

    def test_a_project_added_during_the_check_keeps_its_result(self):
        now = [line("a/one"), line("new/thing")]
        said = self.apply({"a/one": "pass"}, "0.0.27", now, [line("a/one")])
        self.assertIn("Checked 1 projects with Blood 0.0.27", said)
        self.assertEqual({"a/one": ("pass", NEW), "new/thing": ("pass", OLD)}, self.rows)
        self.assertEqual(["new/thing"], self.info["unanswered"])

    def test_the_same_release_needs_no_second_look_at_a_new_project(self):
        self.apply({"a/one": "older"}, now=[line("a/one"), line("new/thing")], tried=[line("a/one")])
        self.assertNotIn("unanswered", self.info)

    def test_a_package_folder_changed_during_the_check_keeps_its_result(self):
        self.apply({"a/one": "older", "a/two": "pass"}, "0.0.27", [line("a/one", package="cli"), line("a/two")])
        self.assertEqual(("pass", OLD), self.rows["a/one"])
        self.assertEqual(["a/one"], self.info["unanswered"])

    def test_a_project_removed_during_the_check_stays_removed(self):
        results = {"gone/one": "clone-failed", **{f"a/p{n}": "pass" for n in range(4)}}
        self.apply(results, "0.0.27", [line(f"a/p{n}") for n in range(4)])
        self.assertNotIn("gone/one", self.rows)
        self.assertNotIn("unanswered", self.info)

    def test_no_answer_keeps_the_old_result_until_there_is_one(self):
        results = {"a/one": "timed-out", **{f"a/p{n}": "pass" for n in range(4)}}
        self.assertIn("- a/one: timed out", self.apply(results, "0.0.27"))
        self.assertEqual(("pass", OLD), self.rows["a/one"])
        self.assertEqual(["a/one"], self.info["unanswered"])
        self.apply({**results, "a/one": "pass"}, unanswered=["a/one"])
        self.assertNotIn("unanswered", self.info)

    def test_results_that_dont_match_what_was_tried_are_refused(self):
        tried = [line("a/one"), line("a/two")]
        for results, words in (({"a/one": "pass"}, "no result for: a/two"), ({"a/one": "pass", "a/two": "pass", "x/y": "pass"}, "unexpected"),
                               ({"a/one": "pass", "a/two": "great"}, "unexpected"), ({"a/one": "timed-out", "a/two": "pass"}, "problem with the run")):
            with self.subTest(results=results), self.assertRaisesRegex(SystemExit, words):
                self.apply(results, tried=tried)


if __name__ == "__main__":
    sys.exit(unittest.main())
