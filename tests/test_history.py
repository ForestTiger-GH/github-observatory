from pathlib import Path
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from github_api import GitHubAPIError
from history import HeadResolution, group_commits, history_fields, list_commits, native_groups, plan_dirty_days, resolve_head
from materials import GitObjects
from native_work import NativeWork

REPO = {"id": "1", "full_name": "example/project"}


def node(oid, day="2026-01-01", parents=()):
    return {"oid": oid, "committedDate": day + "T12:00:00Z", "tree": {"oid": oid + "-tree"},
            "changedFilesIfAvailable": 1, "parents": {"totalCount": len(parents),
            "nodes": [{"oid": p, "tree": {"oid": p + "-tree"}} for p in parents[:1]]}}


def normalized(oid, day="2026-01-01", parents=()):
    return {"oid": oid, "committedDate": day + "T12:00:00Z", "parent_count": len(parents), "parents": list(parents[:1])}


def page(nodes, more=False, cursor=None, total=None, head="head"):
    return {"repository": {"databaseId": 1, "object": {"oid": head, "history": {
        "totalCount": len(nodes) if total is None else total, "nodes": nodes,
        "pageInfo": {"hasNextPage": more, "endCursor": cursor}}}}}


class Client:
    def __init__(self, values): self.values, self.calls = iter(values), []
    def graphql(self, query, variables):
        self.calls.append((query, variables))
        return next(self.values)


class NativeRepositoryFormatTests(unittest.TestCase):
    def test_new_object_store_matches_the_pinned_commit_before_fetch(self):
        native = NativeWork("", time.monotonic() + 30)
        self.addCleanup(native.close)
        for width, expected in ((40, "sha1"), (64, "sha256")):
            with self.subTest(expected=expected), mock.patch.object(native, "_fetch") as fetch:
                oid = "a" * width
                path = native(REPO, oid)
                fetch.assert_called_once_with(path, oid)
                actual = subprocess.check_output(["git", "-C", str(path), "rev-parse", "--show-object-format"])
                self.assertEqual(actual.decode().strip(), expected)


class HistoryContracts(unittest.TestCase):
    def test_pinned_input_all_pages_and_nonmonotonic_dates(self):
        client = Client([page([node("head", "2026-01-01", ("root",))], True, "cursor", 2),
                         page([node("root", "2026-01-05")], total=2)])
        values = list_commits(client, REPO, "head", expected_total=2)
        self.assertEqual(len(values), 2)
        self.assertEqual((values[0]["tree_oid"], values[0]["parent_tree_oid"]), ("head-tree", "root-tree"))
        self.assertEqual([x[1]["oid"] for x in client.calls], ["head", "head"])
        self.assertNotIn("defaultBranchRef", client.calls[0][0])
        self.assertEqual(set(group_commits(values, "2026-01-03")), {"2026-01-01"})

    def test_confirmed_empty_differs_unavailable(self):
        empty = Client([{"repository": {"databaseId": 1, "isEmpty": True, "defaultBranchRef": None}}])
        self.assertTrue(resolve_head(empty, REPO).is_empty)
        for value in (None, {"databaseId": 1, "isEmpty": False, "defaultBranchRef": None}, {"defaultBranchRef": None}):
            with self.assertRaises(GitHubAPIError): resolve_head(Client([{"repository": value}]), REPO)
        full = Client([{"repository": {"databaseId": 1, "isEmpty": False, "defaultBranchRef": {"target": {"oid": "head", "tree": {"oid": "head-tree"}, "history": {"totalCount": 3}}}}}])
        head = resolve_head(full, REPO)
        self.assertEqual((head.total_commits, head.tree_oid), (3, "head-tree"))

    def test_graphql_lookup_uses_exact_discovered_node_identity(self):
        repo = {**REPO, "node_id": "R_identity"}
        empty = {"id": "R_identity", "isEmpty": True, "defaultBranchRef": None}
        client = Client([{"repository": empty}])
        self.assertTrue(resolve_head(client, repo).is_empty)
        self.assertIn("node(id: $repositoryId)", client.calls[0][0])
        self.assertEqual(client.calls[0][1], {"repositoryId": "R_identity"})
        with self.assertRaises(GitHubAPIError):
            resolve_head(Client([{"repository": {**empty, "id": "R_other"}}]), repo)

    def test_history_rejects_mismatched_census_and_missing_parent(self):
        with self.assertRaises(GitHubAPIError):
            list_commits(Client([page([node("head")])]), REPO, "head", expected_total=2)
        with self.assertRaises(GitHubAPIError):
            list_commits(Client([page([node("head", parents=("missing",))])]), REPO, "head")

    def test_stalled_cursor_and_incomplete_total_rejected(self):
        stalled = Client([page([node("head")], True, "same", 3), page([node("other")], True, "same", 3)])
        with self.assertRaises(GitHubAPIError) as caught: list_commits(stalled, REPO, "head")
        self.assertEqual(caught.exception.code, "pagination_stalled")
        with self.assertRaises(GitHubAPIError): list_commits(Client([page([node("head")], total=3)]), REPO, "head")

    def test_duplicate_identity_conflict_rejected(self):
        conflict = Client([page([node("head")], True, "a", 2), page([node("head", "2026-01-02")], total=2)])
        with self.assertRaises(GitHubAPIError): list_commits(conflict, REPO, "head")

    def test_old_dated_merge_and_removed_history(self):
        old = [normalized("root", "2026-01-01"), normalized("gone", "2026-01-03")]
        new = [normalized("root", "2026-01-01"), normalized("oldside", "2025-01-01"), normalized("merge", "2026-02-01", ("root", "oldside"))]
        dirty = plan_dirty_days(new, old, cutoff_date="2026-02-01", previous_cutoff="2026-01-31")
        self.assertEqual(dirty, {"2025-01-01", "2026-01-03", "2026-02-01"})

    def test_same_head_elapsed_cutoff_and_lost_basis(self):
        values = [normalized("future", "2026-01-03")]
        dirty = plan_dirty_days(values, values, previous_cutoff="2026-01-01", cutoff_date="2026-01-03")
        self.assertEqual(dirty, {"2026-01-02", "2026-01-03"})
        self.assertEqual(plan_dirty_days(values, None, existing_days=["2025-01-01"], cutoff_date="2026-01-03"), {"2025-01-01", "2026-01-03"})

    def test_commit_counts_and_timezone(self):
        values = [normalized("root"), normalized("normal", parents=("root",)), normalized("merge", parents=("normal", "side"))]
        self.assertEqual(history_fields(values), {"commits": 3, "non_merge_commits": 2, "merge_commits": 1, "commits_expected": 3, "commits_processed": 3})
        values[0]["committedDate"] = "2026-01-02T00:30:00+03:00"
        self.assertIn("2026-01-01", group_commits(values, "2026-01-01"))

    def test_native_difference_keeps_survivors_and_finds_preexisting_calendar_gaps(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            subprocess.run(["git", "init", "--quiet", "--bare", directory], check=True)
            env = dict(os.environ, GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="a@example.test",
                       GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="a@example.test")

            def commit(day, subject, *parents):
                when = day + "T12:00:00Z"
                parent_args = [arg for parent in parents for arg in ("-p", parent)]
                return subprocess.check_output(
                    ["git", "-C", directory, "commit-tree", tree, "-m", subject, *parent_args],
                    env=dict(env, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when),
                ).decode().strip()

            tree = subprocess.check_output(["git", "-C", directory, "mktree"], input=b"").decode().strip()
            root = commit("2026-01-01", "survivor")
            replaced = commit("2026-01-02", "old member", root)
            old = commit("2026-01-03", "deleted day", replaced)
            new_member = commit("2026-01-02", "same-count replacement", root)
            late = commit("2025-11-01", "previously unseen day", root)
            merge = commit("2026-01-04", "merge", new_member, late)
            future = commit("2026-01-06", "held for cutoff", merge)
            proven = {"fingerprint": "b" * 64, "basis": "c" * 64, "count": 1}
            graph = native_groups(
                GitObjects(path, {}), HeadResolution(future, 5, False, tree_oid=tree),
                {"accepted_head": old, "accepted_tree": tree, "reachable_commits": 3,
                 "census_membership": {"2026-01-01/non_merge": proven}}, "2026-01-04", set(),
            )
            self.assertEqual(graph.retained, {"2026-01-01/non_merge": proven})
            self.assertEqual([node["oid"] for node in graph.groups["2025-11-01"]], [late])
            self.assertEqual([node["oid"] for node in graph.groups["2026-01-02"]], [new_member])
            self.assertEqual(graph.groups["2026-01-03"], [])
            self.assertEqual(graph.groups["2026-01-04"][0]["parents"], [new_member])
            self.assertEqual(graph.groups["2026-01-04"][0]["parent_count"], 2)
            self.assertEqual(graph.next_eligible_date, "2026-01-06")


if __name__ == "__main__": unittest.main()
