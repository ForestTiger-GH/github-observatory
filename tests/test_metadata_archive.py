import csv
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from sys import path

path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import daily
import metadata
import metadata_archive


D1, D2, D3, D4, D5 = (f"2025-11-0{day}" for day in range(1, 6))
PUSH_A = "2025-10-12T16:20:00Z"
PUSH_B = "2025-11-01T16:20:00Z"
PUSH_C = "2025-11-02T16:20:00Z"


def archive_bytes(day, acquired, *, name="demo/first", push=PUSH_A, rid="1", traffic=False):
    fields = sorted(metadata_archive.ARCHIVE_FIELDS)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerow({"record_type": "day"})
    shared = {"schema_version": "daily-v2", "date_utc": day, "repository_id": rid}
    writer.writerow({
        **shared, "record_type": "metadata", "repository_full_name": name, "visibility": "private",
        "observation_basis": "legacy_run_start", "metric_profile": "legacy_repository_snapshot",
        "observed_at": f"{acquired}T03:00:00Z", "status": "complete", "pushed_at": push,
        "description": "Quoted,\nmultiline description", "archived": "false", "fork": "true",
        "created_at": "2025-02-11T00:00:00Z", **dict.fromkeys(metadata_archive.PROVIDER_METRICS, "2"),
    })
    writer.writerow({**shared, "record_type": "github_languages", "status": "complete", "returned_count": 1,
                     "metric_profile": "legacy_github_languages", "observation_basis": "legacy_run_start",
                     "observed_at": f"{acquired}T03:00:00Z"})
    writer.writerow({**shared, "record_type": "github_language", "language": "Python", "github_language_bytes": 13})
    if traffic:
        proxy = {"observation_basis": "legacy_run_start", "observed_at": f"{acquired}T03:00:00Z"}
        writer.writerow({**shared, **proxy, "record_type": "traffic_daily", "family": "views",
                         "status": "complete", "metric_profile": "legacy_github_daily_traffic", "count": 4, "uniques": 3})
        writer.writerow({**shared, **proxy, "record_type": "traffic_top", "family": "paths", "status": "complete",
                         "metric_profile": "legacy_github_rolling_traffic", "visibility": "public", "returned_count": 1,
                         "top_n_limit": 10, "window_basis": "source_rolling_window", "repository_full_name": name})
        writer.writerow({**shared, "record_type": "traffic_path", "traffic_path": f"/{name}/tree/main", "count": 4,
                         "uniques": 3, "rank": 1})
    return stream.getvalue().encode()


def git(repository, *arguments):
    return subprocess.run(["git", "-C", repository, *arguments], capture_output=True, check=True, text=True).stdout.strip()


def make_archive(repository, partitions):
    repository.mkdir()
    git(repository, "init", "-q")
    for day, content in partitions.items():
        target = repository / "observations" / "daily" / day[:4] / f"{day}.csv"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    git(repository, "add", ".")
    git(repository, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "Archive")
    return git(repository, "rev-parse", "HEAD")


class MetadataArchiveTests(unittest.TestCase):
    def test_selects_exact_metadata_with_source_clock_and_skips_other_records(self):
        content = archive_bytes(D1, D2)
        rows, stock = metadata_archive.archived_evidence(content, D1)
        self.assertEqual(len(rows), 1)
        record = rows["1"]
        self.assertEqual(record["repository_id"], "1")
        self.assertEqual(record["time_basis"], "run_start_proxy")
        self.assertEqual(record["description"], "Quoted,\nmultiline description")
        self.assertEqual(stock["1", "github_push"][0]["value"], PUSH_A)
        self.assertEqual(stock["1", "languages"][1]["value"], "13")
        self.assertEqual(metadata_archive.archived_evidence(content, D1, frozenset({"2"})), ({}, {}))
        with self.assertRaisesRegex(ValueError, "follow its reporting date"):
            metadata_archive.archived_evidence(archive_bytes(D1, D1), D1)

    def test_stages_independent_change_points_and_keeps_later_confirmations(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            repository = base / "source"
            commit = make_archive(repository, {
                D1: archive_bytes(D1, D2),
                D2: archive_bytes(D2, D3, push=PUSH_B),
                D3: archive_bytes(D3, D4, name="demo/renamed", push=PUSH_C),
            })
            root = base / "current" / "observations"
            metadata.write(metadata.path_for(root), [])
            stamp = "2025-11-05T03:04:05Z"
            traffic = daily.row("views", "1", value=17)
            for day in (D1, D2, D3, D4):
                rows = [daily.row("coverage.discovery", status="not_observed")]
                if day in (D2, D4):
                    _, checks = daily.merge_state(root, day, [daily.row(
                        "github_pushed_at", "1", value=PUSH_B, status="complete", repository="demo/first",
                        observed_at=f"{D3 if day == D2 else D5}T03:00:00Z", time_basis="source_observation",
                    )])
                    rows.extend(checks)
                if day == D3:
                    rows.extend([daily.row("coverage.traffic_views", "1", status="complete", observed_at=stamp,
                                           time_basis="source_observation"), traffic,
                                 daily.row("unique_views", "1", value=10)])
                daily.write_day(root, day, rows)

            output = base / "candidate"
            candidate = output / "observations"
            self.assertEqual(metadata_archive.recover(repository, root, output, D1, D3, commit=commit),
                             {"descriptions": 2, "github_push": 2, "languages": 3, "metadata": 3})
            history = metadata.read_history(candidate)["1"]
            self.assertEqual(sorted(history), [D1, D3])
            self.assertEqual(history[D3]["repository"], "demo/renamed")
            self.assertEqual(history[D3]["source_commit"], commit)
            self.assertEqual(daily.read_state_at(candidate, D1, "1", confirmed=True)["github_push"][1][0]["value"], PUSH_A)
            self.assertEqual(daily.read_state_at(candidate, D4, "1", confirmed=True)["github_push"][1][0]["value"], PUSH_B)
            self.assertEqual(daily.read_state_at(candidate, D3, "1", confirmed=True)["github_push"][1][0]["value"], PUSH_C)
            self.assertEqual(daily.family_rows(daily.read_day(root, D3), "1", "views"),
                             daily.family_rows(daily.read_day(candidate, D3), "1", "views"))
            self.assertNotIn("github_push", daily.read_state_at(root, D1, "1", confirmed=True))

            second = base / "second"
            self.assertEqual(metadata_archive.recover(repository, candidate, second, D1, D3, commit=commit),
                             {"descriptions": 0, "github_push": 0, "languages": 0, "metadata": 0})
            self.assertEqual(metadata.read_history(second / "observations")["1"], history)

    def test_traffic_recovers_missing_scopes_without_replacing_admitted_buckets(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            repository = base / "source"
            commit = make_archive(repository, {D1: archive_bytes(D1, D2, traffic=True),
                                                D2: archive_bytes(D2, D3, traffic=True)})
            root = base / "current" / "observations"
            metadata.write(metadata.path_for(root), [])
            daily.write_day(root, D1, [daily.row("coverage.traffic_views", "1", status="complete",
                                                  observed_at=f"{D2}T04:30:00Z"),
                                      daily.row("views", "1", value=19), daily.row("unique_views", "1", value=5)])
            output = base / "candidate"
            counts = metadata_archive.recover(repository, root, output, D1, D2, commit=commit)
            self.assertEqual((counts["views"], counts["paths"]), (1, 2))
            result = output / "observations"
            self.assertEqual(daily.family_rows(daily.read_day(result, D1), "1", "views"), daily.read_day(root, D1))
            filled = {row["metric"]: row for row in daily.read_day(result, D2)}
            self.assertEqual(filled["coverage.traffic_views"]["time_basis"], "run_start_proxy")
            self.assertEqual(filled["views"]["value"], "4")
            self.assertEqual(filled["path_views"]["item"], "/demo/first/tree/main")
            self.assertEqual(filled["path_rank"]["value"], "1")

    def test_live_records_capture_changes_and_keep_archive_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "observations"
            record = metadata.row("1", repository="demo/first", description="one", visibility="public",
                                  observed_at=f"{D2}T03:00:00Z", time_basis="run_start_proxy")
            archived = {"date_utc": D1, **record, "source_commit": "a" * 40}
            self.assertEqual(metadata.merge_history(root, {"1": {D1: archived}})[1], 1)
            live = {**record, "time_basis": "source_observation", "observed_at": f"{D2}T04:00:00Z"}
            self.assertFalse(metadata.record_history(root, D1, [{**live, "description": "attempted rewrite"}]))
            self.assertFalse(metadata.record_history(root, D2, [{**live, "observed_at": f"{D3}T03:00:00Z"}]))
            changed = {**live, "description": "two", "observed_at": f"{D3}T04:00:00Z"}
            self.assertEqual(len(metadata.record_history(root, D2, [changed])), 1)
            self.assertEqual(len(metadata.record_history(root, D2, [
                {**changed, "description": "three", "observed_at": f"{D3}T05:00:00Z"},
            ])), 1)
            rows = metadata.read_history(root)["1"]
            self.assertEqual(rows[D1], archived)
            self.assertEqual(rows[D2]["description"], "three")


if __name__ == "__main__":
    unittest.main()
