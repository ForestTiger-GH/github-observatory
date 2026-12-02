"""Typed, compact daily observations and atomic partition publication.

Source paths, object IDs, bodies and per-commit records have no storage field.
Unknown values are empty cells; zero is always a measured value.
"""
from __future__ import annotations

import csv
import datetime as dt
import os
import pathlib
import re
import tempfile
from collections import defaultdict
from collections.abc import Iterable, Mapping
from typing import Any

SCHEMA_VERSION = "daily-v1"
UTC = dt.timezone.utc
RECORD_TYPES = ("repository", "material_flow", "material_stock", "github_language", "traffic_referrer", "traffic_path")
FAMILIES = ("discovery", "metadata", "history", "flow", "stock", "github_languages", "views", "clones", "referrers", "paths")
PROVENANCE_SUFFIXES = ("run_id", "source_revision", "metric_profile", "classifier_version", "classifier_fingerprint", "observed_from", "observed_to", "observed_at", "status", "basis")
MATERIAL_DIMENSIONS = ("file_extension", "file_format", "language", "material_type", "material_origin", "git_entry_kind", "content_kind")
COMMON_FIELDS = ("schema_version", "metric_profile", "classifier_version", "classifier_fingerprint", "date_utc", "record_type", "repository_id", "repository_name", "repository_full_name", "run_id", "source_revision", "observed_at", "observed_from", "observed_to", "data_cutoff_utc", "observation_basis")
OPERATION_FIELDS = ("files_added", "files_modified", "files_deleted", "files_renamed", "files_copied", "files_type_changed", "files_unknown")
FLOW_QUANTITIES = OPERATION_FIELDS + ("file_change_occurrences", "unique_changed_paths", "binary_file_changes", "text_file_changes", "unknown_content_file_changes", "lines_added", "lines_deleted", "file_bytes_before", "file_bytes_after", "text_bytes_added", "text_bytes_deleted", "characters_added", "characters_deleted")
FLOW_COVERAGE = ("commits_expected", "commits_processed", "file_changes_expected", "file_changes_processed", "unique_paths_occurrences_processed", "line_stats_eligible", "line_stats_measured", "line_stats_unknown", "size_sides_expected", "size_sides_measured", "size_sides_unknown", "text_sides_expected", "text_sides_measured", "text_sides_unknown", "operation_classification_units_known", "operation_classification_units_unknown", "side_classification_units_known", "side_classification_units_unknown", "content_occurrences_measured", "content_occurrences_unknown")
FLOW_STATUSES = ("operations_status", "unique_paths_status", "line_stats_status", "endpoint_bytes_status", "text_churn_status", "classification_status", "content_status")
STOCK_QUANTITIES = ("files_present", "file_bytes_present", "text_lines_present", "text_characters_present", "lfs_pointer_files_present", "lfs_pointer_bytes_present", "lfs_declared_payload_bytes_present")
STOCK_COVERAGE = ("tree_entries_processed", "tree_complete", "stock_files_expected", "stock_files_processed", "stock_size_files_measured", "stock_size_files_unknown", "stock_text_files_eligible", "stock_text_files_measured", "stock_text_files_unknown", "stock_classification_units_known", "stock_classification_units_unknown")
STOCK_STATUSES = ("stock_count_status", "stock_bytes_status", "stock_text_status", "lfs_status")
CURRENCY_FIELDS = ("flow_currency", "flow_attempted_run_id", "flow_attempted_source_revision", "flow_attempted_metric_profile", "flow_attempted_classifier_fingerprint", "flow_attempted_at", "flow_attempted_status")
METADATA_FIELDS = ("description", "visibility", "archived", "fork", "created_at", "updated_at", "pushed_at", "github_repository_size_kb", "stars", "forks", "subscribers")
HISTORY_FIELDS = ("commits", "non_merge_commits", "merge_commits")
REPOSITORY_SCALARS = ("present_on_scan",) + METADATA_FIELDS + ("canonical_commits_observed",) + HISTORY_FIELDS + ("activity_condition", "legacy_changed_file_occurrences", "legacy_commits_with_unknown_changed_files", "directories_present", "gitlinks_present", "symlinks_present", "views_count", "views_uniques", "clones_count", "clones_uniques")
WINDOW_SUFFIXES = ("window_start_utc", "window_end_utc", "window_basis", "top_n_limit", "returned_count")
SOURCE_FIELDS = ("github_language_bytes", "traffic_referrer", "traffic_path", "traffic_title", "traffic_count", "traffic_uniques") + tuple("traffic_" + x for x in WINDOW_SUFFIXES) + tuple(p + "_" + x for p in ("referrers", "paths") for x in WINDOW_SUFFIXES)
FLOW_CONTROL_FIELDS = FLOW_QUANTITIES + FLOW_COVERAGE + FLOW_STATUSES
DAILY_FIELDS = tuple(dict.fromkeys(COMMON_FIELDS + tuple(f + "_" + s for f in FAMILIES for s in PROVENANCE_SUFFIXES) + CURRENCY_FIELDS + REPOSITORY_SCALARS + ("history_kind",) + MATERIAL_DIMENSIONS + FLOW_QUANTITIES + STOCK_QUANTITIES + FLOW_STATUSES + STOCK_STATUSES + ("metric_status",) + FLOW_COVERAGE + STOCK_COVERAGE + ("limitation_code",) + tuple("merge_" + x for x in FLOW_CONTROL_FIELDS) + SOURCE_FIELDS))
FIELD_SET = frozenset(DAILY_FIELDS)
STATUSES = frozenset(("complete", "partial", "unavailable", "not_observed", "not_applicable"))
ROLES = frozenset(("implementation", "tests", "documentation", "specification", "research", "knowledge", "data", "configuration", "automation", "build", "assets", "other", "unknown"))
ORIGINS = frozenset(("first_party", "generated", "vendored", "imported", "unknown"))
BOOL_FIELDS = frozenset(("archived", "fork", "present_on_scan", "tree_complete"))
INTEGER_FIELDS = frozenset(FLOW_QUANTITIES + FLOW_COVERAGE + STOCK_QUANTITIES + tuple(x for x in STOCK_COVERAGE if x != "tree_complete") + HISTORY_FIELDS + ("canonical_commits_observed", "github_repository_size_kb", "stars", "forks", "subscribers", "legacy_changed_file_occurrences", "legacy_commits_with_unknown_changed_files", "directories_present", "gitlinks_present", "symlinks_present", "views_count", "views_uniques", "clones_count", "clones_uniques", "github_language_bytes", "traffic_count", "traffic_uniques") + tuple("merge_" + x for x in FLOW_QUANTITIES + FLOW_COVERAGE) + tuple(p + "_" + x for p in ("traffic", "referrers", "paths") for x in ("top_n_limit", "returned_count")))
DETAIL_TYPE = {"flow": "material_flow", "stock": "material_stock", "github_languages": "github_language", "referrers": "traffic_referrer", "paths": "traffic_path"}
ASSEMBLY_FIELDS = frozenset(COMMON_FIELDS + ("repository_name", "repository_full_name"))
FAMILY_FIELDS: dict[str, frozenset[str]] = {}
for _family in FAMILIES:
    _fields = {f"{_family}_{s}" for s in PROVENANCE_SUFFIXES}
    if _family == "discovery": _fields.update(("present_on_scan", "repository_name", "repository_full_name"))
    if _family == "metadata": _fields.update(METADATA_FIELDS)
    if _family == "history": _fields.update(HISTORY_FIELDS)
    if _family == "flow": _fields.update(FLOW_CONTROL_FIELDS + tuple("merge_" + x for x in FLOW_CONTROL_FIELDS) + CURRENCY_FIELDS + ("legacy_changed_file_occurrences", "legacy_commits_with_unknown_changed_files", "activity_condition", "limitation_code"))
    if _family == "stock": _fields.update(STOCK_QUANTITIES + STOCK_COVERAGE + STOCK_STATUSES + ("canonical_commits_observed", "directories_present", "gitlinks_present", "symlinks_present", "limitation_code"))
    if _family in ("views", "clones"): _fields.update((f"{_family}_count", f"{_family}_uniques"))
    if _family in ("referrers", "paths"): _fields.update(f"{_family}_{x}" for x in WINDOW_SUFFIXES)
    FAMILY_FIELDS[_family] = frozenset(_fields)
REPOSITORY_FIELDS = frozenset(COMMON_FIELDS + REPOSITORY_SCALARS + tuple(x for s in FAMILY_FIELDS.values() for x in s) + ("metric_status",))
APPLICABLE_FIELDS = {
    "repository": REPOSITORY_FIELDS,
    "material_flow": frozenset(COMMON_FIELDS + MATERIAL_DIMENSIONS + ("history_kind", "metric_status", "limitation_code") + FLOW_QUANTITIES + FLOW_COVERAGE + FLOW_STATUSES),
    "material_stock": frozenset(COMMON_FIELDS + MATERIAL_DIMENSIONS + ("metric_status", "limitation_code", "classification_status", "content_status") + STOCK_QUANTITIES + STOCK_COVERAGE + STOCK_STATUSES),
    "github_language": frozenset(COMMON_FIELDS + ("language", "github_language_bytes", "metric_status", "limitation_code")),
    "traffic_referrer": frozenset(COMMON_FIELDS + tuple(x for x in SOURCE_FIELDS if x.startswith("traffic_") and x not in ("traffic_path", "traffic_title")) + ("metric_status", "limitation_code")),
    "traffic_path": frozenset(COMMON_FIELDS + tuple(x for x in SOURCE_FIELDS if x.startswith("traffic_") and x != "traffic_referrer") + ("metric_status", "limitation_code")),
}


def _day(value: str | dt.date) -> dt.date:
    return value if isinstance(value, dt.date) and not isinstance(value, dt.datetime) else dt.date.fromisoformat(str(value))


def _cell(value: Any) -> str:
    if value is None: return ""
    if isinstance(value, bool): return str(value).lower()
    if isinstance(value, (str, int)): return str(value)
    raise ValueError(f"Unsupported CSV value type: {type(value).__name__}")


def blank_row(record_type: str, repoid: str | int, date: str | dt.date, **fields: Any) -> dict[str, str]:
    """Construct one typed row; fields remain unknown unless supplied."""
    if record_type not in RECORD_TYPES: raise ValueError("Unknown record type")
    if set(fields) - FIELD_SET: raise ValueError("Unknown daily fields: " + ",".join(sorted(set(fields) - FIELD_SET)))
    day = _day(date)
    row = dict.fromkeys(DAILY_FIELDS, "")
    row.update(schema_version=SCHEMA_VERSION, record_type=record_type, repository_id=str(repoid), date_utc=day.isoformat(), data_cutoff_utc=(day + dt.timedelta(days=1)).isoformat() + "T00:00:00Z")
    if record_type.startswith("material_"): row.update(dict.fromkeys(MATERIAL_DIMENSIONS, "unknown"))
    if record_type == "repository": row["observation_basis"] = "mixed_families"
    row.update({k: _cell(v) for k, v in fields.items()})
    return row


def row_key(row: Mapping[str, Any]) -> tuple[str, ...]:
    kind = str(row.get("record_type", ""))
    keys: tuple[str, ...] = ("record_type", "repository_id")
    if kind == "material_flow": keys += ("history_kind",) + MATERIAL_DIMENSIONS
    elif kind == "material_stock": keys += MATERIAL_DIMENSIONS
    elif kind == "github_language": keys += ("language",)
    elif kind == "traffic_referrer": keys += ("traffic_referrer",)
    elif kind == "traffic_path": keys += ("traffic_path",)
    elif kind != "repository": raise ValueError("Unknown record type")
    result = tuple(str(row.get(k, "")) for k in keys)
    if any(not x for x in result): raise ValueError("Missing typed row key")
    return result


def _timestamp(value: str) -> dt.datetime:
    if not value.endswith("Z"): raise ValueError("Timestamp must be UTC Z")
    return dt.datetime.fromisoformat(value[:-1] + "+00:00")


def _normalize(row: Mapping[str, Any]) -> dict[str, str]:
    extras = set(row) - FIELD_SET
    if extras: raise ValueError("Unknown daily fields: " + ",".join(sorted(extras)))
    return {f: _cell(row.get(f)) for f in DAILY_FIELDS}


def validate_day(rows: Iterable[Mapping[str, Any]], date: str | dt.date) -> list[dict[str, str]]:
    """Validate key, type, applicability and exact control/detail relationships."""
    day = _day(date).isoformat(); result = [_normalize(r) for r in rows]
    keys: set[tuple[str, ...]] = set(); controls: dict[str, dict[str, str]] = {}
    for row in result:
        kind = row["record_type"]
        if row["schema_version"] != SCHEMA_VERSION or row["date_utc"] != day: raise ValueError("Schema/day mismatch")
        if not re.fullmatch(r"[0-9]+", row["repository_id"]): raise ValueError("Repository ID must be an exact decimal string")
        key = row_key(row)
        if key in keys: raise ValueError("Duplicate typed daily row key")
        keys.add(key)
        if kind == "repository": controls[row["repository_id"]] = row
        for field, value in row.items():
            if not value: continue
            if field not in APPLICABLE_FIELDS[kind]: raise ValueError(f"Field {field} is inapplicable to {kind}")
            if field in INTEGER_FIELDS and not re.fullmatch(r"[0-9]+", value): raise ValueError(f"Invalid nonnegative integer: {field}")
            if field in BOOL_FIELDS and value not in ("true", "false"): raise ValueError(f"Invalid boolean: {field}")
            if field.endswith("_status") and value not in STATUSES: raise ValueError(f"Invalid status: {field}")
            if field.endswith(("_at", "_from", "_to")) or field in ("data_cutoff_utc", "traffic_window_start_utc", "traffic_window_end_utc", "referrers_window_start_utc", "referrers_window_end_utc", "paths_window_start_utc", "paths_window_end_utc"):
                _timestamp(value)
            if field.endswith("source_revision") and re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", value): raise ValueError("Raw source OID is not public provenance")
        if row["data_cutoff_utc"] != (_day(day) + dt.timedelta(days=1)).isoformat() + "T00:00:00Z": raise ValueError("Cutoff must be next UTC midnight")
        for prefix in ("",) + tuple(f + "_" for f in FAMILIES):
            left, right = row.get(prefix + "observed_from"), row.get(prefix + "observed_to")
            if left and right and _timestamp(left) > _timestamp(right): raise ValueError("Reversed observation interval")
        if kind.startswith("material_"):
            if row["material_type"] not in ROLES or row["material_origin"] not in ORIGINS: raise ValueError("Unknown material vocabulary")
            if row["git_entry_kind"] not in ("file", "symlink", "gitlink", "unknown"): raise ValueError("Unknown Git entry kind")
            if row["content_kind"] not in ("text", "binary", "unknown", "not_applicable"): raise ValueError("Unknown content kind")
            if kind == "material_stock" and row["git_entry_kind"] == "gitlink": raise ValueError("Gitlinks are repository controls, not blob stock")
            if kind == "material_flow" and row["history_kind"] not in ("non_merge", "merge_first_parent"): raise ValueError("Missing history channel")
        if row["flow_currency"] and row["flow_currency"] not in ("current", "stale", "unknown"): raise ValueError("Invalid flow currency")
        if row["activity_condition"] and row["activity_condition"] not in ("activity", "no_activity", "undetermined", "outside_lifetime"): raise ValueError("Invalid activity condition")
        for prefix in ("", "merge_"):
            names = tuple(prefix + x for x in OPERATION_FIELDS)
            total = row.get(prefix + "file_change_occurrences", "")
            if total and all(row.get(n, "") != "" for n in names) and sum(int(row[n]) for n in names) != int(total): raise ValueError("Operation control does not reconcile")
            for expected, measured, unknown in (("line_stats_eligible", "line_stats_measured", "line_stats_unknown"), ("size_sides_expected", "size_sides_measured", "size_sides_unknown"), ("text_sides_expected", "text_sides_measured", "text_sides_unknown")):
                values = [row.get(prefix + n, "") for n in (expected, measured, unknown)]
                if all(v != "" for v in values) and int(values[0]) != int(values[1]) + int(values[2]): raise ValueError("Coverage denominator does not reconcile")
        if row["commits"] and row["non_merge_commits"] and row["merge_commits"] and int(row["commits"]) != int(row["non_merge_commits"]) + int(row["merge_commits"]): raise ValueError("Commit controls do not reconcile")
    for row in result:
        if row["repository_id"] not in controls: raise ValueError("Detail row has no repository control")
        if row["record_type"] in ("traffic_referrer", "traffic_path") and controls[row["repository_id"]]["visibility"] == "private": raise ValueError("Private navigation detail cannot be published")
    for repoid, control in controls.items():
        for kind, prefix in (("material_stock", ""), ("material_flow", ""), ("material_flow", "merge_")):
            selected = [r for r in result if r["repository_id"] == repoid and r["record_type"] == kind and (kind != "material_flow" or r["history_kind"] == ("merge_first_parent" if prefix else "non_merge"))]
            metric_statuses = (("files_present", "stock_count_status"), ("file_bytes_present", "stock_bytes_status")) if kind == "material_stock" else (("file_change_occurrences", "operations_status"), ("lines_added", "line_stats_status"), ("lines_deleted", "line_stats_status"), ("file_bytes_before", "endpoint_bytes_status"), ("file_bytes_after", "endpoint_bytes_status"))
            for metric, status in metric_statuses:
                value = control.get(prefix + metric, "")
                if value == "" or control.get(prefix + status) != "complete": continue
                legacy_count = kind == "material_stock" and metric == "files_present" and control.get("stock_metric_profile") == "legacy_tree_blob_count"
                if not selected and int(value) != 0 and not legacy_count: raise ValueError(f"Complete nonzero control lacks material detail: {prefix}{metric}")
                if selected and all(r.get(status) in ("complete", "not_applicable") for r in selected):
                    measured = sum(int(r[metric]) for r in selected if r.get(metric, "") != "")
                    if measured != int(value): raise ValueError(f"Material control mismatch: {prefix}{metric}")
    return sorted(result, key=lambda r: (int(r["repository_id"]), RECORD_TYPES.index(r["record_type"]), row_key(r)))


def day_path(root: str | pathlib.Path, date: str | dt.date) -> pathlib.Path:
    day = _day(date)
    return pathlib.Path(root) / "daily" / str(day.year) / (day.isoformat() + ".csv")


def read_day(root: str | pathlib.Path, date: str | dt.date) -> list[dict[str, str]]:
    path = day_path(root, date)
    if not path.exists(): return []
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(DAILY_FIELDS): raise ValueError("Unexpected daily CSV header")
        return validate_day(list(reader), date)


def _atomic_csv(path: pathlib.Path, fields: tuple[str, ...], rows: Iterable[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent, prefix=".staging-", delete=False) as handle:
            name = handle.name
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="raise", lineterminator="\n")
            writer.writeheader(); writer.writerows(rows)
            handle.flush(); os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if name and os.path.exists(name): os.unlink(name)


def write_day(root: str | pathlib.Path, date: str | dt.date, rows: Iterable[Mapping[str, Any]]) -> pathlib.Path:
    path = day_path(root, date)
    admitted = validate_day(rows, date)
    _atomic_csv(path, DAILY_FIELDS, admitted)
    return path


def merge_family(existing: Iterable[Mapping[str, Any]], repo_id: str | int, family: str, repository_fields: Mapping[str, Any], detail_rows: Iterable[Mapping[str, Any]] = (), *, preserve_values: bool = False) -> list[dict[str, str]]:
    """Replace one already-admitted family without altering its independent peers.

    preserve_values=True permits a currency/attempt update without replacing facts.
    The caller decides admission against old and new graph/profile bases.
    """
    if family not in FAMILIES: raise ValueError("Unknown source family")
    rows = [_normalize(r) for r in existing]; details = [_normalize(r) for r in detail_rows]
    repoid = str(repo_id)
    own = FAMILY_FIELDS[family]
    supplied = set(repository_fields)
    if supplied - (own | ASSEMBLY_FIELDS): raise ValueError("Cross-family repository update: " + ",".join(sorted(supplied - (own | ASSEMBLY_FIELDS))))
    control = next((r for r in rows if r["record_type"] == "repository" and r["repository_id"] == repoid), None)
    if control is None:
        date = repository_fields.get("date_utc") or (details[0]["date_utc"] if details else None)
        if not date: raise ValueError("New repository control needs date_utc")
        control = blank_row("repository", repoid, str(date)); rows.append(control)
    if not preserve_values:
        for key in own: control[key] = ""
    control.update({k: _cell(v) for k, v in repository_fields.items()})
    typ = DETAIL_TYPE.get(family)
    if not preserve_values and typ:
        rows = [r for r in rows if not (r["repository_id"] == repoid and r["record_type"] == typ)]
        for row in details:
            if row["record_type"] != typ or row["repository_id"] != repoid or row["date_utc"] != control["date_utc"]: raise ValueError("Wrong family detail ownership")
        rows.extend(details)
    elif details: raise ValueError("This family update cannot accept details")
    return rows


def select_days(root: str | pathlib.Path, start: str | dt.date, end: str | dt.date, *, require_files: bool = True) -> list[dict[str, str]]:
    first, last = _day(start), _day(end)
    if last < first: raise ValueError("Reversed date range")
    rows: list[dict[str, str]] = []
    while first <= last:
        if require_files and not day_path(root, first).exists(): raise ValueError("Missing daily partition: " + first.isoformat())
        rows.extend(read_day(root, first)); first += dt.timedelta(days=1)
    return rows


def aggregate_metric(rows: Iterable[Mapping[str, Any]], metric: str, *, record_type: str = "repository", operator: str = "sum", require_complete: bool = True) -> int | None:
    """Small reader with explicit nonadditive and stock operators."""
    if metric not in INTEGER_FIELDS: raise ValueError("Unknown numeric metric")
    base_metric = metric.removeprefix("merge_")
    prefix = "merge_" if metric.startswith("merge_") else ""
    if base_metric == "unique_changed_paths" and operator != "path_days": raise ValueError("Daily unique paths aggregate only as explicitly named path_days")
    stocks = set(STOCK_QUANTITIES) | {"directories_present", "gitlinks_present", "symlinks_present", "canonical_commits_observed", "github_repository_size_kb", "stars", "forks", "subscribers", "github_language_bytes"}
    if metric in stocks and operator not in ("first", "last"): raise ValueError("Stocks require first/last snapshot selection")
    if record_type in ("traffic_path", "traffic_referrer") and operator not in ("first", "last"): raise ValueError("Rolling snapshots cannot be time-summed")
    if "uniques" in metric and operator in ("sum", "path_days"): raise ValueError("Source daily uniques are not period-unique people")
    selected = [r for r in rows if r.get("record_type") == record_type]
    if operator in ("first", "last"):
        # Select a whole snapshot for each repository, rather than one last bucket
        # or independently carrying a disappeared bucket from an older date.
        family = "stock" if metric in set(STOCK_QUANTITIES) | {"canonical_commits_observed", "directories_present", "gitlinks_present", "symlinks_present"} else "metadata"
        groups: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
        for row in selected: groups[str(row["repository_id"])].append(row)
        selected = []
        for group in groups.values():
            stamp_key = lambda r: (str(r.get(family + "_observed_at") or r.get("observed_at") or r.get("date_utc")), str(r.get("date_utc")))
            chosen = (min if operator == "first" else max)(group, key=stamp_key)
            selected.extend(r for r in group if r.get("date_utc") == chosen.get("date_utc"))
    family = "flow"
    if metric == "canonical_commits_observed": family, status = "stock", "stock_status"
    elif metric in HISTORY_FIELDS: family, status = "history", "history_status"
    elif metric in ("views_count", "views_uniques"): family, status = "views", "views_status"
    elif metric in ("clones_count", "clones_uniques"): family, status = "clones", "clones_status"
    elif metric in STOCK_QUANTITIES or metric in ("directories_present", "gitlinks_present", "symlinks_present"):
        family = "stock"
        status = "stock_bytes_status" if metric == "file_bytes_present" else "stock_text_status" if metric in ("text_lines_present", "text_characters_present") else "lfs_status" if metric.startswith("lfs_") else "stock_count_status"
    elif metric in ("stars", "forks", "subscribers", "github_repository_size_kb"): family, status = "metadata", "metadata_status"
    elif record_type in ("github_language", "traffic_path", "traffic_referrer"):
        family, status = {"github_language": "github_languages", "traffic_path": "paths", "traffic_referrer": "referrers"}[record_type], "metric_status"
    else:
        status = prefix + ("unique_paths_status" if base_metric == "unique_changed_paths" else "line_stats_status" if base_metric in ("lines_added", "lines_deleted") else "text_churn_status" if base_metric in ("text_bytes_added", "text_bytes_deleted", "characters_added", "characters_deleted") else "endpoint_bytes_status" if base_metric in ("file_bytes_before", "file_bytes_after") else "content_status" if base_metric in ("binary_file_changes", "text_file_changes", "unknown_content_file_changes") else "operations_status")
    values: list[int] = []
    signatures = set()
    for row in selected:
        if row.get(metric, "") == "":
            if require_complete: raise ValueError("Unknown requested metric")
            continue
        if require_complete and row.get(status) != "complete": raise ValueError("Incomplete requested metric")
        if require_complete and family == "flow" and row.get("flow_currency") in ("stale", "unknown"): raise ValueError("Stale flow metric")
        profile_prefix = family + "_" if record_type == "repository" else ""
        signatures.add((row.get(profile_prefix + "metric_profile", ""), row.get(profile_prefix + "classifier_version", ""), row.get(profile_prefix + "classifier_fingerprint", ""), row.get("history_kind", "") if record_type == "material_flow" else ""))
        values.append(int(row[metric]))
    if require_complete and len(signatures) > 1: raise ValueError("Incompatible measurement/classification profiles; select one explicit subset")
    if not values: return None
    if operator in ("sum", "path_days", "first", "last"): return sum(values)
    raise ValueError("Unsupported aggregation operator")


SERVICE_FIELDS = {
    "runs": ("run_id", "mode", "date_utc", "data_date_utc", "started_at", "finished_at", "status", "outcome", "publication_id", "repositories_seen", "repositories_succeeded", "repositories_with_errors", "repositories_degraded", "repositories_failed", "requests", "request_count", "limitation_code", "source_mode", "stateless"),
    "sources": ("run_id", "mode", "date_utc", "data_date_utc", "repository_id", "repository_name", "family", "status", "legacy_status", "started_at", "finished_at", "observed_from", "observed_to", "observed_at", "publication_id", "source_revision", "metric_profile", "classifier_fingerprint", "requests", "request_count", "expected", "processed", "limitation_code", "currency"),
}


def write_service(root: str | pathlib.Path, table: str, rows: Iterable[Mapping[str, Any]], start_time: str | None = None) -> list[pathlib.Path]:
    """Upsert safe operational rows into monthly files, retaining attempts."""
    if table not in SERVICE_FIELDS: raise ValueError("Unknown service table")
    fields = SERVICE_FIELDS[table]; groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for supplied in rows:
        if set(supplied) - set(fields): raise ValueError("Unknown service field")
        row = {f: _cell(supplied.get(f)) for f in fields}
        stamp = row.get("started_at") or start_time or row.get("observed_at") or row.get("finished_at")
        if not stamp: raise ValueError("Service row needs an actual observation/start time")
        date = _timestamp(stamp)
        if not row["run_id"]: raise ValueError("Service row needs run_id")
        groups[f"{date.year:04d}/{date.month:02d}"].append(row)
    paths = []
    for month, new_rows in sorted(groups.items()):
        path = pathlib.Path(root) / "_collection" / month / (table + ".csv")
        old_rows: list[dict[str, str]] = []
        if path.exists():
            with path.open(encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != list(fields): raise ValueError("Unexpected service CSV header")
                old_rows = list(reader)
        key_fields = ("run_id",) if table == "runs" else ("run_id", "repository_id", "family", "date_utc", "data_date_utc")
        merged = {tuple(r[f] for f in key_fields): r for r in old_rows + new_rows}
        _atomic_csv(path, fields, [merged[k] for k in sorted(merged)])
        paths.append(path)
    return paths
