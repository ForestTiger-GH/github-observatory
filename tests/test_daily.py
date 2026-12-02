import csv
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import daily


class DailyTests(unittest.TestCase):
    def control(self, day="2026-12-01", **fields):
        return daily.blank_row("repository", "123", day, **fields)

    def material(self, day="2026-12-01", **fields):
        values = dict(history_kind="non_merge", file_extension="md", file_format="markdown", language="Markdown", material_type="research", material_origin="first_party", git_entry_kind="file", content_kind="text")
        values.update(fields)
        return daily.blank_row("material_flow", "123", day, **values)

    def test_unknown_zero_and_inapplicable_survive_roundtrip(self):
        with tempfile.TemporaryDirectory() as root:
            row = self.control(commits=0, lines_added=None, history_status="complete")
            daily.write_day(root, "2026-12-01", [row])
            read = daily.read_day(root, "2026-12-01")[0]
            self.assertEqual(read["commits"], "0")
            self.assertEqual(read["lines_added"], "")
            self.assertEqual(read["github_language_bytes"], "")

    def test_header_keys_and_applicability_are_strict(self):
        row = self.control()
        with self.assertRaises(ValueError): daily.blank_row("repository", "123", "2026-12-01", invented=2)
        with self.assertRaises(ValueError): daily.validate_day([row, row], "2026-12-01")
        with self.assertRaises(ValueError): daily.validate_day([self.material()], "2026-12-01")
        bad = self.material(views_count=1)
        with self.assertRaises(ValueError): daily.validate_day([row, bad], "2026-12-01")
        with self.assertRaises(ValueError): daily.validate_day([self.control(commits="1.5")], "2026-12-01")

    def test_family_repair_preserves_original_snapshot_provenance(self):
        rows = [self.control(stock_metric_profile="stock-v1", stock_observed_at="2026-12-02T02:11:12Z", files_present=10, stock_source_revision="stock-token", commits=2)]
        updated = daily.merge_family(rows, "123", "flow", {"lines_added": 12, "flow_status": "complete", "flow_metric_profile": "api-v1"}, [self.material(lines_added=12)])
        control = updated[0]
        self.assertEqual(control["stock_source_revision"], "stock-token")
        self.assertEqual(control["stock_observed_at"], "2026-12-02T02:11:12Z")
        self.assertEqual(control["files_present"], "10")
        self.assertEqual(control["commits"], "2")
        self.assertEqual(len(updated), 2)

    def test_stale_attempt_preserves_last_good_flow_and_details(self):
        rows = [self.control(flow_source_revision="old", lines_added=14, flow_currency="current"), self.material(lines_added=14)]
        result = daily.merge_family(rows, "123", "flow", {"flow_currency": "stale", "flow_attempted_source_revision": "new", "flow_attempted_status": "partial"}, preserve_values=True)
        self.assertEqual(result[0]["lines_added"], "14")
        self.assertEqual(result[0]["flow_source_revision"], "old")
        self.assertEqual(result[0]["flow_currency"], "stale")
        self.assertEqual(len(result), 2)

    def test_cross_year_selection_requires_every_partition(self):
        with tempfile.TemporaryDirectory() as root:
            daily.write_day(root, "2026-12-31", [self.control("2026-12-31", commits=1, history_status="complete")])
            daily.write_day(root, "2027-01-01", [self.control("2027-01-01", commits=2, history_status="complete")])
            selected = daily.select_days(root, "2026-12-31", "2027-01-01")
            self.assertEqual(daily.aggregate_metric(selected, "commits"), 3)
            with self.assertRaises(ValueError): daily.select_days(root, "2026-12-30", "2027-01-01")

    def test_aggregate_refuses_stock_sum_and_period_distinct_fabrication(self):
        rows = [self.control(files_present=10, unique_changed_paths=2, unique_paths_status="complete", flow_currency="current", operations_status="complete")]
        with self.assertRaises(ValueError): daily.aggregate_metric(rows, "files_present")
        with self.assertRaises(ValueError): daily.aggregate_metric(rows, "unique_changed_paths")
        self.assertEqual(daily.aggregate_metric(rows, "unique_changed_paths", operator="path_days"), 2)
        with self.assertRaises(ValueError): daily.aggregate_metric([self.control(views_uniques=3)], "views_uniques")

    def test_controls_reconcile_without_summing_distincts(self):
        row = self.control(lines_added=12, line_stats_status="complete", unique_changed_paths=1)
        a = self.material(lines_added=5, line_stats_status="complete", unique_changed_paths=1)
        b = self.material(material_type="documentation", lines_added=7, line_stats_status="complete", unique_changed_paths=1)
        daily.validate_day([row, a, b], "2026-12-01")
        b["lines_added"] = "8"
        with self.assertRaises(ValueError): daily.validate_day([row, a, b], "2026-12-01")

    def test_latest_stock_is_whole_snapshot_per_repository(self):
        rows = [self.control("2026-12-01", files_present=10, stock_count_status="complete", stock_observed_at="2026-12-02T02:00:00Z"), self.control("2026-12-02", files_present=12, stock_count_status="complete", stock_observed_at="2026-12-03T02:00:00Z")]
        rows.append(daily.blank_row("repository", "456", "2026-12-02", files_present=4, stock_count_status="complete", stock_observed_at="2026-12-03T02:05:00Z"))
        self.assertEqual(daily.aggregate_metric(rows, "files_present", operator="last"), 16)
        rows[0]["observed_at"] = "2026-12-10T00:00:00Z"  # later flow repair
        self.assertEqual(daily.aggregate_metric(rows, "files_present", operator="last"), 16)

    def test_private_navigation_is_rejected(self):
        detail = daily.blank_row("traffic_path", "123", "2026-12-01", traffic_path="/public-looking")
        with self.assertRaises(ValueError): daily.validate_day([self.control(visibility="private"), detail], "2026-12-01")

    def test_exact_nonzero_control_requires_detail_except_legacy_count(self):
        with self.assertRaises(ValueError): daily.validate_day([self.control(files_present=10, stock_count_status="complete", stock_metric_profile="api-v1")], "2026-12-01")
        daily.validate_day([self.control(files_present=10, stock_count_status="complete", stock_metric_profile="legacy_tree_blob_count")], "2026-12-01")
        with self.assertRaises(ValueError): daily.validate_day([self.control(file_change_occurrences=2, operations_status="complete")], "2026-12-01")

    def test_aggregation_uses_family_status_and_rejects_mixed_methods(self):
        with self.assertRaises(ValueError): daily.aggregate_metric([self.control(views_count=3, views_status="partial")], "views_count")
        self.assertEqual(daily.aggregate_metric([self.control(views_count=3, views_status="complete")], "views_count"), 3)
        with self.assertRaises(ValueError): daily.aggregate_metric([self.control(merge_lines_added=4, merge_line_stats_status="partial")], "merge_lines_added")
        self.assertEqual(daily.aggregate_metric([self.control(merge_lines_added=4, merge_line_stats_status="complete", flow_currency="current")], "merge_lines_added"), 4)
        first = self.control(lines_added=5, line_stats_status="complete", flow_metric_profile="api-v1")
        second = self.control("2026-12-02", lines_added=6, line_stats_status="complete", flow_metric_profile="git-v1")
        with self.assertRaises(ValueError): daily.aggregate_metric([first, second], "lines_added")
        with self.assertRaises(ValueError): daily.aggregate_metric([self.control(text_bytes_added=30, line_stats_status="complete", text_churn_status="partial")], "text_bytes_added")

    def test_event_history_repair_does_not_replace_observed_graph_stock(self):
        rows = [self.control(canonical_commits_observed=21, stock_observed_at="2026-12-02T02:00:00Z", stock_source_revision="stock-old")]
        result = daily.merge_family(rows, "123", "history", {"commits": 5, "history_observed_at": "2026-12-10T02:00:00Z", "history_source_revision": "history-new"})
        self.assertEqual(result[0]["canonical_commits_observed"], "21")
        self.assertEqual(result[0]["stock_observed_at"], "2026-12-02T02:00:00Z")
        with self.assertRaises(ValueError): daily.merge_family(rows, "123", "history", {"canonical_commits_observed": 99})

    def test_failed_replace_leaves_previous_canonical_bytes(self):
        with tempfile.TemporaryDirectory() as root:
            path = daily.write_day(root, "2026-12-01", [self.control(commits=1)])
            before = path.read_bytes()
            with mock.patch.object(daily.os, "replace", side_effect=OSError("interrupted")):
                with self.assertRaises(OSError): daily.write_day(root, "2026-12-01", [self.control(commits=2)])
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(path.parent.glob(".staging-*")), [])

    def test_monthly_service_keeps_distinct_attempts_and_legacy_evidence(self):
        with tempfile.TemporaryDirectory() as root:
            rows = [{"run_id": "a", "started_at": "2026-12-01T04:00:00Z", "outcome": "legacy_observation"}, {"run_id": "b", "started_at": "2026-12-01T05:00:00Z", "outcome": "degraded"}]
            paths = daily.write_service(root, "runs", rows)
            self.assertTrue(str(paths[0]).endswith("2026/12/runs.csv"))
            daily.write_service(root, "runs", rows[:1])
            with paths[0].open() as handle: self.assertEqual(len(list(csv.DictReader(handle))), 2)


if __name__ == "__main__": unittest.main()
