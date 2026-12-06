import datetime as dt
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import daily
import history
import materials
import metadata
import publish
import reconstruct
import verify
from classification import load_rules
from native_work import GIB


FIRST = "2021-01-02"
LAST = "2021-01-07"
STAMP = "2021-01-09T05:00:00Z"
REPO = {"id": "10", "name": "fixture", "full_name": "example/fixture", "created_at": FIRST + "T01:00:00Z"}


class SourceVerificationTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = pathlib.Path(temporary.name)
        self.repository = self.workspace / "git" / REPO["id"]
        self.repository.mkdir(parents=True)
        self.git("init", "--initial-branch=main")
        self.git("config", "user.name", "Observatory fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("commit", "--allow-empty", "-m", "Root",
                 day=FIRST)
        self.base = self.git("rev-parse", "HEAD")
        source = self.repository / "material.txt"
        source.write_bytes(b"\xff\xfe" + "a\nб\n".encode("utf-16-le"))
        self.git("add", "material.txt")
        self.git("commit", "-m", "UTF-16 text", day="2021-01-03")
        self.git("switch", "-c", "side")
        (self.repository / "side.txt").write_bytes(b"side\n")
        self.git("add", "side.txt")
        self.git("commit", "-m", "Side work", day="2021-01-04")
        self.git("switch", "main")
        source.write_bytes(b"\xff\xfe" + "a\nя".encode("utf-16-le"))
        self.git("add", "material.txt")
        self.git("commit", "-m", "Change UTF-16 text", day="2021-01-05")
        self.git("merge", "--no-ff", "side", "-m", "Merge side", day="2021-01-06")
        self.head = history.HeadResolution(self.git("rev-parse", "HEAD"), 5, False, tree_oid=self.git("rev-parse", "HEAD^{tree}"))
        self.pin = {**REPO, "head_oid": self.head.head_oid, "tree_oid": self.head.tree_oid,
                    "total_commits": 5, "history_start": FIRST, "stock_start": FIRST}
        self.output = self.workspace / "candidate"
        source_root = self.workspace / "archive" / "observations"
        source_root.mkdir(parents=True)
        metadata.write(metadata.path_for(source_root), [])
        native = mock.Mock(return_value=self.repository, env={}, deadline=time.monotonic() + 30)
        with (mock.patch.object(history, "resolve_head", return_value=self.head),
              mock.patch.object(materials, "now", return_value=STAMP),
              reconstruct.staged_archive(source_root, self.output) as root):
            complete = reconstruct._reconstruct_repository(
                root, REPO, dt.date.fromisoformat(FIRST), dt.date.fromisoformat(LAST), set(reconstruct.FAMILIES),
                "fixture-key", load_rules(), GIB, None, native, reconstruct.Counter(), {},
            )
            self.assertTrue(complete)
        self.root = self.output / "observations"

    def git(self, *args, day=FIRST):
        return subprocess.check_output(
            ["git", "-C", str(self.repository), *args], stderr=subprocess.DEVNULL,
            env={**os.environ, "GIT_AUTHOR_DATE": day + "T12:00:00Z", "GIT_COMMITTER_DATE": day + "T12:00:00Z"},
        ).decode("ascii").strip()

    def check_scope(self, family, repository=None, **options):
        scope = {"repository_id": REPO["id"], "head_oid": self.head.head_oid, "family": family, "start": FIRST, "end": LAST}

        def git(*args, **kwargs):
            return verify._git(args, repo=repository or self.repository, **kwargs)

        return verify._verify_scope(self.root, scope, self.pin, git, daily.reconstruction_ranges(self.root),
                                    load_rules(), "full", self.workspace, {}, lambda _: None, **options)

    def test_verifies_census_stock_and_flow_with_a_merge_and_encoded_text(self):
        history_report, issues = self.check_scope("history")
        self.assertEqual(issues, [])
        self.assertEqual(history_report["commits_checked"], 5)
        stock_report, issues = self.check_scope("stock")
        self.assertEqual(issues, [])
        self.assertEqual(stock_report["stock_states_checked"], 4)
        self.assertEqual(stock_report["stock_transitions_checked"], 3)
        flow_report, issues = self.check_scope("flow")
        self.assertEqual(issues, [])
        self.assertEqual(flow_report["flow_operations_checked"], 4)

    def test_rejects_contract_valid_incorrect_text_quantity(self):
        day = "2021-01-05"
        rows = daily.read_day(self.root, day)
        for row in rows:
            if row["metric"] == "characters_added" and row["file_type"]:
                row["value"] = str(int(row["value"]) + 1)
        daily.write_day(self.root, day, rows)
        publish.validate_observations(self.root)
        _coverage, issues = self.check_scope("flow")
        self.assertTrue(any(issue["reason"] == "characters_added" and issue["date"] == day for issue in issues), issues)

    def test_verifies_existing_flow_and_stock_with_an_unhydrated_source(self):
        self.git("config", "uploadpack.allowFilter", "true")
        self.git("config", "uploadpack.allowAnySHA1InWant", "true")
        expected = {self.git("rev-parse", revision) for revision in
                    ("HEAD:material.txt", "HEAD~2:material.txt", "HEAD:side.txt")}
        for family in ("flow", "stock"):
            with self.subTest(family=family):
                partial = self.workspace / f"partial-{family}"
                subprocess.check_output(["git", "-c", "protocol.file.allow=always", "clone", "--bare",
                                         "--filter=blob:none", self.repository.as_uri(), str(partial)],
                                        stderr=subprocess.PIPE)
                acquired = set()

                def fetch_blobs(oids):
                    subprocess.check_output(["git", "-C", str(partial), "-c", "protocol.file.allow=always",
                                             "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--refetch",
                                             "--no-filter", "origin", *oids], stderr=subprocess.PIPE)
                    acquired.update(oids)

                _, missing = self.check_scope(family, partial)
                self.assertTrue(any(issue["reason"] == "missing_source_blob" for issue in missing), missing)
                _, issues = self.check_scope(family, partial, fetch_blobs=fetch_blobs)
                self.assertEqual(issues, [])
                self.assertEqual(acquired, expected)

    def test_git_uses_the_remaining_verification_budget(self):
        with self.assertRaisesRegex(verify.VerificationLimit, "verification_run_budget"):
            verify._git(("rev-parse", "HEAD"), repo=self.repository, deadline=time.monotonic() - 1)
