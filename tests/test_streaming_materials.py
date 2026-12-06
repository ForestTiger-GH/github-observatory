from copy import deepcopy
from unittest import mock

from test_materials import Fake, GitFixture, REPO, blob, materials, tree
from state import ReconstructionCache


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
        data = b"x" * (materials.STREAM_BLOCK + 255) + "é\r\n尾".encode()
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

    def test_persistent_promisor_stock_resolves_missing_blob_sizes_without_graphql(self):
        _, head, tree_oid = self.stock_source({"data.txt": b"data\n"})
        known_sizes = materials.GitObjects.sizes
        native_run = materials.GitObjects.run
        requested = []

        def sizes(objects, oids):
            return known_sizes(objects, oids) if requested else {}

        def run(objects, args, *other, **options):
            if args[0] == "fetch":
                self.assertIn("--refetch", args)
                requested.extend(args[args.index("origin") + 1:])
                return b""
            return native_run(objects, args, *other, **options)

        with (mock.patch.object(materials.GitObjects, "sizes", sizes),
              mock.patch.object(materials.GitObjects, "run", run)):
            fields, _ = materials.collect_stock(None, REPO, head, {
                "head_tree_oid": tree_oid, "git_repository": self.path, "native_stock": True,
                "native_promisor": True, "native_disk_limits": (self.path, materials.GIB, 0),
            })
        self.assertEqual(len(requested), 1)
        self.assertEqual(fields["file_bytes_present"], 5)
        self.assertEqual(fields["text_lines_present"], 1)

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
        client, head, tree_oid = self.stock_source({"data.txt": b"\xff\xfeA"})
        fields, rows = materials.collect_stock(client, REPO, head, {
            "head_tree_oid": tree_oid, "git_repository": self.path,
        })
        self.assertEqual(rows[0]["kind"], "unknown")
        self.assertEqual(fields["file_bytes_present"], 3)
        self.assertEqual(fields["limitations"]["coverage.stock_text"], "unsupported_encoding")
        self.assertNotIn("text_lines_present", fields)

    def test_stock_retryable_limit_takes_precedence_after_intrinsic_prefix(self):
        client, head, tree_oid = self.stock_source({"a.txt": b"\xff\xfeA", "b.txt": b"data\n"})
        progress = {}
        context = {"head_tree_oid": tree_oid, "git_repository": self.path, "stock_progress": progress}
        fields, _ = materials.collect_stock(client, REPO, head, {**context, "max_total_content_bytes": 3})
        self.assertEqual(fields["limitations"]["coverage.stock_text"], "run_budget")
        self.assertEqual(progress["position"], 1)

        fields, _ = materials.collect_stock(client, REPO, head, {**context, "max_total_content_bytes": 5})
        self.assertEqual(fields["limitations"]["coverage.stock_text"], "unsupported_encoding")
        self.assertEqual(fields["text_lines_present"], 1)
        self.assertEqual(progress, {})

    def test_flow_pair_shares_the_limitation_that_blocks_text_comparison(self):
        self.file("data.txt", b"\xff\xfeA")
        root = self.commit("Unsupported original")
        self.file("data.txt", b"data\n")
        child = self.commit("Decoded replacement")

        limited, _ = self.flow(child, root, max_total_content_bytes=3)
        measured, _ = self.flow(child, root)
        for side in ("removed", "inserted"):
            control = f"coverage.flow_text_{side}"
            self.assertEqual(limited["limitations"][control], "run_budget")
            self.assertEqual(measured["limitations"][control], "unsupported_encoding")

    def test_bom_identified_stock_counts_decoded_lf_and_codepoints(self):
        text = "\ufeffa\u010a🙂\r\n終"
        encodings = ("utf-8", "utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be")
        data = {f"src/{encoding}.txt": text.encode(encoding) for encoding in encodings}
        client, head, tree_oid = self.stock_source(data)
        fields, rows = materials.collect_stock(client, REPO, head, {
            "head_tree_oid": tree_oid, "git_repository": self.path,
        })
        self.assertEqual(fields["file_bytes_present"], sum(map(len, data.values())))
        self.assertEqual(fields["text_lines_present"], 2 * len(encodings))
        self.assertEqual(fields["text_characters_present"], len(text) * len(encodings))
        self.assertEqual([row["kind"] for row in rows], ["text"])

    def test_different_encodings_keep_original_changed_line_bytes(self):
        left, right = "é\r\n", "🙂\r\n"
        source = "\ufeffheader\n" + left + "tail"
        self.file("src/data.txt", source.encode("utf-16-le"))
        root = self.commit("Wide encoding")
        self.file("src/data.txt", source.encode("utf-32-be"))
        recoded = self.commit("Recoding only")
        self.file("src/data.txt", ("\ufeffheader\n" + right + "tail").encode("utf-8"))
        edited = self.commit("Changed line")
        clean, _ = self.flow(recoded, root)
        self.assertNotEqual(clean["file_bytes_before"], clean["file_bytes_after"])
        self.assertEqual((clean["lines_deleted"], clean["lines_added"]), (0, 0))
        changes, _ = self.flow(edited, recoded)
        self.assertEqual((changes["lines_deleted"], changes["lines_added"]), (1, 1))
        self.assertEqual((changes["characters_deleted"], changes["characters_added"]), (len(left), len(right)))
        self.assertEqual(changes["text_bytes_deleted"], len(left.encode("utf-32-be")))
        self.assertEqual(changes["text_bytes_added"], len(right.encode("utf-8")))

    def test_repository_path_encoding_does_not_spread_to_other_paths_of_blob(self):
        classifier = materials.load_rules()
        data = "Описание\n".encode("cp1251")
        encoded_path = "src/stratbox/shared/reference/okved2/_resources/data/meta.csv"
        other_path = "src/unrelated.csv"
        client, head, tree_oid = self.stock_source({encoded_path: data, other_path: data})
        fields, rows = materials.collect_stock(client, {**REPO, "id": 1144531837}, head, {
            "head_tree_oid": tree_oid, "git_repository": self.path, "classifier": classifier,
        })
        self.assertEqual(fields["text_lines_present"], 1)
        self.assertEqual(fields["file_bytes_present"], 2 * len(data))
        self.assertEqual({row["kind"] for row in rows}, {"unknown", "text"})
        self.assertEqual(fields["limitations"]["coverage.stock_text"], "unsupported_encoding")
        self.assertEqual(classifier.classify(encoded_path, "1144531837", content=data)["kind"], "text")
        self.assertEqual(classifier.classify(encoded_path, "99", content=data)["kind"], "unknown")

    def test_completed_tree_blob_and_pair_measurements_survive_reopening_the_cache(self):
        self.file("src/data.txt", b"old content\n")
        root = self.commit("Old")
        root_tree = self.git("rev-parse", "HEAD^{tree}")
        self.file("src/data.txt", "new 🙂\n".encode())
        child = self.commit("Changed")
        tree_oid = self.git("rev-parse", "HEAD^{tree}")
        cache_path = self.path / "measurements.sqlite"
        context = {"native_stock": True, "git_repository": self.path}
        with ReconstructionCache(cache_path) as cache:
            for commit, tree in ((root, root_tree), (child, tree_oid)):
                fields, _ = materials.collect_stock(None, REPO, commit, {
                    **context, "head_tree_oid": tree, "measurement_cache": cache,
                })
                self.assertEqual(fields["stock_status"], "complete")
        with ReconstructionCache(cache_path) as cache:
            with mock.patch.object(materials.GitObjects, "read_blobs", side_effect=AssertionError("remeasured blob")):
                with mock.patch.object(materials, "_stock_tree", side_effect=AssertionError("remeasured tree")):
                    stock, _ = materials.collect_stock(None, REPO, child, {
                        **context, "head_tree_oid": tree_oid, "measurement_cache": cache,
                        "head_observed_at": "2026-01-01T00:00:00Z",
                    })
                flow, _ = self.flow(child, root, measurement_cache=cache)
            self.assertEqual(stock["observed_at"], "2026-01-01T00:00:00Z")
            self.assertEqual(flow["lines_added"], 1)
        with ReconstructionCache(cache_path) as cache:
            with mock.patch.object(materials.GitObjects, "materialize_blob", side_effect=AssertionError("respools blob")):
                reused, _ = self.flow(child, root, measurement_cache=cache)
            self.assertEqual(reused["text_bytes_deleted"], flow["text_bytes_deleted"])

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
