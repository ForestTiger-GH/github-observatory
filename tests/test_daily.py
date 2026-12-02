import csv
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import daily

DAY = "2026-01-03"
INSTANT = "2026-01-04T02:03:00Z"


class DailyTests(unittest.TestCase):
    def row(self, kind, rid="1", day=DAY, **fields):
        return daily.blank_row(kind, rid, day, **fields)

    def partition(self, *rows, day=DAY):
        return [
            self.row("day", "", day, status="complete", repositories_seen=1),
            self.row("repository", "1", day, present_on_scan=True, repository_full_name="owner/repo"),
            *rows,
        ]

    def history(self, *, count=1, revision="census-one", day=DAY):
        return self.row(
            "history", day=day, status="complete", currency="current", source_revision=revision,
            metric_profile="history-v1", commits=count, non_merge_commits=count, merge_commits=0,
        )

    def flow(self, *, basis="census-one", status="complete", channel="non_merge", **fields):
        return self.row(
            "flow_total", status=status, currency="current", source_revision="channel-one",
            basis_revision=basis, history_kind=channel, **fields,
        )

    def detail(self, *, source_revision="", **fields):
        return self.row(
            "material_flow", history_kind="non_merge", status="complete",
            file_extension="py", file_format="python", language="Python",
            material_type="implementation", material_origin="first_party", git_entry_kind="file",
            content_kind="text", source_revision=source_revision, **fields,
        )

    def test_unknown_zero_and_quoted_text_round_trip(self):
        rows = self.partition(
            self.row("metadata", status="complete", description='comma, CR\r LF\n and "quote"', stars=0),
            self.row("traffic_daily", family="clones", status="unavailable"),
            self.row("traffic_daily", family="views", status="complete", count=0, uniques=0),
        )
        with tempfile.TemporaryDirectory() as tmp:
            destination = daily.write_day(tmp, DAY, rows)
            self.assertEqual(list(destination.relative_to(tmp).parts), ["daily", "2026", DAY + ".csv"])
            loaded = daily.read_day(tmp, DAY)
            self.assertEqual(daily.list_days(tmp), [DAY])
            self.assertEqual(loaded, daily.validate_day(rows, DAY))
            self.assertEqual(next(row for row in loaded if row["family"] == "views")["count"], "0")
            self.assertEqual(next(row for row in loaded if row["family"] == "clones")["count"], "")

    def test_duplicate_keys_missing_parent_bad_grain_and_invalid_counts(self):
        viewed = self.row("traffic_daily", family="views", status="complete", count=1, uniques=0)
        for candidate in (
            self.partition(viewed, viewed), self.partition(self.detail()),
            self.partition(self.row("day", "", status="unavailable")),
            self.partition(self.row("traffic_daily", family="clones", status="complete", count=1, uniques=2)),
            self.partition(self.row("coverage", family="flow", history_kind="non_merge", coverage_kind="flow_operations", expected=2, measured=2, unknown=1)),
            [self.row("day", "", status="complete", repositories_seen=1)],
        ):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                daily.validate_day(candidate, DAY)
        with self.assertRaises(ValueError):
            self.row("metadata", count=4)

    def test_csv_counts_are_exact_and_failed_write_keeps_previous_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = daily.write_day(tmp, DAY, self.partition())
            original = path.read_bytes()
            with patch.object(daily.os, "replace", side_effect=OSError):
                with self.assertRaises(OSError):
                    daily.write_day(tmp, DAY, self.partition(self.history()))
            self.assertEqual(original, path.read_bytes())
            with path.open("a", encoding="utf-8") as handle:
                handle.write(",\n")
            with self.assertRaises(ValueError):
                daily.read_day(tmp, DAY)

    def test_history_revision_retracts_only_the_selected_channel(self):
        original = self.partition(
            self.history(), self.flow(file_change_occurrences=2),
            self.detail(file_change_occurrences=2),
            self.flow(channel="merge_first_parent", file_change_occurrences=0),
            self.row("metadata", status="complete", stars=2, observed_at=INSTANT),
        )
        daily.validate_day(original, DAY)
        new_members = self.history(count=2, revision="census-two")
        pending = self.flow(basis="census-two", status="not_observed", limitation_code="pending_replay")
        new_rows = daily.replace_family(original, "1", "history", [new_members])
        new_rows = daily.replace_family(new_rows, "1", "flow", [pending], history_kind="non_merge")
        new_rows = daily.replace_family(
            new_rows, "1", "flow", [self.flow(basis="census-two", channel="merge_first_parent", file_change_occurrences=0)],
            history_kind="merge_first_parent",
        )
        selected = daily.validate_day(new_rows, DAY)
        types = [row["record_type"] for row in selected]
        self.assertNotIn("material_flow", types)
        self.assertEqual(types.count("flow_total"), 2)
        self.assertEqual(next(row["observed_at"] for row in selected if row["record_type"] == "metadata"), INSTANT)
        with self.assertRaises(ValueError):
            daily.validate_day(daily.replace_family(original, "1", "history", [new_members]), DAY)

    def test_detail_currency_and_coverage_cannot_be_bypassed(self):
        rows = self.partition(
            self.history(), self.flow(status="partial", lines_added=1),
            self.detail(lines_added=1),
            self.row("coverage", family="flow", history_kind="non_merge", coverage_kind="flow_lines", status="partial", expected=2, measured=1, unknown=1),
        )
        daily.validate_day(rows, DAY)
        with self.assertRaises(ValueError):
            daily.aggregate_metric(rows, "lines_added", record_type="material_flow", history_kind="non_merge")
        self.assertEqual(daily.aggregate_metric(
            rows, "lines_added", record_type="material_flow", history_kind="non_merge", require_complete=False,
        ), 1)
        with self.assertRaises(ValueError):
            daily.aggregate_metric([self.detail(lines_added=1)], "lines_added", record_type="material_flow", history_kind="non_merge")

    def test_detail_is_validated_against_same_basis_and_totals(self):
        for candidate in (
            self.partition(self.history(), self.flow(lines_added=1), self.detail(lines_added=2)),
            self.partition(self.history(), self.flow(lines_added=1), self.detail(lines_added=1, source_revision="old-channel")),
        ):
            with self.assertRaises(ValueError):
                daily.validate_day(candidate, DAY)
        raw_category = {**self.detail(lines_added=1), "file_extension": "unique-secret-name"}
        with self.assertRaises(ValueError):
            daily.validate_day(self.partition(self.history(), self.flow(lines_added=1), raw_category), DAY)

    def test_public_top_list_requires_own_eligibility_and_safe_scope(self):
        top = self.row(
            "traffic_top", family="paths", visibility="public", status="complete",
            returned_count=1, top_n_limit=10, repository_full_name="owner/repo",
        )
        detail = self.row("traffic_path", traffic_path="/owner/repo/issues", rank=1, count=3, uniques=2)
        daily.validate_day(self.partition(top, detail), DAY)
        for parent, path in (
            ({**top, "visibility": "private"}, detail),
            (top, {**detail, "traffic_path": "/another/repo"}),
            (top, {**detail, "traffic_path": "/owner/repo?secret=1"}),
        ):
            with self.assertRaises(ValueError):
                daily.validate_day(self.partition(parent, path), DAY)

    def test_empty_new_list_does_not_carry_old_snapshot_detail_forward(self):
        later = "2026-01-04"
        old = self.partition(
            self.row("github_languages", status="complete", returned_count=1, metric_profile="linguist"),
            self.row("github_language", language="Python", github_language_bytes=42),
        )
        new = self.partition(
            self.row("github_languages", day=later, status="complete", returned_count=0, metric_profile="linguist"),
            day=later,
        )
        rows = old + new
        self.assertEqual(daily.aggregate_metric(rows, "github_language_bytes", record_type="github_language", operator="first"), 42)
        self.assertIsNone(daily.aggregate_metric(rows, "github_language_bytes", record_type="github_language", operator="last"))

    def test_cross_year_selection_and_scope(self):
        first, next_year = "2026-12-31", "2027-01-01"
        with tempfile.TemporaryDirectory() as tmp:
            for day in (first, next_year):
                daily.write_day(tmp, day, self.partition(self.history(day=day), day=day))
            self.assertEqual(daily.aggregate_metric(daily.select_days(tmp, first, next_year), "commits"), 2)
            with self.assertRaises(ValueError):
                daily.select_days(tmp, "2026-12-30", next_year)
            planning = daily.read_planning_rows(tmp, first)
            self.assertEqual([row["record_type"] for row in planning], ["day", "repository", "history"])
