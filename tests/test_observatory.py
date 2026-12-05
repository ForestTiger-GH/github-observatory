import argparse
import datetime as dt
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from sys import path
from unittest import mock

path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import daily
import materials
import metadata
from github_api import GitHubAPIError, GitHubResponse
from observatory import run_collection

STAMP = "2026-12-02T03:00:00Z"
INSTANT = dt.datetime.fromisoformat(STAMP)
TARGET = "2026-12-01"
REPO = {"id": 1, "name": "demo", "full_name": "example/demo", "owner": {"login": "example", "id": 77},
        "visibility": "private", "archived": False, "fork": False, "created_at": "2026-11-25T00:00:00Z",
        "size": 1, "stargazers_count": 0, "forks_count": 0, "subscribers_count": 0}


class FakeClient:
    token = "fixture-credential"

    def __init__(self, *, repos=None, errors=(), nodes=(), bad_last_bucket=False):
        self.repos = [REPO.copy()] if repos is None else repos
        self.errors = set(errors)
        self.nodes = list(nodes)
        self.bad_last_bucket = bad_last_bucket
        self.calls = []
        self.last_response = None
        self.request_count = 0

    def _seen(self, source):
        self.calls.append(source)
        self.request_count += 1
        if source in self.errors:
            raise GitHubAPIError(403, "permission_denied")

    def _response(self, value):
        self.last_response = GitHubResponse(value, {}, 200, STAMP, STAMP)
        return self.last_response

    def get_paginated(self, *args, **kwargs):
        self._seen("discovery")
        return [repo.copy() for repo in self.repos]

    def graphql(self, query, variables):
        repo = next(repo for repo in self.repos if repo["name"] == variables.get("name"))
        identity = {"databaseId": repo["id"]}
        if "defaultBranchRef" in query:
            self._seen("head")
            target = {**self.nodes[0], "history": {"totalCount": len(self.nodes)}} if self.nodes else None
            repository = {**identity, "isEmpty": not self.nodes, "defaultBranchRef": {"target": target} if target else None}
        elif "history(first: 100" in query:
            self._seen("graph")
            listing = {"totalCount": len(self.nodes), "nodes": self.nodes, "pageInfo": {"hasNextPage": False, "endCursor": None}}
            repository = {**identity, "object": {"oid": variables["oid"], "history": listing}}
        elif "...on Blob" in query:
            self._seen("blob_metadata")
            repository = {"b" + key[1:]: {"oid": oid, "byteSize": 12, "isBinary": False}
                          for key, oid in variables.items() if key.startswith("o") and key != "owner"}
        else:
            raise AssertionError("Unexpected GraphQL path")
        return self._response({"repository": repository}).data

    def get(self, request_path, params=None):
        if request_path == "/user":
            self._seen("account")
            return self._response({"login": "example", "id": 77})
        if "/git/trees/" in request_path:
            self._seen("tree")
            return self._response({"sha": request_path.rsplit("/", 1)[1], "truncated": False, "tree": [
                {"path": "src/a.py", "type": "blob", "mode": "100644", "sha": "b" * 40, "size": 12}]})
        if "/git/blobs/" in request_path:
            self._seen("blob")
            raise GitHubAPIError(404, "not_found")
        if "/commits/" in request_path:
            self._seen("diff")
            oid = request_path.rsplit("/", 1)[1]
            source = next(node for node in self.nodes if node["oid"] == oid)
            parents = [{"sha": parent["oid"]} for parent in source["parents"]["nodes"]]
            return self._response({"sha": oid, "parents": parents, "files": [
                {"filename": "src/a.py", "status": "added", "additions": 1, "deletions": 0, "changes": 1, "patch": "@@ -0,0 +1 @@\n+print('ok')"}]})
        if request_path.endswith("/languages"):
            self._seen("languages")
            return self._response({"Python": 12})
        if "/traffic/popular/" in request_path:
            family = request_path.rsplit("/", 1)[1]
            self._seen(family)
            return self._response([{"referrer": "github.com", "count": 2, "uniques": 1}] if family == "referrers" else [
                {"path": "/example/demo", "title": "Overview", "count": 1, "uniques": 1}])
        if "/traffic/" in request_path:
            family = request_path.rsplit("/", 1)[1]
            self._seen(family)
            entries = [{"timestamp": TARGET + "T00:00:00Z", "count": 2 if family == "views" else 0,
                        "uniques": 1 if family == "views" else 0}]
            if family == "views":
                entries.append({"timestamp": "2026-12-02T00:00:00Z", "count": 3, "uniques": 1})
                if self.bad_last_bucket:
                    entries.append({"timestamp": "2026-11-30T00:00:00Z", "count": -1, "uniques": 1})
            return self._response({family: entries})
        self._seen("metadata")
        return self._response(next(repo.copy() for repo in self.repos if request_path == "/repos/" + repo["full_name"]))


def commit(day=TARGET, letter="a", parent=None):
    return {"oid": letter * 40, "tree": {"oid": chr(ord(letter) + 10) * 40},
            "committedDate": day + "T10:00:00Z", "changedFilesIfAvailable": 1,
            "parents": {"totalCount": int(parent is not None), "nodes": [parent] if parent else []}}


def find(rows, metric, **key):
    candidates = [row for row in rows if row["metric"] == metric
                  and all(row[name] == value for name, value in key.items())]
    if len(candidates) != 1:
        raise AssertionError(f"Expected a single {metric} row for {key}, found {len(candidates)}")
    return candidates[0]


class CollectionContracts(unittest.TestCase):
    def args(self, directory, **overrides):
        fields = dict(data_root=Path(directory) / "observations", state_root=None, owner="example",
                      start=None, end=None, max_days=30, max_requests=100, timeout_seconds=30, git_profile="never")
        fields.update(overrides)
        return argparse.Namespace(**fields)

    def run_fixed(self, mode, args, client, instant=INSTANT):
        with mock.patch("observatory.utc_now", return_value=instant):
            return run_collection(mode, args, client, instant)

    def test_confirmed_empty_portfolio_and_source_unavailable_are_distinct(self):
        fixtures = ((FakeClient(repos=[]), 0, "complete", "0"),
                    (FakeClient(errors=("discovery",)), 3, "unavailable", ""))
        for client, expected_exit, status, seen in fixtures:
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                args = self.args(directory)
                self.assertEqual(self.run_fixed("collect", args, client), expected_exit)
                rows = daily.read_day(args.data_root, TARGET)
                day = find(rows, "coverage.discovery")
                self.assertEqual((day["status"], day["value"]), (status, seen))
                self.assertFalse(any(row["repository_id"] for row in rows))

    def test_empty_repository_admits_exact_zero_without_native_acquisition(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, git_profile="always")
            with mock.patch("observatory.NativeWork.__call__", side_effect=AssertionError("empty native acquisition")):
                self.assertEqual(self.run_fixed("collect", args, FakeClient()), 0)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "coverage.history")["value"], "0")
            self.assertEqual(find(rows, "coverage.stock_files_detail")["value"], "0")
            self.assertEqual(find(rows, "coverage.stock_bytes")["value"], "0")
            self.assertEqual(find(rows, "coverage.flow_operations", channel="non_merge")["value"], "0")
            self.assertEqual(find(rows, "coverage.traffic_paths")["status"], "not_applicable")
            self.assertEqual(find(rows, "repository_present")["value"], "1")
            self.assertEqual(find(rows, "clones")["value"], "0")
            self.assertEqual(find(rows, "unique_clones")["value"], "0")
            self.assertFalse(daily.day_path(args.data_root, "2026-12-02").exists())
            self.assertNotIn("schema_version", rows[0])
            self.assertEqual(metadata.read(metadata.path_for(args.data_root))[0]["visibility"], "private")

    def test_late_start_freezes_closed_target_but_not_acquisition_clock(self):
        with tempfile.TemporaryDirectory() as directory:
            late = dt.datetime.fromisoformat("2026-12-02T18:45:00Z")
            client = FakeClient()
            client._response = lambda value: GitHubResponse(value, {}, 200, late.isoformat(), late.isoformat())
            args = self.args(directory)
            self.assertEqual(self.run_fixed("collect", args, client, late), 0)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "coverage.history")["observed_at"], "2026-12-02T18:45:00Z")
            self.assertEqual(find(rows, "coverage.traffic_views")["observed_at"], "2026-12-02T18:45:00Z")
            self.assertFalse(daily.day_path(args.data_root, "2026-12-02").exists())

    def test_public_top_lists_use_paired_counts_and_verified_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            client = FakeClient(repos=[{**REPO, "visibility": "public"}])
            self.assertEqual(self.run_fixed("collect", args, client), 0)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "path_views")["item"], "/example/demo")
            self.assertEqual(find(rows, "referrer_rank")["value"], "1")
            self.assertEqual(client.calls.count("metadata"), 5)
            for family in ("paths", "referrers"):
                index = client.calls.index(family)
                self.assertEqual(client.calls[index - 1:index + 2], ["metadata", family, "metadata"])
            self.assertNotIn("traffic_title", rows[0])

    def test_slug_replaced_during_slug_based_reads_rejects_pending_families(self):
        class ReplacedRepo(FakeClient):
            def get(self, request_path, params=None):
                response = super().get(request_path, params)
                if request_path == "/repos/example/demo" and self.calls.count("metadata") == 2:
                    return self._response({**response.data, "id": 9})
                return response

        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            client = ReplacedRepo(repos=[{**REPO, "visibility": "public"}])
            self.assertEqual(self.run_fixed("collect", args, client), 1)
            rows = daily.read_day(args.data_root, TARGET)
            for family in ("coverage.traffic_views", "coverage.traffic_paths", "coverage.github_languages"):
                self.assertEqual(find(rows, family)["status"], "unavailable")
            self.assertEqual(find(rows, "stars")["value"], "0")

    def test_invalid_last_traffic_bucket_preserves_earlier_observations(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(self.run_fixed("collect", args, FakeClient()), 0)
            self.assertEqual(self.run_fixed("collect", args, FakeClient(bad_last_bucket=True)), 1)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "coverage.traffic_views")["status"], "complete")
            self.assertEqual(find(rows, "views")["value"], "2")
            self.assertEqual(find(rows, "clones")["value"], "0")

    def test_backfill_is_bounded_and_does_not_create_snapshot_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            date = "2026-09-10"
            args = self.args(directory, start=date, end=date)
            self.assertEqual(self.run_fixed("backfill", args, FakeClient()), 0)
            self.assertFalse(metadata.path_for(args.data_root).exists())
            self.assertEqual(daily.list_days(args.data_root), [date])
            rows = daily.read_day(args.data_root, date)
            self.assertEqual(find(rows, "coverage.discovery")["status"], "not_observed")
            self.assertFalse(any(row["metric"].startswith(("coverage.stock", "coverage.github_")) for row in rows))

    def test_same_count_rewrite_retracts_material_when_replay_is_unavailable(self):
        from metrics import MATERIAL_AXES
        from observatory import COVERAGE
        from classification import load_rules

        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, start=TARGET, end=TARGET, state_root=Path(directory) / "state")
            base = "e" * 40
            observed_tree = "d" * 40
            accepted = {}
            original = materials.collect_flow

            def measured(client, repo, nodes, context):
                if not nodes:
                    return original(client, repo, nodes, context)
                dims = load_rules().classify("src/a.py", "1", content=b"x\n")
                row = {**{axis: dims[axis] for axis in MATERIAL_AXES}, "files_added": 1,
                       "statuses": {"files_added": "complete"}}
                fields = {"coverage": {metric: {"status": "complete", "value": 1} for metric in COVERAGE["flow"]},
                          "statuses": {"unique_changed_paths": "complete"}, "unique_changed_paths": 1}
                return fields, [row]

            def acknowledge(_root, repoid, checkpoint, _publication):
                accepted[repoid] = {**checkpoint, "published_commit": base, "observation_tree": observed_tree}

            with (mock.patch.dict(os.environ, {"OBSERVATORY_MEMBERSHIP_KEY": "protected test key"}),
                  mock.patch("observatory.capture_base", return_value=base),
                  mock.patch("observatory.observation_tree", return_value=observed_tree),
                  mock.patch("observatory.write_manifest"),
                  mock.patch("observatory.state.stage_checkpoint", side_effect=acknowledge),
                  mock.patch("observatory.state.load_checkpoint", side_effect=lambda _, rid: accepted.get(rid))):
                with mock.patch("observatory.materials.collect_flow", side_effect=measured):
                    self.assertEqual(self.run_fixed("backfill", args, FakeClient(nodes=[commit()])), 0)
                rows = daily.read_day(args.data_root, TARGET)
                self.assertEqual(find(rows, "files_added")["value"], "1")
                original_basis = find(rows, "coverage.history_channel", channel="non_merge")["basis"]
                prior_checkpoint = dict(accepted["1"])
                previous_content = daily.day_path(args.data_root, TARGET).read_bytes()
                warm_source = FakeClient(nodes=[commit()])
                warm_source.token = "rotated-fixture-credential"
                with mock.patch("observatory.capture_base", return_value="c" * 40):
                    self.assertEqual(self.run_fixed("backfill", args, warm_source), 0)
                self.assertNotIn("graph", warm_source.calls)
                self.assertEqual(daily.day_path(args.data_root, TARGET).read_bytes(), previous_content)

                with mock.patch("observatory.observation_tree", return_value="f" * 40):
                    prior_bytes = daily.day_path(args.data_root, TARGET).read_bytes()
                    self.run_fixed("backfill", args, FakeClient(nodes=[commit(letter="b")]))
                    self.assertEqual(daily.day_path(args.data_root, TARGET).read_bytes(), prior_bytes)

                # Restore the actual previously accepted proof and show that the same-count rewrite retracts it.
                with mock.patch("observatory.state.load_checkpoint", return_value=prior_checkpoint):
                    self.assertEqual(self.run_fixed("backfill", args, FakeClient(nodes=[commit(letter="b")])), 1)
                rows = daily.read_day(args.data_root, TARGET)
                self.assertEqual(find(rows, "commits", channel="non_merge")["value"], "1")
                self.assertNotEqual(find(rows, "coverage.history_channel", channel="non_merge")["basis"], original_basis)
                self.assertNotIn("files_added", {row["metric"] for row in rows})
                self.assertIn(find(rows, "coverage.flow_operations", channel="non_merge")["status"],
                              {"unavailable", "not_observed"})

    def test_collection_creates_previously_unobserved_old_event_day(self):
        late_day = "2026-09-10"
        late = commit(day=late_day, letter="b")
        head = commit(parent=late)
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, measure_text=False)
            self.run_fixed("collect", args, FakeClient(nodes=[head, late]))
            earlier = daily.read_day(args.data_root, late_day)
            self.assertEqual(find(earlier, "commits", channel="non_merge")["value"], "1")
            self.assertEqual(find(earlier, "coverage.discovery")["status"], "not_observed")
            self.assertTrue(find(earlier, "coverage.history_channel", channel="non_merge")["basis"])

    def test_real_git_file_measurement_reaches_validated_compact_partition(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            repo = workspace / "git"
            repo.mkdir()
            env = dict(os.environ, GIT_AUTHOR_DATE=TARGET + "T10:00:00Z",
                       GIT_COMMITTER_DATE=TARGET + "T10:00:00Z",
                       GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
                       GIT_AUTHOR_EMAIL="fixture@example.test", GIT_COMMITTER_EMAIL="fixture@example.test")

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], env=env).decode().strip()

            git("init", "--quiet")
            (repo / "src").mkdir()
            (repo / "src" / "hello.py").write_bytes("café\n".encode())
            git("add", "src/hello.py")
            git("commit", "--quiet", "-m", "Material fixture")
            head = git("rev-parse", "HEAD")
            tree = git("rev-parse", "HEAD^{tree}")
            subdir = git("rev-parse", "HEAD:src")
            blob = git("rev-parse", "HEAD:src/hello.py")
            node = {**commit(), "oid": head, "tree": {"oid": tree}}

            class PinnedTree(FakeClient):
                def get(self, request_path, params=None):
                    if request_path.endswith("/git/trees/" + tree):
                        self._seen("tree")
                        return self._response({"sha": tree, "truncated": False, "tree": [
                            {"path": "src", "type": "tree", "mode": "040000", "sha": subdir},
                            {"path": "src/hello.py", "type": "blob", "mode": "100644", "sha": blob, "size": 6},
                        ]})
                    return super().get(request_path, params)

            args = self.args(directory, git_profile="always")
            with mock.patch("observatory.NativeWork.__call__", return_value=repo):
                self.assertEqual(self.run_fixed("collect", args, PinnedTree(nodes=[node])), 0)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "files_present")["file_type"], "py")
            self.assertEqual(find(rows, "files_present")["role"], "implementation")
            self.assertEqual(find(rows, "text_lines_present")["value"], "1")
            self.assertEqual(find(rows, "files_added")["value"], "1")
            self.assertEqual(find(rows, "lines_added")["value"], "1")
            self.assertEqual(find(rows, "characters_added")["value"], "5")
            self.assertEqual(find(rows, "text_bytes_added")["value"], "6")
            self.assertNotIn("src/hello.py", daily.day_path(args.data_root, TARGET).read_text())

    def test_collection_uses_the_previous_dated_state_even_before_the_census_floor(self):
        class Languages(FakeClient):
            def __init__(self, value, stamp):
                super().__init__()
                self.value = value
                self.stamp = stamp

            def _response(self, value):
                self.last_response = GitHubResponse(value, {}, 200, self.stamp, self.stamp)
                return self.last_response

            def get(self, request_path, params=None):
                if request_path.endswith("/languages"):
                    self._seen("languages")
                    return self._response({"Python": self.value})
                return super().get(request_path, params)

        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            root = args.data_root
            oldest = "2021-03-04"
            daily.write_day(root, oldest, [
                daily.row("coverage.discovery", status="not_observed"),
                daily.row("coverage.github_languages", "1", status="complete", value=1, observed_at=STAMP),
                daily.row("github_language_bytes", "1", item="Python", value=12),
            ])
            cases = (
                ("2026-12-01", "2026-12-02", 12, oldest),
                ("2026-12-02", "2026-12-03", 15, "2026-12-02"),
                ("2026-12-03", "2026-12-04", 12, "2026-12-03"),
            )
            for day, after, amount, anchor in cases:
                stamp = after + "T03:00:00Z"
                instant = dt.datetime.fromisoformat(stamp)
                self.run_fixed("collect", args, Languages(amount, stamp), instant)
                reference = find(daily.read_planning_rows(root, day), "snapshot.languages")
                self.assertEqual(reference["item"].split("@")[0], anchor)
                self.assertEqual(reference["observed_at"], stamp)
                self.assertEqual(find(daily.read_day(root, day), "github_language_bytes")["value"], str(amount))

    def test_older_text_debt_remains_eligible_independently_of_operations(self):
        from observatory import _older_history

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            older = "2026-09-10"
            daily.write_day(root, older, [
                daily.row("coverage.history", "1", status="complete", observed_at=STAMP, value=1),
                daily.row("commits", "1", status="complete", observed_at=STAMP, channel="non_merge", value=1),
                daily.row("commits", "1", status="complete", observed_at=STAMP, channel="merge_first_parent", value=0),
                daily.row("coverage.flow_operations", "1", status="complete", observed_at=STAMP, channel="non_merge"),
                daily.row("coverage.flow_text_inserted", "1", status="partial", observed_at=STAMP, channel="non_merge"),
            ])
            self.assertTrue(_older_history(root, TARGET, optional=())[0]["1"][older]["pending"])
            self.assertFalse(_older_history(root, TARGET, optional=("coverage.flow_text_inserted",))[0]["1"][older]["pending"])

    def test_existing_candidate_is_resumed_before_authorization_and_source_reads(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, state_root=Path(directory) / "state")
            client = FakeClient()
            with (mock.patch("observatory.capture_base", return_value="a" * 40),
                  mock.patch("observatory.resume_candidate", return_value=1) as resume):
                self.assertEqual(self.run_fixed("collect", args, client), 1)
            self.assertEqual(resume.call_args.kwargs["start_date"], TARGET)
            self.assertEqual(client.calls, [])

    def test_date_errors_precede_source_acquisition(self):
        with tempfile.TemporaryDirectory() as directory:
            client = FakeClient()
            for mode, overrides in (("collect", {"end": "2026-11-30"}), ("backfill", {}),
                                    ("backfill", {"start": "20261201", "end": TARGET}),
                                    ("backfill", {"start": TARGET, "end": "2026-12-02"}),
                                    ("backfill", {"start": "2023-01-01", "end": TARGET})):
                with self.subTest(mode=mode, overrides=overrides), self.assertRaises(ValueError):
                    self.run_fixed(mode, self.args(directory, **overrides), client)
            self.assertEqual(client.calls, [])


class HistoricalCorrectionContracts(unittest.TestCase):
    def test_repairs_selected_days_and_keeps_shared_prior_evidence(self):
        from correct_state import correct

        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory) / "repository"
            repository.mkdir()
            root = repository / "observations"
            plan_path = repository.parent / "correction.json"

            def git(*args):
                return subprocess.check_output(["git", "-C", str(repository), *args], text=True).strip()

            git("init", "--quiet")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.test")
            first, untouched, last = "2026-11-29", "2026-11-30", TARGET
            seen = {}
            for day in (first, untouched, last):
                daily.write_day(root, day, [
                    daily.row("coverage.discovery", status="not_observed"),
                    daily.row("coverage.github_languages", "1", status="complete", observed_at=STAMP, value=1),
                    daily.row("github_language_bytes", "1", item="Python", value=12),
                ], previous=seen)
                seen["1", "languages"] = find(daily.read_physical(root, day), "snapshot.languages")["item"]
            original = seen["1", "languages"]
            untouched_rows = daily.read_day(root, untouched)
            git("add", "observations")
            git("commit", "--quiet", "-m", "Dated archive fixture")
            base = git("rev-parse", "HEAD")
            plan = {
                "base_commit": base, "repository_id": "1", "family": "languages",
                "evidence": "Rechecked the archived provider totals",
                "days": {
                    day: {
                        "expected": original,
                        "rows": [daily.row("coverage.github_languages", "1", status="complete", observed_at=STAMP, value=1),
                                 daily.row("github_language_bytes", "1", item="Python", value=17)],
                    } for day in (first, last)
                },
            }
            plan_path.write_text(json.dumps(plan))
            self.assertEqual(correct(repository, plan_path), base)
            self.assertEqual(git("status", "--porcelain"), "")
            self.assertEqual(git("rev-parse", "HEAD"), base)
            head = correct(repository, plan_path, apply=True)
            self.assertEqual(git("rev-parse", "HEAD"), head)
            self.assertEqual(git("rev-parse", "HEAD^"), base)
            new = find(daily.read_physical(root, first), "snapshot.languages")["item"]
            self.assertNotEqual(new, original)
            self.assertTrue(new.startswith(first + "@"))
            self.assertEqual(find(daily.read_physical(root, last), "snapshot.languages")["item"], new)
            self.assertEqual(find(daily.read_physical(root, untouched), "snapshot.languages")["item"],
                             f"{untouched}@{original.split('@')[1]}")
            self.assertEqual(daily.read_day(root, untouched), untouched_rows)
            for day, expected in ((first, "17"), (untouched, "12"), (last, "17")):
                self.assertEqual(find(daily.read_day(root, day), "github_language_bytes")["value"], expected)
            with self.assertRaisesRegex(ValueError, "declared base"):
                correct(repository, plan_path, apply=True)
            plan["base_commit"] = head
            plan_path.write_text(json.dumps(plan))
            with self.assertRaisesRegex(ValueError, "expected state"):
                correct(repository, plan_path, apply=True)


if __name__ == "__main__":
    unittest.main()
