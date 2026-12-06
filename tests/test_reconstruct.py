import datetime as dt
import os
import pathlib
import subprocess
import tempfile
import time
import unittest
from types import SimpleNamespace
from unittest import mock

from test_materials import REPO

import analytics
import daily
import history
import materials
import metadata
import reconstruct
from classification import load_rules
from native_work import GIB


class ReconstructionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workspace = pathlib.Path(directory.name)
        self.repository = self.workspace / "local-source"
        self.repository.mkdir()
        self.git("init", "--initial-branch=main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Observatory fixture")
        self.archive = self.workspace / "source" / "observations"
        self.output = self.workspace / "candidate"

    def git(self, *args, day="2021-01-02"):
        return subprocess.check_output(
            ["git", "-C", str(self.repository), *args],
            env={**os.environ, "GIT_AUTHOR_DATE": day + "T12:00:00Z", "GIT_COMMITTER_DATE": day + "T12:00:00Z"},
            stderr=subprocess.DEVNULL,
        ).decode().strip()

    def commit(self, path, text, day):
        target = self.repository / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self.git("add", path)
        self.git("commit", "-m", "Fixture change", day=day)
        return self.git("rev-parse", "HEAD")

    def index(self, root, day):
        return {daily.row_key(row): row for row in daily.read_day(root, day)}

    def test_distinguishes_merged_activity_from_first_parent_states(self):
        root_commit = self.commit("main.txt", "a\n", "2021-01-02")
        self.git("switch", "-c", "side")
        self.commit("side.txt", "side\n", "2021-01-03")
        self.git("switch", "main")
        self.commit("main.txt", "a\nb\n", "2021-01-04")
        self.git("merge", "--no-ff", "side", "-m", "Fixture merge", day="2021-01-05")
        tip = self.git("rev-parse", "HEAD")
        tree = self.git("rev-parse", "HEAD^{tree}")
        head = history.HeadResolution(tip, 4, False, tree_oid=tree)
        native = mock.Mock(return_value=self.repository)
        native.env = {}
        native.deadline = time.monotonic() + 30
        source_day = "2021-01-04"
        old_traffic = [
            daily.row("coverage.traffic_views", REPO["id"], status="complete", observed_at="2021-01-05T05:00:00Z"),
            daily.row("views", REPO["id"], value=9, status="complete", observed_at="2021-01-05T05:00:00Z"),
            daily.row("unique_views", REPO["id"], value=3, status="complete", observed_at="2021-01-05T05:00:00Z"),
        ]
        daily.write_day(self.archive, source_day, old_traffic)
        metadata.write(metadata.path_for(self.archive), [])
        observed = [
            daily.row("coverage.stock_reachable", REPO["id"], status="complete", observed_at="2021-01-05T05:00:00Z"),
            daily.row("reachable_commits", REPO["id"], value=2, status="complete", observed_at="2021-01-05T05:00:00Z"),
        ]
        daily.merge_state(self.archive, source_day, observed)
        original = daily.day_path(self.archive, source_day).read_bytes()

        fixed_clock = "2021-01-08T01:00:00Z"
        with (mock.patch.object(history, "resolve_head", return_value=head),
              mock.patch.object(materials, "now", return_value=fixed_clock),
              reconstruct.staged_archive(self.archive, self.output) as candidate):
            self.assertTrue(reconstruct._reconstruct_repository(
                candidate, {**REPO, "created_at": "2021-01-02T09:00:00Z"},
                dt.date(2021, 1, 2), dt.date(2021, 1, 6), set(reconstruct.FAMILIES),
                "fixture-key", load_rules(), GIB, None, native, reconstruct.Counter(), {},
            ))
        native.assert_called_once_with(mock.ANY, tip)

        output = self.output / "observations"
        self.assertEqual(daily.day_path(self.archive, source_day).read_bytes(), original)
        self.assertEqual(daily.family_rows(daily.read_day(output, source_day), REPO["id"], "views"),
                         sorted(old_traffic, key=daily.row_key))
        side_day = self.index(output, "2021-01-03")
        key = daily.row_key(daily.row("commits", REPO["id"], channel="non_merge"))
        self.assertEqual(side_day[key]["value"], "1")
        merge_day = self.index(output, "2021-01-05")
        key = daily.row_key(daily.row("commits", REPO["id"], channel="merge_first_parent"))
        self.assertEqual(merge_day[key]["value"], "1")
        self.assertTrue(any(row["metric"] == "files_added" and row["channel"] == "merge_first_parent"
                            for row in merge_day.values()))
        side_state = daily.read_state_at(output, "2021-01-03", REPO["id"], source="reconstructed", confirmed=True)
        self.assertEqual(side_state["stock_tree"][0], "2021-01-02")
        self.assertEqual(side_state["stock_reachable"][0], "2021-01-02")
        last_state = daily.read_state_at(output, "2021-01-06", REPO["id"], source="reconstructed", confirmed=True)
        counts = {row["metric"]: row for row in last_state["stock_reachable"][1]}
        self.assertEqual(counts["reachable_commits"]["value"], "4")
        self.assertEqual(counts["reachable_commits"]["time_basis"], "git_reconstruction")
        stock = last_state["stock_tree"][1]
        self.assertEqual(sum(int(row["value"]) for row in stock if row["metric"] == "text_lines_present"), 3)
        self.assertEqual(daily.read_state_at(output, source_day, REPO["id"], confirmed=True)["stock_reachable"][1],
                         sorted(observed, key=daily.row_key))
        self.assertNotIn(root_commit.encode(), b"".join(file.read_bytes() for file in output.rglob("*.csv")))

        repeated = self.workspace / "repeated"
        with (mock.patch.object(history, "resolve_head", return_value=head),
              mock.patch.object(materials, "now", return_value=fixed_clock),
              reconstruct.staged_archive(output, repeated) as candidate):
            confirmations = daily.state_confirmations(candidate, source="reconstructed")
            self.assertTrue(reconstruct._reconstruct_repository(
                candidate, {**REPO, "created_at": "2021-01-02T09:00:00Z"},
                dt.date(2021, 1, 2), dt.date(2021, 1, 6), set(reconstruct.FAMILIES),
                "fixture-key", load_rules(), 1, None, native, reconstruct.Counter(), confirmations,
            ))
        repeated_root = repeated / "observations"
        self.assertEqual(
            {path.relative_to(output): path.read_bytes() for path in output.rglob("*.csv")},
            {path.relative_to(repeated_root): path.read_bytes() for path in repeated_root.rglob("*.csv")},
        )

    def test_first_parent_selection_uses_graph_order_when_dates_are_skewed(self):
        first = self.commit("file.txt", "before\n", "2021-01-04")
        last = self.commit("file.txt", "after\n", "2021-01-02")
        native = materials.GitObjects(self.repository, {})
        nodes = history._native_nodes(native, last, all_parents=True)
        self.assertEqual(reconstruct.first_parent_states(nodes, last),
                         [("2021-01-02", next(node for node in nodes if node["oid"] == last), 2)])
        self.assertEqual(next(node for node in nodes if node["oid"] == last)["parents"], [first])

    def test_intervals_cover_empty_days_and_preserve_unedited_state_after_a_repair(self):
        repo = {**REPO, "created_at": "2021-01-02T09:00:00Z"}
        repoid = repo["id"]
        self.archive.mkdir(parents=True)
        metadata.write(metadata.path_for(self.archive), [])
        self.commit("initial.txt", "first\n", "2021-01-02")

        def reconstruct_candidate(source, output, first, last, clock):
            native = SimpleNamespace(env={}, deadline=time.monotonic() + 30)
            head = history.HeadResolution(
                self.git("rev-parse", "HEAD"), int(self.git("rev-list", "--count", "HEAD")), False,
                tree_oid=self.git("rev-parse", "HEAD^{tree}"),
            )
            with (mock.patch.object(history, "resolve_head", return_value=head),
                  mock.patch.object(materials, "now", return_value=clock),
                  reconstruct.staged_archive(source, output) as candidate):
                self.assertTrue(reconstruct._reconstruct_repository(
                    candidate, repo, dt.date.fromisoformat(first), dt.date.fromisoformat(last),
                    set(reconstruct.FAMILIES), "fixture-key", load_rules(), GIB, None,
                    mock.Mock(return_value=self.repository, env=native.env, deadline=native.deadline),
                    reconstruct.Counter(), {},
                ))
            return output / "observations"

        first, last = "2021-01-02", "2021-04-04"
        original = reconstruct_candidate(self.archive, self.output, first, last, "2021-04-05T05:00:00Z")
        self.assertEqual(daily.list_days(original), [first, last])
        self.assertEqual(daily.state_dates(original, repoid), [first])
        self.assertFalse(daily.read_day(original, "2021-02-01"))
        self.assertEqual(analytics.query(original, "commits", "2021-02-01", repository_ids=[repoid]).exact, 0)
        self.assertEqual(analytics.query(original, "files_added", "2021-02-01", repository_ids=[repoid],
                                         channel="non_merge").exact, 0)
        self.assertEqual(analytics.query(original, "commits", "2021-02-01", repository_ids=[repoid],
                                         history_after="2021-04-06T00:00:00Z").status, "not_observed")
        self.assertEqual(analytics.query(original, "commits", "2021-02-01").status, "not_observed")

        changed = "2021-02-01"
        self.commit("new.txt", "new\n", changed)
        repaired = reconstruct_candidate(original, self.workspace / "repaired", changed, changed, "2021-04-06T05:00:00Z")
        self.assertEqual(analytics.query(repaired, "commits", changed, repository_ids=[repoid]).exact, 1)
        for day, expected in (("2021-01-31", 1), (changed, 2), ("2021-02-02", 1), (last, 1)):
            result = analytics.query(repaired, "files_present", day, repository_ids=[repoid],
                                     snapshot_source="reconstructed")
            self.assertEqual((result.status, result.exact), ("complete", expected))
        self.assertEqual(analytics.query(repaired, "commits", "2021-02-02", repository_ids=[repoid]).exact, 0)

    def test_staged_candidate_is_removed_after_error(self):
        self.archive.mkdir(parents=True)
        with self.assertRaisesRegex(RuntimeError, "fixture"):
            with reconstruct.staged_archive(self.archive, self.output):
                raise RuntimeError("fixture")
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
