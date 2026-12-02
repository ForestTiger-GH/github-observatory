"""The typed portfolio partition, its family scopes and statistical admission rules."""
from __future__ import annotations

import csv
import datetime as dt
import os
import pathlib
import re
import tempfile
import urllib.parse
from collections import defaultdict
from collections.abc import Iterable, Mapping
from typing import Any

from classification import MATERIAL_TYPES, ORIGIN_ORDER, load_rules

SCHEMA_VERSION = "daily-v2"
RECORD_TYPES = (
    "day", "repository", "metadata", "history", "flow_total", "material_flow",
    "stock_total", "material_stock", "github_languages", "github_language",
    "traffic_daily", "traffic_top", "traffic_referrer", "traffic_path",
    "coverage", "collection_run", "collection_issue", "legacy_activity",
)
MATERIAL_DIMENSIONS = (
    "file_extension", "file_format", "language", "material_type",
    "material_origin", "git_entry_kind", "content_kind",
)
IDENTITY = ("repository_name", "repository_full_name")
PROVENANCE = (
    "observed_at", "observed_from", "observed_to", "observation_basis",
    "metric_profile", "classifier_version", "classifier_fingerprint",
    "source_revision", "status", "currency", "limitation_code",
)
METADATA_FIELDS = (
    "description", "visibility", "archived", "fork", "created_at", "updated_at",
    "pushed_at", "github_repository_size_kb", "stars", "forks", "subscribers",
)
HISTORY_FIELDS = ("commits", "non_merge_commits", "merge_commits")
LEGACY_ACTIVITY = ("commits", "legacy_changed_file_occurrences", "legacy_commits_with_unknown_changed_files")
OPERATIONS = (
    "files_added", "files_modified", "files_deleted", "files_renamed",
    "files_copied", "files_type_changed", "files_unknown",
)
FLOW_QUANTITIES = OPERATIONS + (
    "file_change_occurrences", "unique_changed_paths", "binary_file_changes",
    "text_file_changes", "unknown_content_file_changes", "lines_added", "lines_deleted",
    "file_bytes_before", "file_bytes_after", "text_bytes_added", "text_bytes_deleted",
    "characters_added", "characters_deleted",
)
STOCK_QUANTITIES = (
    "files_present", "directories_present", "symlinks_present", "gitlinks_present",
    "file_bytes_present", "text_lines_present", "text_characters_present",
    "lfs_pointer_files_present", "lfs_pointer_bytes_present", "lfs_declared_payload_bytes_present",
)
STOCK_DETAIL = tuple(field for field in STOCK_QUANTITIES if field not in ("directories_present", "symlinks_present", "gitlinks_present"))
TRAFFIC_VALUES = ("count", "uniques")
TOP_LIST = ("returned_count", "top_n_limit", "window_basis", "window_start_utc", "window_end_utc")
COVERAGE_VALUES = ("expected", "attempted", "measured", "unknown")
RUN_COUNTS = ("repositories_seen", "repositories_succeeded", "repositories_with_errors")
RUN_FIELDS = (
    "run_id", "mode", "attempt_role", "outcome", "started_at", "finished_at",
    *RUN_COUNTS, "scope_start_utc", "scope_end_utc",
)
BASE = ("schema_version", "date_utc", "record_type", "repository_id")
DAILY_FIELDS = tuple(dict.fromkeys(
    BASE + IDENTITY + ("family", "history_kind") + MATERIAL_DIMENSIONS
    + ("referrer", "traffic_path", "traffic_title") + PROVENANCE + ("present_on_scan",)
    + METADATA_FIELDS + HISTORY_FIELDS + ("basis_revision", "canonical_commits_observed") + LEGACY_ACTIVITY
    + FLOW_QUANTITIES + STOCK_QUANTITIES + ("github_language_bytes",) + TRAFFIC_VALUES
    + TOP_LIST + ("rank", "coverage_kind") + COVERAGE_VALUES + RUN_FIELDS
))
FIELD_SET = frozenset(DAILY_FIELDS)
INTEGERS = frozenset(
    METADATA_FIELDS[-4:] + HISTORY_FIELDS + LEGACY_ACTIVITY + ("canonical_commits_observed",)
    + FLOW_QUANTITIES + STOCK_QUANTITIES + ("github_language_bytes",)
    + TRAFFIC_VALUES + ("returned_count", "top_n_limit", "rank") + COVERAGE_VALUES + RUN_COUNTS
)
BOOLEANS = frozenset(("archived", "fork", "present_on_scan"))
STATUSES = frozenset(("complete", "partial", "unavailable", "not_observed", "not_applicable"))
OUTCOMES = frozenset(("complete", "degraded", "source_unavailable", "legacy_observed"))
CHANNELS = ("non_merge", "merge_first_parent")
VISIBILITIES = frozenset(("public", "private", "internal"))
SCOPES = {
    "metadata": ("metadata",),
    "history": ("history",),
    "flow": ("flow_total", "material_flow"),
    "stock": ("stock_total", "material_stock"),
    "languages": ("github_languages", "github_language"),
    "views": ("traffic_daily",),
    "clones": ("traffic_daily",),
    "referrers": ("traffic_top", "traffic_referrer"),
    "paths": ("traffic_top", "traffic_path"),
}
FAMILIES = frozenset((*SCOPES, "discovery", "collection"))
COVERAGE_DOMAINS = {
    "metadata": frozenset(("metadata_fields",)),
    "history": frozenset(("history_census",)),
    "flow": frozenset((
        "flow_commits", "flow_operations", "flow_paths", "flow_lines", "flow_lines_added",
        "flow_lines_deleted", "flow_endpoint_bytes", "flow_endpoint_before", "flow_endpoint_after",
        "flow_text", "flow_text_added", "flow_text_deleted", "flow_operation_classification",
        "flow_side_classification", "flow_content",
    )),
    "stock": frozenset((
        "stock_tree", "stock_count", "stock_bytes", "stock_text", "stock_lfs",
        "stock_classification", "stock_content", "stock_head_commits",
    )),
}
FIELDS_BY_TYPE = {
    "day": ("repositories_seen",),
    "repository": IDENTITY + ("present_on_scan", "visibility", "archived", "fork"),
    "metadata": IDENTITY + METADATA_FIELDS,
    "history": HISTORY_FIELDS,
    "legacy_activity": LEGACY_ACTIVITY,
    "flow_total": ("history_kind", "basis_revision") + FLOW_QUANTITIES,
    "material_flow": ("history_kind",) + MATERIAL_DIMENSIONS + FLOW_QUANTITIES,
    "stock_total": STOCK_QUANTITIES + ("canonical_commits_observed",),
    "material_stock": MATERIAL_DIMENSIONS + STOCK_DETAIL,
    "github_languages": ("returned_count",),
    "github_language": ("language", "github_language_bytes"),
    "traffic_daily": ("family",) + TRAFFIC_VALUES,
    "traffic_top": ("family", "visibility") + IDENTITY + TOP_LIST,
    "traffic_referrer": ("referrer", "rank") + TRAFFIC_VALUES,
    "traffic_path": ("traffic_path", "traffic_title", "rank") + TRAFFIC_VALUES,
    "coverage": ("family", "history_kind", "coverage_kind") + MATERIAL_DIMENSIONS + COVERAGE_VALUES,
    "collection_run": RUN_FIELDS,
    "collection_issue": ("run_id", "family", "history_kind"),
}
KEY_FIELDS = {
    "day": (),
    "flow_total": ("repository_id", "history_kind"),
    "material_flow": ("repository_id", "history_kind") + MATERIAL_DIMENSIONS,
    "material_stock": ("repository_id",) + MATERIAL_DIMENSIONS,
    "github_language": ("repository_id", "language"),
    "traffic_referrer": ("repository_id", "referrer"),
    "traffic_path": ("repository_id", "traffic_path"),
    "traffic_top": ("repository_id", "family"),
    "traffic_daily": ("repository_id", "family"),
    "coverage": ("repository_id", "family", "history_kind", "coverage_kind") + MATERIAL_DIMENSIONS,
    "collection_run": ("run_id",),
    "collection_issue": ("run_id", "repository_id", "family", "history_kind", "limitation_code"),
}
COMMON = frozenset(BASE + PROVENANCE)
TYPE_FIELDS = {kind: COMMON | set(fields) for kind, fields in FIELDS_BY_TYPE.items()}
ORDER = {kind: number for number, kind in enumerate(RECORD_TYPES)}
NUMERIC = re.compile(r"(?:0|[1-9][0-9]*)\Z")
REPOSITORY_ID = re.compile(r"[1-9][0-9]*\Z")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
INSTANT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z\Z")
SAFE_CODE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:+-]{0,159}\Z")
NAME = re.compile(r"[A-Za-z0-9_.-]+\Z")
CONTROL_CHAR = re.compile(r"[\x00-\x1f\x7f]")
EXTENSIONS = load_rules().extension_categories
TIMESTAMPS = (
    "observed_at", "observed_from", "observed_to", "created_at", "updated_at", "pushed_at",
    "started_at", "finished_at", "window_start_utc", "window_end_utc",
)


def _day(value: str | dt.date) -> dt.date:
    if isinstance(value, dt.date) and not isinstance(value, dt.datetime):
        return value
    if not isinstance(value, str) or not DATE.fullmatch(value):
        raise ValueError("A day must be YYYY-MM-DD")
    return dt.date.fromisoformat(value)


def _cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (str, int)):
        return str(value)
    raise ValueError("Unsupported CSV value type")


def blank_row(record_type: str, repoid: str | int, date: str | dt.date, **fields: Any) -> dict[str, str]:
    if record_type not in TYPE_FIELDS or set(fields) - (TYPE_FIELDS[record_type] - set(BASE)):
        raise ValueError("Unknown observation type or field")
    row = dict.fromkeys(DAILY_FIELDS, "")
    row.update(
        schema_version=SCHEMA_VERSION, date_utc=_day(date).isoformat(),
        record_type=record_type, repository_id=str(repoid),
    )
    row.update({field: _cell(value) for field, value in fields.items()})
    return row


def row_key(row: Mapping[str, Any]) -> tuple[str, ...]:
    kind = row.get("record_type")
    if kind not in TYPE_FIELDS:
        raise ValueError("Unknown record type")
    return (kind, *(str(row.get(field, "")) for field in KEY_FIELDS.get(kind, ("repository_id",))))


def _timestamp(value: str) -> dt.datetime:
    if not INSTANT.fullmatch(value):
        raise ValueError("Timestamp must use canonical UTC Z notation")
    return dt.datetime.fromisoformat(value[:-1] + "+00:00")


def _number(row: Mapping[str, str], field: str) -> int | None:
    value = row.get(field, "")
    return int(value) if value != "" else None


def _scalar_validation(row: dict[str, str], day: str) -> None:
    kind = row["record_type"]
    if kind not in TYPE_FIELDS or row["schema_version"] != SCHEMA_VERSION or row["date_utc"] != day:
        raise ValueError("Observation type, schema or day mismatch")
    rid = row["repository_id"]
    if kind in ("day", "collection_run"):
        if rid:
            raise ValueError("Portfolio row has a repository ID")
    elif not (kind == "collection_issue" and not rid) and not REPOSITORY_ID.fullmatch(rid):
        raise ValueError("Invalid repository ID")
    for field, value in row.items():
        if not value:
            continue
        if field not in TYPE_FIELDS[kind]:
            raise ValueError(f"{field} is inapplicable to {kind}")
        if field in INTEGERS and not NUMERIC.fullmatch(value):
            raise ValueError(f"Invalid nonnegative integer: {field}")
        if field in BOOLEANS and value not in ("true", "false"):
            raise ValueError(f"Invalid boolean: {field}")
        if "\x00" in value or (field not in ("description", "traffic_title") and CONTROL_CHAR.search(value)):
            raise ValueError("Forbidden control character")
    for field in TIMESTAMPS:
        if row[field]:
            _timestamp(row[field])
    for first, last in (
        ("observed_from", "observed_to"), ("started_at", "finished_at"),
        ("window_start_utc", "window_end_utc"),
    ):
        if row[first] and row[last] and _timestamp(row[first]) > _timestamp(row[last]):
            raise ValueError("Reversed observation interval")
    if row["observed_at"]:
        instant = _timestamp(row["observed_at"])
        if any(row[key] and relation(instant, _timestamp(row[key])) for key, relation in (
            ("observed_from", lambda value, limit: value < limit),
            ("observed_to", lambda value, limit: value > limit),
        )):
            raise ValueError("Observation instant outside acquisition bounds")
    if row["scope_start_utc"] or row["scope_end_utc"]:
        if not all(row[key] for key in ("scope_start_utc", "scope_end_utc")):
            raise ValueError("Attempt scope needs both boundaries")
        if not _day(row["scope_start_utc"]) <= _day(day) <= _day(row["scope_end_utc"]):
            raise ValueError("Attempt row outside its scope")
    for field in ("metric_profile", "observation_basis", "classifier_version", "source_revision", "basis_revision", "run_id", "limitation_code"):
        if row[field] and not SAFE_CODE.fullmatch(row[field]):
            raise ValueError(f"Unsafe observation code: {field}")
    if any(re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", row[field]) for field in ("source_revision", "basis_revision")):
        raise ValueError("Raw object identity is not public provenance")
    if row["classifier_fingerprint"] and not re.fullmatch(r"[a-f0-9]{64}", row["classifier_fingerprint"]):
        raise ValueError("Invalid classifier fingerprint")
    if row["status"] and row["status"] not in STATUSES:
        raise ValueError("Invalid observation status")
    if row["currency"] and (kind not in ("history", "flow_total", "legacy_activity") or row["currency"] not in ("current", "unknown")):
        raise ValueError("Invalid history basis currency")
    if row["family"] and row["family"] not in FAMILIES:
        raise ValueError("Unknown source family")
    if row["visibility"] and row["visibility"] not in VISIBILITIES:
        raise ValueError("Unknown source visibility")
    if row["repository_name"] and not NAME.fullmatch(row["repository_name"]):
        raise ValueError("Invalid repository label")
    if row["repository_full_name"]:
        parts = row["repository_full_name"].split("/")
        if len(parts) != 2 or not all(NAME.fullmatch(part) for part in parts) or (
            row["repository_name"] and row["repository_name"].casefold() != parts[1].casefold()
        ):
            raise ValueError("Inconsistent repository label")
    if row["history_kind"] and row["history_kind"] not in CHANNELS:
        raise ValueError("Unknown history channel")
    dimensions = tuple(row[field] for field in MATERIAL_DIMENSIONS)
    material = kind.startswith("material_") or kind == "coverage" and any(dimensions)
    if material:
        if not all(dimensions) or row["material_type"] not in MATERIAL_TYPES or row["material_origin"] not in ORIGIN_ORDER:
            raise ValueError("Invalid material dimensions")
        if row["file_extension"] not in EXTENSIONS or not all(
            re.fullmatch(r"[A-Za-z0-9_.+ #/-]{1,80}", row[field]) for field in ("file_format", "language")
        ):
            raise ValueError("Invalid material category")
        if row["git_entry_kind"] not in ("file", "symlink", "gitlink", "unknown"):
            raise ValueError("Invalid Git entry kind")
        if row["content_kind"] not in ("text", "binary", "unknown", "not_applicable"):
            raise ValueError("Invalid content kind")
        if (kind == "material_stock" or row["family"] == "stock") and row["git_entry_kind"] == "gitlink":
            raise ValueError("Gitlinks are separate from blob stock")
    if kind in ("flow_total", "material_flow") and row["history_kind"] not in CHANNELS:
        raise ValueError("Flow requires a history channel")
    if kind == "traffic_daily" and row["family"] not in ("views", "clones"):
        raise ValueError("Unknown daily Traffic endpoint")
    if kind == "traffic_top" and row["family"] not in ("referrers", "paths"):
        raise ValueError("Unknown rolling Traffic endpoint")
    if kind == "github_language" and not row["language"]:
        raise ValueError("Missing GitHub language key")
    if kind == "traffic_referrer" and not row["referrer"]:
        raise ValueError("Missing referrer key")
    if kind == "traffic_path" and not safe_traffic_path(row["traffic_path"]):
        raise ValueError("Unsafe public navigation path")
    if kind == "coverage":
        if row["coverage_kind"] not in COVERAGE_DOMAINS.get(row["family"], ()):
            raise ValueError("Unknown coverage population for family")
        if bool(row["history_kind"]) != (row["family"] == "flow"):
            raise ValueError("Coverage scope requires the matching history channel")
        if material and row["family"] not in ("flow", "stock"):
            raise ValueError("Coverage material has no family owner")
        expected, attempted, measured, unknown = (_number(row, field) for field in COVERAGE_VALUES)
        if any(a is not None and b is not None and a > b for a, b in (
            (measured, attempted), (attempted, expected), (measured, expected), (unknown, expected),
        )):
            raise ValueError("Coverage populations are inconsistent")
        if None not in (expected, measured, unknown) and expected != measured + unknown:
            raise ValueError("Coverage denominator does not reconcile")
    if kind == "collection_run":
        if not row["run_id"] or row["outcome"] not in OUTCOMES or row["mode"] not in ("collect", "backfill", "legacy"):
            raise ValueError("Invalid collection attempt")
        if row["attempt_role"] not in ("target", "repair") or not row["started_at"] or not row["finished_at"]:
            raise ValueError("Collection attempt lacks timing or role")
    if kind == "collection_issue" and (not row["run_id"] or not row["family"] or not row["limitation_code"]):
        raise ValueError("Collection issue lacks provenance or scope")
    if row["status"] in ("unavailable", "not_observed", "not_applicable") and any(
        row[field] for field in INTEGERS - frozenset(COVERAGE_VALUES)
    ):
        raise ValueError("Unmeasured or inapplicable value is numeric")
    if kind == "traffic_daily" and row["status"] == "complete" and not all(row[field] for field in TRAFFIC_VALUES):
        raise ValueError("Complete daily Traffic requires both source counts")
    if kind == "github_language" and not row["github_language_bytes"]:
        raise ValueError("GitHub language item lacks its source byte count")
    if kind in ("traffic_path", "traffic_referrer") and not all(row[field] for field in TRAFFIC_VALUES):
        raise ValueError("Rolling Traffic item lacks its source counts")
    total, ordinary, merge = (_number(row, field) for field in HISTORY_FIELDS)
    if None not in (total, ordinary, merge) and total != ordinary + merge:
        raise ValueError("Commit controls do not reconcile")
    if kind == "history" and row["status"] == "complete" and (
        None in (total, ordinary, merge) or row["currency"] != "current" or not row["source_revision"]
    ):
        raise ValueError("Complete history requires a verified census")
    if row["uniques"] and (not row["count"] or int(row["uniques"]) > int(row["count"])):
        raise ValueError("Traffic unique count is inconsistent")
    if row["returned_count"] and row["top_n_limit"] and int(row["returned_count"]) > int(row["top_n_limit"]):
        raise ValueError("Rolling result exceeds its limit")
    if row["rank"] and int(row["rank"]) < 1:
        raise ValueError("Rolling rank must be positive")
    operation_total = _number(row, "file_change_occurrences")
    operation_values = [_number(row, field) for field in OPERATIONS]
    if operation_total is not None and all(value is not None for value in operation_values) and sum(operation_values) != operation_total:
        raise ValueError("Operation quantities do not reconcile")


def safe_traffic_path(path: str, repository: str = "") -> bool:
    if (
        not isinstance(path, str) or not path.startswith("/") or path.startswith("//")
        or len(path) > 4096 or CONTROL_CHAR.search(path)
        or any(character in path for character in ("?", "#", "\\"))
    ):
        return False
    try:
        decoded = urllib.parse.unquote(path, errors="strict")
    except UnicodeError:
        return False
    if decoded.startswith("//") or "\\" in decoded or CONTROL_CHAR.search(decoded) or any(
        part in (".", "..") for part in decoded.split("/")
    ):
        return False
    root = "/" + repository.casefold()
    return not repository or decoded.casefold() == root or decoded.casefold().startswith(root + "/")


def _parent_key(row: Mapping[str, str]) -> tuple[str, ...] | None:
    kind, rid = row["record_type"], row["repository_id"]
    match kind:
        case "material_flow":
            return "flow_total", rid, row["history_kind"]
        case "material_stock":
            return "stock_total", rid
        case "github_language":
            return "github_languages", rid
        case "traffic_referrer":
            return "traffic_top", rid, "referrers"
        case "traffic_path":
            return "traffic_top", rid, "paths"
        case "collection_issue":
            return "collection_run", row["run_id"]
        case "coverage":
            family = row["family"]
            dimensions = tuple(row[field] for field in MATERIAL_DIMENSIONS)
            if any(dimensions):
                return ("material_flow", rid, row["history_kind"], *dimensions) if family == "flow" else ("material_stock", rid, *dimensions)
            return ("flow_total", rid, row["history_kind"]) if family == "flow" else (SCOPES[family][0], rid)
    return None


def _coverage_status(
    rows: Mapping[tuple[str, ...], Mapping[str, str]],
    row: Mapping[str, str], family: str, domain: str,
) -> str:
    channel = row.get("history_kind", "")
    dimensions = tuple(row.get(field, "") for field in MATERIAL_DIMENSIONS) if row["record_type"].startswith("material_") else ("",) * len(MATERIAL_DIMENSIONS)
    key = ("coverage", row["repository_id"], family, channel, domain)
    return rows.get(key + dimensions, {}).get("status", "") or row.get("status", "")


def _reconcile_details(
    index: Mapping[tuple[str, ...], Mapping[str, str]],
    parent: Mapping[str, str], details: list[dict[str, str]],
) -> None:
    kind = parent["record_type"]
    if kind in ("github_languages", "traffic_top"):
        count = _number(parent, "returned_count")
        if count is not None and count != len(details):
            raise ValueError("List control does not match its children")
        if parent["status"] == "complete" and count is None:
            raise ValueError("Complete list needs a measured count")
        if kind == "traffic_top":
            if (details or parent["status"] == "complete") and parent["visibility"] != "public":
                raise ValueError("Public navigation eligibility is unverified")
            if parent["family"] == "paths" and any(
                not safe_traffic_path(detail["traffic_path"], parent["repository_full_name"]) for detail in details
            ):
                raise ValueError("Public navigation path falls outside its observed repository")
            ranks = [detail["rank"] for detail in details if detail["rank"]]
            if len(set(ranks)) != len(ranks):
                raise ValueError("Duplicate rolling rank")
            limit = _number(parent, "top_n_limit")
            if limit is not None and any(int(rank) > limit for rank in ranks):
                raise ValueError("Rolling rank exceeds response limit")
        return
    if kind == "stock_total":
        family = "stock"
        metrics = (
            ("files_present", "stock_count"), ("file_bytes_present", "stock_bytes"),
            ("text_lines_present", "stock_text"), ("text_characters_present", "stock_text"),
        )
    else:
        family = "flow"
        metrics = (
            ("file_change_occurrences", "flow_operations"),
            ("lines_added", "flow_lines"), ("lines_deleted", "flow_lines"),
            ("file_bytes_before", "flow_endpoint_bytes"), ("file_bytes_after", "flow_endpoint_bytes"),
        )
    for metric, domain in metrics:
        value = _number(parent, metric)
        if value is None or _coverage_status(index, parent, family, domain) != "complete":
            continue
        if kind == "stock_total" and metric == "files_present" and parent["metric_profile"] == "legacy_tree_blob_count":
            continue
        if any(_coverage_status(index, detail, family, domain) not in ("complete", "not_applicable") for detail in details):
            raise ValueError("Complete additive control has incomplete detail")
        if sum(_number(detail, metric) or 0 for detail in details) != value:
            raise ValueError("Material control does not match additive detail")


def validate_day(rows: Iterable[Mapping[str, Any]], date: str | dt.date) -> list[dict[str, str]]:
    """Return canonical rows after verifying all type and same-file references."""
    day = _day(date).isoformat()
    index: dict[tuple[str, ...], dict[str, str]] = {}
    children: dict[tuple[str, ...], list[dict[str, str]]] = defaultdict(list)
    for supplied in rows:
        if set(supplied) - FIELD_SET:
            raise ValueError("Unknown daily CSV field")
        row = {field: _cell(supplied.get(field)) for field in DAILY_FIELDS}
        _scalar_validation(row, day)
        key = row_key(row)
        if key in index:
            raise ValueError("Duplicate typed daily row key")
        index[key] = row
        parent = _parent_key(row)
        if parent and row["record_type"] not in ("coverage", "collection_issue"):
            children[parent].append(row)
    control = index.get(("day",))
    if control is None:
        raise ValueError("Daily partition requires one portfolio control")
    if control["status"] == "complete":
        seen = sum(row["record_type"] == "repository" and row["present_on_scan"] == "true" for row in index.values())
        if _number(control, "repositories_seen") != seen:
            raise ValueError("Complete discovery cohort does not reconcile")
    for key, row in index.items():
        rid, kind = row["repository_id"], row["record_type"]
        if rid and kind != "collection_issue" and ("repository", rid) not in index:
            raise ValueError("Observation has no repository identity")
        parent_key = _parent_key(row)
        if parent_key and parent_key not in index:
            raise ValueError("Observation has no same-day parent")
        if kind in ("flow_total", "stock_total", "github_languages", "traffic_top"):
            _reconcile_details(index, row, children[key])
        if kind == "flow_total" and row["currency"] == "current":
            history = index.get(("history", rid), {})
            if history.get("currency") != "current" or history.get("source_revision") != row["basis_revision"] or not row["source_revision"]:
                raise ValueError("Flow basis does not match admitted current history")
        if kind.startswith("material_") and row["source_revision"] and row["source_revision"] != index[parent_key]["source_revision"]:
            raise ValueError("Material detail uses a different basis from its control")
    return sorted(index.values(), key=lambda row: (ORDER[row["record_type"]], int(row["repository_id"] or 0), row_key(row)))


def day_path(root: str | pathlib.Path, date: str | dt.date) -> pathlib.Path:
    day = _day(date)
    return pathlib.Path(root) / "daily" / f"{day.year:04d}" / f"{day.isoformat()}.csv"


def list_days(root: str | pathlib.Path) -> list[str]:
    path = pathlib.Path(root) / "daily"
    return sorted({
        file.stem for file in path.glob("*/*.csv")
        if DATE.fullmatch(file.stem) and file.parent.name == file.stem[:4] and file.is_file()
    })


def _read_csv(path: pathlib.Path):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if next(reader, None) != list(DAILY_FIELDS):
            raise ValueError("Unexpected daily CSV header")
        yield from (dict(zip(DAILY_FIELDS, cells, strict=True)) for cells in reader)


def read_day(root: str | pathlib.Path, date: str | dt.date) -> list[dict[str, str]]:
    path = day_path(root, date)
    return validate_day(_read_csv(path), date) if path.exists() else []


def read_planning_rows(root: str | pathlib.Path, date: str | dt.date) -> list[dict[str, str]]:
    """Read only census, replay and cohort controls during stateless reconciliation."""
    path = day_path(root, date)
    if not path.exists():
        return []
    day = _day(date).isoformat()
    result = []
    for row in _read_csv(path):
        if row["record_type"] in ("day", "repository", "history", "legacy_activity", "flow_total"):
            _scalar_validation(row, day)
            result.append(row)
    return result


def write_day(root: str | pathlib.Path, date: str | dt.date, rows: Iterable[Mapping[str, Any]]) -> pathlib.Path:
    path = day_path(root, date)
    admitted = validate_day(rows, date)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent, prefix=".staging-", delete=False) as handle:
            name = handle.name
            writer = csv.writer(handle, lineterminator="\n")
            quote_all = csv.writer(handle, lineterminator="\n", quoting=csv.QUOTE_ALL)
            writer.writerow(DAILY_FIELDS)
            for row in admitted:
                values = tuple(row[field] for field in DAILY_FIELDS)
                (quote_all if any("\r" in value for value in values) else writer).writerow(values)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if name:
            pathlib.Path(name).unlink(missing_ok=True)
    return path


def family_rows(
    rows: Iterable[Mapping[str, Any]], repo_id: str | int, family: str, *, history_kind: str = "",
) -> list[Mapping[str, Any]]:
    if family not in SCOPES or (history_kind and (family != "flow" or history_kind not in CHANNELS)):
        raise ValueError("Unknown observation family scope")
    return [
        row for row in rows
        if row.get("repository_id") == str(repo_id)
        and (row.get("record_type") in SCOPES[family] and row.get("family", "") in ("", family)
             or row.get("record_type") == "coverage" and row.get("family") == family)
        and (not history_kind or row.get("history_kind") == history_kind)
    ]


def replace_family(
    existing: Iterable[Mapping[str, Any]], repo_id: str | int, family: str,
    replacement: Iterable[Mapping[str, Any]], *, history_kind: str = "",
) -> list[Mapping[str, Any]]:
    old, candidate = list(existing), list(replacement)
    selected = family_rows(candidate, repo_id, family, history_kind=history_kind)
    if len(selected) != len(candidate) or len({row["date_utc"] for row in old + candidate}) > 1:
        raise ValueError("Candidate crosses its observation scope")
    removed = {row_key(row) for row in family_rows(old, repo_id, family, history_kind=history_kind)}
    return [row for row in old if row_key(row) not in removed] + candidate


def select_days(
    root: str | pathlib.Path, start: str | dt.date, end: str | dt.date, *, require_files: bool = True,
) -> list[dict[str, str]]:
    first, last = _day(start), _day(end)
    if last < first:
        raise ValueError("Reversed date range")
    rows = []
    while first <= last:
        daily = read_day(root, first)
        if require_files and not daily:
            raise ValueError("Missing daily partition")
        rows.extend(daily)
        first += dt.timedelta(days=1)
    return rows


def _measurement(row: Mapping[str, Any], family: str, prefix: str = "") -> dict[str, Any]:
    prefix = f"{family}_" if prefix else ""
    fields = {
        field: row.get(prefix + field)
        for field in ("observed_at", "observed_from", "observed_to", "metric_profile", "classifier_version", "classifier_fingerprint", "source_revision")
        if row.get(prefix + field) not in (None, "")
    }
    fields["observation_basis"] = "canonical_committer_day" if family == "flow" else "observed_after_close"
    return fields


def _append_coverage(
    result: list[dict[str, str]], row: Mapping[str, Any], raw: Mapping[str, Any],
    family: str, specs: tuple, *, prefix: str = "", detail: bool = False,
) -> None:
    for domain, status_field, expected_field, attempted_field, measured_field, unknown_field in specs:
        def value(field):
            return raw.get(prefix + field) if field else None

        status = value(status_field) or row["status"]
        expected, attempted, measured, unknown = map(value, (expected_field, attempted_field, measured_field, unknown_field))
        if domain in ("stock_classification", "flow_operation_classification", "flow_side_classification", "flow_content"):
            population_status = value("operations_status" if family == "flow" else "stock_count_status")
            if status not in ("not_observed", "not_applicable", "unavailable") and unknown not in (None, ""):
                status = "complete" if population_status == "complete" and not int(unknown) else "partial"
        if detail and status == row["status"] == "complete":
            continue
        if not any(item not in (None, "") for item in (expected, attempted, measured, unknown)) and status == row["status"]:
            continue
        dimensions = {field: row[field] for field in MATERIAL_DIMENSIONS} if detail else {}
        result.append(blank_row(
            "coverage", row["repository_id"], row["date_utc"], family=family,
            history_kind=row.get("history_kind", ""), coverage_kind=domain, status=status,
            expected=expected, attempted=attempted, measured=measured, unknown=unknown,
            **dimensions,
        ))


FLOW_DOMAINS = (
    ("flow_commits", "operations_status", "commits_expected", "commits_attempted", "commits_processed", ""),
    ("flow_operations", "operations_status", "file_changes_expected", "", "file_changes_processed", ""),
    ("flow_paths", "unique_paths_status", "file_changes_expected", "", "unique_paths_occurrences_processed", ""),
    ("flow_lines", "line_stats_status", "line_stats_eligible", "", "line_stats_measured", "line_stats_unknown"),
    ("flow_endpoint_bytes", "endpoint_bytes_status", "size_sides_expected", "", "size_sides_measured", "size_sides_unknown"),
    ("flow_text", "text_churn_status", "text_sides_expected", "", "text_sides_measured", "text_sides_unknown"),
    ("flow_operation_classification", "classification_status", "", "", "operation_classification_units_known", "operation_classification_units_unknown"),
    ("flow_side_classification", "classification_status", "", "", "side_classification_units_known", "side_classification_units_unknown"),
    ("flow_content", "content_status", "", "", "content_occurrences_measured", "content_occurrences_unknown"),
)
STOCK_DOMAINS = (
    ("stock_tree", "stock_count_status", "", "", "tree_entries_processed", ""),
    ("stock_count", "stock_count_status", "stock_files_expected", "", "stock_files_processed", ""),
    ("stock_bytes", "stock_bytes_status", "stock_files_expected", "", "stock_size_files_measured", "stock_size_files_unknown"),
    ("stock_text", "stock_text_status", "stock_text_files_eligible", "", "stock_text_files_measured", "stock_text_files_unknown"),
    ("stock_lfs", "lfs_status", "", "", "", ""),
    ("stock_classification", "classification_status", "", "", "stock_classification_units_known", "stock_classification_units_unknown"),
    ("stock_content", "content_status", "", "", "", ""),
)


def material_rows(
    date: str, repo_id: str | int, family: str,
    fields: Mapping[str, Any], details: Iterable[Mapping[str, Any]],
) -> list[dict[str, str]]:
    """Project a stock or flow measurement into controls, classified details and coverage."""
    if family not in ("flow", "stock"):
        raise ValueError("Invalid material family")
    flow = family == "flow"
    specs = FLOW_DOMAINS if flow else STOCK_DOMAINS
    provenance = _measurement(fields, family, prefix=family)
    result = []
    for channel, prefix in (("non_merge", ""), ("merge_first_parent", "merge_")) if flow else (("", ""),):
        scope = {"history_kind": channel} if flow else {}
        quantity_fields = FLOW_QUANTITIES if flow else STOCK_QUANTITIES + ("canonical_commits_observed",)
        quantities = {name: fields[prefix + name] for name in quantity_fields if prefix + name in fields}
        status = fields.get(f"{family}_status", "not_observed")
        if flow and status != "unavailable" and fields.get(prefix + "operations_status"):
            status = "complete" if all(
                fields.get(prefix + component) in ("complete", "not_applicable")
                for component in ("operations_status", "unique_paths_status", "line_stats_status", "endpoint_bytes_status")
            ) else "partial"
        limit = fields.get(prefix + "limitation_code") or fields.get("limitation_code")
        control = blank_row(
            f"{family}_total", repo_id, date, status=status, limitation_code=limit,
            **provenance, **scope, **quantities,
        )
        result.append(control)
        _append_coverage(result, control, fields, family, specs, prefix=prefix)
        for raw in details:
            if flow and raw["history_kind"] != channel:
                continue
            detail_fields = FLOW_QUANTITIES if flow else STOCK_DETAIL
            detail = blank_row(
                f"material_{family}", repo_id, date, **scope,
                **{name: raw[name] for name in MATERIAL_DIMENSIONS},
                **{name: raw[name] for name in detail_fields if name in raw},
                status=raw.get("metric_status", status),
                limitation_code=raw.get("limitation_code"),
            )
            result.append(detail)
            _append_coverage(result, detail, raw, family, specs, detail=True)
    return result


_METRIC_DOMAIN = {
    **dict.fromkeys(OPERATIONS + ("file_change_occurrences",), "flow_operations"),
    "unique_changed_paths": "flow_paths",
    **dict.fromkeys(("lines_added", "lines_deleted"), "flow_lines"),
    **dict.fromkeys(("file_bytes_before", "file_bytes_after"), "flow_endpoint_bytes"),
    **dict.fromkeys(("text_bytes_added", "text_bytes_deleted", "characters_added", "characters_deleted"), "flow_text"),
    **dict.fromkeys(("binary_file_changes", "text_file_changes", "unknown_content_file_changes"), "flow_content"),
    **dict.fromkeys(("files_present", "directories_present", "symlinks_present", "gitlinks_present"), "stock_count"),
    "file_bytes_present": "stock_bytes",
    **dict.fromkeys(("text_lines_present", "text_characters_present"), "stock_text"),
    **dict.fromkeys(("lfs_pointer_files_present", "lfs_pointer_bytes_present", "lfs_declared_payload_bytes_present"), "stock_lfs"),
    "canonical_commits_observed": "stock_head_commits",
}
SNAPSHOT_CONTROL = {
    "metadata": "metadata", "stock_total": "stock_total", "material_stock": "stock_total",
    "github_language": "github_languages", "traffic_referrer": "traffic_top", "traffic_path": "traffic_top",
}


def aggregate_metric(
    rows: Iterable[Mapping[str, Any]], metric: str, *, record_type: str = "history",
    operator: str = "sum", require_complete: bool = True,
    family: str = "", history_kind: str = "",
) -> int | None:
    """Read comparable values and always check the admitted whole-family basis."""
    if record_type not in FIELDS_BY_TYPE or metric not in INTEGERS or metric not in FIELDS_BY_TYPE[record_type]:
        raise ValueError("Unknown observation metric")
    if record_type in ("day", "coverage", "collection_run"):
        raise ValueError("Operational evidence uses its own grain")
    if operator not in ("sum", "path_days", "first", "last"):
        raise ValueError("Unknown aggregation operator")
    if (metric == "unique_changed_paths") != (operator == "path_days"):
        raise ValueError("Daily unique paths aggregate as path-days only")
    if metric == "uniques" and operator == "sum":
        raise ValueError("Source daily uniques are not period-unique people")
    if record_type in SNAPSHOT_CONTROL and operator not in ("first", "last"):
        raise ValueError("Snapshot requires whole first/last observation selection")
    if record_type in ("flow_total", "material_flow") and history_kind not in CHANNELS:
        raise ValueError("Select exactly one flow channel")
    if record_type == "traffic_daily" and family not in ("views", "clones"):
        raise ValueError("Select exactly one daily Traffic family")
    partition = defaultdict(dict)
    for row in rows:
        partition[row["date_utc"]][row_key(row)] = row
    selected_snapshots = {}
    if record_type in SNAPSHOT_CONTROL:
        for index in partition.values():
            for control in index.values():
                if control["record_type"] != SNAPSHOT_CONTROL[record_type]:
                    continue
                if record_type in ("traffic_path", "traffic_referrer") and control["family"] != (
                    "paths" if record_type == "traffic_path" else "referrers"
                ):
                    continue
                rid = control["repository_id"]
                stamp = (control.get("observed_at") or control["date_utc"], control["date_utc"])
                if rid not in selected_snapshots or (stamp > selected_snapshots[rid] if operator == "last" else stamp < selected_snapshots[rid]):
                    selected_snapshots[rid] = stamp
    values = []
    signatures = set()
    for day, index in partition.items():
        for row in index.values():
            if row["record_type"] != record_type or (family and row.get("family") != family) or (history_kind and row.get("history_kind") != history_kind):
                continue
            if record_type in SNAPSHOT_CONTROL and selected_snapshots.get(row["repository_id"], ("", ""))[1] != day:
                continue
            parent_key = _parent_key({field: row.get(field, "") for field in DAILY_FIELDS})
            control = index.get(parent_key) if parent_key else row
            if control is None:
                raise ValueError("Observations require their same-day control")
            if record_type in ("history", "flow_total", "material_flow") and control.get("currency") != "current":
                raise ValueError("History basis has not been verified")
            if record_type in ("flow_total", "material_flow"):
                history = index.get(("history", row["repository_id"]), {})
                if history.get("currency") != "current" or history.get("source_revision") != control.get("basis_revision"):
                    raise ValueError("Flow uses a different census basis")
            domain = _METRIC_DOMAIN.get(metric, "")
            coverage_family = "flow" if domain.startswith("flow_") else "stock"
            status = _coverage_status(index, row, coverage_family, domain) or control.get("status", "")
            if require_complete and (
                status not in ("complete", "not_applicable")
                or _coverage_status(index, control, coverage_family, domain) not in ("complete", "not_applicable")
                or (row.get(metric, "") == "" and status != "not_applicable")
            ):
                raise ValueError("Incomplete requested metric")
            if row.get(metric, "") != "":
                values.append(int(row[metric]))
                signatures.add(tuple(control.get(field, "") for field in ("metric_profile", "classifier_fingerprint")))
    if len(signatures) > 1:
        raise ValueError("Incompatible acquisition or classification profiles")
    return sum(values) if values else None
