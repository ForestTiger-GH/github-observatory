"""One-time projection preserves source facts, dates, and missing evidence."""
from __future__ import annotations

import csv
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import daily
import metadata
from migrate import PROFILE, REQUIRED_FIELDS, migrate


FINAL_DAY = "2026-11-30"
EVENT_DAY = "2025-01-02"
REPO = "12"
STAMP = "2026-12-01T18:18:40Z"
SOURCE = {"observed_at": STAMP, "observation_basis": "legacy_run_start"}
LABEL = {"repository_name": "demo", "repository_full_name": "owner/demo"}


def source_row(kind, day, repo_id=REPO, **fields):
    measurement = {"metric_profile": PROFILE[kind]} if kind in PROFILE else {}
    return {"record_type": kind, "repository_id": repo_id, "schema_version": "daily-v2",
            "date_utc": day, **measurement, **fields}


def index(rows):
    return {(row["metric"], row["item"] or row["language"]): row for row in rows}


class OfflineMigrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        self.source = self.root / "sealed"
        self.output = self.root / "output"
        self.snapshot = [
            source_row("day", FINAL_DAY, "", **SOURCE, status="complete", repositories_seen="1"),
            source_row("repository", FINAL_DAY, **LABEL, **SOURCE, status="complete", present_on_scan="true"),
            source_row("metadata", FINAL_DAY, **LABEL, **SOURCE, status="complete",
                       description="small, old fixture", created_at="2025-01-02T03:04:05Z",
                       visibility="public", archived="false", fork="false",
                       github_repository_size_kb="25", stars="0", forks="2", subscribers="1"),
            source_row("stock_total", FINAL_DAY, **SOURCE, status="partial",
                       files_present="3", canonical_commits_observed="7"),
            source_row("coverage", FINAL_DAY, family="stock", coverage_kind="stock_count", status="complete"),
            source_row("coverage", FINAL_DAY, family="stock", coverage_kind="stock_bytes", status="not_observed"),
            source_row("coverage", FINAL_DAY, family="stock", coverage_kind="stock_head_commits", status="complete"),
            source_row("github_languages", FINAL_DAY, **SOURCE, status="complete", returned_count="1"),
            source_row("github_language", FINAL_DAY, language="Python", github_language_bytes="700"),
            source_row("traffic_daily", FINAL_DAY, **SOURCE, family="views", status="complete", count="0", uniques="0"),
            source_row("traffic_top", FINAL_DAY, **LABEL, **SOURCE, family="paths",
                       status="complete", visibility="public", returned_count="1", top_n_limit="10",
                       window_basis="source_rolling_window"),
            source_row("traffic_path", FINAL_DAY, traffic_path="/owner/demo/wiki", traffic_title="Old title",
                       count="9", uniques="3", rank="1"),
            source_row("traffic_top", FINAL_DAY, **LABEL, **SOURCE, family="referrers", status="partial",
                       limitation_code="legacy_empty_list_unverified", visibility="public", returned_count="0",
                       top_n_limit="10", window_basis="source_rolling_window"),
            source_row("collection_run", FINAL_DAY, "", observation_basis="legacy_run_start",
                       run_id="recorded-run", mode="collect", outcome="legacy_observed",
                       started_at=STAMP, finished_at="2026-12-01T18:30:01Z"),
        ]
        self.events = [
            source_row("day", EVENT_DAY, "", status="not_observed", limitation_code="legacy_cohort_not_observed"),
            source_row("repository", EVENT_DAY),
            source_row("legacy_activity", EVENT_DAY, **SOURCE, status="partial", currency="unknown", commits="3",
                       legacy_changed_file_occurrences="15", legacy_commits_with_unknown_changed_files="0"),
        ]
        self.write(FINAL_DAY, self.snapshot)
        self.write(EVENT_DAY, self.events)

    def write(self, day, records, extra_fields=()):
        path = self.source / "daily" / day[:4] / f"{day}.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=sorted(REQUIRED_FIELDS | set(extra_fields)), lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)

    def test_scoped_evidence_converts_deterministically(self):
        report = migrate(self.source, self.output)
        self.assertEqual(report["reconciliation"], "exact_by_observation_key")
        self.assertEqual(report["counts"]["day_files"], 2)
        self.assertEqual(report["counts"]["archived_attempts"], 1)
        repeated = self.root / "repeated"
        self.assertEqual(migrate(self.source, repeated), report)
        for path in self.output.rglob("*.csv"):
            self.assertEqual(path.read_bytes(), (repeated / path.relative_to(self.output)).read_bytes())

        observations = self.output / "observations"
        self.assertEqual(set(daily.list_days(observations)), {EVENT_DAY, FINAL_DAY})
        rows = index(daily.read_day(observations, FINAL_DAY))
        self.assertEqual(rows["coverage.discovery", ""]["value"], "1")
        self.assertEqual(rows["repository_present", ""]["value"], "1")
        self.assertEqual(rows["files_present", ""]["value"], "3")
        self.assertEqual(rows["files_present", ""]["language"], "")
        self.assertEqual(rows["coverage.stock_files_detail", ""]["status"], "not_observed")
        self.assertEqual(rows["coverage.stock_bytes", ""]["value"], "")
        self.assertEqual(rows["reachable_commits", ""]["value"], "7")
        self.assertEqual(rows["github_language_bytes", "Python"]["value"], "700")
        self.assertEqual(rows["views", ""]["value"], "0")
        self.assertEqual(rows["unique_views", ""]["value"], "0")
        self.assertEqual(rows["views", ""]["observed_at"], STAMP)
        self.assertEqual(rows["views", ""]["time_basis"], "run_start_proxy")
        self.assertEqual(rows["path_views", "/owner/demo/wiki"]["value"], "9")
        self.assertEqual(rows["path_rank", "/owner/demo/wiki"]["value"], "1")
        self.assertEqual(rows["coverage.traffic_paths", ""]["window_start_utc"], "")
        self.assertEqual(rows["coverage.traffic_referrers", ""]["value"], "0")
        self.assertEqual(rows["coverage.traffic_referrers", ""]["status"], "partial")
        self.assertNotIn(("clones", ""), rows)

        historic = index(daily.read_day(observations, EVENT_DAY))
        self.assertEqual(historic["coverage.discovery", ""]["status"], "not_observed")
        self.assertEqual(historic["legacy_observed_commits", ""]["value"], "3")
        self.assertEqual(historic["legacy_changed_file_occurrences", ""]["value"], "15")
        self.assertNotIn(("repository_present", ""), historic)
        self.assertNotIn(("commits", ""), historic)
        catalog = metadata.read(self.output / "metadata" / "repositories.csv")
        self.assertEqual(catalog[0]["description"], "small, old fixture")
        self.assertEqual(catalog[0]["time_basis"], "run_start_proxy")

    def test_old_default_zeroes_do_not_become_observed_empty_stock(self):
        snapshot = next(row for row in self.snapshot if row["record_type"] == "stock_total")
        snapshot.update(canonical_commits_observed="0", files_present="0")
        self.write(FINAL_DAY, self.snapshot)
        report = migrate(self.source, self.output)
        self.assertEqual(report["counts"]["unverified_head_zeros"], 1)
        self.assertEqual(report["counts"]["unverified_tree_zeros"], 1)
        rows = index(daily.read_day(self.output / "observations", FINAL_DAY))
        self.assertNotIn(("reachable_commits", ""), rows)
        self.assertNotIn(("files_present", ""), rows)

    def test_unmapped_populated_rows_are_rejected_without_installing_output(self):
        self.events[-1]["source_revision"] = "newly-populated"
        self.write(EVENT_DAY, self.events, extra_fields=("source_revision",))
        with self.assertRaisesRegex(ValueError, "unhandled populated fields"):
            migrate(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_cannot_overwrite_existing_or_source_tree(self):
        with self.assertRaises(ValueError):
            migrate(self.source, self.source)
        self.output.mkdir()
        with self.assertRaises(FileExistsError):
            migrate(self.source, self.output)

    def test_private_rolling_items_cannot_cross_the_conversion(self):
        snapshot = next(row for row in self.snapshot if row.get("family") == "paths")
        snapshot["visibility"] = "private"
        self.write(FINAL_DAY, self.snapshot)
        with self.assertRaisesRegex(ValueError, "Inconsistent historical rolling"):
            migrate(self.source, self.output)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
