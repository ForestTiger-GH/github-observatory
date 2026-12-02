"""Convert admitted legacy observations without inventing historical measurements."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import pathlib
import shutil
import tempfile
import uuid
from collections import Counter, defaultdict
from typing import Any

import daily

UTC = dt.timezone.utc
REGISTRY_FIELDS = (
    "repository_id", "name", "full_name", "description", "visibility", "archived",
    "first_seen_at", "last_seen_at", "present_on_last_scan",
)
FAMILIES = (
    "discovery", "metadata", "history", "flow", "stock", "github_languages",
    "views", "clones", "referrers", "paths",
)


def _rows(path: pathlib.Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _token(*parts: Any) -> str:
    return "legacy-" + str(uuid.uuid5(uuid.NAMESPACE_URL, "|".join(map(str, parts))))


def _cutoff(day: str) -> str:
    value = dt.date.fromisoformat(day) + dt.timedelta(days=1)
    return value.isoformat() + "T00:00:00Z"


def _write_registry(path: pathlib.Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REGISTRY_FIELDS, lineterminator="\n")
        writer.writeheader()
        for row in sorted(rows, key=lambda x: int(x["repository_id"])):
            writer.writerow({key: row.get(key, "") for key in REGISTRY_FIELDS})


def migrate(source: str | pathlib.Path, output: str | pathlib.Path, *, replace: bool = False) -> dict[str, Any]:
    """Build all canonical outputs in staging, then replace the output directory.

    This is a conversion of recorded evidence. It performs no network calls, source
    replay, source deletion, or inference that sparse activity denotes zero.
    """
    source = pathlib.Path(source).resolve()
    output = pathlib.Path(output).resolve()
    if not source.is_dir() or not (source / "repositories.csv").is_file():
        raise ValueError("Migration source must contain repositories.csv")
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("Migration source and output must be separate directory trees")
    if output.exists() and not replace:
        raise FileExistsError("Output exists; use --replace for an intentional complete reconversion")
    registry = _rows(source / "repositories.csv")
    by_id = {row["repository_id"]: row for row in registry}
    if len(by_id) != len(registry) or any(not key.isdecimal() for key in by_id):
        raise ValueError("Registry repository IDs must be unique decimal strings")
    by_name = {row["name"]: row for row in registry}
    if len(by_name) != len(registry):
        raise ValueError("Registry names must uniquely locate recorded input directories")
    counts: Counter[str] = Counter()
    sums: Counter[str] = Counter()
    days: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    details: dict[str, list[dict[str, Any]]] = defaultdict(list)
    creation_dates: dict[str, str] = {}
    source_statuses = _rows(source / "_collection" / "repository-status.csv")
    source_runs = _rows(source / "_collection" / "runs.csv")
    runs_by_started = {row["started_at"]: row for row in source_runs}

    def run_id(observed: str) -> str:
        known = runs_by_started.get(observed, {})
        return _token("run", observed, known.get("mode", "unattributed"), known.get("data_date_utc", ""))

    def control(day: str, repository_id: str) -> dict[str, Any]:
        dt.date.fromisoformat(day)
        if repository_id not in by_id:
            raise ValueError("Source row references an unknown stable repository ID")
        row = days[day].get(repository_id)
        if row is None:
            meta = by_id[repository_id]
            row = daily.blank_row("repository", repository_id, day)
            row.update(
                repository_name=meta["name"], repository_full_name=meta["full_name"],
                observation_basis="mixed_families", data_cutoff_utc=_cutoff(day),
                flow_currency="unknown", limitation_code="legacy_measurements_not_reconstructed",
            )
            for family in FAMILIES:
                row[family + "_status"] = "not_observed"
            days[day][repository_id] = row
        return row

    def provenance(row: dict[str, Any], family: str, observed: str, profile: str, *, status: str = "complete") -> None:
        row.update({
            family + "_run_id": run_id(observed),
            family + "_source_revision": _token(row["repository_id"], family, row["date_utc"], observed),
            family + "_metric_profile": profile,
            family + "_observed_at": observed,
            family + "_basis": "legacy_observation",
            family + "_status": status,
        })
        if observed and observed > str(row.get("observed_at", "")):
            row["observed_at"] = observed
            row["run_id"] = run_id(observed)

    def detail(kind: str, day: str, repo_id: str, observed: str, profile: str, **fields: Any) -> dict[str, Any]:
        meta = by_id[repo_id]
        row = daily.blank_row(kind, repo_id, day)
        row.update(
            repository_name=meta["name"], repository_full_name=meta["full_name"],
            run_id=run_id(observed), source_revision=_token(repo_id, kind, day, observed),
            metric_profile=profile, observation_basis="legacy_observation",
            observed_at=observed, data_cutoff_utc=_cutoff(day),
            limitation_code="legacy_run_start_timestamp", **fields,
        )
        details[day].append(row)
        return row

    known_paths = {source / "repositories.csv", source / "_collection" / "runs.csv", source / "_collection" / "repository-status.csv"}
    for folder in sorted(path for path in source.iterdir() if path.is_dir() and path.name != "_collection"):
        if folder.name not in by_name:
            raise ValueError("Unregistered input directory cannot be assigned a repository identity")
        repo = by_name[folder.name]
        repo_id = repo["repository_id"]
        path = folder / "repository.csv"
        known_paths.add(path)
        for old in _rows(path):
            if old.get("repository_id") != repo_id:
                raise ValueError("Repository snapshot ID disagrees with registry identity")
            day, observed = old["data_date_utc"], old.get("observed_at", "")
            row = control(day, repo_id)
            for old_key, key in (
                ("name", "repository_name"), ("full_name", "repository_full_name"),
                ("description", "description"), ("visibility", "visibility"),
                ("archived", "archived"), ("fork", "fork"), ("created_at", "created_at"),
                ("updated_at", "updated_at"), ("pushed_at", "pushed_at"),
                ("size_kb", "github_repository_size_kb"), ("stars", "stars"),
                ("forks", "forks"), ("subscribers", "subscribers"),
                ("commits", "canonical_commits_observed"),
            ):
                row[key] = old.get(old_key, "")
            if old.get("created_at"):
                creation_dates[repo_id] = old["created_at"][:10]
            provenance(row, "metadata", observed, "legacy_repository_snapshot")
            status = old.get("files_status", "")
            if status in {"exact", "exact_empty_repository"} and old.get("files", "") != "":
                row["files_present"] = old["files"]
                row["stock_count_status"] = "complete"
                sums["files_present"] += int(old["files"])
            else:
                row["stock_count_status"] = "partial" if status == "unknown_truncated" else "not_observed"
            row["stock_bytes_status"] = "not_observed"
            provenance(row, "stock", observed, "legacy_tree_blob_count", status="partial")
            counts["repository_snapshots"] += 1
            for key in ("size_kb", "commits", "stars", "forks", "subscribers"):
                if old.get(key, "") != "":
                    sums[key] += int(old[key])

        path = folder / "activity.csv"
        known_paths.add(path)
        for old in _rows(path):
            day, observed = old["activity_date_utc"], old.get("last_observed_at", "")
            row = control(day, repo_id)
            row["commits"] = old.get("commits", "")
            row["legacy_changed_file_occurrences"] = old.get("changed_file_occurrences", "")
            row["legacy_commits_with_unknown_changed_files"] = old.get("commits_with_unknown_changed_files", "")
            provenance(row, "flow", observed, "legacy_graphql_all_reachable_known_sum", status="not_observed")
            provenance(row, "history", observed, "legacy_canonical_activity", status="partial")
            counts["activity_rows"] += 1
            for key in ("commits", "changed_file_occurrences", "commits_with_unknown_changed_files"):
                if old.get(key, "") != "":
                    sums["activity_" + key] += int(old[key])

        path = folder / "languages.csv"
        known_paths.add(path)
        language_days: Counter[tuple[str, str]] = Counter()
        for old in _rows(path):
            day, observed = old["data_date_utc"], old.get("observed_at", "")
            provenance(control(day, repo_id), "github_languages", observed, "legacy_github_languages")
            detail("github_language", day, repo_id, observed, "legacy_github_languages", language=old["language"], github_language_bytes=old.get("bytes", ""))
            language_days[(day, observed)] += 1
            counts["language_rows"] += 1
            if old.get("bytes", "") != "":
                sums["language_bytes"] += int(old["bytes"])
        for (day, _), n in language_days.items():
            if "github_languages_returned_count" in daily.DAILY_FIELDS:
                control(day, repo_id)["github_languages_returned_count"] = n

        for family in ("views", "clones"):
            path = folder / "traffic" / (family + ".csv")
            known_paths.add(path)
            for old in _rows(path):
                day, observed = old["traffic_date_utc"], old.get("last_observed_at", "")
                row = control(day, repo_id)
                row[family + "_count"] = old.get("count", "")
                row[family + "_uniques"] = old.get("uniques", "")
                provenance(row, family, observed, "legacy_github_daily_traffic")
                counts[family + "_rows"] += 1
                for key in ("count", "uniques"):
                    if old.get(key, "") != "":
                        sums[family + "_" + key] += int(old[key])

        for family, kind, source_key, target_key in (
            ("referrers", "traffic_referrer", "referrer", "traffic_referrer"),
            ("paths", "traffic_path", "path", "traffic_path"),
        ):
            path = folder / "traffic" / (family + ".csv")
            known_paths.add(path)
            grouped: Counter[tuple[str, str]] = Counter()
            for old in _rows(path):
                day, observed = old["data_date_utc"], old.get("observed_at", "")
                row = control(day, repo_id)
                # Only a recorded public snapshot establishes publication eligibility.
                visibility = row.get("visibility") or repo.get("visibility")
                if visibility != "public":
                    raise ValueError("Private rolling Traffic detail is outside the publication boundary")
                provenance(row, family, observed, "legacy_github_rolling_traffic")
                fields = {target_key: old[source_key], "traffic_count": old.get("count", ""), "traffic_uniques": old.get("uniques", ""), "traffic_window_basis": "source_rolling_window", "traffic_top_n_limit": 10}
                if family == "paths":
                    fields["traffic_title"] = old.get("title", "")
                detail(kind, day, repo_id, observed, "legacy_github_rolling_traffic", **fields)
                grouped[(day, observed)] += 1
                counts[family + "_rows"] += 1
                for key in ("count", "uniques"):
                    if old.get(key, "") != "":
                        sums[family + "_" + key] += int(old[key])
            for (day, _), n in grouped.items():
                row = control(day, repo_id)
                row[family + "_returned_count"] = n
                row[family + "_top_n_limit"] = 10
                row[family + "_window_basis"] = "source_rolling_window"
            for item in details.values():
                for row in item:
                    if row["repository_id"] == repo_id and row["record_type"] == kind:
                        row["traffic_returned_count"] = grouped[(row["date_utc"], row["observed_at"])]

    unknown = [path for path in source.rglob("*.csv") if path not in known_paths]
    if unknown:
        raise ValueError("Unrecognized legacy CSV family; conversion would omit source evidence")

    # Source status evidence is retained in service tables without interpreting old
    # success strings as modern measurement completeness.
    service_sources: list[dict[str, Any]] = []
    for old in source_statuses:
        observed, day, repo_id = old.get("observed_at", ""), old["data_date_utc"], old["repository_id"]
        control(day, repo_id)
        for old_key, family in (("metadata_status", "metadata"), ("languages_status", "github_languages"), ("activity_status", "history"), ("traffic_status", "traffic")):
            service_sources.append({
                "run_id": run_id(observed), "date_utc": day, "repository_id": repo_id,
                "repository_name": old.get("repository_name", ""), "family": family,
                "observed_at": observed, "status": "legacy_observation",
                "limitation_code": "legacy_status_not_metric_coverage", "legacy_status": old.get(old_key, ""),
            })
    service_runs = [{
        "run_id": run_id(old["started_at"]), "publication_id": "", "date_utc": old["data_date_utc"],
        "mode": old["mode"], "started_at": old["started_at"], "finished_at": old.get("finished_at", ""),
        "outcome": "legacy_observation", "repositories_seen": old.get("repositories_seen", ""),
        "repositories_succeeded": old.get("repositories_succeeded", ""),
        "repositories_with_errors": old.get("repositories_with_errors", ""),
        "limitation_code": "legacy_outcome_not_coverage",
    } for old in source_runs]

    # Registry is last-known discovery evidence, not historical daily metadata.
    # Add explicit unknown control rows for the applicable population on source days.
    for day in list(days):
        for repo_id in by_id:
            created = creation_dates.get(repo_id)
            if created and created <= day:
                control(day, repo_id)

    output.parent.mkdir(parents=True, exist_ok=True)
    staging = pathlib.Path(tempfile.mkdtemp(prefix=".migration-", dir=output.parent))
    backup: pathlib.Path | None = None
    try:
        _write_registry(staging / "repositories.csv", registry)
        for day in sorted(days):
            rows = list(days[day].values()) + details.get(day, [])
            daily.write_day(staging, day, rows)
            counts["output_rows"] += len(rows)
        for table, records, timestamp in (("runs", service_runs, "started_at"), ("sources", service_sources, "observed_at")):
            months: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for row in records:
                months[row[timestamp][:7]].append(row)
            for month_records in months.values():
                daily.write_service(staging, table, month_records, month_records[0][timestamp])
        target_sums: Counter[str] = Counter()
        for path in (staging / "daily").rglob("*.csv"):
            for row in _rows(path):
                if row["record_type"] == "repository":
                    for key, target in (("files_present", "files_present"), ("size_kb", "github_repository_size_kb"), ("commits", "canonical_commits_observed"), ("stars", "stars"), ("forks", "forks"), ("subscribers", "subscribers"), ("activity_commits", "commits"), ("activity_changed_file_occurrences", "legacy_changed_file_occurrences"), ("activity_commits_with_unknown_changed_files", "legacy_commits_with_unknown_changed_files")):
                        if row.get(target, "") != "":
                            target_sums[key] += int(row[target])
                    for family in ("views", "clones"):
                        for key in ("count", "uniques"):
                            target = family + "_" + key
                            if row.get(target, "") != "":
                                target_sums[target] += int(row[target])
                elif row["record_type"] == "github_language" and row.get("github_language_bytes", "") != "":
                    target_sums["language_bytes"] += int(row["github_language_bytes"])
                elif row["record_type"] in ("traffic_referrer", "traffic_path"):
                    family = "referrers" if row["record_type"] == "traffic_referrer" else "paths"
                    for key in ("count", "uniques"):
                        if row.get("traffic_" + key, "") != "":
                            target_sums[family + "_" + key] += int(row["traffic_" + key])
        if sums != target_sums:
            raise ValueError("Migration reconciliation failed: recorded numeric quantities changed")
        if output.exists():
            backup = output.parent / (".migration-backup-" + uuid.uuid4().hex)
            os.replace(output, backup)
        try:
            os.replace(staging, output)
        except BaseException:
            if backup is not None:
                os.replace(backup, output)
            raise
        if backup is not None:
            shutil.rmtree(backup)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    counts.update(repositories=len(registry), day_files=len(days), legacy_runs=len(source_runs), legacy_status_rows=len(source_statuses), output_source_rows=len(service_sources))
    return {"counts": dict(counts), "source_numeric_checksums": dict(sums), "target_numeric_checksums": dict(target_sums), "reconciliation": "exact", "new_material_rows": 0, "new_unmeasured_fields": "empty"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, default=pathlib.Path("observations"))
    parser.add_argument("--replace", action="store_true", help="Intentionally replace an existing complete converted output")
    args = parser.parse_args(argv)
    report = migrate(args.source, args.output, replace=args.replace)
    print(json.dumps(report, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
