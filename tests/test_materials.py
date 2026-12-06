import base64
import pathlib
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import materials
from github_api import GitHubAPIError


REPO = {"id": "17", "name": "sample", "full_name": "owner/sample"}
PIN_CLOCK = "2026-12-02T02:03:04Z"


def blob(path, oid="blob1", size=10, mode="100644"):
    return {"path": path, "sha": oid, "type": "blob", "size": size, "mode": mode}


def tree(oid, entries, truncated=False):
    return {"sha": oid, "tree": entries, "truncated": truncated}


class Fake:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def get(self, path, params=None):
        self.calls.append((path, params))
        response = self.responses.get((path, tuple(sorted((params or {}).items()))), self.responses.get(path))
        if response is None:
            raise GitHubAPIError(404, "not_found")
        return SimpleNamespace(data=response)

    def graphql(self, query, variables):
        return {"repository": {"databaseId": 17}}


def blob_response(oid, data):
    return {"sha": oid, "size": len(data), "encoding": "base64", "content": base64.b64encode(data).decode()}


class StockTests(unittest.TestCase):
    def test_logical_blob_multiplicity_symlink_and_gitlink(self):
        tree_url = "/repos/owner/sample/git/trees/root-tree"
        fake = Fake({tree_url: tree("root-tree", [
            blob("src/a.py"), blob("src/b.py"), blob("link", "linkblob", 5, "120000"),
            {"path": "src", "sha": "tree", "type": "tree", "mode": "040000"},
            {"path": "module", "sha": "gitlink", "type": "commit", "mode": "160000"},
        ])})
        fields, rows = materials.collect_stock(fake, REPO, "head", {
            "head_tree_oid": "root-tree", "head_observed_at": PIN_CLOCK, "measure_text": False,
        })
        self.assertEqual((fields["files_present"], fields["file_bytes_present"], fields["symlinks_present"], fields["gitlinks_present"]), (3, 25, 1, 1))
        self.assertEqual(fields["observed_at"], PIN_CLOCK)
        self.assertEqual(sum(row["file_bytes_present"] for row in rows), 25)
        self.assertFalse(any(row["kind"] == "gitlink" for row in rows))
        self.assertEqual(fake.calls[0][0], tree_url)

    def test_truncated_recursive_tree_expands_each_shared_subtree_path(self):
        tree_url = "/repos/owner/sample/git/trees/"
        fake = Fake({
            (tree_url + "head", (("recursive", "1"),)): tree("head", [], True),
            tree_url + "head": tree("head", [{"path": name, "sha": "shared", "type": "tree", "mode": "040000"} for name in ("a", "b")]),
            tree_url + "shared": tree("shared", [blob("f.py")]),
        })
        result = materials.read_complete_tree(fake, REPO, "head")
        self.assertTrue(result.complete)
        self.assertEqual({entry["path"] for entry in result.entries}, {"a", "b", "a/f.py", "b/f.py"})
        self.assertEqual(sum(call[0].endswith("shared") for call in fake.calls), 1)

    def test_unverified_tree_identity_or_truncation_cannot_establish_stock(self):
        for invalid in (tree("head-commit", []), {"sha": "head-tree", "tree": []}):
            fake = Fake({
                "/repos/owner/sample/git/commits/head-commit": {"sha": "head-commit", "tree": {"sha": "head-tree"}},
                "/repos/owner/sample/git/trees/head-tree": invalid,
            })
            fields, rows = materials.collect_stock(fake, REPO, "head-commit", {})
            self.assertEqual(fields["stock_status"], "unavailable")
            self.assertNotIn("files_present", fields)
            self.assertEqual(rows, [])

    def test_unknown_byte_size_does_not_remove_exact_count(self):
        entry = blob("src/a.py")
        del entry["size"]
        fake = Fake({"/repos/owner/sample/git/trees/head": tree("head", [entry])})
        fields, rows = materials.collect_stock(fake, REPO, "head-commit", {"head_tree_oid": "head"})
        self.assertEqual(fields["files_present"], 1)
        self.assertNotIn("file_bytes_present", fields)
        self.assertEqual(fields["coverage"]["coverage.stock_bytes"], {"status": "partial", "value": ""})
        self.assertNotIn("file_bytes_present", rows[0])

    def test_empty_tree_is_exact_zero(self):
        fields, rows = materials.collect_stock(Fake({}), REPO, None, {})
        self.assertEqual((fields["files_present"], fields["file_bytes_present"], fields["stock_status"]), (0, 0, "complete"))
        self.assertEqual(fields["text_lines_present"], 0)
        self.assertEqual(rows, [])

    def test_symlink_blob_bytes_do_not_enter_text_totals(self):
        target = b"src/file.py"
        fake = Fake({
            "/repos/owner/sample/git/trees/head": tree("head", [blob("alias", "link", len(target), "120000")]),
            "/repos/owner/sample/git/blobs/link": blob_response("link", target),
        })
        fields, rows = materials.collect_stock(fake, REPO, "head-commit", {"head_tree_oid": "head"})
        self.assertEqual((fields["files_present"], fields["file_bytes_present"]), (1, len(target)))
        self.assertEqual(rows[0]["kind"], "symlink")
        self.assertEqual(fields["coverage"]["coverage.stock_text"]["status"], "not_applicable")
        self.assertNotIn("text_lines_present", fields)

    def test_lfs_pointer_with_declared_extension(self):
        digest = b"a" * 64
        pointer = (b"version https://git-lfs.github.com/spec/v1\next-0-custom sha256:" + digest
                   + b"\noid sha256:" + digest + b"\nsize 12\n")
        self.assertEqual(materials._lfs_size(pointer), 12)
        self.assertIsNone(materials._lfs_size(pointer.replace(b"size 12", b"size -1")))
        self.assertIsNone(materials._lfs_size(pointer.replace(b"size 12", b"size 12\nsize 12")))

    def test_stock_utf8_literal_lfs_and_partial_text(self):
        text = b"\xef\xbb\xbfline\r\n" + "é".encode()
        pointer = b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"a" * 64 + b"\nsize 2048\n"
        fake = Fake({
            "/repos/owner/sample/git/trees/head": tree("head", [
                blob("src/a.py", "text", len(text)), blob("assets/a.pdf", "lfs", len(pointer)), blob("too-big.md", "unknown", 9000),
            ]),
            "/repos/owner/sample/git/blobs/text": blob_response("text", text),
            "/repos/owner/sample/git/blobs/lfs": blob_response("lfs", pointer),
        })
        fields, rows = materials.collect_stock(fake, REPO, "head-commit", {
            "head_tree_oid": "head", "inspect_lfs": True, "max_content_bytes": 1000,
        })
        self.assertEqual(fields["statuses"]["file_bytes_present"], "complete")
        self.assertEqual(fields["coverage"]["coverage.stock_text"], {"status": "partial", "value": 2})
        self.assertEqual(fields["lfs_declared_payload_bytes_present"], 2048)
        self.assertEqual(fields["statuses"]["lfs_declared_payload_bytes_present"], "complete")
        python = next(row for row in rows if row["file_type"] == "py")
        self.assertEqual((python["text_lines_present"], python["text_characters_present"]), (2, 8))
        self.assertNotIn("too-big.md", str(rows))


class GitFixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = pathlib.Path(temporary.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")

    def git(self, *args):
        process = subprocess.run(["git", "-C", str(self.path), *args], stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, check=True)
        return process.stdout.decode().strip()

    def file(self, name, data):
        path = self.path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def commit(self, title):
        self.git("add", "--all")
        self.git("commit", "-qm", title)
        return self.git("rev-parse", "HEAD")

    def flow(self, oid, *parents, **options):
        nodes = [{"oid": oid, "parents": list(parents), "parent_count": len(parents)}]
        return materials.collect_flow(None, REPO, nodes, {"git_repository": self.path, **options})


class FlowTests(GitFixture):
    def test_exact_rename_and_unchanged_source_copy_are_distinct(self):
        self.file("research/a.md", b"first\n")
        self.file("src/module.py", b"code\n")
        root = self.commit("Root")
        self.file("docs/a.md", b"first\n")
        (self.path / "research/a.md").unlink()
        self.file("src/copied.py", b"code\n")
        child = self.commit("Rename and copy")
        fields, rows = self.flow(child, root)
        self.assertEqual((fields["file_change_occurrences"], fields["files_renamed"], fields["files_copied"]), (2, 1, 1))
        self.assertEqual(fields["unique_changed_paths"], 2)
        research = next(row for row in rows if row["role"] == "research")
        docs = next(row for row in rows if row["role"] == "documentation")
        self.assertEqual((research["file_bytes_before"], research["lines_deleted"]), (6, 0))
        self.assertEqual((docs["files_renamed"], docs["file_bytes_after"], docs["lines_added"]), (1, 6, 0))
        self.assertTrue(all(not {"path", "sha", "patch", "content"} & row.keys() for row in rows))

    def test_changed_lf_segments_own_line_unicode_and_byte_measures(self):
        self.file("src/unicode.py", "café".encode())
        root = self.commit("Root")
        self.file("src/unicode.py", "cafés".encode())
        child = self.commit("Modify text")
        fields, _ = self.flow(child, root)
        self.assertEqual((fields["lines_deleted"], fields["characters_deleted"], fields["text_bytes_deleted"]), (1, 4, 5))
        self.assertEqual((fields["lines_added"], fields["characters_added"], fields["text_bytes_added"]), (1, 5, 6))

    def test_binary_transition_retains_old_text_and_new_blob_bytes(self):
        self.file("src/a.py", b"from text\n")
        root = self.commit("Root")
        self.file("src/a.py", b"to\0binary")
        child = self.commit("Replace text")
        fields, _ = self.flow(child, root)
        self.assertEqual(fields["lines_deleted"], 1)
        self.assertEqual(fields["file_bytes_after"], 9)
        self.assertEqual(fields["coverage"]["coverage.flow_text_inserted"]["status"], "not_applicable")
        self.assertNotIn("lines_added", fields)

    def test_merge_uses_first_parent_only(self):
        self.file("main_file", b"root")
        root = self.commit("Root")
        primary = self.git("branch", "--show-current")
        self.git("checkout", "-qb", "side")
        self.file("side_file", b"side")
        side = self.commit("Side")
        self.git("checkout", "-q", primary)
        self.file("primary_file", b"primary")
        first = self.commit("Primary")
        self.git("merge", "--no-ff", "-qm", "Merge", "side")
        merge = self.git("rev-parse", "HEAD")
        fields, _ = self.flow(merge, first, side, history_kind="merge_first_parent")
        self.assertEqual(fields["files_added"], 1)
        self.assertEqual(fields["file_bytes_after"], 4)
        self.assertEqual(fields["unique_changed_paths"], 1)
        root_fields, _ = self.flow(root)
        self.assertEqual(root_fields["files_added"], 1)

    def test_unreadable_source_keeps_exact_operations_and_endpoint_bytes(self):
        self.file("src/a.py", b"old content")
        root = self.commit("Root")
        self.file("src/a.py", b"new")
        child = self.commit("Change")
        fields, rows = self.flow(child, root, max_content_bytes=4)
        self.assertEqual(fields["files_modified"], 1)
        self.assertEqual(fields["file_bytes_before"], 11)
        self.assertEqual(fields["file_bytes_after"], 3)
        self.assertEqual(fields["coverage"]["coverage.flow_text_removed"]["status"], "partial")
        self.assertEqual(fields["coverage"]["coverage.flow_text_inserted"]["status"], "partial")
        self.assertEqual(fields["flow_status"], "partial")
        self.assertNotIn("lines_added", fields)
        self.assertTrue(any(row["kind"] == "unknown" for row in rows))

    def test_empty_channel_is_zero_without_material_source(self):
        fields, rows = materials.collect_flow(None, REPO, [], {"history_kind": "merge_first_parent"})
        self.assertEqual((fields["file_change_occurrences"], fields["unique_changed_paths"], fields["lines_added"]), (0, 0, 0))
        self.assertEqual((fields["flow_status"], rows), ("complete", []))

    def test_native_unavailable_has_no_invented_api_operations(self):
        with mock.patch.object(materials, "_open_git", side_effect=RuntimeError("native_unavailable")):
            fields, rows = materials.collect_flow(Fake({}), REPO, [{"oid": "a" * 40, "parents": []}], {})
        self.assertEqual(fields["flow_status"], "unavailable")
        self.assertNotIn("file_change_occurrences", fields)
        self.assertEqual(rows, [])

    def test_diff_timeout_does_not_remove_operations_or_sizes(self):
        self.file("a.txt", b"old\n")
        root = self.commit("Root")
        self.file("a.txt", b"new\n")
        child = self.commit("Edit")
        fields, _ = self.flow(child, root, max_text_diff_seconds=0)
        self.assertEqual(fields["coverage"]["coverage.flow_operations"]["status"], "complete")
        self.assertEqual(fields["file_bytes_before"], 4)
        control = "coverage.flow_text_inserted"
        self.assertEqual(fields["coverage"][control], {"status": "partial", "value": ""})
        self.assertEqual(fields["limitations"][control], "text_diff_timeout")
        self.assertNotIn("lines_added", fields)


if __name__ == "__main__":
    unittest.main()
