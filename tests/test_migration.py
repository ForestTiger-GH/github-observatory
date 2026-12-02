"""Recorded quantities survive conversion; unavailable historical facts stay blank."""
from __future__ import annotations

import csv
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import daily
from migrate import migrate


def write(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.source = self.root / "old"
        self.out = self.root / "observations"
        write(self.source / "repositories.csv", ("repository_id", "name", "full_name", "description", "visibility", "archived", "first_seen_at", "last_seen_at", "present_on_last_scan"), [
            dict(repository_id="12", name="demo", full_name="owner/demo", description="", visibility="public", archived="false", first_seen_at="2026-01-03T02:00:00Z", last_seen_at="2026-01-04T02:00:00Z", present_on_last_scan="true")
        ])
        write(self.source / "demo" / "repository.csv", ("data_date_utc", "observed_at", "repository_id", "name", "full_name", "description", "visibility", "archived", "fork", "created_at", "updated_at", "pushed_at", "size_kb", "files", "files_status", "commits", "stars", "forks", "subscribers"), [
            dict(data_date_utc="2026-01-02", observed_at="2026-01-03T02:00:00Z", repository_id="12", name="demo", full_name="owner/demo", description="", visibility="public", archived="false", fork="false", created_at="2026-01-01T10:00:00Z", updated_at="2026-01-02T10:00:00Z", pushed_at="2026-01-02T11:00:00Z", size_kb="25", files="3", files_status="exact", commits="4", stars="0", forks="0", subscribers="1")
        ])
        write(self.source / "demo" / "activity.csv", ("activity_date_utc", "commits", "changed_file_occurrences", "commits_with_unknown_changed_files", "last_observed_at"), [
            dict(activity_date_utc="2026-01-01", commits="4", changed_file_occurrences="13", commits_with_unknown_changed_files="1", last_observed_at="2026-01-04T02:00:00Z")
        ])
        write(self.source / "demo" / "languages.csv", ("data_date_utc", "observed_at", "language", "bytes"), [
            dict(data_date_utc="2026-01-02", observed_at="2026-01-03T02:00:00Z", language="Python", bytes="2048")
        ])
        write(self.source / "demo" / "traffic" / "views.csv", ("traffic_date_utc", "count", "uniques", "last_observed_at"), [
            dict(traffic_date_utc="2026-01-02", count="0", uniques="0", last_observed_at="2026-01-03T02:00:00Z")
        ])
        write(self.source / "demo" / "traffic" / "paths.csv", ("data_date_utc", "observed_at", "path", "title", "count", "uniques"), [
            dict(data_date_utc="2026-01-02", observed_at="2026-01-03T02:00:00Z", path="/owner/demo", title="Demo", count="7", uniques="3")
        ])
        write(self.source / "_collection" / "runs.csv", ("data_date_utc", "started_at", "finished_at", "mode", "repositories_seen", "repositories_succeeded", "repositories_with_errors"), [
            dict(data_date_utc="2026-01-02", started_at="2026-01-03T02:00:00Z", finished_at="2026-01-03T02:01:00Z", mode="collect", repositories_seen="1", repositories_succeeded="1", repositories_with_errors="0")
        ])
        write(self.source / "_collection" / "repository-status.csv", ("data_date_utc", "observed_at", "repository_id", "repository_name", "metadata_status", "languages_status", "activity_status", "traffic_status"), [
            dict(data_date_utc="2026-01-02", observed_at="2026-01-03T02:00:00Z", repository_id="12", repository_name="demo", metadata_status="ok", languages_status="ok", activity_status="full_canonical_history_closed_days", traffic_status="ok")
        ])

    def test_exact_recorded_values_and_empty_new_measurements(self):
        report = migrate(self.source, self.out)
        self.assertEqual(report["counts"]["activity_rows"], 1)
        self.assertEqual(report["counts"]["output_source_rows"], 4)
        day1 = daily.read_day(self.out, "2026-01-01")
        row1 = next(r for r in day1 if r["record_type"] == "repository")
        self.assertEqual(str(row1["commits"]), "4")
        self.assertEqual(str(row1["legacy_changed_file_occurrences"]), "13")
        self.assertEqual(str(row1["legacy_commits_with_unknown_changed_files"]), "1")
        self.assertEqual(row1["file_change_occurrences"], "")
        self.assertEqual(row1["non_merge_commits"], "")
        self.assertEqual(row1["merge_commits"], "")
        day2 = daily.read_day(self.out, "2026-01-02")
        row2 = next(r for r in day2 if r["record_type"] == "repository")
        self.assertEqual(row2["commits"], "")  # Sparse old activity is not a measured zero.
        self.assertEqual(str(row2["files_present"]), "3")
        self.assertEqual(row2["file_bytes_present"], "")
        self.assertEqual(str(row2["views_count"]), "0")
        self.assertEqual(row2["clones_count"], "")
        self.assertEqual(row2["stock_observed_at"], "2026-01-03T02:00:00Z")
        self.assertEqual(row2["stock_basis"], "legacy_observation")
        language = next(r for r in day2 if r["record_type"] == "github_language")
        self.assertEqual(str(language["github_language_bytes"]), "2048")
        rolling = next(r for r in day2 if r["record_type"] == "traffic_path")
        self.assertEqual(rolling["traffic_path"], "/owner/demo")
        self.assertEqual(rolling["traffic_window_start_utc"], "")
        self.assertFalse(any(r["record_type"].startswith("material_") for r in day1 + day2))
        self.assertTrue((self.source / "demo" / "activity.csv").exists())

    def test_activity_replay_preserves_original_stock_count_provenance(self):
        snapshot_path = self.source / "demo" / "repository.csv"
        with snapshot_path.open(newline="") as handle:
            reader = csv.DictReader(handle)
            fields, snapshots = reader.fieldnames, list(reader)
        snapshots[0]["data_date_utc"] = "2026-09-22"
        snapshots[0]["observed_at"] = "2026-09-23T02:00:00Z"
        write(snapshot_path, fields, snapshots)
        activity_path = self.source / "demo" / "activity.csv"
        with activity_path.open(newline="") as handle:
            reader = csv.DictReader(handle)
            fields, activity = reader.fieldnames, list(reader)
        activity.append(dict(activity_date_utc="2026-09-22", commits="2", changed_file_occurrences="7", commits_with_unknown_changed_files="0", last_observed_at="2026-12-01T02:00:00Z"))
        write(activity_path, fields, activity)
        migrate(self.source, self.out)
        control = next(row for row in daily.read_day(self.out, "2026-09-22") if row["record_type"] == "repository")
        self.assertEqual(control["canonical_commits_observed"], "4")
        self.assertEqual(control["stock_observed_at"], "2026-09-23T02:00:00Z")
        self.assertEqual(control["stock_metric_profile"], "legacy_tree_blob_count")
        self.assertEqual(control["commits"], "2")
        self.assertEqual(control["history_observed_at"], "2026-12-01T02:00:00Z")
        self.assertEqual(control["history_metric_profile"], "legacy_canonical_activity")

    def test_failed_conversion_keeps_existing_output_and_source(self):
        self.out.mkdir()
        marker = self.out / "keep.txt"
        marker.write_text("last-good")
        with self.assertRaises(FileExistsError):
            migrate(self.source, self.out)
        write(self.source / "demo" / "unrecognized.csv", ("x",), [{"x": "1"}])
        with self.assertRaises(ValueError):
            migrate(self.source, self.out, replace=True)
        self.assertEqual(marker.read_text(), "last-good")

    def test_no_identity_inference_from_name(self):
        (self.source / "demo" / "repository.csv").write_text("data_date_utc,repository_id\n2026-01-02,999\n")
        with self.assertRaises(ValueError):
            migrate(self.source, self.out)
        self.assertFalse(self.out.exists())

    def test_conversion_is_deterministic(self):
        migrate(self.source, self.out)
        original = {p.relative_to(self.out): p.read_bytes() for p in self.out.rglob("*.csv")}
        migrate(self.source, self.out, replace=True)
        current = {p.relative_to(self.out): p.read_bytes() for p in self.out.rglob("*.csv")}
        self.assertEqual(original, current)


if __name__ == "__main__":
    unittest.main()
