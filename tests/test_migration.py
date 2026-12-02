"""The offline cutover preserves recorded evidence by typed key."""
from __future__ import annotations

import csv
import datetime as dt
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import daily
from migrate import (BASIC_FIELDS, DETAIL_FIELDS, LEGACY_PROFILES, REGISTRY_FIELDS, REPOSITORY_FIELDS,
                     ROLLING_FIELDS, RUN_FIELDS, SOURCE_FIELDS, migrate)


ANCHOR_DAY = "2026-11-30"
EVENT_DAY = "2025-01-02"
REPO_ID = "12"
RUN_ID = "legacy-run-a"
START = "2026-12-01T02:00:00Z"
RUN_END = "2026-12-01T02:01:00Z"
LABELS = {"repository_name": "demo", "repository_full_name": "owner/demo"}
FAMILY_FIELDS = {family + "_status": "not_observed" for family in LEGACY_PROFILES}


def write(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=tuple(dict.fromkeys(fields)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def old_row(record_type, day, **fields):
    cutoff = dt.date.fromisoformat(day) + dt.timedelta(days=1)
    return {
        "schema_version": "daily-v1", "repository_id": REPO_ID, "date_utc": day,
        "record_type": record_type, "data_cutoff_utc": cutoff.isoformat() + "T00:00:00Z",
        **LABELS, **fields,
    }


def provenance(family, status="complete"):
    return {
        f"{family}_run_id": RUN_ID,
        f"{family}_source_revision": "legacy-revision-a",
        f"{family}_metric_profile": LEGACY_PROFILES[family],
        f"{family}_observed_at": START,
        f"{family}_basis": "legacy_observation",
        f"{family}_status": status,
    }


def control(day, **values):
    return old_row("repository", day, observation_basis="mixed_families", flow_currency="unknown",
                   limitation_code="legacy_measurements_not_reconstructed", discovery_status="not_observed",
                   **{**FAMILY_FIELDS, **values})


def select(rows, record_type, **keys):
    return next(row for row in rows if row["record_type"] == record_type
                and all(row.get(field) == value for field, value in keys.items()))


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.source = self.root / "old"
        self.out = self.root / "observations"
        write(self.source / "repositories.csv", REGISTRY_FIELDS, [{
            "repository_id": REPO_ID, "name": "demo", "full_name": "owner/demo", "description": "small\nfixture",
            "visibility": "public", "archived": "false", "first_seen_at": START, "last_seen_at": START,
            "present_on_last_scan": "true",
        }])
        predecessor_service = self.source / "_collection" / "2026" / "12"
        write(predecessor_service / "runs.csv", RUN_FIELDS, [{
            "run_id": RUN_ID, "date_utc": ANCHOR_DAY, "mode": "collect", "started_at": START,
            "finished_at": RUN_END, "outcome": "legacy_observation", "limitation_code": "legacy_outcome_not_coverage",
            "repositories_seen": "1", "repositories_succeeded": "1", "repositories_with_errors": "0",
        }])
        write(predecessor_service / "sources.csv", SOURCE_FIELDS, [
            {"run_id": RUN_ID, "date_utc": ANCHOR_DAY, "observed_at": START, "repository_id": REPO_ID,
             "repository_name": "demo", "family": family, "status": "legacy_observation",
             "legacy_status": status, "limitation_code": "legacy_status_not_metric_coverage"}
            for family, status in (("metadata", "ok"), ("github_languages", "ok"),
                                   ("history", "full_canonical_history_closed_days"), ("traffic", "ok"))
        ])
        self.closed = control(
            ANCHOR_DAY, observed_at=START, run_id=RUN_ID, visibility="public", archived="false", fork="false",
            description="small\nfixture", github_repository_size_kb="25", stars="0", forks="0", subscribers="1",
            files_present="3", canonical_commits_observed="4", stock_count_status="complete", stock_bytes_status="not_observed",
            views_count="0", views_uniques="0", paths_window_basis="source_rolling_window", paths_top_n_limit="10",
            paths_returned_count="1", **provenance("metadata"), **provenance("views"), **provenance("paths"),
            **provenance("stock", status="partial"),
        )
        self.rolling_path = old_row(
            "traffic_path", ANCHOR_DAY, observed_at=START, run_id=RUN_ID, source_revision="legacy-revision-b",
            metric_profile=LEGACY_PROFILES["paths"], observation_basis="legacy_observation",
            limitation_code="legacy_run_start_timestamp", traffic_path="/owner/demo/wiki",
            traffic_title="A, B", traffic_count="7", traffic_uniques="3", traffic_top_n_limit="10",
            traffic_returned_count="1", traffic_window_basis="source_rolling_window",
        )
        self.event = control(
            EVENT_DAY, observed_at=START, run_id=RUN_ID, commits="4",
            legacy_changed_file_occurrences="13", legacy_commits_with_unknown_changed_files="0",
            **provenance("history", status="partial"), **provenance("flow", status="not_observed"),
        )
        self.write_fixtures()

    def write_fixtures(self):
        write(self.source / "daily" / "2025" / f"{EVENT_DAY}.csv", REPOSITORY_FIELDS, [self.event])
        fields = (REPOSITORY_FIELDS + BASIC_FIELDS + ("source_revision", "metric_profile")
                  + DETAIL_FIELDS["traffic_path"] + ROLLING_FIELDS)
        write(self.source / "daily" / "2026" / f"{ANCHOR_DAY}.csv", fields, [self.closed, self.rolling_path])

    def test_exact_recorded_values_and_empty_new_measurements(self):
        report = migrate(self.source, self.out)
        self.assertEqual(report["reconciliation"], "exact_by_typed_key")
        self.assertEqual(report["counts"]["positive_sightings"], 1)
        self.assertEqual(report["counts"]["legacy_activity_rows"], 1)
        self.assertEqual(report["counts"]["legacy_source_rows"], 4)
        self.assertEqual(daily.list_days(self.out), [EVENT_DAY, ANCHOR_DAY])
        event = daily.read_day(self.out, EVENT_DAY)
        admitted = select(event, "legacy_activity")
        self.assertEqual(admitted["commits"], "4")
        self.assertEqual(admitted["legacy_changed_file_occurrences"], "13")
        self.assertEqual(admitted["legacy_commits_with_unknown_changed_files"], "0")
        self.assertEqual(admitted["currency"], "unknown")
        self.assertEqual(admitted["observed_at"], START)
        self.assertEqual(admitted["observation_basis"], "legacy_run_start")
        self.assertEqual(select(event, "repository").get("present_on_scan", ""), "")
        self.assertEqual(select(event, "day")["status"], "not_observed")
        self.assertFalse(any(row["record_type"] in ("history", "material_flow", "flow_total") for row in event))

        closed = daily.read_day(self.out, ANCHOR_DAY)
        self.assertEqual(select(closed, "repository")["present_on_scan"], "true")
        self.assertEqual(select(closed, "metadata")["description"], "small\nfixture")
        stock = select(closed, "stock_total")
        self.assertEqual(stock["files_present"], "3")
        self.assertEqual(stock["canonical_commits_observed"], "4")
        self.assertEqual(stock["observed_at"], START)
        self.assertEqual(stock.get("file_bytes_present", ""), "")
        self.assertEqual(select(closed, "coverage", coverage_kind="stock_count")["status"], "complete")
        self.assertEqual(select(closed, "coverage", coverage_kind="stock_bytes")["status"], "not_observed")
        self.assertEqual(select(closed, "traffic_daily", family="views")["count"], "0")
        self.assertFalse(any(row.get("family") == "clones" for row in closed))
        self.assertEqual(select(closed, "github_languages")["returned_count"], "0")
        empty_top = select(closed, "traffic_top", family="referrers")
        self.assertEqual(empty_top["returned_count"], "0")
        self.assertEqual(empty_top["status"], "partial")
        self.assertEqual(empty_top["limitation_code"], "legacy_empty_list_unverified")
        top = select(closed, "traffic_top", family="paths")
        self.assertEqual(top["returned_count"], "1")
        self.assertEqual(top.get("window_start_utc", ""), "")
        path = select(closed, "traffic_path")
        self.assertEqual((path["traffic_path"], path["count"], path["uniques"]), ("/owner/demo/wiki", "7", "3"))
        attempt = select(closed, "collection_run")
        self.assertEqual((attempt["date_utc"], attempt["started_at"], attempt["finished_at"]), (ANCHOR_DAY, START, RUN_END))
        self.assertEqual(attempt["run_id"], RUN_ID)
        self.assertFalse((self.out / "_collection").exists())
        self.assertFalse((self.out / "repositories.csv").exists())
        self.assertTrue((self.source / "repositories.csv").exists())

    def test_remote_ready_bytes_are_deterministic(self):
        report = migrate(self.source, self.out)
        original = {p.relative_to(self.out): p.read_bytes() for p in self.out.rglob("*.csv")}
        replacement = migrate(self.source, self.out, replace=True)
        current = {p.relative_to(self.out): p.read_bytes() for p in self.out.rglob("*.csv")}
        self.assertEqual(original, current)
        self.assertEqual(report, replacement)

    def test_unmapped_input_does_not_replace_existing_output(self):
        self.out.mkdir()
        marker = self.out / "keep.txt"
        marker.write_text("last-good")
        with self.assertRaises(FileExistsError):
            migrate(self.source, self.out)
        write(self.source / "daily" / "2025" / f"{EVENT_DAY}.csv", REPOSITORY_FIELDS + ("lines_added",),
              [{**self.event, "lines_added": "0"}])
        with self.assertRaisesRegex(ValueError, "Unmapped populated fields"):
            migrate(self.source, self.out, replace=True)
        self.assertEqual(marker.read_text(), "last-good")

    def test_keyed_reconciliation_rejects_a_changed_quantity(self):
        real_write = daily.write_day

        def changed_write(root, date, rows):
            changed = [dict(row) for row in rows]
            if date == EVENT_DAY:
                select(changed, "legacy_activity")["legacy_changed_file_occurrences"] = "12"
            return real_write(root, date, changed)

        with mock.patch.object(daily, "write_day", side_effect=changed_write):
            with self.assertRaisesRegex(ValueError, "Keyed reconciliation"):
                migrate(self.source, self.out)
        self.assertFalse(self.out.exists())

    def test_unsafe_legacy_traffic_path_blocks_public_candidate(self):
        self.rolling_path["traffic_path"] = "/owner/another/private-view"
        self.write_fixtures()
        with self.assertRaises(ValueError):
            migrate(self.source, self.out)
        self.assertFalse(self.out.exists())

    def test_unknown_legacy_status_cannot_be_silently_removed(self):
        path = self.source / "_collection" / "2026" / "12" / "sources.csv"
        with path.open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        rows[0]["legacy_status"] = "error_new_source_failure"
        write(path, SOURCE_FIELDS, rows)
        with self.assertRaisesRegex(ValueError, "outcome requires an explicit conversion rule"):
            migrate(self.source, self.out)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
