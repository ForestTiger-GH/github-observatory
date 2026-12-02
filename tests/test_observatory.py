import argparse
import datetime as dt
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import daily
from github_api import GitHubAPIError, GitHubResponse
from observatory import run_collection

STAMP = "2026-12-02T03:00:00Z"
REPO = {"id": "1", "name": "demo", "full_name": "example/demo", "owner": {"login": "example"}, "visibility": "private", "archived": False, "created_at": "2026-12-01T00:00:00Z", "size": 1, "stargazers_count": 0, "forks_count": 0, "subscribers_count": 0}
INSTANT = dt.datetime(2026, 12, 2, 3, tzinfo=dt.timezone.utc)


class FakeClient:
    token = "fixture-credential"
    request_count = 0
    def __init__(self, *, history_failure=False, clones_failure=False, discovery_failure=False):
        self.history_failure, self.clones_failure, self.discovery_failure = history_failure, clones_failure, discovery_failure
        self.last_response = None
    def get_paginated(self, *args, **kwargs):
        if self.discovery_failure: raise GitHubAPIError(403, "permission_denied")
        return [REPO.copy()]
    def graphql(self, query, variables):
        if self.history_failure: raise GitHubAPIError(403, "permission_denied")
        self.last_response = GitHubResponse({}, {}, 200, STAMP, STAMP)
        return {"repository": {"databaseId": 1, "isEmpty": True, "defaultBranchRef": None}}
    def get(self, path, params=None):
        self.request_count += 1
        if path.endswith("/languages"): value = {}
        elif path.endswith("/traffic/views"):
            value = {"views": [{"timestamp": "2026-12-01T00:00:00Z", "count": 2, "uniques": 1}, {"timestamp": "2026-12-02T00:00:00Z", "count": 99, "uniques": 99}]}
        elif path.endswith("/traffic/clones"):
            if self.clones_failure: raise GitHubAPIError(403, "permission_denied")
            value = {"clones": [{"timestamp": "2026-12-01T00:00:00Z", "count": 0, "uniques": 0}]}
        elif path == "/repos/example/demo": value = REPO.copy()
        else: raise AssertionError(path)
        return GitHubResponse(value, {}, 200, STAMP, STAMP)


class NonemptyClient(FakeClient):
    HEAD = "a" * 40
    BLOB = "b" * 40
    def graphql(self, query, variables):
        self.last_response = GitHubResponse({}, {}, 200, STAMP, STAMP)
        if "defaultBranchRef" in query:
            return {"repository": {"databaseId": 1, "isEmpty": False, "defaultBranchRef": {"target": {"oid": self.HEAD, "history": {"totalCount": 1}}}}}
        if "history(first: 100" in query:
            node = {"oid": self.HEAD, "committedDate": "2026-12-01T10:00:00Z", "additions": 1, "deletions": 0, "changedFilesIfAvailable": 1, "parents": {"totalCount": 0, "nodes": []}}
            return {"repository": {"object": {"oid": self.HEAD, "history": {"totalCount": 1, "nodes": [node], "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}
        if "...on Blob" in query:
            return {"repository": {"b0": {"oid": self.BLOB, "byteSize": 12, "isBinary": False}}}
        raise AssertionError("Unexpected GraphQL source")
    def get(self, path, params=None):
        if "/git/trees/" in path:
            value = {"truncated": False, "tree": [{"path": "src", "type": "tree", "mode": "040000", "sha": "c" * 40}, {"path": "src/a.py", "type": "blob", "mode": "100644", "sha": self.BLOB, "size": 12}]}
            return GitHubResponse(value, {}, 200, STAMP, STAMP)
        if path.endswith("/commits/" + self.HEAD):
            value = {"sha": self.HEAD, "parents": [], "files": [{"filename": "src/a.py", "status": "added", "additions": 1, "deletions": 0, "changes": 1, "patch": "@@ -0,0 +1 @@\n+print('ok')"}]}
            return GitHubResponse(value, {}, 200, STAMP, STAMP)
        return super().get(path, params)


class CollectionContracts(unittest.TestCase):
    def args(self, directory, **overrides):
        fields = dict(data_root=Path(directory) / "observations", state_root=Path(directory) / "protected", owner="example", start=None, end=None, max_days=30, max_requests=100, timeout_seconds=30, git_profile="never")
        fields.update(overrides)
        return argparse.Namespace(**fields)

    def test_empty_repository_end_to_end_and_staged_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            result = run_collection("collect", args, FakeClient(), INSTANT)
            self.assertEqual(result, 0)
            rows = daily.read_day(args.data_root, "2026-12-01")
            control = next(r for r in rows if r["record_type"] == "repository")
            self.assertEqual(control["commits"], "0")
            self.assertEqual(control["files_present"], "0")
            self.assertEqual(control["file_bytes_present"], "0")
            self.assertEqual(control["flow_currency"], "current")
            self.assertEqual(control["stock_status"], "complete")
            self.assertEqual(control["canonical_commits_observed"], "0")
            self.assertTrue(control["flow_source_revision"].startswith("day-v1-"))
            self.assertFalse((args.state_root / "checkpoints" / "1.json").exists())
            manifest = json.loads((args.state_root / "publication.json").read_text())
            self.assertTrue((args.state_root / "pending" / manifest["publication_id"] / "1.json").exists())
            self.assertFalse(daily.day_path(args.data_root, "2026-12-02").exists())

    def test_audience_failures_do_not_discard_successful_endpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(run_collection("collect", args, FakeClient(clones_failure=True), INSTANT), 0)
            control = daily.read_day(args.data_root, "2026-12-01")[0]
            self.assertEqual(control["views_count"], "2")
            self.assertEqual(control["clones_count"], "")
            self.assertEqual(control["clones_status"], "unavailable")
            self.assertEqual(control["referrers_status"], "not_applicable")

    def test_history_failure_is_unknown_never_empty(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(run_collection("collect", args, FakeClient(history_failure=True), INSTANT), 1)
            control = daily.read_day(args.data_root, "2026-12-01")[0]
            self.assertEqual(control["commits"], "")
            self.assertEqual(control["files_present"], "")
            self.assertEqual(control["history_status"], "unavailable")
            self.assertEqual(control["flow_currency"], "unknown")
            self.assertEqual(control["views_count"], "2")

    def test_discovery_failure_preserves_registry_and_existing_days(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            run_collection("collect", args, FakeClient(), INSTANT)
            before = (args.data_root / "repositories.csv").read_bytes()
            daybefore = daily.day_path(args.data_root, "2026-12-01").read_bytes()
            self.assertEqual(run_collection("collect", args, FakeClient(discovery_failure=True), INSTANT), 2)
            self.assertEqual((args.data_root / "repositories.csv").read_bytes(), before)
            self.assertEqual(daily.day_path(args.data_root, "2026-12-01").read_bytes(), daybefore)

    def test_stateless_membership_reuse_avoids_repeat_file_reads(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, state_root=None)
            run_collection("collect", args, FakeClient(), INSTANT)
            with mock.patch("observatory.materials.collect_flow", side_effect=AssertionError("unnecessary replay")):
                self.assertEqual(run_collection("collect", args, FakeClient(), INSTANT), 0)

    def test_backfill_flow_repair_preserves_original_stock(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            run_collection("collect", args, FakeClient(), INSTANT)
            control = daily.read_day(args.data_root, "2026-12-01")[0]
            stock = {key: value for key, value in control.items() if key.startswith("stock_") or key in ("files_present", "file_bytes_present", "canonical_commits_observed")}
            # Rotate credential to request an independently verified flow replay.
            client = FakeClient(); client.token = "rotated-fixture-key"
            args.start = args.end = dt.date(2026, 12, 1)
            with mock.patch("observatory.materials.collect_stock", side_effect=AssertionError("backfill cannot reobserve stock")):
                self.assertEqual(run_collection("backfill", args, client, INSTANT), 0)
            after = daily.read_day(args.data_root, "2026-12-01")[0]
            self.assertEqual({key: after[key] for key in stock}, stock)

    def test_nonempty_source_runs_real_history_and_material_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, state_root=None)
            self.assertEqual(run_collection("collect", args, NonemptyClient(), INSTANT), 0)
            rows = daily.read_day(args.data_root, "2026-12-01")
            control = next(row for row in rows if row["record_type"] == "repository")
            self.assertEqual(control["commits"], "1")
            self.assertEqual(control["files_added"], "1")
            self.assertEqual(control["file_change_occurrences"], "1")
            self.assertEqual(control["lines_added"], "1")
            self.assertEqual(control["lines_deleted"], "0")
            self.assertEqual(control["files_present"], "1")
            self.assertEqual(control["file_bytes_present"], "12")
            self.assertEqual(control["file_bytes_after"], "12")
            self.assertEqual(control["flow_status"], "complete")
            self.assertEqual(control["canonical_commits_observed"], "1")
            self.assertEqual([row["language"] for row in rows if row["record_type"] == "material_flow"], ["Python"])
            self.assertEqual([row["file_bytes_present"] for row in rows if row["record_type"] == "material_stock"], ["12"])
            with mock.patch("observatory.materials.collect_flow", side_effect=AssertionError("nonempty replay")):
                self.assertEqual(run_collection("collect", args, NonemptyClient(), INSTANT), 0)

    def test_missing_metadata_booleans_remain_unknown_and_naive_traffic_is_isolated(self):
        class IncompleteClient(FakeClient):
            def get(self, path, params=None):
                response = super().get(path, params)
                if path == "/repos/example/demo":
                    response.data.pop("archived", None)
                    response.data.pop("fork", None)
                elif path.endswith("/traffic/views"):
                    response.data = {"views": [{"timestamp": "2026-12-01T00:00:00", "count": 2, "uniques": 1}]}
                return response
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(run_collection("collect", args, IncompleteClient(), INSTANT), 0)
            control = daily.read_day(args.data_root, "2026-12-01")[0]
            self.assertEqual(control["archived"], "")
            self.assertEqual(control["fork"], "")
            self.assertEqual(control["views_status"], "unavailable")
            self.assertEqual(control["views_count"], "")
            self.assertEqual(control["clones_status"], "complete")
            self.assertEqual(control["clones_count"], "0")

    def test_malformed_optional_metadata_and_language_do_not_invalidate_peers(self):
        class InvalidClient(FakeClient):
            def get(self, path, params=None):
                response = super().get(path, params)
                if path == "/repos/example/demo": response.data["size"] = True
                elif path.endswith("/languages"): response.data = {"Python": True}
                return response
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory)
            self.assertEqual(run_collection("collect", args, InvalidClient(), INSTANT), 1)
            control = daily.read_day(args.data_root, "2026-12-01")[0]
            self.assertEqual(control["metadata_status"], "unavailable")
            self.assertEqual(control["github_repository_size_kb"], "")
            self.assertEqual(control["github_languages_status"], "unavailable")
            self.assertEqual(control["views_count"], "2")
            self.assertEqual(control["stock_status"], "complete")

    def test_current_date_arguments_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.args(directory, end=dt.date(2026, 12, 2))
            with self.assertRaises(ValueError): run_collection("collect", args, FakeClient(), INSTANT)


if __name__ == "__main__": unittest.main()
