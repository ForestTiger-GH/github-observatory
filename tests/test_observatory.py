import argparse
import datetime as dt
import tempfile
import unittest
from pathlib import Path
from sys import path
from unittest import mock

path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import daily
from github_api import GitHubAPIError, GitHubResponse
from observatory import run_collection

STAMP = "2026-12-02T03:00:00Z"
INSTANT = dt.datetime.fromisoformat(STAMP)
TARGET = "2026-12-01"
REPO = {"id": 1, "name": "demo", "full_name": "example/demo", "owner": {"login": "example"},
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
            return self._response({"login": "example"})
        if "/git/trees/" in request_path:
            self._seen("tree")
            return self._response({"sha": request_path.rsplit("/", 1)[1], "truncated": False, "tree": [
                {"path": "src/a.py", "type": "blob", "mode": "100644", "sha": "b" * 40, "size": 12}]})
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


def find(rows, record_type, **key):
    candidates = [row for row in rows if row["record_type"] == record_type and all(row[name] == value for name, value in key.items())]
    if len(candidates) != 1:
        raise AssertionError(f"Expected a single {record_type} row for {key}, found {len(candidates)}")
    return candidates[0]


class CollectionContracts(unittest.TestCase):
    def args(self, directory, **overrides):
        fields = dict(data_root=Path(directory) / "observations", state_root=None, owner="example",
                      start=None, end=None, max_days=30, max_requests=100, timeout_seconds=30, git_profile="never")
        fields.update(overrides)
        return argparse.Namespace(**fields)

    def run_fixed(self, mode, args, client):
        with mock.patch("observatory.utc_now", return_value=INSTANT):
            return run_collection(mode, args, client, INSTANT)

    def test_confirmed_empty_portfolio_and_source_unavailable_are_distinct(self):
        fixtures = ((FakeClient(repos=[]), 0, "complete", "0"), (FakeClient(errors=("discovery",)), 3, "unavailable", ""))
        for client, expected_exit, status, seen in fixtures:
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                args = self.args(directory)
                self.assertEqual(self.run_fixed("collect", args, client), expected_exit)
                rows = daily.read_day(args.data_root, TARGET)
                day = find(rows, "day")
                self.assertEqual((day["status"], day["repositories_seen"]), (status, seen))
                self.assertEqual(find(rows, "collection_run")["outcome"], "complete" if expected_exit == 0 else "source_unavailable")
                self.assertFalse(any(row["repository_id"] for row in rows))

    def test_empty_repository_and_native_profile_admit_exact_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, git_profile="always")
            with mock.patch("observatory.NativeWork.__call__", side_effect=AssertionError("empty native acquisition")):
                self.assertEqual(self.run_fixed("collect", args, FakeClient()), 0)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "history")["commits"], "0")
            self.assertEqual(find(rows, "stock_total")["file_bytes_present"], "0")
            self.assertEqual(find(rows, "flow_total", history_kind="non_merge")["file_change_occurrences"], "0")
            self.assertEqual(find(rows, "traffic_top", family="paths")["status"], "not_applicable")
            self.assertFalse(daily.day_path(args.data_root, "2026-12-02").exists())

    def test_audience_failures_preserve_other_endpoints_and_reject_malformed_buckets(self):
        fixtures = ((FakeClient(errors=("clones",)), "views", "2", "clones"),
                    (FakeClient(bad_last_bucket=True), "clones", "0", "views"))
        for client, valid, count, invalid in fixtures:
            with self.subTest(family=invalid), tempfile.TemporaryDirectory() as directory:
                args = self.args(directory)
                self.assertEqual(self.run_fixed("collect", args, client), 1)
                rows = daily.read_day(args.data_root, TARGET)
                self.assertEqual(find(rows, "traffic_daily", family=valid)["count"], count)
                failed = find(rows, "traffic_daily", family=invalid)
                self.assertEqual((failed["count"], failed["status"]), ("", "unavailable"))

    def test_history_failure_preserves_accepted_flow_and_stock(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(self.run_fixed("collect", args, FakeClient(nodes=(commit(),))), 0)
            before = daily.read_day(args.data_root, TARGET)
            self.assertEqual(self.run_fixed("collect", args, FakeClient(nodes=(commit(),), errors=("graph",))), 1)
            after = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(before, "flow_total", history_kind="non_merge"), find(after, "flow_total", history_kind="non_merge"))
            self.assertEqual(find(before, "stock_total"), find(after, "stock_total"))
            self.assertEqual(find(after, "collection_issue", family="history")["limitation_code"], "permission_denied")

    def test_discovery_failure_preserves_admitted_values_and_publishes_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(self.run_fixed("collect", args, FakeClient()), 0)
            before = find(daily.read_day(args.data_root, TARGET), "day")
            args.state_root = Path(directory) / "protected"
            with mock.patch("observatory.capture_base", return_value="a" * 40), mock.patch("observatory.write_manifest") as manifest:
                self.assertEqual(self.run_fixed("collect", args, FakeClient(errors=("discovery",))), 3)
                self.assertEqual(manifest.call_args.kwargs["outcome"], 3)
                self.assertEqual(manifest.call_args.kwargs["changed_days"], [TARGET])
            after = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(after, "day"), before)
            self.assertEqual(find(after, "traffic_daily", family="views")["count"], "2")

    def test_same_membership_skips_file_replay_and_prior_attempt_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            client = FakeClient(nodes=(commit(),))
            with mock.patch.dict("os.environ", {"OBSERVATORY_RUN_ID": "test-first"}):
                self.assertEqual(self.run_fixed("collect", args, client), 0)
                client.calls.clear()
                self.assertEqual(self.run_fixed("collect", args, client), 0)
                self.assertEqual(client.calls, [])
            with mock.patch.dict("os.environ", {"OBSERVATORY_RUN_ID": "test-second"}), mock.patch(
                "observatory.materials.collect_flow", side_effect=AssertionError("unnecessary replay")
            ):
                self.assertEqual(self.run_fixed("collect", args, client), 0)
                self.assertIn("graph", client.calls)
                self.assertNotIn("diff", client.calls)

    def test_backfill_scope_and_resident_stock_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(self.run_fixed("collect", args, FakeClient()), 0)
            prior = find(daily.read_day(args.data_root, TARGET), "stock_total")
            args.start = args.end = dt.date.fromisoformat(TARGET)
            client = FakeClient(nodes=(commit(),))
            self.assertEqual(self.run_fixed("backfill", args, client), 0)
            self.assertFalse(set(client.calls) & {"metadata", "languages", "referrers", "paths"})
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "history")["commits"], "1")
            self.assertEqual(find(rows, "stock_total"), prior)
            self.assertEqual(find(rows, "collection_run", mode="backfill")["scope_start_utc"], TARGET)

    def test_authoritative_rewrite_retracts_old_amounts_even_when_new_diff_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(self.run_fixed("collect", args, FakeClient(nodes=(commit(letter="a"),))), 0)
            former = find(daily.read_day(args.data_root, TARGET), "flow_total", history_kind="non_merge")
            self.assertEqual(former["files_added"], "1")
            self.assertEqual(self.run_fixed("collect", args, FakeClient(nodes=(commit(letter="c"),), errors=("diff",))), 1)
            rows = daily.read_day(args.data_root, TARGET)
            current = find(rows, "flow_total", history_kind="non_merge")
            self.assertNotEqual(current["source_revision"], former["source_revision"])
            self.assertEqual(current["basis_revision"], find(rows, "history")["source_revision"])
            self.assertEqual((current["status"], current["files_added"]), ("unavailable", ""))
            self.assertFalse(any(row["record_type"] == "material_flow" for row in rows))

    def test_stateless_calendar_repair_and_global_phase_order(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            another = {**REPO, "id": 2, "name": "other", "full_name": "example/other"}
            client = FakeClient(repos=[REPO, another], nodes=(commit(),))
            self.assertEqual(self.run_fixed("collect", args, client), 0)
            self.assertEqual(client.calls[:8], ["account", "discovery", "metadata", "metadata", "views", "clones", "views", "clones"])
            self.assertGreater(client.calls.index("graph"), max(index for index, event in enumerate(client.calls) if event in ("views", "clones")))
            repaired = daily.read_day(args.data_root, "2026-11-30")
            self.assertEqual(find(repaired, "day")["status"], "not_observed")
            self.assertEqual(find(repaired, "history", repository_id="1")["commits"], "0")
            self.assertEqual(find(repaired, "repository", repository_id="1")["present_on_scan"], "")
            self.assertFalse(any(row["record_type"] == "metadata" for row in repaired))

    def test_public_top_lists_are_validated(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            client = FakeClient(repos=[{**REPO, "visibility": "public"}])
            self.assertEqual(self.run_fixed("collect", args, client), 0)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "traffic_top", family="paths")["visibility"], "public")
            self.assertEqual(find(rows, "traffic_path")["rank"], "1")
            self.assertEqual(find(rows, "traffic_referrer")["referrer"], "github.com")

    def test_public_top_list_is_rejected_if_repository_becomes_private(self):
        class ChangingClient(FakeClient):
            def get(self, request_path, params=None):
                response = super().get(request_path, params)
                if request_path == "/repos/example/demo" and self.calls.count("metadata") == 2:
                    response.data["visibility"] = "private"
                return response

        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            client = ChangingClient(repos=[{**REPO, "visibility": "public"}])
            self.assertEqual(self.run_fixed("collect", args, client), 1)
            rows = daily.read_day(args.data_root, TARGET)
            self.assertEqual(find(rows, "traffic_top", family="paths")["limitation_code"], "public_visibility_unverified")
            self.assertFalse(any(row["record_type"] in ("traffic_referrer", "traffic_path") for row in rows))

    def test_mode_scope_is_validated_before_source_acquisition(self):
        with tempfile.TemporaryDirectory() as directory:
            client = FakeClient()
            for mode, overrides in (("collect", {"end": "2026-11-30"}), ("backfill", {}),
                                    ("backfill", {"start": "20261201", "end": TARGET}),
                                    ("backfill", {"start": TARGET, "end": "2026-12-02"}),
                                    ("backfill", {"start": "2023-01-01", "end": TARGET})):
                with self.subTest(mode=mode, overrides=overrides), self.assertRaises(ValueError):
                    self.run_fixed(mode, self.args(directory, **overrides), client)
            self.assertEqual(client.calls, [])


if __name__ == "__main__":
    unittest.main()
