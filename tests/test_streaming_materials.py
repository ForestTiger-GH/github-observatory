from copy import deepcopy
from unittest import mock

from test_materials import Fake, GitFixture, REPO, blob, materials, tree


class StreamingMaterialsTests(GitFixture):
    def stock_source(self, files):
        for name, data in files.items():
            self.file(name, data)
        head = self.commit("Pinned stock")
        tree_oid = self.git("rev-parse", "HEAD^{tree}")
        entries = [blob(name, self.git("rev-parse", "HEAD:" + name), len(data)) for name, data in files.items()]
        client = Fake({"/repos/owner/sample/git/trees/" + tree_oid: tree(tree_oid, entries)})
        return client, head, tree_oid

    def test_native_stock_decodes_code_point_across_blocks(self):
        data = b"x" * (materials.STREAM_BLOCK - 1) + "é\r\n尾".encode()
        client, head, tree_oid = self.stock_source({"src/plain.txt": data})
        stats = {}
        fields, rows = materials.collect_stock(client, REPO, head, {
            "head_tree_oid": tree_oid, "git_repository": self.path, "native_stats": stats,
        })
        self.assertEqual(fields["file_bytes_present"], len(data))
        self.assertEqual(fields["text_lines_present"], 2)
        self.assertEqual(fields["text_characters_present"], len(data.decode()))
        self.assertEqual(rows[0]["kind"], "text")
        self.assertEqual(stats, {"native_blob_objects": 1, "native_blob_bytes": len(data)})

    def test_native_stock_timeout_releases_source_without_losing_exact_tree_facts(self):
        client, head, tree_oid = self.stock_source({"src/plain.txt": b"data\n"})
        native = mock.Mock(side_effect=RuntimeError("run_budget"))
        fields, _ = materials.collect_stock(client, REPO, head, {
            "head_tree_oid": tree_oid, "native_factory": native, "max_http_content_objects": 0,
        })
        self.assertEqual(fields["files_present"], 1)
        self.assertEqual(fields["file_bytes_present"], 5)
        self.assertEqual(fields["coverage"]["coverage.stock_tree"]["status"], "complete")
        self.assertEqual(fields["limitations"]["coverage.stock_text"], "run_budget")
        self.assertNotIn("text_lines_present", fields)

    def test_stock_resumes_a_prefix_from_the_same_pinned_tree(self):
        client, head, tree_oid = self.stock_source({
            "src/a.txt": b"abc\n", "src/b.txt": b"xyz\n", "src/c.txt": b"123\n",
        })
        progress = {}
        context = {"head_tree_oid": tree_oid, "git_repository": self.path, "stock_progress": progress,
                   "max_total_content_bytes": 8}
        fields, _ = materials.collect_stock(client, REPO, head, context.copy())
        self.assertEqual(fields["files_present"], 3)
        self.assertEqual(fields["text_lines_present"], 2)
        self.assertEqual(fields["expected"]["coverage.stock_text"], 3)
        self.assertEqual((progress["tree_oid"], progress["position"]), (tree_oid, 2))
        self.assertEqual(progress["fingerprint"], materials.stock_fingerprint(context))
        self.assertNotIn("src/", repr(progress))

        different_settings = {**context, "stock_progress": deepcopy(progress), "inspect_lfs": True}
        fields, _ = materials.collect_stock(client, REPO, head, different_settings)
        self.assertEqual(fields["text_lines_present"], 2)
        self.assertNotEqual(different_settings["stock_progress"]["fingerprint"], progress["fingerprint"])

        stats = {}
        fields, rows = materials.collect_stock(client, REPO, head, {**context, "native_stats": stats})
        self.assertEqual((fields["files_present"], fields["text_lines_present"]), (3, 3))
        self.assertEqual(fields["coverage"]["coverage.stock_text"]["status"], "complete")
        self.assertEqual(sum(row["text_lines_present"] for row in rows), 3)
        self.assertEqual(stats, {"native_blob_objects": 1, "native_blob_bytes": 4})
        self.assertEqual(progress, {})

    def test_large_myers_diff_preserves_single_mutation_and_git_units(self):
        left = [b"repeat\n"] * 100_000
        right = left.copy()
        left[75_021] = "é@@\r\n".encode()
        right[75_021] = "尾@@\r\n".encode()
        self.file("src/plain.txt", b"".join(left))
        root = self.commit("Root")
        self.file("src/plain.txt", b"".join(right))
        child = self.commit("Edit")
        fields, _ = self.flow(child, root)
        self.assertEqual(fields["file_change_occurrences"], 1)
        self.assertEqual((fields["lines_deleted"], fields["lines_added"]), (1, 1))
        self.assertEqual((fields["characters_deleted"], fields["characters_added"]), (5, 5))
        self.assertEqual((fields["text_bytes_deleted"], fields["text_bytes_added"]), (6, 7))

    def test_unmeasurable_encoding_is_visible_without_binary_assertion(self):
        client, head, tree_oid = self.stock_source({"data.txt": b"\xff\xfeA\x00"})
        fields, rows = materials.collect_stock(client, REPO, head, {
            "head_tree_oid": tree_oid, "git_repository": self.path,
        })
        self.assertEqual(rows[0]["kind"], "unknown")
        self.assertEqual(fields["file_bytes_present"], 4)
        self.assertEqual(fields["limitations"]["coverage.stock_text"], "unsupported_encoding")
        self.assertNotIn("text_lines_present", fields)

    def test_flow_resumes_nonadjacent_additive_subsets_on_same_basis(self):
        self.file("src/a.txt", b"aaa\n")
        self.file("src/b.txt", b"bbbbbbb\n")
        self.file("src/c.txt", b"ccc\n")
        root = self.commit("Root")
        basis = "a" * 64
        progress = {}
        context = {"max_total_content_bytes": 8, "flow_basis": basis, "flow_progress": progress}
        fields, _ = self.flow(root, **context)
        self.assertEqual((fields["files_added"], fields["unique_changed_paths"], fields["lines_added"]), (3, 3, 2))
        self.assertEqual(fields["expected"]["coverage.flow_text_inserted"], 3)
        self.assertEqual((progress["basis"], progress["ranges"]), (basis, [[0, 1], [2, 3]]))
        self.assertNotIn("src/", repr(progress))
        self.assertNotIn(root, repr(progress))
        checkpoint = deepcopy(progress)

        # A distinct membership or measurement setting cannot consume measured positions.
        unrelated, _ = self.flow(root, **{**context, "flow_basis": "b" * 64, "flow_progress": checkpoint})
        self.assertEqual(unrelated["lines_added"], 2)
        self.assertEqual(checkpoint["basis"], "b" * 64)
        checkpoint = deepcopy(progress)
        changed, _ = self.flow(root, **{**context, "max_content_bytes": 9, "flow_progress": checkpoint})
        self.assertEqual(changed["lines_added"], 2)
        self.assertNotEqual(checkpoint["fingerprint"], progress["fingerprint"])

        stats = {}
        fields, rows = self.flow(root, **context, native_stats=stats)
        self.assertEqual((fields["files_added"], fields["unique_changed_paths"], fields["lines_added"]), (3, 3, 3))
        self.assertEqual(fields["text_bytes_added"], 16)
        self.assertEqual(sum(row["lines_added"] for row in rows), 3)
        self.assertEqual(stats, {"native_blob_objects": 1, "native_blob_bytes": 8})
        self.assertEqual(progress, {})

    def test_text_reuses_bounded_prepared_native_operations(self):
        self.file("src/a.txt", b"abc\n")
        root = self.commit("Root")
        prepared = {}
        context = {"head_oid": root, "flow_basis": "a" * 64, "prepared_flow": prepared}
        fields, _ = self.flow(root, **context, measure_text=False)
        self.assertEqual(fields["files_added"], 1)
        self.assertIn("changes", prepared)
        with mock.patch.object(materials, "_native_changes", side_effect=AssertionError("raw comparison repeated")):
            fields, _ = self.flow(root, **context)
        self.assertEqual((fields["files_added"], fields["lines_added"]), (1, 1))
        self.assertEqual(prepared, {})
