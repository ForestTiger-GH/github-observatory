import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import daily
import materials


REPO = {"id": "17", "name": "sample", "full_name": "owner/sample"}


def context(**extra):
    return {"date_utc": "2026-12-01", "run_id": "attempt-1", "source_revision": "basis-1", **extra}


def blob(path, oid="blob1", size=10, mode="100644"):
    return {"path": path, "sha": oid, "type": "blob", "size": size, "mode": mode}


class Fake:
    def __init__(self, responses, binary=False):
        self.responses = responses
        self.calls = []
        self.binary = binary

    def get(self, path, params=None):
        self.calls.append((path, params))
        response = self.responses.get((path, tuple(sorted((params or {}).items()))), self.responses.get(path))
        if isinstance(response, Exception):
            raise response
        if response is None:
            raise RuntimeError("unexpected_fake_request")
        if isinstance(response, tuple):
            return SimpleNamespace(data=response[0], headers=response[1], status=200)
        return SimpleNamespace(data=response, headers={}, status=200)

    def graphql(self, query, variables):
        return {"repository": {"b" + name[1:]: {"oid": oid, "byteSize": int(oid[4:]) if oid.startswith("size") else 10, "isBinary": self.binary} for name, oid in variables.items() if name.startswith("o") and name != "owner"}}


class StockTests(unittest.TestCase):
    def test_logical_blob_multiplicity_symlink_and_gitlink(self):
        fake = Fake({"/repos/owner/sample/git/trees/head": {"tree": [blob("src/a.py"), blob("src/b.py"), blob("link", "linkblob", 5, "120000"), {"path": "src", "sha": "tree", "type": "tree", "mode": "040000"}, {"path": "module", "sha": "gitlink", "type": "commit", "mode": "160000"}], "truncated": False}})
        fields, rows = materials.collect_stock(fake, REPO, "head", context())
        self.assertEqual((fields["files_present"], fields["file_bytes_present"], fields["symlinks_present"], fields["gitlinks_present"]), (3, 25, 1, 1))
        self.assertEqual(sum(r["file_bytes_present"] for r in rows), 25)
        self.assertFalse(any(r["git_entry_kind"] == "gitlink" for r in rows))
        daily.validate_day([daily.blank_row("repository", "17", "2026-12-01", **fields), *rows], "2026-12-01")

    def test_truncated_recursive_tree_expands_each_shared_subtree_path(self):
        tree_url = "/repos/owner/sample/git/trees/"
        fake = Fake({(tree_url + "head", (("recursive", "1"),)): {"tree": [], "truncated": True}, tree_url + "head": {"tree": [{"path": name, "sha": "shared", "type": "tree", "mode": "040000"} for name in ("a", "b")]}, tree_url + "shared": {"tree": [blob("f.py")]}})
        tree = materials.read_complete_tree(fake, REPO, "head")
        self.assertTrue(tree.complete)
        self.assertEqual({e["path"] for e in tree.entries}, {"a", "b", "a/f.py", "b/f.py"})
        self.assertEqual(sum(c[0].endswith("shared") for c in fake.calls), 1)

    def test_size_unavailable_stays_unknown(self):
        entry = blob("src/a.py")
        del entry["size"]
        fake = Fake({"/repos/owner/sample/git/trees/head": {"tree": [entry], "truncated": False}})
        fields, rows = materials.collect_stock(fake, REPO, "head", context())
        self.assertEqual(fields["files_present"], 1)
        self.assertEqual(fields["file_bytes_present"], "")
        self.assertEqual(fields["stock_bytes_status"], "partial")
        self.assertEqual(rows[0]["file_bytes_present"], "")

    def test_empty_tree_is_exact_zero(self):
        fields, rows = materials.collect_stock(Fake({}), REPO, None, context())
        self.assertEqual((fields["files_present"], fields["file_bytes_present"], fields["stock_status"]), (0, 0, "complete"))
        self.assertEqual(rows, [])

    def test_optional_text_budget_does_not_invent_eligibility(self):
        fake = Fake({"/repos/owner/sample/git/trees/head": {"tree": [blob("src/a.py", size=100)]}})
        fields, rows = materials.collect_stock(fake, REPO, "head", context(measure_text=True, max_content_bytes=10))
        self.assertEqual(rows[0]["stock_text_files_eligible"], "")
        self.assertEqual(fields["stock_text_files_eligible"], "")
        self.assertEqual(fields["text_lines_present"], "")
        self.assertEqual(fields["stock_text_status"], "partial")


class FlowTests(unittest.TestCase):
    def source(self, status="modified", binary=False, additions=2, deletions=1, old="docs/a.md", new="docs/a.md"):
        record = {"filename": new, "status": status, "additions": additions, "deletions": deletions}
        if status == "renamed": record["previous_filename"] = old
        fake = Fake({"/repos/owner/sample/commits/child": {"sha": "child", "parents": [{"sha": "parent"}], "files": [record]}, "/repos/owner/sample/git/trees/parent": {"tree": [blob(old, "size10", 10)]}, "/repos/owner/sample/git/trees/child": {"tree": [blob(new, "size15", 15)]}}, binary=binary)
        node = {"oid": "child", "parents": ["parent"], "parent_count": 1, "changedFilesIfAvailable": 1}
        return fake, node

    def test_rename_directional_classification_and_primary_unique(self):
        fake, node = self.source("renamed", old="docs/a.md", new="research/a.md")
        fields, rows = materials.collect_flow(fake, REPO, [node], context(git_profile="never"))
        research = next(r for r in rows if r["material_type"] == "research")
        docs = next(r for r in rows if r["material_type"] == "documentation")
        self.assertEqual((research["files_renamed"], research["unique_changed_paths"], research["lines_added"], research["file_bytes_after"]), (1, 1, 2, 15))
        self.assertEqual((docs["file_change_occurrences"], docs["unique_changed_paths"], docs["lines_deleted"], docs["file_bytes_before"]), (0, 0, 1, 10))
        self.assertEqual(fields["unique_changed_paths"], 1)
        daily.validate_day([daily.blank_row("repository", "17", "2026-12-01", **fields), *rows], "2026-12-01")
        self.assertTrue(all("path" not in r and "sha" not in r and "patch" not in r for r in rows))

    def test_binary_lines_inapplicable_not_numeric_zero(self):
        fake, node = self.source(binary=True, additions=0, deletions=0)
        fields, rows = materials.collect_flow(fake, REPO, [node], context(git_profile="never"))
        self.assertEqual(rows[0]["binary_file_changes"], 1)
        self.assertEqual((rows[0]["lines_added"], rows[0]["line_stats_status"]), ("", "not_applicable"))
        self.assertEqual(fields["lines_added"], "")

    def test_missing_patch_is_not_proof_of_binary(self):
        fake, node = self.source(binary=None, additions=0, deletions=0)
        fields, rows = materials.collect_flow(fake, REPO, [node], context(git_profile="never"))
        self.assertEqual(rows[0]["unknown_content_file_changes"], 1)
        self.assertEqual(rows[0]["lines_added"], "")
        self.assertEqual(rows[0]["line_stats_status"], "partial")

    def test_object_file_pagination(self):
        base = "/repos/owner/sample/commits/root"
        page1 = {"sha": "root", "parents": [], "files": [{"filename": str(i)} for i in range(100)]}
        page2 = {"sha": "root", "parents": [], "files": [{"filename": "last"}]}
        fake = Fake({(base, (("page", 1), ("per_page", 100))): (page1, {"link": '<https://api.github.com/next>; rel="next"'}), (base, (("page", 2), ("per_page", 100))): page2})
        files, complete, code = materials.iter_commit_file_changes(fake, REPO, {"oid": "root", "parents": [], "changedFilesIfAvailable": 101})
        self.assertEqual((len(files), complete, code), (101, True, ""))

    def test_commit_file_cap_remains_partial(self):
        base = "/repos/owner/sample/commits/root"
        fake = Fake({(base, (("page", page), ("per_page", 100))): {"sha": "root", "parents": [], "files": [{"filename": str(page * 100 + i)} for i in range(100)]} for page in range(1, 31)})
        files, complete, code = materials.iter_commit_file_changes(fake, REPO, {"oid": "root", "parents": []})
        self.assertEqual((len(files), complete, code), (3000, False, "commit_file_cap"))

    def test_merge_requires_explicit_parent_compare(self):
        base = "/repos/owner/sample/compare/first...merge"
        fake = Fake({base: {"merge_base_commit": {"sha": "first"}, "files": []}})
        _, complete, _ = materials.iter_commit_file_changes(fake, REPO, {"oid": "merge", "parents": ["first", "second"], "parent_count": 2})
        self.assertTrue(complete)
        self.assertEqual(fake.calls[0][0], base)


class NativeTests(unittest.TestCase):
    def test_native_root_rename_and_binary_are_coherent(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = pathlib.Path(temporary)
            def git(*args):
                result = subprocess.run(["git", "-C", str(path), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                return result.stdout.decode().strip()
            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            (path / "docs").mkdir()
            (path / "docs" / "a.md").write_text("hello\nworld\n")
            git("add", "."); git("commit", "-qm", "root")
            root = git("rev-parse", "HEAD")
            (path / "research").mkdir()
            git("mv", "docs/a.md", "research/a.md")
            (path / "binary.bin").write_bytes(b"a\x00b")
            git("add", "."); git("commit", "-qm", "rename and binary")
            child = git("rev-parse", "HEAD")
            nodes = [{"oid": root, "parents": [], "parent_count": 0}, {"oid": child, "parents": [root], "parent_count": 1}]
            fields, rows = materials.collect_flow(None, REPO, nodes, context(git_profile="always", git_repository=path, measure_text=True))
            self.assertTrue(fields["flow_metric_profile"].startswith(materials.GIT_PROFILE))
            self.assertEqual(fields["file_change_occurrences"], 3)
            self.assertEqual(fields["files_renamed"], 1)
            self.assertEqual(fields["unique_changed_paths"], 3)
            self.assertEqual(fields["binary_file_changes"], 1)
            self.assertEqual(fields["characters_added"], 12)
            self.assertEqual(fields["text_churn_status"], "complete")
            daily.validate_day([daily.blank_row("repository", "17", "2026-12-01", **fields), *rows], "2026-12-01")
            incomplete = {channel: {"complete": False, "expected": 3001, "expected_known": True, "processed": 0, "limitation": "commit_file_cap"} for channel in ("non_merge", "merge_first_parent")}
            with mock.patch.object(materials, "_api_records", return_value=([], incomplete)):
                auto_fields, _ = materials.collect_flow(None, REPO, nodes, context(git_profile="auto", native_factory=lambda repo, head: path))
            self.assertEqual(auto_fields["flow_metric_profile"], materials.GIT_PROFILE)
            self.assertEqual(auto_fields["file_change_occurrences"], fields["file_change_occurrences"])

    def test_lfs_pointer_validation(self):
        pointer = b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"a" * 64 + b"\nsize 2048\n"
        self.assertEqual(materials._lfs_size(pointer), 2048)
        self.assertIsNone(materials._lfs_size(b"size 2048\n"))


if __name__ == "__main__":
    unittest.main()
