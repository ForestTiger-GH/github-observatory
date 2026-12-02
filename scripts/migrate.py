"""Convert the pre-cutover daily-v1 evidence in a separate, offline data tree."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import pathlib
import shutil
import tempfile
from collections import Counter, defaultdict
from typing import Any

import daily

METADATA = (
    "description", "visibility", "archived", "fork", "created_at", "updated_at", "pushed_at",
    "github_repository_size_kb", "stars", "forks", "subscribers",
)
LEGACY_ACTIVITY = ("commits", "legacy_changed_file_occurrences", "legacy_commits_with_unknown_changed_files")
REGISTRY_FIELDS = ("repository_id", "name", "full_name", "description", "visibility", "archived",
                   "first_seen_at", "last_seen_at", "present_on_last_scan")
RUN_COUNTS = ("repositories_seen", "repositories_succeeded", "repositories_with_errors")
RUN_FIELDS = ("run_id", "date_utc", "mode", "started_at", "finished_at", "outcome", "limitation_code") + RUN_COUNTS
SOURCE_FIELDS = ("run_id", "date_utc", "repository_id", "repository_name", "family", "status",
                 "legacy_status", "observed_at", "limitation_code")
PROVENANCE_SUFFIXES = ("run_id", "source_revision", "metric_profile", "observed_at", "basis", "status")
LEGACY_PROFILES = {
    "metadata": "legacy_repository_snapshot",
    "history": "legacy_canonical_activity",
    "flow": "legacy_graphql_all_reachable_known_sum",
    "stock": "legacy_tree_blob_count",
    "github_languages": "legacy_github_languages",
    "views": "legacy_github_daily_traffic",
    "clones": "legacy_github_daily_traffic",
    "referrers": "legacy_github_rolling_traffic",
    "paths": "legacy_github_rolling_traffic",
}
LEGACY_STATUS = {"history": "partial", "flow": "not_observed", "stock": "partial"}
BASIC_FIELDS = ("schema_version", "date_utc", "record_type", "repository_id", "repository_name",
                "repository_full_name", "data_cutoff_utc", "observation_basis", "observed_at", "run_id",
                "limitation_code")
REPOSITORY_FIELDS = (BASIC_FIELDS + METADATA + LEGACY_ACTIVITY +
                     ("discovery_status", "flow_currency", "stock_count_status", "stock_bytes_status",
                      "canonical_commits_observed", "files_present", "views_count", "views_uniques",
                      "clones_count", "clones_uniques") +
                     tuple(f"{family}_{suffix}" for family in LEGACY_PROFILES for suffix in PROVENANCE_SUFFIXES) +
                     tuple(f"{family}_{suffix}" for family in ("referrers", "paths")
                           for suffix in ("window_basis", "top_n_limit", "returned_count")))
DETAIL_FIELDS = {
    "github_language": ("language", "github_language_bytes"),
    "traffic_referrer": ("traffic_referrer",),
    "traffic_path": ("traffic_path", "traffic_title"),
}
ROLLING_FIELDS = ("traffic_count", "traffic_uniques", "traffic_window_basis", "traffic_top_n_limit",
                  "traffic_returned_count")
TOP_FAMILIES = {"referrers": "traffic_referrer", "paths": "traffic_path"}
OBSERVED_FROM_RUN = "legacy_run_start"


def _rows(path: pathlib.Path, required: tuple[str, ...]):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or set(required) - set(header):
            raise ValueError(f"Invalid predecessor header in {path.name}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Predecessor row width differs from header in {path.name}")
            yield row


def _supported(row: dict[str, str], fields: tuple[str, ...], scope: str) -> None:
    extras = sorted(key for key, value in row.items() if value and key not in fields)
    if extras:
        raise ValueError(f"Unmapped populated fields in {scope}: {', '.join(extras)}")


def _expect(row: dict[str, str], **values: str) -> None:
    inconsistent = sorted(key for key, value in values.items() if row.get(key, "") != value)
    if inconsistent:
        raise ValueError(f"Predecessor evidence disagrees for {', '.join(inconsistent)}")


def _unique(rows, key_fields: tuple[str, ...], scope: str) -> dict:
    result = {}
    for row in rows:
        key = tuple(row[field] for field in key_fields)
        if not all(key) or key in result:
            raise ValueError(f"Missing or duplicate predecessor key in {scope}")
        result[key] = row
    return result


def _canonical_date(value: str) -> str:
    result = dt.date.fromisoformat(value).isoformat()
    if value != result:
        raise ValueError("Predecessor requires canonical UTC dates")
    return result


def _sealed_layout(source: pathlib.Path):
    days = {}
    services = defaultdict(list)
    for path in sorted(source.rglob("*")):
        if path.is_symlink():
            raise ValueError("Symlinks are not part of the predecessor archive")
        if path.is_dir():
            continue
        parts = path.relative_to(source).parts
        if parts == ("repositories.csv",):
            continue
        if len(parts) == 3 and parts[0] == "daily" and path.suffix == ".csv":
            date = _canonical_date(path.stem)
            if date[:4] != parts[1] or date in days:
                raise ValueError("Mismatched or duplicate predecessor day path")
            days[date] = path
        elif len(parts) == 4 and parts[0] == "_collection" and path.name in ("runs.csv", "sources.csv"):
            _canonical_date(f"{parts[1]}-{parts[2]}-01")
            services[path.stem].append(path)
        else:
            raise ValueError("Unknown file in predecessor archive")
    if not days:
        raise ValueError("Predecessor archive contains no daily data")
    return days, services


def _read_services(source: pathlib.Path, paths: dict, days: dict):
    registries = _unique(_rows(source / "repositories.csv", REGISTRY_FIELDS), ("repository_id",), "registry")
    registry = {key[0]: row for key, row in registries.items()}
    for row in registry.values():
        _supported(row, REGISTRY_FIELDS, "registry")
    runs = {}
    run_dates = set()
    run_times = set()
    for path in paths["runs"]:
        for row in _rows(path, RUN_FIELDS):
            _supported(row, RUN_FIELDS, "collection run")
            _expect(row, outcome="legacy_observation", limitation_code="legacy_outcome_not_coverage")
            run_id, date, started = row["run_id"], row["date_utc"], row["started_at"]
            if (not run_id.startswith("legacy-") or run_id in runs or date in run_dates or started in run_times
                    or date not in days or started[:7] != path.parent.parent.name + "-" + path.parent.name
                    or row["mode"] not in ("collect", "backfill")):
                raise ValueError("Unexpected legacy run identity, mode, time, or day")
            runs[run_id] = row
            run_dates.add(date)
            run_times.add(started)
    if not runs:
        raise ValueError("Pinned conversion requires its recorded collection runs")
    cohorts = defaultdict(dict)
    source_keys = set()
    for path in paths["sources"]:
        for row in _rows(path, SOURCE_FIELDS):
            _supported(row, SOURCE_FIELDS, "collection source")
            _expect(row, status="legacy_observation", limitation_code="legacy_status_not_metric_coverage")
            run_id, repo_id, family = row["run_id"], row["repository_id"], row["family"]
            run = runs.get(run_id)
            key = (run_id, repo_id, family)
            if (not run or repo_id not in registry or key in source_keys
                    or row["observed_at"][:7] != path.parent.parent.name + "-" + path.parent.name):
                raise ValueError("Unexpected legacy source identity, timestamp, or duplicate")
            _expect(row, date_utc=run["date_utc"], observed_at=run["started_at"])
            source_keys.add(key)
            cohorts[run["date_utc"]].setdefault(repo_id, {})[family] = row
    for run in runs.values():
        cohort = cohorts[run["date_utc"]]
        if (row_count := str(len(cohort))) != run["repositories_seen"] or (
            run["repositories_succeeded"], run["repositories_with_errors"]
        ) != (row_count, "0"):
            raise ValueError("Pinned conversion requires every legacy cohort and run count to reconcile")
    return registry, runs, cohorts, len(source_keys)


def _provenance(row: dict, kind: str, runs: dict, family: str = "") -> dict[str, str]:
    prefix = f"{family}_" if family else ""
    observed = row.get(prefix + "observed_at", "")
    if not observed:
        return {}
    profile = LEGACY_PROFILES[kind]
    run = runs.get(row.get(prefix + "run_id"))
    basis_field = prefix + "basis" if family else "observation_basis"
    _expect(row, **{prefix + "metric_profile": profile, basis_field: "legacy_observation"})
    if not row.get(prefix + "source_revision", "").startswith("legacy-") or not run or run["started_at"] != observed:
        raise ValueError("Legacy family provenance lacks its recorded run")
    if family:
        _expect(row, **{prefix + "status": LEGACY_STATUS.get(kind, "complete")})
    return {"observation_basis": OBSERVED_FROM_RUN, "observed_at": observed, "metric_profile": profile}


def _facts(row: dict, fields: tuple[str, ...]) -> dict[str, str]:
    return {field: row.get(field, "") for field in fields}


def _plain(row: dict) -> dict[str, str]:
    return {key: value for key, value in row.items() if value != ""}


class DayConversion:
    def __init__(self, date: str, run: dict, runs: dict, cohort: dict, registry: dict,
                 counts: Counter):
        self.date = date
        self.run = run
        self.runs = runs
        self.cohort = cohort
        self.registry = registry
        self.counts = counts
        self.expected: dict[tuple, dict] = {}

    def add(self, kind: str, repo_id: str = "", **fields: Any) -> None:
        row = _plain(daily.blank_row(kind, repo_id, self.date, **fields))
        key = daily.row_key(row)
        if key in self.expected:
            raise ValueError("Two predecessor facts map to one canonical key")
        self.expected[key] = row

    def _read_old_day(self, path: pathlib.Path):
        source_controls = {}
        details = defaultdict(list)
        cutoff = (dt.date.fromisoformat(self.date) + dt.timedelta(days=1)).isoformat() + "T00:00:00Z"
        for row in _rows(path, BASIC_FIELDS):
            _expect(row, schema_version="daily-v1", date_utc=self.date, data_cutoff_utc=cutoff)
            kind, repo_id = row["record_type"], row["repository_id"]
            if repo_id not in self.registry:
                raise ValueError("Predecessor day references an unknown repository ID")
            if kind == "repository":
                if repo_id in source_controls:
                    raise ValueError("Duplicate predecessor repository control")
                _supported(row, REPOSITORY_FIELDS, kind)
                _expect(row, observation_basis="mixed_families", flow_currency="unknown",
                        limitation_code="legacy_measurements_not_reconstructed", discovery_status="not_observed")
                source_controls[repo_id] = row
            elif kind in DETAIL_FIELDS:
                extra = ROLLING_FIELDS if kind != "github_language" else ()
                _supported(row, BASIC_FIELDS + ("metric_profile", "source_revision") + DETAIL_FIELDS[kind] + extra, kind)
                _expect(row, limitation_code="legacy_run_start_timestamp")
                details[repo_id, kind].append(row)
            else:
                raise ValueError("Unsupported predecessor row type in one-time legacy conversion")
        if any(repo_id not in source_controls for repo_id, _ in details) or set(self.cohort) - set(source_controls):
            raise ValueError("Predecessor observation or sighting lacks a repository control")
        return source_controls, details

    def _coverage(self, repo_id: str, kind: str, status: str) -> None:
        self.add("coverage", repo_id, family="stock", coverage_kind=kind, status=status)

    def _convert_repository(self, row: dict, details: dict) -> None:
        repo_id = row["repository_id"]
        provenance = {family: _provenance(row, family, self.runs, family) for family in LEGACY_PROFILES}
        for family, value in provenance.items():
            if not value:
                inactive = {f"{family}_{key}": "" for key in PROVENANCE_SUFFIXES if key != "status"}
                _expect(row, **inactive, **{f"{family}_status": "not_observed"})
        observations = [value["observed_at"] for value in provenance.values() if value]
        if observations:
            assembly = self.runs.get(row["run_id"], {})
            _expect(row, observed_at=max(observations))
            if assembly.get("started_at") != row["observed_at"]:
                raise ValueError("Legacy assembly does not summarize its family clocks")
        else:
            _expect(row, observed_at="", run_id="")
        if not observations and repo_id not in self.cohort:
            registered = self.registry[repo_id]
            _expect(row, repository_name=registered["name"], repository_full_name=registered["full_name"])
            self.counts["unobserved_placeholders_removed"] += 1
        else:
            self.add("repository", repo_id, **self._sighting(repo_id, row, provenance))

        names = _facts(row, ("repository_name", "repository_full_name"))
        if provenance["metadata"]:
            self.add("metadata", repo_id, **names, **provenance["metadata"], status="complete", **_facts(row, METADATA))
            self.counts["metadata_snapshots"] += 1
        else:
            _expect(row, **dict.fromkeys(METADATA, ""))

        if provenance["stock"]:
            stock_status = row.get("stock_count_status", "")
            if stock_status not in ("complete", "partial", "not_observed"):
                raise ValueError("Unmapped predecessor stock count status")
            if (stock_status == "complete") != bool(row.get("files_present")):
                raise ValueError("Legacy stock count status and value disagree")
            _expect(row, stock_bytes_status="not_observed")
            self.add("stock_total", repo_id, **provenance["stock"], status="partial",
                     **_facts(row, ("files_present", "canonical_commits_observed")))
            self._coverage(repo_id, "stock_count", stock_status)
            self._coverage(repo_id, "stock_bytes", row["stock_bytes_status"])
            head_status = "complete" if row.get("canonical_commits_observed") else "not_observed"
            self._coverage(repo_id, "stock_head_commits", head_status)
            self.counts["stock_snapshots"] += 1
        else:
            _expect(row, files_present="", canonical_commits_observed="", stock_count_status="", stock_bytes_status="")

        if provenance["history"]:
            _expect(row, flow_observed_at=provenance["history"]["observed_at"], flow_run_id=row["history_run_id"])
            if any(not row.get(field) for field in LEGACY_ACTIVITY):
                raise ValueError("Legacy activity row lacks one of its original integers")
            self.add("legacy_activity", repo_id, **provenance["history"], status="partial", currency="unknown",
                     **_facts(row, LEGACY_ACTIVITY))
            self.counts["legacy_activity_rows"] += 1
        else:
            _expect(row, **dict.fromkeys(LEGACY_ACTIVITY + ("flow_observed_at",), ""))

        for family in ("views", "clones"):
            values = {field: row.get(f"{family}_{field}", "") for field in ("count", "uniques")}
            if provenance[family]:
                if not all(values.values()):
                    raise ValueError("Legacy Traffic bucket lacks one of its original integers")
                self.add("traffic_daily", repo_id, family=family, **provenance[family], status="complete", **values)
                self.counts[f"{family}_buckets"] += 1
            elif any(values.values()):
                raise ValueError("Legacy Traffic bucket has quantities without provenance")

        for family in TOP_FAMILIES:
            if not provenance[family]:
                _expect(row, **{f"{family}_{key}": "" for key in ("returned_count", "top_n_limit", "window_basis")})
        self._lists(repo_id, row, provenance, details)

    def _sighting(self, repo_id: str, row: dict, provenance: dict) -> dict[str, str]:
        if repo_id not in self.cohort:
            if not provenance["metadata"]:
                registered = self.registry[repo_id]
                _expect(row, repository_name=registered["name"], repository_full_name=registered["full_name"])
            return {}
        source_rows = self.cohort[repo_id]
        if set(source_rows) != {"metadata", "github_languages", "history", "traffic"}:
            raise ValueError("Pinned cohort lacks one of its four source outcomes")
        name = source_rows["metadata"]["repository_name"]
        if any(source["repository_name"] != name for source in source_rows.values()):
            raise ValueError("Legacy cohort outcome labels disagree for one stable ID")
        owner, sep, recorded_name = row["repository_full_name"].partition("/")
        if not sep or recorded_name != name or row["repository_name"] != name:
            raise ValueError("No coherent dated repository label for an observed member")
        mode = self.run["mode"]
        outcomes = {family: source["legacy_status"] for family, source in source_rows.items()}
        if mode == "collect":
            traffic = "ok" if row.get("visibility") == "public" else "ok_aggregate_only_private"
            if (row.get("visibility") not in ("public", "private", "internal")
                    or provenance["metadata"].get("observed_at") != self.run["started_at"]):
                raise ValueError("Legacy metadata or visibility does not corroborate its source outcome")
            expected = dict(metadata="ok", github_languages="ok", traffic=traffic)
        else:
            if provenance["metadata"] or provenance["github_languages"] or any(provenance[x] for x in TOP_FAMILIES):
                raise ValueError("Legacy backfill carries unexpected current snapshot evidence")
            expected = dict(metadata="skipped_backfill_current_snapshot",
                            github_languages="skipped_backfill_current_snapshot", traffic="ok_closed_days_only")
        if outcomes != {**expected, "history": "full_canonical_history_closed_days"}:
            raise ValueError("Legacy source outcome requires an explicit conversion rule")
        self.counts["positive_sightings"] += 1
        self.counts.update(f"source:{family}:{status}" for family, status in outcomes.items())
        return dict(repository_name=name, repository_full_name=f"{owner}/{name}", present_on_scan="true",
                    status="complete", observed_at=self.run["started_at"], observation_basis=OBSERVED_FROM_RUN)

    def _lists(self, repo_id: str, control: dict, provenance: dict, details: dict) -> None:
        in_collect = repo_id in self.cohort and self.run["mode"] == "collect"
        for family in ("github_languages", *TOP_FAMILIES):
            kind = TOP_FAMILIES.get(family, "github_language")
            items = details.get((repo_id, kind), [])
            prov = provenance[family]
            if bool(items) != bool(prov):
                raise ValueError("Legacy list control and detail presence disagree")
            if not in_collect:
                if items:
                    raise ValueError("Legacy list lies outside its recorded collection attempt")
                continue
            observed = self.run["started_at"]
            if prov and prov["observed_at"] != observed:
                raise ValueError("Legacy list belongs to a different acquisition")
            prov = dict(observed_at=observed, observation_basis=OBSERVED_FROM_RUN, metric_profile=LEGACY_PROFILES[family])
            if family == "github_languages":
                self.add("github_languages", repo_id, **prov, status="complete", returned_count=len(items))
            elif control.get("visibility") != "public":
                if items:
                    raise ValueError("Legacy private navigation detail cannot be published")
                self.add("traffic_top", repo_id, family=family, **prov, status="not_applicable",
                         limitation_code="private_navigation_suppressed")
                continue
            else:
                names = _facts(control, ("repository_name", "repository_full_name"))
                self.add("traffic_top", repo_id, family=family, **prov, **names, visibility="public",
                         status="complete" if items else "partial", returned_count=len(items), top_n_limit=10,
                         window_basis="source_rolling_window", limitation_code="" if items else "legacy_empty_list_unverified")
                if items:
                    _expect(control, **{f"{family}_returned_count": str(len(items)),
                                        f"{family}_top_n_limit": "10", f"{family}_window_basis": "source_rolling_window"})
            self.counts[f"{family}_lists"] += 1
            if not items:
                self.counts[f"{family}_empty_lists"] += 1
            for row in items:
                item_provenance = _provenance(row, family, self.runs)
                if not item_provenance or item_provenance["observed_at"] != observed:
                    raise ValueError("Legacy list item does not match the observed list provenance")
                # v1 detail labels were filled from the final registry, rather than the dated source.
                registered = self.registry[repo_id]
                _expect(row, repository_name=registered["name"], repository_full_name=registered["full_name"])
                if family == "github_languages":
                    values = _facts(row, DETAIL_FIELDS[kind])
                    if not all(values.values()):
                        raise ValueError("Legacy language item has a missing name or value")
                else:
                    _expect(row, traffic_window_basis="source_rolling_window", traffic_top_n_limit="10",
                            traffic_returned_count=str(len(items)))
                    values = dict(count=row.get("traffic_count", ""), uniques=row.get("traffic_uniques", ""))
                    if not all(values.values()):
                        raise ValueError("Legacy rolling Traffic item has a missing quantity")
                    if kind == "traffic_referrer":
                        values["referrer"] = row["traffic_referrer"]
                    else:
                        values.update(_facts(row, DETAIL_FIELDS[kind]))
                self.add(kind, repo_id, **values)
                self.counts[f"{family}_items"] += 1

    def convert(self, path: pathlib.Path):
        controls, details = self._read_old_day(path)
        if self.run:
            stamp = self.run["started_at"]
            self.add("day", status="complete", repositories_seen=self.run["repositories_seen"],
                     observed_at=stamp, observation_basis=OBSERVED_FROM_RUN)
            self.add("collection_run", run_id=self.run["run_id"], mode=self.run["mode"], outcome="legacy_observed",
                     attempt_role="target", started_at=stamp, finished_at=self.run["finished_at"],
                     metric_profile="legacy_closed_history_collection", observation_basis=OBSERVED_FROM_RUN,
                     **_facts(self.run, RUN_COUNTS))
        else:
            self.add("day", status="not_observed", limitation_code="legacy_cohort_not_observed")
        for row in controls.values():
            self._convert_repository(row, details)
        return list(self.expected.values())


def _check_derived_registry(registry: dict, sightings: dict, metadata: dict, last_scan: str) -> None:
    for repo_id, row in registry.items():
        seen = sightings.get(repo_id, [])
        latest = metadata.get(repo_id, {})
        if not seen or not latest:
            raise ValueError("Predecessor registry includes a fact without dated evidence")
        _expect(row, first_seen_at=min(seen), last_seen_at=max(seen),
                present_on_last_scan=str(max(seen) == last_scan).lower(),
                name=latest.get("repository_name", ""), full_name=latest.get("repository_full_name", ""),
                **_facts(latest, ("description", "visibility", "archived")))


def migrate(source: str | pathlib.Path, output: str | pathlib.Path, *, replace: bool = False) -> dict[str, Any]:
    """Reconcile the pinned legacy daily corpus by typed key, then install the isolated output."""
    source = pathlib.Path(source).resolve()
    output = pathlib.Path(output)
    if output.is_symlink():
        raise ValueError("Migration output cannot be a symbolic link")
    output = output.resolve()
    if not source.is_dir() or not (source / "repositories.csv").is_file():
        raise ValueError("Migration requires the pre-cutover observations directory")
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("Migration source and output must be separate directory trees")
    if output.exists() and not replace:
        raise FileExistsError("Output exists; use --replace for an intentional complete reconversion")
    if output.exists() and not output.is_dir():
        raise ValueError("Migration output must be a directory")
    paths, service_paths = _sealed_layout(source)
    registry, runs, cohorts, source_count = _read_services(source, service_paths, paths)
    daily_runs = {run["date_utc"]: run for run in runs.values()}
    counts = Counter(day_files=len(paths), repositories=len(registry), legacy_runs=len(runs), legacy_source_rows=source_count)
    sightings = defaultdict(list)
    metadata = {}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".migration-", dir=output.parent) as work_dir:
        work = pathlib.Path(work_dir)
        staged = work / "output"
        digest = hashlib.sha256()
        for date, path in paths.items():
            converter = DayConversion(date, daily_runs.get(date, {}), runs, cohorts[date], registry, counts)
            rows = converter.convert(path)
            target = daily.write_day(staged, date, rows)
            reloaded = {daily.row_key(row): _plain(row) for row in daily.read_day(staged, date)}
            if reloaded != converter.expected:
                raise ValueError("Keyed reconciliation changed an admitted record or field")
            for row in reloaded.values():
                repo_id = row.get("repository_id")
                if row["record_type"] == "repository" and row.get("present_on_scan") == "true":
                    sightings[repo_id].append(row["observed_at"])
                if row["record_type"] == "metadata":
                    if row["observed_at"] > metadata.get(repo_id, {}).get("observed_at", ""):
                        metadata[repo_id] = row
            counts["output_rows"] += len(reloaded)
            digest.update(date.encode("ascii") + b"\x00" + hashlib.sha256(target.read_bytes()).digest())
        if set(daily.list_days(staged)) != set(paths):
            raise ValueError("Keyed reconciliation changed the set of archive days")
        _check_derived_registry(registry, sightings, metadata, max(run["started_at"] for run in runs.values()))
        if sum(value for key, value in counts.items() if key.startswith("source:")) != source_count:
            raise ValueError("Keyed reconciliation failed to represent all recorded source outcomes")
        if not output.exists():
            os.replace(staged, output)
        else:
            if not replace:
                raise FileExistsError("Output was created during conversion")
            # Keep the backup outside temporary staging so a failed restoration
            # still leaves the last coherent tree available for recovery.
            previous = pathlib.Path(tempfile.mkdtemp(prefix=".migration-backup-", dir=output.parent))
            backup = previous / "observations"
            try:
                os.replace(output, backup)
                try:
                    os.replace(staged, output)
                except BaseException:
                    os.replace(backup, output)
                    raise
                shutil.rmtree(backup)
            finally:
                if not backup.exists():
                    previous.rmdir()
    return {"counts": dict(counts), "daily_sha256": digest.hexdigest(), "reconciliation": "exact_by_typed_key"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    parser.add_argument("--replace", action="store_true", help="Intentionally replace an existing converted output")
    args = parser.parse_args(argv)
    report = migrate(args.source, args.output, replace=args.replace)
    print(json.dumps(report, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
