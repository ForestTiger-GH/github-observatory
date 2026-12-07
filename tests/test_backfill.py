import contextlib
import datetime as dt
import io
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import analytics
import backfill
import classification
import daily
import history
import materials
import metadata
import publish
import reconstruct

FIRST = "2021-01-02"
CHANGE = "2021-01-04"
LAST = "2021-01-18"
STAMP = "2021-01-19T00:00:00Z"
SOURCE = {
    "id": "17", "name": "source", "full_name": "Example/source", "default_branch": "main",
    "created_at": FIRST + "T01:00:00Z", "visibility": "private",
}


def git(repository, *args, day=FIRST):
    date = day + "T12:00:00Z"
    env = {**os.environ, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
    return subprocess.run(
        ["git", "-C", str(repository), *args], env=env, check=True, capture_output=True, text=True,
    ).stdout.strip()


class HistoricalBackfillTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        directory = pathlib.Path(temporary.name)
        self.checkout = directory / "observatory"
        self.remote = directory / "observatory.git"
        self.source = directory / "source"
        self.workspace = directory / "protected"
        for repository in (self.checkout, self.remote, self.source):
            repository.mkdir()
        for repository in (self.checkout, self.source):
            git(repository, "init", "-b", "main")
            git(repository, "config", "user.email", "observatory-fixture@example.invalid")
            git(repository, "config", "user.name", "Observatory fixture")
            git(repository, "config", "core.autocrlf", "false")
        git(self.remote, "init", "--bare", "-b", "main")
        git(self.checkout, "remote", "add", "origin", str(self.remote))

        self.archive = self.checkout / "observations"
        self.traffic = [
            daily.row("coverage.traffic_views", SOURCE["id"], status="complete", observed_at=STAMP),
            daily.row("views", SOURCE["id"], value=4),
            daily.row("unique_views", SOURCE["id"], value=2),
        ]
        daily.write_day(self.archive, LAST, self.traffic)
        metadata.write(metadata.path_for(self.archive), [])
        rules = self.checkout / "classification"
        rules.mkdir()
        for name in classification.MEASUREMENT_RULE_FILES:
            shutil.copyfile(classification.RULES_ROOT / name, rules / name)
        git(self.checkout, "add", "-A")
        git(self.checkout, "commit", "-m", "Seed Observatory")
        git(self.checkout, "push", "origin", "main")
        self.base = git(self.checkout, "rev-parse", "HEAD")

        self.change_source(b"first\n", FIRST)
        self.change_source(b"first\nsecond\n", CHANGE)

    def change_source(self, payload, day, *, amend=False):
        (self.source / "material.txt").write_bytes(payload)
        git(self.source, "add", "material.txt")
        if amend:
            git(self.source, "commit", "--amend", "--no-edit", day=day)
        else:
            git(self.source, "commit", "-m", "Source change", day=day)

    def acquire(self, repository, client, native, **kwargs):
        self.assertEqual(repository["id"], SOURCE["id"])
        target = native.root / SOURCE["id"]
        if not target.is_dir():
            subprocess.run(
                ["git", "clone", "--bare", "--quiet", str(self.source), str(target)],
                check=True, capture_output=True,
            )
        oid = git(target, "rev-parse", "HEAD")
        resolved = history.HeadResolution(
            oid, int(git(target, "rev-list", "--count", oid)), False,
            tree_oid=git(target, "rev-parse", oid + "^{tree}"),
        )
        return resolved, reconstruct._pinned_nodes(materials.GitObjects(target, {}), resolved), target

    def run_backfill(self, *, publish_package=None):
        real_publish = publish_package or publish.publish_reconstruction
        self.workspace.mkdir(mode=0o700, exist_ok=True)
        with (
            mock.patch.object(backfill, "BATCH_DAYS", 7),
            mock.patch.object(backfill, "list_owned_repositories", return_value=("1", [SOURCE])),
            mock.patch.object(reconstruct, "_acquire_pin", side_effect=self.acquire),
            mock.patch.object(reconstruct.observatory, "latest_closed_utc_date", return_value=dt.date.fromisoformat(LAST)),
            mock.patch.object(publish, "publish_reconstruction", wraps=real_publish) as publication,
            mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "false", "OBSERVATORY_PUBLISH_TOKEN": ""}),
            contextlib.redirect_stdout(io.StringIO()) as summary,
            contextlib.redirect_stderr(io.StringIO()),
        ):
            result = backfill.run(
                self.checkout, self.workspace, "Example", "source-token", "membership-key",
                deadline=time.monotonic() + 60,
            )
        self.assertNotIn(git(self.source, "rev-parse", "HEAD"), summary.getvalue())
        return result, publication.call_count

    def remote_head(self):
        return git(self.remote, "rev-parse", "refs/heads/main")

    def exact(self, metric, day, **options):
        result = analytics.query(self.archive, metric, day, repository_ids=[SOURCE["id"]], **options)
        self.assertEqual(result.status, "complete")
        return result.exact

    def test_publishes_verified_chunks_and_skips_days_after_restart(self):
        (status, _), packages = self.run_backfill()
        self.assertEqual(status, "complete")
        self.assertGreaterEqual(packages, 2)
        measured = self.remote_head()
        self.assertNotEqual(measured, self.base)
        self.assertEqual(git(self.checkout, "rev-parse", "HEAD"), measured)
        self.assertEqual(self.exact("commits", CHANGE), 1)
        self.assertEqual(self.exact("commits", LAST), 0)
        self.assertEqual(self.exact("lines_added", CHANGE, channel="non_merge"), 1)
        self.assertEqual(self.exact("text_lines_present", LAST, snapshot_source="reconstructed"), 2)
        self.assertEqual(self.exact("views", LAST), 4)

        shutil.rmtree(self.workspace, ignore_errors=True)
        (status, _), packages = self.run_backfill()
        self.assertEqual(status, "complete")
        self.assertEqual(packages, 0)
        self.assertEqual(self.remote_head(), measured)

    def test_reopens_scope_after_same_count_source_rewrite(self):
        self.run_backfill()
        previous = self.remote_head()
        shutil.rmtree(self.workspace, ignore_errors=True)
        self.change_source(b"first\nsecond\nthird\n", CHANGE, amend=True)

        _result, packages = self.run_backfill()
        self.assertGreaterEqual(packages, 1)
        self.assertNotEqual(self.remote_head(), previous)
        self.assertEqual(self.exact("commits", CHANGE), 1)
        self.assertEqual(self.exact("lines_added", CHANGE, channel="non_merge"), 2)
        self.assertEqual(self.exact("text_lines_present", LAST, snapshot_source="reconstructed"), 3)

    def test_intrinsic_coverage_limit_remains_settled_after_restart(self):
        self.change_source(b"\xff\xfeA", CHANGE, amend=True)
        self.run_backfill()
        published = self.remote_head()
        self.assertNotEqual(published, self.base)
        self.assertTrue(any(
            row["metric"] == "coverage.flow_text_inserted" and row["reason"] == "unsupported_encoding"
            for row in daily.read_day(self.archive, CHANGE)
        ))
        stock = daily.read_state_at(self.archive, LAST, SOURCE["id"], source="reconstructed", confirmed=True)
        self.assertTrue(any(row["metric"] == "coverage.stock_text" and row["reason"] == "unsupported_encoding"
                            for row in stock["stock_tree"][1]))

        shutil.rmtree(self.workspace, ignore_errors=True)
        _result, packages = self.run_backfill()
        self.assertEqual(packages, 0)
        self.assertEqual(self.remote_head(), published)

    def test_published_package_survives_later_publication_failure(self):
        original_publish = publish.publish_reconstruction
        published = []
        attempted = []

        def publish_only_first(*args, **kwargs):
            attempted.append(True)
            if published:
                raise publish.PublicationError("fixture_publication_failure")
            outcome = original_publish(*args, **kwargs)
            published.append(outcome.commit)
            return outcome

        with self.assertRaisesRegex(publish.PublicationError, "fixture_publication_failure"):
            self.run_backfill(publish_package=publish_only_first)
        self.assertEqual(len(attempted), 2)
        self.assertEqual(self.remote_head(), published[0])
        self.assertNotEqual(published[0], self.base)

        shutil.rmtree(self.workspace, ignore_errors=True)
        _result, packages = self.run_backfill()
        self.assertGreaterEqual(packages, 1)
        self.assertEqual(git(self.remote, "merge-base", self.remote_head(), published[0]), published[0])
        self.assertEqual(self.exact("text_lines_present", LAST, snapshot_source="reconstructed"), 2)

    def test_remote_admission_is_counted_even_if_local_synchronization_fails(self):
        diagnostics = backfill.Diagnostics(self.checkout)
        real_git = publish._git

        def fail_local_merge(arguments, repository, **kwargs):
            if arguments[:2] == ["merge", "--ff-only"] and repository == self.checkout:
                raise publish.PublicationError("git_merge_failed")
            return real_git(arguments, repository, **kwargs)

        with (mock.patch.object(backfill, "Diagnostics", return_value=diagnostics),
              mock.patch.object(publish, "_git", side_effect=fail_local_merge)):
            with self.assertRaisesRegex(publish.PublicationError, "git_merge_failed") as failure:
                self.run_backfill()
        self.assertEqual(diagnostics.totals["published_intervals"], 1)
        self.assertGreater(diagnostics.totals["verified_scope_days"], 0)
        self.assertNotEqual(self.remote_head(), self.base)
        self.assertEqual(failure.exception._backfill_stage[0], "synchronization")

    def test_retryable_day_keeps_neighboring_work_and_census(self):
        measure = reconstruct._reconstruct_repository
        missed = dt.date.fromisoformat(CHANGE)

        def measure_except_flow_day(root, repo, first, last, families, key, classifier, max_content,
                                    client, native, stats, confirmations, **options):
            if families == {"flow"} and first <= missed <= last:
                stats["pending_measurements"] += 1
                return True
            return measure(root, repo, first, last, families, key, classifier, max_content,
                           client, native, stats, confirmations, **options)

        with mock.patch.object(reconstruct, "_reconstruct_repository", side_effect=measure_except_flow_day):
            (status, totals), packages = self.run_backfill()
        self.assertEqual(status, "pending")
        self.assertEqual(totals["measurement_pending"], 1)
        self.assertGreater(packages, 1)
        self.assertEqual(self.exact("lines_added", FIRST, channel="non_merge"), 1)
        self.assertEqual(self.exact("commits", CHANGE), 1)
        self.assertEqual(analytics.query(self.archive, "lines_added", CHANGE, repository_ids=[SOURCE["id"]],
                                         channel="non_merge").status, "not_observed")
        self.assertEqual(self.exact("lines_added", LAST, channel="non_merge"), 0)
        self.assertEqual(self.exact("text_lines_present", LAST, snapshot_source="reconstructed"), 2)

        shutil.rmtree(self.workspace, ignore_errors=True)
        (status, _), packages = self.run_backfill()
        self.assertEqual(status, "complete")
        self.assertEqual(packages, 1)
        self.assertEqual(self.exact("lines_added", CHANGE, channel="non_merge"), 1)


if __name__ == "__main__":
    unittest.main()
