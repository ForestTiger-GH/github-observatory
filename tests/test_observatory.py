import argparse
import datetime as dt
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
from observatory import membership_secret, run_collection

STAMP = "2026-12-02T03:00:00Z"
INSTANT = dt.datetime.fromisoformat(STAMP)
TARGET = "2026-12-01"
REPO = {"id": 1, "name": "demo", "full_name": "example/demo", "owner": {"login": "example", "id": 77},
        "visibility": "private", "archived": False, "fork": False, "created_at": "2026-11-25T00:00:00Z",
        "pushed_at": "2026-11-26T14:00:00Z", "size": 1, "stargazers_count": 0, "forks_count": 0, "subscribers_count": 0}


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


def observed_state(root, day):
    return [row for _, rows in daily.read_state_at(root, day, "1", confirmed=True).values() for row in rows]


class CollectionContracts(unittest.TestCase):
    def test_membership_key_uses_explicit_secret_or_stable_token_derivation(self):
        with mock.patch.dict(os.environ, {"OBSERVATORY_MEMBERSHIP_KEY": ""}):
            key = membership_secret("source-token")
            self.assertEqual(len(key), 64)
            self.assertEqual(key, membership_secret("source-token"))
            self.assertNotEqual(key, membership_secret("rotated-token"))
        with mock.patch.dict(os.environ, {"OBSERVATORY_MEMBERSHIP_KEY": "fixed-key"}):
            self.assertEqual(membership_secret("rotated-token"), "fixed-key")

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

    def test_metadata_history_admits_first_observation_of_known_description(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            previous = metadata.row("1", repository=REPO["full_name"], created_at=REPO["created_at"],
                                    visibility="private", archived=False, fork=False,
                                    observed_at="2026-11-30T03:00:00Z", time_basis="run_start_proxy")
            metadata.write(metadata.path_for(args.data_root), [previous])
            self.assertEqual(self.run_fixed("collect", args, FakeClient()), 0)
            self.assertEqual(metadata.read(metadata.path_for(args.data_root)), [previous])
            history = metadata.read_history(args.data_root)["1"]
            self.assertEqual(history[TARGET]["observed_at"], STAMP)
            self.assertEqual(history[TARGET]["time_basis"], "source_observation")

    def test_empty_repository_admits_exact_zero_without_native_acquisition(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, git_profile="always")
            with mock.patch("observatory.NativeWork.__call__", side_effect=AssertionError("empty native acquisition")):
                self.assertEqual(self.run_fixed("collect", args, FakeClient()), 0)
            rows = daily.read_day(args.data_root, TARGET)
            state = observed_state(args.data_root, TARGET)
            self.assertEqual(find(rows, "coverage.history")["value"], "0")
            self.assertEqual(find(state, "coverage.stock_files_detail")["value"], "0")
            self.assertEqual(find(state, "coverage.stock_bytes")["value"], "0")
            self.assertEqual(find(state, "github_pushed_at")["value"], REPO["pushed_at"])
            self.assertFalse(any(daily.state_family(row) for row in rows))
            self.assertEqual(find(rows, "coverage.flow_operations", channel="non_merge")["value"], "0")
            self.assertEqual(find(rows, "coverage.traffic_paths")["status"], "not_applicable")
            self.assertEqual(find(rows, "repository_present")["value"], "1")
            self.assertEqual(find(rows, "clones")["value"], "0")
            self.assertEqual(find(rows, "unique_clones")["value"], "0")
            self.assertFalse(daily.day_path(args.data_root, "2026-12-02").exists())
            self.assertNotIn("schema_version", rows[0])
            self.assertEqual(metadata.read(metadata.path_for(args.data_root))[0]["visibility"], "private")
            descriptive = metadata.read_history(args.data_root)["1"][TARGET]
            self.assertEqual((descriptive["visibility"], descriptive["observed_at"]), ("private", STAMP))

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
            rows = daily.read_day(args.data_root, TARGET) + observed_state(args.data_root, TARGET)
            for family in ("coverage.traffic_views", "coverage.traffic_paths", "coverage.github_languages"):
                self.assertEqual(find(rows, family)["status"], "unavailable")
            self.assertEqual(find(rows, "stars")["value"], "0")

    def test_invalid_traffic_counts_for_an_earlier_day_do_not_invalidate_the_target(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(self.run_fixed("collect", args, FakeClient(bad_last_bucket=True)), 0)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "coverage.traffic_views")["status"], "complete")
            self.assertEqual(find(rows, "views")["value"], "2")
            self.assertEqual(find(rows, "clones")["value"], "0")

    def test_partial_provider_state_is_refined_at_one_acquisition_clock(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            incomplete = FakeClient(repos=[{**REPO, "subscribers_count": None}])
            self.assertEqual(self.run_fixed("collect", args, incomplete), 4)
            self.assertEqual(find(observed_state(args.data_root, TARGET), "coverage.metadata")["status"], "partial")

            stamp = "2026-12-02T03:01:00Z"
            instant = dt.datetime.fromisoformat(stamp)
            complete = FakeClient()
            complete._response = lambda value: GitHubResponse(value, {}, 200, stamp, stamp)
            self.assertEqual(self.run_fixed("collect", args, complete, instant), 0)
            facts = observed_state(args.data_root, TARGET)
            self.assertEqual(find(facts, "coverage.metadata")["status"], "complete")
            self.assertEqual(find(facts, "stars")["observed_at"], stamp)
            self.assertEqual(find(facts, "subscribers")["observed_at"], stamp)

    def test_same_count_rewrite_retracts_material_when_replay_is_unavailable(self):
        from metrics import MATERIAL_AXES
        from observatory import COVERAGE
        from classification import load_rules

        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, measure_text=False, state_root=Path(directory) / "state")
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
                    self.assertEqual(self.run_fixed("collect", args, FakeClient(nodes=[commit()])), 0)
                rows = daily.read_day(args.data_root, TARGET)
                self.assertEqual(find(rows, "files_added")["value"], "1")
                original_basis = find(rows, "coverage.history_channel", channel="non_merge")["basis"]
                prior_checkpoint = dict(accepted["1"])
                previous_content = daily.day_path(args.data_root, TARGET).read_bytes()
                warm_source = FakeClient(nodes=[commit()])
                warm_source.token = "rotated-fixture-credential"
                with mock.patch("observatory.capture_base", return_value="c" * 40):
                    self.assertEqual(self.run_fixed("collect", args, warm_source), 0)
                self.assertNotIn("graph", warm_source.calls)
                self.assertEqual(daily.day_path(args.data_root, TARGET).read_bytes(), previous_content)

                with mock.patch("observatory.observation_tree", return_value="f" * 40):
                    prior_bytes = daily.day_path(args.data_root, TARGET).read_bytes()
                    self.run_fixed("collect", args, FakeClient(nodes=[commit(letter="b")]))
                    self.assertEqual(daily.day_path(args.data_root, TARGET).read_bytes(), prior_bytes)

                # Restore the actual previously accepted proof and show that the same-count rewrite retracts it.
                with mock.patch("observatory.state.load_checkpoint", return_value=prior_checkpoint):
                    self.assertEqual(self.run_fixed("collect", args, FakeClient(nodes=[commit(letter="b")])), 1)
                rows = daily.read_day(args.data_root, TARGET)
                self.assertEqual(find(rows, "commits", channel="non_merge")["value"], "1")
                self.assertNotEqual(find(rows, "coverage.history_channel", channel="non_merge")["basis"], original_basis)
                self.assertNotIn("files_added", {row["metric"] for row in rows})
                self.assertIn(find(rows, "coverage.flow_operations", channel="non_merge")["status"],
                              {"unavailable", "not_observed"})

    def test_collection_creates_previously_unobserved_old_event_day(self):
        late_day = "2021-03-04"
        late = commit(day=late_day, letter="b")
        head = commit(parent=late)
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, measure_text=False)
            self.run_fixed("collect", args, FakeClient(nodes=[head, late]))
            earlier = daily.read_day(args.data_root, late_day)
            self.assertEqual(find(earlier, "commits", channel="non_merge")["value"], "1")
            self.assertEqual(find(earlier, "coverage.discovery")["status"], "not_observed")
            self.assertTrue(find(earlier, "coverage.history_channel", channel="non_merge")["basis"])

    def test_collection_compacts_long_idle_intervals_and_admits_late_events(self):
        import analytics

        oldest = "2026-03-01"
        idle = "2026-08-03"
        anchor = commit(day=oldest, letter="b")
        initial = commit(parent=anchor)
        with (tempfile.TemporaryDirectory() as directory,
              mock.patch.dict(os.environ, {"OBSERVATORY_MEMBERSHIP_KEY": "protected test key"})):
            args = self.args(directory)
            self.run_fixed("collect", args, FakeClient(nodes=[initial, anchor]))
            root = args.data_root
            self.assertFalse(daily.day_path(root, idle).exists())
            ranges = daily.reconstruction_ranges(root)
            proof = daily.reconstruction_range(ranges, "1", "flow", idle)
            self.assertEqual(proof["scope_start_utc"], "2026-03-02")
            self.assertEqual(proof["time_basis"], "git_reconstruction")
            result = analytics.query(root, "commits", idle, repository_ids=["1"])
            self.assertEqual((result.exact, result.status), (0, "complete"))
            self.assertIsNone(analytics.query(root, "views", idle, repository_ids=["1"]).exact)

            first_day = daily.day_path(root, oldest).read_bytes()
            self.run_fixed("collect", args, FakeClient(nodes=[initial, anchor]))
            self.assertEqual(daily.reconstruction_ranges(root), ranges)
            self.assertEqual(daily.day_path(root, oldest).read_bytes(), first_day)

            later = dt.datetime.fromisoformat("2026-12-03T03:00:00Z")
            later_stamp = later.isoformat().replace("+00:00", "Z")
            later_client = FakeClient(nodes=[initial, anchor])
            later_client._response = lambda value: GitHubResponse(value, {}, 200, later_stamp, later_stamp)
            self.run_fixed("collect", args, later_client, later)
            refreshed = analytics.query(root, "commits", idle, repository_ids=["1"], history_after=later_stamp)
            self.assertEqual((refreshed.exact, refreshed.status), (0, "complete"))

            old_commit = commit(day=idle, letter="c", parent=anchor)
            new_tip = commit(letter="d", parent=old_commit)
            self.run_fixed("collect", args, FakeClient(nodes=[new_tip, old_commit, anchor]))
            result = analytics.query(root, "commits", idle, repository_ids=["1"])
            self.assertEqual((result.exact, result.status), (1, "complete"))
            self.assertEqual(daily.reconstruction_ranges(root), ranges)

    def test_collection_does_not_infer_text_coverage_when_disabled(self):
        early = commit(day="2026-06-01", letter="b")
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, measure_text=False)
            self.run_fixed("collect", args, FakeClient(nodes=[commit(parent=early), early]))
            ranges = daily.reconstruction_ranges(args.data_root)
            idle = "2026-08-03"
            self.assertIsNotNone(daily.reconstruction_range(ranges, "1", "history", idle))
            self.assertIsNone(daily.reconstruction_range(ranges, "1", "flow", idle))

    def test_collection_prints_bounded_stock_recovery_scope(self):
        mainline = commit(day="2026-11-28", letter="b")
        old_side_branch = commit(day="2026-06-01", letter="c")
        merge = commit(parent=mainline)
        merge["parents"]["totalCount"] = 2
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, max_days=2, measure_text=False)
            with mock.patch("builtins.print") as log:
                self.run_fixed("collect", args, FakeClient(nodes=[merge, mainline, old_side_branch]))
            log.assert_any_call("stock_recovery_plan repository_id=1 start=2026-11-28 end=2026-11-29")
            self.assertFalse(daily.read_state_at(args.data_root, "2026-11-28", "1",
                                                source="reconstructed", confirmed=True))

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
            rows = daily.read_day(args.data_root, TARGET) + observed_state(args.data_root, TARGET)
            self.assertEqual(find(rows, "files_present")["file_type"], "py")
            self.assertEqual(find(rows, "files_present")["role"], "implementation")
            self.assertEqual(find(rows, "text_lines_present")["value"], "1")
            self.assertEqual(find(rows, "files_added")["value"], "1")
            self.assertEqual(find(rows, "lines_added")["value"], "1")
            self.assertEqual(find(rows, "characters_added")["value"], "5")
            self.assertEqual(find(rows, "text_bytes_added")["value"], "6")
            self.assertNotIn("src/hello.py", daily.day_path(args.data_root, TARGET).read_text())

    def test_collection_confirms_unchanged_state_without_repeating_its_values(self):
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
            daily.merge_state(root, oldest, [
                daily.row("coverage.github_languages", "1", repository="example/demo", status="complete",
                          value=1, observed_at=STAMP),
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
                calendar = daily.read_day(root, day)
                controls = [row for row in calendar if row["metric"] == "coverage.state" and row["item"] == "languages"]
                self.assertEqual(len(controls), int(anchor != day))
                actual_anchor, block = daily.read_state_at(root, day, "1", confirmed=True)["languages"]
                self.assertEqual(actual_anchor, anchor)
                self.assertEqual(find(block, "coverage.github_languages")["observed_at"], stamp)
                self.assertEqual(find(block, "github_language_bytes")["value"], str(amount))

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
            self.assertTrue(_older_history(root, TARGET, optional=())["1"][older]["pending"])
            self.assertFalse(_older_history(root, TARGET, optional=("coverage.flow_text_inserted",))["1"][older]["pending"])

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
            for mode, overrides in (("collect", {"end": "2026-11-30"}), ("backfill", {})):
                with self.subTest(mode=mode, overrides=overrides), self.assertRaises(ValueError):
                    self.run_fixed(mode, self.args(directory, **overrides), client)
            self.assertEqual(client.calls, [])


if __name__ == "__main__":
    unittest.main()
