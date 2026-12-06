import contextlib
import datetime as dt
import io
import os
import pathlib
import subprocess
import tempfile
import time
import unittest
from unittest import mock

from test_materials import REPO

import analytics
import daily
import history
import materials
import metadata
import observatory
import publish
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

    def reconstruct(self, source, output, first, last, clock, *, key="fixture-key", budget=GIB, families=None):
        repo = {**REPO, "created_at": "2021-01-02T09:00:00Z"}
        head = history.HeadResolution(
            self.git("rev-parse", "HEAD"), int(self.git("rev-list", "--count", "HEAD")), False,
            tree_oid=self.git("rev-parse", "HEAD^{tree}"),
        )
        native = mock.Mock(return_value=self.repository, env={}, deadline=time.monotonic() + 30)
        with (mock.patch.object(history, "resolve_head", return_value=head),
              mock.patch.object(materials, "now", return_value=clock),
              reconstruct.staged_archive(source, output) as candidate):
            self.assertTrue(reconstruct._reconstruct_repository(
                candidate, repo, dt.date.fromisoformat(first), dt.date.fromisoformat(last),
                families or set(reconstruct.FAMILIES), key, load_rules(), budget, None, native,
                reconstruct.Counter(), daily.state_confirmations(candidate, source="reconstructed"),
            ))
        return output / "observations"

    def stock_text(self, root, day):
        block = daily.read_state_at(root, day, REPO["id"], source="reconstructed", confirmed=True)
        return next(row for row in block["stock_tree"][1] if row["metric"] == "coverage.stock_text")

    def stock_proof(self, root, day):
        return daily.reconstruction_range(daily.reconstruction_ranges(root), REPO["id"], "stock_tree", day)

    def test_workspace_reuses_pinned_objects_after_interrupted_measurement(self):
        first_oid = self.commit("main.txt", "a\n", "2021-01-02")
        first_tree = self.git("rev-parse", "HEAD^{tree}")
        source = self.archive.parent
        daily.write_day(self.archive, "2021-01-02", [daily.row("coverage.discovery", status="not_observed")])
        metadata.write(metadata.path_for(self.archive), [])
        subprocess.run(["git", "init", "-q", str(source)], check=True)
        git = ["git", "-C", str(source)]
        subprocess.run([*git, "add", "observations", "metadata"], check=True)
        subprocess.run([*git, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                        "commit", "-qm", "Observation base"], check=True)
        workspace = self.workspace / "protected"
        objects = workspace / "git" / REPO["id"]
        objects.parent.mkdir(parents=True, mode=0o700)
        workspace.chmod(0o700)
        subprocess.run(["git", "clone", "-q", "--bare", str(self.repository), str(objects)], check=True)
        head = history.HeadResolution(first_oid, 1, False, tree_oid=first_tree)
        repo = {**REPO, "name": REPO["full_name"].split("/")[1],
                "created_at": "2021-01-02T09:00:00Z", "visibility": "public"}
        arguments = [
            "--all", "--full-history", "--end", "2021-01-03", "--disk-reserve-gib", "1",
            "--workspace", str(workspace), "--output", str(self.output), "--data-root", str(self.archive),
        ]
        with (mock.patch.dict(os.environ, {"OBSERVATORY_TOKEN": "fixture",
                                           "OBSERVATORY_MEMBERSHIP_KEY": "fixture-key"}),
              mock.patch.object(reconstruct, "list_owned_repositories", return_value=("1", [repo])),
              mock.patch.object(history, "resolve_head", return_value=head) as resolve,
              mock.patch.object(reconstruct.NativeWork, "_fetch") as fetch,
              contextlib.redirect_stdout(io.StringIO())):
            self.assertEqual(reconstruct.main([*arguments, "--plan"]), 0)
            self.commit("main.txt", "new\n", "2021-01-03")
            with mock.patch.object(reconstruct, "_reconstruct_repository", return_value=False):
                self.assertEqual(reconstruct.main(arguments), 1)
            self.assertFalse(self.output.exists())
            self.assertEqual(reconstruct.main(arguments), 0)
            resolve.assert_called_once()
            fetch.assert_not_called()
        manifest = publish.read_reconstruction_manifest(self.output, repository=source)
        self.assertEqual({scope["head_oid"] for scope in manifest["scopes"]}, {first_oid})
        self.assertTrue((objects / "refs" / "observatory" / "pins" / first_oid).exists())
        self.assertFalse(any(row["metric"] == "commits" and row["value"] == "1"
                             for row in daily.read_day(self.output / "observations", "2021-01-03")))

    def test_graph_replacement_removes_superseded_stock_without_changing_later_coverage(self):
        self.commit("main.txt", "a\n", "2021-01-02")
        daily.write_day(self.archive, "2021-01-02", [daily.row("coverage.discovery", status="not_observed")])
        metadata.write(metadata.path_for(self.archive), [])
        original = self.reconstruct(self.archive, self.output, "2021-01-02", "2021-01-06", "2021-01-08T00:00:00Z")
        later = daily.read_state_at(original, "2021-01-05", REPO["id"], source="reconstructed", confirmed=True)
        self.git("switch", "--orphan", "rewound")
        self.commit("other.txt", "first\nsecond\n", "2021-01-04")
        result = self.reconstruct(original, self.workspace / "rewound", "2021-01-02", "2021-01-04", "2021-01-09T00:00:00Z")
        for day in ("2021-01-02", "2021-01-03"):
            self.assertEqual(daily.read_state_at(result, day, REPO["id"], source="reconstructed", confirmed=True), {})
        self.assertEqual(self.stock_text(result, "2021-01-04")["status"], "complete")
        preserved = daily.read_state_at(result, "2021-01-05", REPO["id"], source="reconstructed", confirmed=True)
        self.assertEqual({key: value[1] for key, value in preserved.items()},
                         {key: value[1] for key, value in later.items()})

    def test_intrinsic_coverage_limit_ends_work_without_converting_unknown_to_zero(self):
        family = "stock"
        stats = reconstruct.Counter()
        rows = [daily.row(metric, REPO["id"], status="complete") for metric in observatory.COVERAGE[family]]
        old = [row.copy() for row in rows]
        limited = next(row for row in rows if row["metric"] == "coverage.stock_text")
        limited.update(status="partial", reason="unsupported_encoding")
        reconstruct._count_limits(stats, family, rows, "limited_stock_trees")
        self.assertEqual(stats["stock_limit_unsupported_encoding"], 1)
        self.assertEqual(stats["pending_measurements"], 0)
        self.assertTrue(reconstruct._weaker_stock(rows, old, same_tree=True))
        self.assertFalse(reconstruct._weaker_stock(rows, old, same_tree=True, remeasure=True))
        limited["reason"] = "run_budget"
        reconstruct._count_limits(stats, family, rows, "limited_stock_trees")
        self.assertEqual(stats["pending_measurements"], 1)
        self.assertTrue(reconstruct._weaker_stock(rows, old, same_tree=True, remeasure=True))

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
        repoid = REPO["id"]
        self.archive.mkdir(parents=True)
        metadata.write(metadata.path_for(self.archive), [])
        self.commit("initial.txt", "first\n", "2021-01-02")

        first, last = "2021-01-02", "2021-04-04"
        original = self.reconstruct(self.archive, self.output, first, last, "2021-04-05T05:00:00Z")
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
        later = "2021-02-02"
        confirmation = daily.row("coverage.state_reconstructed", repoid, item="stock_tree", status="complete",
                                 observed_at="2021-04-04T05:00:00Z", time_basis="git_reconstruction")
        daily.write_day(original, later, [confirmation])
        self.commit("new.txt", "new\n", changed)
        repaired = self.reconstruct(original, self.workspace / "repaired", changed, changed, "2021-04-06T05:00:00Z")
        self.assertEqual(analytics.query(repaired, "commits", changed, repository_ids=[repoid]).exact, 1)
        for day, expected in (("2021-01-31", 1), (changed, 2), (later, 1), (last, 1)):
            result = analytics.query(repaired, "files_present", day, repository_ids=[repoid],
                                     snapshot_source="reconstructed")
            self.assertEqual((result.status, result.exact), ("complete", expected))
        self.assertEqual(analytics.query(repaired, "commits", later, repository_ids=[repoid]).exact, 0)
        self.assertIn(confirmation, daily.read_day(repaired, later))
        self.assertEqual(self.stock_text(repaired, later), self.stock_text(original, later))
        old_proof = self.stock_proof(original, changed)
        for day in ("2021-01-31", later):
            proof = self.stock_proof(repaired, day)
            self.assertEqual((proof["basis"], proof["observed_at"]), (old_proof["basis"], old_proof["observed_at"]))
        proof = self.stock_proof(repaired, changed)
        self.assertNotEqual(proof["basis"], old_proof["basis"])
        self.assertEqual(proof["observed_at"], "2021-04-06T05:00:00Z")

    def test_quality_is_compared_only_within_the_same_identified_tree(self):
        first, last = "2021-01-02", "2021-01-04"
        self.archive.mkdir(parents=True)
        metadata.write(metadata.path_for(self.archive), [])
        for path, content in (("a.txt", "abc\n"), ("b.txt", "xyz\n"), ("c.txt", "123\n")):
            self.commit(path, content, first)
        old_clock = "2021-01-05T01:00:00Z"
        original = self.reconstruct(self.archive, self.output, first, last, old_clock, budget=8, families={"stock"})
        old = self.stock_text(original, last)
        self.assertEqual((old["status"], old["value"], old["expected"]), ("partial", "2", "3"))
        proof = self.stock_proof(original, last)
        self.assertTrue(proof["basis"])

        weaker = self.reconstruct(original, self.workspace / "weaker", first, last,
                                  "2021-01-06T01:00:00Z", budget=4, families={"stock"})
        self.assertEqual(self.stock_text(weaker, last), old)
        self.assertEqual(self.stock_proof(weaker, last), proof)
        stronger = self.reconstruct(original, self.workspace / "stronger", first, last,
                                    "2021-01-06T01:00:00Z", budget=12, families={"stock"})
        self.assertEqual(self.stock_text(stronger, last)["status"], "complete")
        self.assertEqual(self.stock_proof(stronger, last)["observed_at"], "2021-01-06T01:00:00Z")

        self.commit("d.txt", "456\n", first)
        other = self.reconstruct(original, self.workspace / "other", first, last,
                                 "2021-01-07T01:00:00Z", budget=4, families={"stock"})
        control = self.stock_text(other, last)
        self.assertEqual((control["status"], control["value"], control["expected"]), ("partial", "1", "4"))
        self.assertNotEqual(self.stock_proof(other, last)["basis"], proof["basis"])

        rotated = self.reconstruct(original, self.workspace / "rotated", first, last,
                                   "2021-01-07T01:00:00Z", key="rotated", budget=4, families={"stock"})
        self.assertEqual(self.stock_text(rotated, last), old)
        self.assertEqual(self.stock_proof(rotated, last), proof)

        calendar = daily.read_day(original, last)
        daily.write_day(original, last, [{**row, "basis": ""} if row == proof else row for row in calendar])
        undated = self.reconstruct(original, self.workspace / "unknown", first, last,
                                   "2021-01-07T01:00:00Z", budget=4, families={"stock"})
        self.assertEqual(self.stock_text(undated, last), old)
        self.assertEqual(self.stock_proof(undated, last), {**proof, "basis": ""})

    def test_changed_tree_with_equal_measurements_updates_proof_without_new_body(self):
        first, changed, last = "2021-01-02", "2021-01-03", "2021-01-04"
        self.archive.mkdir(parents=True)
        metadata.write(metadata.path_for(self.archive), [])
        self.commit("file.txt", "one\n", first)
        original = self.reconstruct(self.archive, self.output, first, last, "2021-01-05T01:00:00Z", families={"stock"})
        (self.repository / "file.txt").write_text("two\n", encoding="utf-8")
        self.git("commit", "-am", "Rewrite fixture tree", "--amend", day=first)
        repaired = self.reconstruct(original, self.workspace / "repaired", changed, changed,
                                    "2021-01-06T01:00:00Z", families={"stock"})
        self.assertEqual(daily.state_dates(repaired, REPO["id"]), [first])
        self.assertNotEqual(self.stock_proof(repaired, changed)["basis"], self.stock_proof(original, changed)["basis"])
        self.assertEqual(self.stock_text(repaired, changed)["observed_at"], "2021-01-06T01:00:00Z")
        self.assertEqual(self.stock_text(repaired, last), self.stock_text(original, last))

    def test_staged_candidate_is_removed_after_error(self):
        self.archive.mkdir(parents=True)
        with self.assertRaisesRegex(RuntimeError, "fixture"):
            with reconstruct.staged_archive(self.archive, self.output):
                raise RuntimeError("fixture")
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
