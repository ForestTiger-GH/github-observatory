"""Canonical encoding and admission for one closed UTC observation day."""

from __future__ import annotations

import csv
import datetime as dt
import io
import os
import re
import tempfile
import urllib.parse
from collections import defaultdict
from collections.abc import Iterable, Mapping
from functools import lru_cache
from pathlib import Path
from typing import Any

import classification
from metrics import CHANNELS, FAMILIES, MATERIAL_AXES, METRICS, OPERATIONS, SPARSE_SCALARS, STATUSES, coverage_key, observation_key

TRAFFIC_RECOVERY_DAYS = 14
DAILY_FIELDS = (
    "repository_id", "repository", "metric", *MATERIAL_AXES, "channel", "item",
    "value", "status", "observed_at", "window_start_utc", "window_end_utc", "time_basis",
    "basis", "scope_start_utc", "scope_end_utc", "reason", "expected",
)
_FIELDS = frozenset(DAILY_FIELDS)
_NUMBER = re.compile(r"(?:0|[1-9][0-9]*)\Z")
_REPOSITORY_ID = re.compile(r"[1-9][0-9]*\Z")
_LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}\Z")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
_INSTANT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z\Z")
_CONTROL_CHAR = re.compile(r"[\x00-\x1f\x7f]")
_REFERRER = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .-]{0,252}\Z")
_PROVIDER_LANGUAGE = re.compile(r"[\w+.#*' /()&!$@,:-]{1,100}\Z")
_TIME_BASES = ("source_observation", "run_start_proxy", "git_reconstruction")
_MEASURED = ("complete", "partial")
_REQUIRED_SCOPES = frozenset(("discovery", "history", "languages", "paths", "referrers"))
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
_STATE_PATH = re.compile(r"repositories/([1-9][0-9]*)/([0-9]{4})/([0-9]{4}-[0-9]{2}-[0-9]{2})\.csv\Z")
_STATE_CLOCK_FIELDS = ("observed_at", "time_basis")
_STATE_FIELDS = ("source", "metric", *MATERIAL_AXES, "item", "value", "status", *_STATE_CLOCK_FIELDS, "expected")
_REPEAT_FIELDS = ("repository", *_STATE_CLOCK_FIELDS)
_REPEAT = "="
STATE_FAMILIES = frozenset({"stock_tree", "stock_reachable", "languages", "metadata", "github_push", "legacy_reachable"})
_STATE_CHECK = {"observed": "coverage.state", "reconstructed": "coverage.state_reconstructed"}
_RECONSTRUCTED = frozenset({"stock_tree", "stock_reachable"})
_RECONSTRUCTION_SCOPES = _RECONSTRUCTED | {"history", "flow"}
_STOCK_REACHABILITY = frozenset({"reachable_commits", "coverage.stock_reachable"})
_FLOW_CONTROLS = tuple(name for name, descriptor in METRICS.items()
                       if descriptor.family == "flow" and descriptor.control)
_FLOW_TEXT = frozenset({"coverage.flow_text_inserted", "coverage.flow_text_removed"})
_LIMIT_REASONS = frozenset({
    "source_permission", "source_rate_limited", "source_invalid", "source_unavailable",
    "graph_incomplete", "tree_truncated", "blob_fetch_failed", "blob_size_limit",
    "unsupported_encoding", "text_diff_timeout", "text_diff_failed", "text_memory_limit", "text_disabled",
    "run_budget", "disk_budget",
    "pending_replay", "bucket_omitted", "bucket_expired",
})


def _day(value: str | dt.date) -> dt.date:
    if isinstance(value, dt.date) and not isinstance(value, dt.datetime):
        return value
    if not isinstance(value, str) or not _DATE.fullmatch(value):
        raise ValueError("An observation day must be YYYY-MM-DD")
    return dt.date.fromisoformat(value)


def _clock(value: str) -> dt.datetime:
    if not _INSTANT.fullmatch(value):
        raise ValueError("An observation instant must use canonical UTC Z notation")
    return dt.datetime.fromisoformat(value[:-1] + "+00:00")


def recoverable_views(control: Mapping[str, str] | None, day: str, target: str, observed_at: str) -> bool:
    """Only an explicit omission can become a late, directly observed views pair."""
    if not (control and control["metric"] == "coverage.traffic_views"
            and control["status"] == "not_observed" and control["reason"] == "bucket_omitted"
            and control["time_basis"] == "source_observation" and control["observed_at"]):
        return False
    bucket, acquired = _day(day), _clock(observed_at)
    return (bucket < _day(target) < acquired.date()
            and (acquired.date() - bucket).days <= TRAFFIC_RECOVERY_DAYS
            and _clock(control["observed_at"]) < acquired)


def _cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str) or type(value) is int:
        return str(value)
    raise ValueError("A CSV cell must be a string, integer, or null")


def row(metric: str, repository_id: str | int = "", **fields: Any) -> dict[str, str]:
    """Build a row. Its partition supplies the date."""
    if metric not in METRICS or set(fields) - (_FIELDS - {"metric", "repository_id"}):
        raise ValueError("Unknown observation metric or field")
    cells = {**fields, "metric": metric, "repository_id": repository_id}
    if cells.get("observed_at") and "time_basis" not in cells:
        cells["time_basis"] = "source_observation"
    return {field: _cell(cells.get(field)) for field in DAILY_FIELDS}


def row_key(observation: Mapping[str, str]) -> tuple[str, ...]:
    return observation_key(observation)


def _get(rows: Mapping[tuple[str, ...], dict[str, str]], metric: str, rid: str = "", **axes: str):
    return rows.get(row_key({"metric": metric, "repository_id": rid, **axes}))


@lru_cache(maxsize=1)
def _material_vocabulary() -> dict[str, frozenset[str]]:
    rules = classification.load_rules()
    return {
        "file_type": rules.file_type_categories,
        "role": classification.FILE_ROLES,
        "kind": classification.KINDS,
    }


def _is_material(observation: Mapping[str, str]) -> bool:
    return bool(observation.get("file_type"))


def safe_referrer_label(value: str) -> bool:
    return isinstance(value, str) and bool(_REFERRER.fullmatch(value))


def safe_provider_language(value: str) -> bool:
    return isinstance(value, str) and bool(_PROVIDER_LANGUAGE.fullmatch(value))


def safe_traffic_path(path: str, repository: str = "") -> bool:
    if (
        not isinstance(path, str) or not path.startswith("/") or path.startswith("//")
        or len(path) > 2048 or _CONTROL_CHAR.search(path)
        or any(character in path for character in ("?", "#", "\\"))
    ):
        return False
    try:
        decoded = urllib.parse.unquote(path, errors="strict")
    except UnicodeError:
        return False
    if decoded.startswith("//") or "\\" in decoded or _CONTROL_CHAR.search(decoded) or any(
        part in (".", "..") for part in decoded.split("/")
    ):
        return False
    root = "/" + repository.casefold()
    return not repository or decoded.casefold() == root or decoded.casefold().startswith(root + "/")


def _validate_time(observation: dict[str, str], day: dt.date, temporal: str) -> None:
    instant = observation["observed_at"]
    basis = observation["time_basis"]
    start, end = observation["window_start_utc"], observation["window_end_utc"]
    if bool(instant) != bool(basis) or (basis and basis not in _TIME_BASES):
        raise ValueError("Observation time requires an explicit clock basis")
    if instant and _clock(instant).date() <= day:
        raise ValueError("Observation time must follow the closed UTC day")
    if start or end:
        if temporal != "rolling" or not (start and end) or _clock(start) >= _clock(end):
            raise ValueError("Time-window bounds require an ordered rolling source window")


def _validate_evidence(observation: dict[str, str], day: dt.date) -> None:
    metric = observation["metric"]
    basis = observation["basis"]
    start, end = (observation[field] for field in ("scope_start_utc", "scope_end_utc"))
    reason = observation["reason"]
    if basis:
        if metric == "coverage.state_cohort":
            if not all(_REPOSITORY_ID.fullmatch(rid) for rid in basis.split(",")):
                raise ValueError("Invalid state cohort exclusions")
        elif not _DIGEST.fullmatch(basis) or not (
            metric in _FLOW_CONTROLS and not _is_material(observation)
            or metric in ("coverage.history_channel", "flow.empty", "history.empty")
            or metric == "coverage.reconstructed_range" and observation["item"] == "stock_tree"
        ):
            raise ValueError("Evidence basis is invalid for this observation")
    if metric == "coverage.history_channel" and (observation["status"] != "complete"
                                                   or not observation["observed_at"]):
        raise ValueError("A census channel control requires a complete dated observation")
    if metric == "coverage.history_refresh":
        if (not start or not end or _day(start) > _day(end) or _day(end) > day
                or observation["status"] != "complete" or observation["time_basis"] != "source_observation"):
            raise ValueError("History refresh requires a verified closed UTC date range")
    elif metric == "coverage.reconstructed_range":
        if (not start or not end or _day(start) > _day(end) or _day(end) != day
                or observation["status"] != "complete"
                or observation["time_basis"] != "git_reconstruction"):
            raise ValueError("Reconstructed evidence requires an inclusive range ending on its partition date")
    elif start or end:
        raise ValueError("A closed-date scope requires a range control")
    compact_text_limit = metric in {"flow.empty", "history.empty"} and reason == "text_disabled"
    intrinsic_tree_limit = (metric == "coverage.reconstructed_range" and observation["item"] == "stock_tree"
                            and bool(basis) and reason == "unsupported_encoding")
    if reason and not (compact_text_limit or intrinsic_tree_limit) and (
            reason not in _LIMIT_REASONS or not METRICS[metric].control or observation["status"] == "complete"):
        raise ValueError("Invalid coverage limitation reason")


def _validate_row(observation: dict[str, str], day: dt.date) -> None:
    name = observation["metric"]
    metric = METRICS.get(name)
    if metric is None:
        raise ValueError("Unknown observation metric")
    for value in observation.values():
        if _CONTROL_CHAR.search(value):
            raise ValueError("Forbidden control character")
    rid, label = observation["repository_id"], observation["repository"]
    if metric.grain in ("portfolio", "state_cohort"):
        if rid or label:
            raise ValueError("Portfolio controls cannot have a repository")
    elif not _REPOSITORY_ID.fullmatch(rid):
        raise ValueError("Invalid repository identity")
    if label and (not _LABEL.fullmatch(label) or label.rsplit("/", 1)[1] in (".", "..")):
        raise ValueError("Invalid qualified repository label")

    dimensions = tuple(observation[axis] for axis in MATERIAL_AXES)
    if metric.material and any(dimensions):
        vocab = _material_vocabulary()
        if any(not value or value not in vocab[axis] for axis, value in zip(MATERIAL_AXES, dimensions)):
            raise ValueError("Material observations require one complete public tuple")
        if metric.family == "stock" and observation["kind"] == "gitlink":
            raise ValueError("Gitlinks are separate from blob stock")
    elif any(dimensions):
        raise ValueError("Material dimensions are inapplicable to this metric")
    channel = observation["channel"]
    if (metric.channel and channel not in CHANNELS) or (not metric.channel and channel):
        raise ValueError("Metric has an invalid channel coordinate")
    item = observation["item"]
    if metric.grain == "language":
        if not safe_provider_language(item):
            raise ValueError("Invalid provider language coordinate")
    elif metric.grain == "item":
        valid = safe_traffic_path(item, label) if metric.family == "paths" else safe_referrer_label(item)
        if not valid:
            raise ValueError("Unsafe Traffic item")
    elif metric.grain in ("state_family", "state_cohort"):
        if item not in STATE_FAMILIES or name == _STATE_CHECK["reconstructed"] and item not in _RECONSTRUCTED:
            raise ValueError("Invalid state confirmation family")
    elif metric.grain == "reconstructed_range":
        if item not in _RECONSTRUCTION_SCOPES:
            raise ValueError("Invalid reconstruction scope")
    elif item:
        raise ValueError("Item coordinate is inapplicable to this metric")
    _validate_time(observation, day, metric.temporal)
    _validate_evidence(observation, day)

    value, status = observation["value"], observation["status"]
    if status and status not in STATUSES:
        raise ValueError("Invalid observation status")
    if value and metric.unit == "instant":
        value_clock = _clock(value)
        if observation["time_basis"] == "source_observation" and value_clock > _clock(observation["observed_at"]):
            raise ValueError("Provider timestamp follows its source observation")
    elif value and not _NUMBER.fullmatch(value):
        raise ValueError("Observation values must be nonnegative decimal integers")
    if metric.family == "state_check":
        clock = observation["time_basis"]
        if (status != "complete" or not clock or
                (clock == "git_reconstruction") != (name == _STATE_CHECK["reconstructed"])):
            raise ValueError("State confirmation requires its source acquisition clock")
    if value and status and status not in _MEASURED:
        raise ValueError("An unmeasured observation cannot carry a numeric value")
    expected = observation["expected"]
    if expected and (not metric.control or metric.unit == "status" or not _NUMBER.fullmatch(expected)
                     or value and int(expected) < int(value)
                     or status == "complete" and expected != value):
        raise ValueError("A known coverage denominator must bound its measured count")
    if metric.reduction == "form":
        if value or status != "complete" or not observation["observed_at"]:
            raise ValueError("Incomplete compact observation form")
        return
    if name == "coverage.reconstructed_range" and label:
        raise ValueError("A reconstruction range uses stable repository identity alone")
    if metric.control and (not status or metric.unit == "status" and value):
        raise ValueError("Invalid population control")
    if metric.unit == "presence" and value not in ("0", "1"):
        raise ValueError("Repository membership must be a measured Boolean")
    if metric.unit == "position" and (not value or not 1 <= int(value) <= 10):
        raise ValueError("Traffic item rank must fall in the top ten")
    if not metric.control and not value and status in ("complete", ""):
        raise ValueError("A measured observation requires a value")


def _validate_association(observation, index) -> None:
    metric = METRICS[observation["metric"]]
    root_key = coverage_key(observation)
    parent = index.get(root_key)
    if observation["metric"] == "commits":
        parent = _get(index, "coverage.history_channel", observation["repository_id"],
                      channel=observation["channel"]) or parent
    material = _is_material(observation)
    joint_control = metric.control and metric.material and material
    if joint_control:
        root = {**observation, **dict.fromkeys(MATERIAL_AXES, "")}
        root_control = index.get(row_key(root))
        if not root_control:
            raise ValueError("A material coverage exception requires its common control")
        if root_control["status"] == "complete" and observation["status"] not in ("complete", "not_applicable"):
            raise ValueError("Incomplete material coverage contradicts the common completed scope")
    if not metric.control and (
        metric.material or metric.family in _REQUIRED_SCOPES and root_key
    ) and not parent:
        raise ValueError("Observation is missing its required coverage control")
    if not observation["status"] and (not parent or parent["status"] not in _MEASURED):
        raise ValueError("A fact can inherit only from measured coverage")
    scoped_by_parent = parent is not None and (not metric.material or material)
    if scoped_by_parent:
        exception = index.get(coverage_key(observation, material=True)) if material else None
        enclosing = exception or parent
        if observation["value"] and enclosing["status"] not in _MEASURED:
            raise ValueError("A numeric detail requires measured coverage")
        if enclosing["status"] == "complete" and observation["status"] not in ("", "complete", "not_applicable"):
            raise ValueError("Incomplete detail contradicts the completed scope")
    if scoped_by_parent and parent["observed_at"] and observation["observed_at"] and any(
        observation[name] != parent[name] for name in ("observed_at", "time_basis")
    ):
        raise ValueError("An observation disagrees with its source control clock")
    if parent and observation["window_start_utc"] and any(
        observation[name] != parent[name] for name in ("window_start_utc", "window_end_utc")
    ):
        raise ValueError("A Traffic item disagrees with its source control window")


def _amount(item: Mapping[str, str] | None) -> int | None:
    return int(item["value"]) if item and item["value"] else None


def _scalar_zeros(rows):
    """Supply the logical rows implied by fixed complete scalar populations."""
    index = {row_key(item): item for item in rows}
    for control in rows:
        metric = control["metric"]
        amounts = SPARSE_SCALARS.get(metric)
        if not amounts or control["status"] != "complete":
            continue
        rid = control["repository_id"]
        # A returned Traffic bucket proves both zeros together. A single missing
        # component of a stored pair is invalid evidence.
        if metric.startswith("coverage.traffic_") and any(_get(index, name, rid) for name in amounts):
            continue
        for name in amounts:
            if name == "symlinks_present" and any(
                item["metric"] == "files_present" and item["kind"] == "symlink"
                and (_amount(item) or 0) > 0 for item in rows
            ):
                continue
            for channel in CHANNELS if name == "commits" else ("",):
                clock = control
                if channel:
                    clock = _get(index, "coverage.history_channel", rid, channel=channel) or control
                proof = {field: clock[field] or control[field] for field in _REPEAT_FIELDS}
                yield row(name, rid, **proof, channel=channel, value=0, status="complete")


def _expand_scalar_zeros(rows):
    index = {row_key(item) for item in rows}
    return [*rows, *(item for item in _scalar_zeros(rows) if row_key(item) not in index)]


def _compact_scalar_zeros(rows):
    inferred = {row_key(item): item for item in _scalar_zeros(rows)}
    # Test the Traffic pair against its implied form without either quantity.
    index = {row_key(item): item for item in rows}
    for item in rows:
        if item["metric"] not in ("coverage.traffic_views", "coverage.traffic_clones"):
            continue
        rid = item["repository_id"]
        pair = tuple(daily_row for name in SPARSE_SCALARS[item["metric"]]
                     if (daily_row := _get(index, name, rid)) is not None)
        if len(pair) == 2 and list(pair) == list(_scalar_zeros([item])):
            inferred.update((row_key(fact), fact) for fact in pair)
    return [item for item in rows if inferred.get(row_key(item)) != item]


def _check_counts(index, families, labels) -> None:
    discovery = _get(index, "coverage.discovery")
    if discovery:
        memberships = [item["value"] for item in index.values() if item["metric"] == "repository_present"]
        if discovery["status"] == "complete":
            if _amount(discovery) != memberships.count("1"):
                raise ValueError("Complete discovery must reconcile its membership count")
        elif "0" in memberships:
            raise ValueError("Repository absence requires completed discovery")

    for (rid, family), group in families.items():
        if family == "history":
            control = _get(index, "coverage.history", rid)
            if control and control["status"] == "complete":
                counts = [_amount(_get(index, "commits", rid, channel=channel)) for channel in CHANNELS]
                if None in counts or _amount(control) not in (None, sum(counts)):
                    raise ValueError("Complete history requires both channel counts")
            for channel in CHANNELS:
                proof = _get(index, "coverage.history_channel", rid, channel=channel)
                if proof:
                    count = _get(index, "commits", rid, channel=channel)
                    if not control or control["status"] != "complete" or _amount(count) is None:
                        raise ValueError("A census basis requires a complete census count")
                    if any(count[key] and proof[key] != count[key] for key in ("observed_at", "time_basis")):
                        raise ValueError("A census basis disagrees with its count observation time")
        elif family == "stock":
            control = _get(index, "coverage.stock_files_detail", rid)
            if control and control["status"] == "complete" and control["value"]:
                facts = (item for item in group if item["metric"] == "files_present" and _is_material(item))
                if int(control["value"]) != sum(_amount(item) or 0 for item in facts):
                    raise ValueError("File counts do not reconcile the complete material population")
        elif family == "flow":
            for channel in CHANNELS:
                control = _get(index, "coverage.flow_operations", rid, channel=channel)
                if control and control["status"] == "complete" and control["value"]:
                    _check_operation_count(group, channel, int(control["value"]))
                proof = _get(index, "coverage.history_channel", rid, channel=channel)
                for item in group:
                    if item["channel"] == channel and item["basis"] and (not proof or item["basis"] != proof["basis"]):
                        raise ValueError("Flow basis does not match the census channel")
        elif family in ("views", "clones"):
            count = _get(index, family, rid)
            control = _get(index, f"coverage.traffic_{family}", rid)
            unique = _get(index, "unique_" + family, rid)
            _check_traffic_pair(count, unique, control)
            if _amount(count) is not None and (not control or control["status"] != "complete"
                                                or not control["observed_at"]):
                raise ValueError("Measured daily Traffic requires a complete dated source control")
            if control and control["status"] == "complete" and _amount(count) is None:
                raise ValueError("Complete daily Traffic requires the returned source bucket")
        elif family in ("referrers", "paths", "languages"):
            _check_list(index, rid, family, group, labels.get(rid, ""))


def _check_operation_count(group, channel: str, expected: int) -> None:
    operations: dict[tuple[str, ...], int] = defaultdict(int)
    quantities: dict[tuple[str, ...], int] = {}
    for item in group:
        if item["channel"] != channel or not _is_material(item) or not item["value"]:
            continue
        key = tuple(item[axis] for axis in MATERIAL_AXES)
        if item["metric"] in OPERATIONS:
            operations[key] += int(item["value"])
        elif item["metric"] == "file_change_occurrences":
            quantities[key] = int(item["value"])
    if any(key in operations and value != operations[key] for key, value in quantities.items()):
        raise ValueError("Operation quantities disagree within a material tuple")
    if expected != sum((operations | quantities).values()):
        raise ValueError("Operation counts do not reconcile the complete population")


def _check_traffic_pair(count, unique, control=None) -> None:
    total, distinct = _amount(count), _amount(unique)
    if (total is None) != (distinct is None) or (total is not None and total < distinct):
        raise ValueError("Traffic needs paired count and valid unique count")
    keys = ("status", "observed_at", "time_basis")
    if total is not None and any((count[key] or (control or {}).get(key, ""))
                                 != (unique[key] or (control or {}).get(key, "")) for key in keys):
        raise ValueError("Traffic counts require one observation basis")


def _check_list(index, rid: str, family: str, group, label: str) -> None:
    language_list = family == "languages"
    control = _get(index, "coverage.github_languages" if language_list else f"coverage.traffic_{family}", rid)
    if control is None:
        raise ValueError("Provider lists require a coverage control")
    details = [item for item in group if not METRICS[item["metric"]].control]
    items = {item["item"] for item in details}
    declared = _amount(control)
    if (control["status"] == "complete" and declared != len(items)) or (declared is not None and declared < len(items)):
        raise ValueError("Provider list does not reconcile admitted items")
    if language_list:
        return
    if len(items) > 10 or declared is not None and declared > 10:
        raise ValueError("Rolling result exceeds its limit")
    prefix = "referrer" if family == "referrers" else "path"
    ranks = []
    for item in items:
        if family == "paths" and (not label or not safe_traffic_path(item, label)):
            raise ValueError("Public path is outside the named repository")
        count = _get(index, f"{prefix}_views", rid, item=item)
        unique = _get(index, f"{prefix}_unique_views", rid, item=item)
        _check_traffic_pair(count, unique)
        if _amount(count) is None:
            raise ValueError("Traffic item has no numeric count")
        rank = _amount(_get(index, f"{prefix}_rank", rid, item=item))
        if rank is not None:
            ranks.append(rank)
    if len(ranks) != len(set(ranks)):
        raise ValueError("Rolling ranks must be unique within the source list")


def _check_material_grains(index) -> None:
    scalars = {}
    detail_subtotals: dict[tuple[str, ...], int] = defaultdict(int)
    for observation in index.values():
        metric = METRICS[observation["metric"]]
        if metric.material and not metric.control and observation["value"]:
            key = tuple(observation[field] for field in ("repository_id", "metric", "channel"))
            if _is_material(observation):
                detail_subtotals[key] += int(observation["value"])
            else:
                scalars[key] = observation
    for key, scalar in scalars.items():
        control = index.get(coverage_key(scalar))
        # Even an empty complete additive vector already owns its total.
        if control and control["status"] == "complete":
            raise ValueError("A complete material population must not duplicate a scalar total")
        if not scalar["status"]:
            raise ValueError("An independent scalar must have its own measurement status")
        if key in detail_subtotals:
            if scalar["status"] != "complete":
                raise ValueError("Only a separately complete scalar can coexist with partial detail")
            if int(scalar["value"]) < detail_subtotals[key]:
                raise ValueError("Material subtotal exceeds its independent scalar")


def validate_day(rows: Iterable[Mapping[str, Any]], day: str | dt.date) -> list[dict[str, str]]:
    """Validate all admission relationships and return deterministically ordered cells."""
    date = _day(day)
    index: dict[tuple[str, ...], dict[str, str]] = {}
    labels: dict[str, str] = {}
    families: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for supplied in rows:
        if supplied.keys() != _FIELDS:
            raise ValueError("Observation row does not match the canonical header")
        observation = {field: _cell(supplied[field]) for field in DAILY_FIELDS}
        _validate_row(observation, date)
        if METRICS[observation["metric"]].reduction == "form":
            raise ValueError("Compact observations require expansion before semantic validation")
        key = row_key(observation)
        if key in index:
            raise ValueError("Duplicate observation key")
        index[key] = observation
        rid, label = observation["repository_id"], observation["repository"]
        if label and labels.setdefault(rid, label) != label:
            raise ValueError("Conflicting repository labels in one day")
        families[(rid, METRICS[observation["metric"]].family)].append(observation)

    if not index:
        raise ValueError("A stored day must contain observation evidence")
    for observation in index.values():
        _validate_association(observation, index)
    _check_counts(index, families, labels)
    _check_material_grains(index)
    return [index[key] for key in sorted(index)]


def day_path(root: str | Path, day: str | dt.date) -> Path:
    date = _day(day)
    return Path(root) / f"{date.year:04d}" / f"{date.isoformat()}.csv"


def list_days(root: str | Path) -> list[str]:
    base = Path(root)
    return sorted(path.stem for path in base.glob("[0-9][0-9][0-9][0-9]/*.csv")
                  if _DATE.fullmatch(path.stem) and path == day_path(base, path.stem))


def _csv_rows(stream, fields: tuple[str, ...]):
    reader = csv.DictReader(stream, strict=True)
    try:
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError("Unexpected observation CSV header")
        for item in reader:
            if None in item or None in item.values():
                raise ValueError("Observation field count does not match the header")
            yield item
    except csv.Error as exc:
        raise ValueError("Invalid observation CSV encoding") from exc


def decode_day(content: bytes) -> list[dict[str, str]]:
    """Decode the physical rows of a partition, including its compact forms."""
    stream = io.StringIO(content.decode("utf-8"), newline="")
    return list(_daily_cells(_csv_rows(stream, DAILY_FIELDS), encode=False))


def encode_day(rows: Iterable[dict[str, str]]) -> bytes:
    """Encode physical rows in canonical observation order."""
    return _csv_bytes(DAILY_FIELDS, _daily_cells(sorted(rows, key=row_key), encode=True))


def read_physical(root: str | Path, day: str | dt.date) -> list[dict[str, str]]:
    path = day_path(root, day)
    _check_regular_path(path)
    try:
        content = path.read_bytes()
    except FileNotFoundError:
        return []
    return decode_day(content)


def _daily_cells(rows: Iterable[dict[str, str]], *, encode: bool, fields: tuple[str, ...] = _REPEAT_FIELDS):
    prior = defaultdict(dict)
    for observation in rows:
        item = dict(observation)
        previous = prior[item["repository_id"]]
        for field in fields:
            value = item[field]
            if not value:
                continue
            if encode and previous.get(field) == value:
                item[field] = _REPEAT
            elif not encode and value == _REPEAT:
                if field not in previous:
                    raise ValueError("An observation repeat requires a prior value in its repository scope")
                item[field] = previous[field]
            else:
                previous[field] = value
        yield item


def _csv_bytes(fields: tuple[str, ...], rows: Iterable[Mapping[str, str]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fields, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def _check_regular_path(path: Path) -> None:
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
        raise ValueError("Observation paths must not use symbolic links")
    if path.exists() and not path.is_file():
        raise ValueError("Observation paths must point to regular files")


def state_family(value: Mapping[str, str] | str) -> str | None:
    metric = value if isinstance(value, str) else value["metric"]
    family = METRICS[metric].family
    if family == "stock":
        return "stock_reachable" if metric in _STOCK_REACHABILITY else "stock_tree"
    if metric == "legacy_reachable_commits":
        return "legacy_reachable"
    return family if family in STATE_FAMILIES else None


def body_path(root: str | Path, repository_id: str | int, day: str | dt.date) -> Path:
    rid = str(repository_id)
    if not _REPOSITORY_ID.fullmatch(rid):
        raise ValueError("Invalid state repository identity")
    return day_path(Path(root) / "repositories" / rid, day)


def is_body_path(path: str | Path) -> bool:
    match = _STATE_PATH.fullmatch(path.as_posix() if isinstance(path, Path) else path)
    if not match:
        return False
    try:
        return match[2] == f"{_day(match[3]).year:04d}"
    except ValueError:
        return False


def state_repositories(root: str | Path, through: str | dt.date | None = None) -> set[str]:
    end = _day(through).isoformat() if through is not None else "9999-12-31"
    return {path.name for path in (Path(root) / "repositories").glob("*")
            if _REPOSITORY_ID.fullmatch(path.name) and any(day <= end for day in list_days(path))}


def _state_bytes(blocks: Mapping[tuple[str, str], list[dict[str, str]]]) -> bytes:
    if not blocks or any(not block for block in blocks.values()):
        raise ValueError("A stored state date and each of its blocks must contain observation evidence")
    rows = ({**item, "source": "" if index else source} for (source, _), block in sorted(blocks.items())
            for index, item in enumerate(_daily_cells(sorted(block, key=row_key), encode=True, fields=_STATE_CLOCK_FIELDS)))
    return _csv_bytes(_STATE_FIELDS, rows)


def state_payload(observation: Mapping[str, str]) -> dict[str, str]:
    """Project a source row to its canonical state payload."""
    return {**observation, "repository": "", "reason": ""}


def encode_state(blocks: Mapping[tuple[str, str], list[dict[str, str]]]) -> bytes:
    """Encode state vectors with their provable scalar zeros omitted."""
    return _state_bytes({key: _compact_scalar_zeros([state_payload(item) for item in block])
                         for key, block in blocks.items()})


def _validate_state(rows, day: dt.date, source: str, family: str) -> list[dict[str, str]]:
    rows = list(rows)
    if family == "metadata" and {item["metric"] for item in rows} == set(SPARSE_SCALARS["coverage.metadata"]):
        clock = {field: _check_clock(rows, field) for field in _STATE_CLOCK_FIELDS}
        if clock["observed_at"] and clock["time_basis"] and all(
            item["status"] == "complete" and item["value"]
            and all(item[field] == clock[field] for field in _STATE_CLOCK_FIELDS) for item in rows
        ):
            rows.append(row("coverage.metadata", rows[0]["repository_id"], status="complete", **clock))
    block = validate_day(_expand_scalar_zeros(rows), day)
    if source not in _STATE_CHECK or family not in STATE_FAMILIES:
        raise ValueError("Invalid state source or family")
    if source == "reconstructed" and family not in _RECONSTRUCTED:
        raise ValueError("Only Git state can be reconstructed")
    clocks = {item["time_basis"] for item in block if item["time_basis"]}
    if (source == "reconstructed" and clocks != {"git_reconstruction"} or
            source == "observed" and "git_reconstruction" in clocks):
        raise ValueError("State source disagrees with its evidence clock")
    if any(state_family(item) != family or item["channel"] or item["window_start_utc"] or item["window_end_utc"]
           for item in block):
        raise ValueError("Dated state block includes rows outside its family")
    return [state_payload(item) for item in block]


class CanonicalStateEncodingError(ValueError):
    """Dated state differs from its canonical byte encoding."""


def decode_state(relative: str | Path, content: bytes) -> dict[tuple[str, str], list[dict[str, str]]]:
    """Validate state using repository identity and date from its path."""
    if not is_body_path(relative):
        raise ValueError("Invalid dated state path")
    match = _STATE_PATH.fullmatch(Path(relative).as_posix())
    rid, date = match[1], _day(match[3])
    raw = defaultdict(list)
    key = None
    for item in _csv_rows(io.StringIO(content.decode("utf-8"), newline=""), _STATE_FIELDS):
        source = item.pop("source")
        metric = item.pop("metric")
        if metric not in METRICS:
            raise ValueError("Unknown state metric")
        family = state_family(metric)
        if source:
            key = source, family
            if source not in _STATE_CHECK or family not in STATE_FAMILIES or key in raw:
                raise ValueError("Invalid or repeated state block")
        elif key is None or family != key[1]:
            raise ValueError("A state block requires an explicit source on its first row")
        raw[key].append(row(metric, rid, **item))
    physical = {key: list(_daily_cells(items, encode=False, fields=_STATE_CLOCK_FIELDS))
                for key, items in raw.items()}
    if _state_bytes(physical) != content:
        raise CanonicalStateEncodingError("Dated state is outside canonical encoding")
    return {key: _validate_state(block, date, *key) for key, block in physical.items()}


def read_state(root: str | Path, repository_id: str | int, day: str | dt.date):
    path = body_path(root, repository_id, day)
    _check_regular_path(path)
    try:
        content = path.read_bytes()
    except FileNotFoundError:
        return {}
    return decode_state(path.relative_to(root), content)


def state_dates(root, rid: str) -> list[str]:
    return list_days(body_path(root, rid, "2000-01-01").parent.parent)


def reconstruction_ranges(root, *, first: str = "", last: str = "9999-12-31") -> dict:
    """Index compact reconstruction evidence that overlaps a requested interval."""
    ranges = defaultdict(list)
    for day in list_days(root):
        if day < first:
            continue
        for item in read_physical(root, day):
            if item["metric"] == "coverage.reconstructed_range":
                _validate_row(item, _day(day))
                if item["scope_start_utc"] <= last:
                    ranges[item["repository_id"], item["item"]].append(item)
    return ranges


def reconstruction_range(ranges, rid: str, item: str, day: str):
    return max((row for row in ranges.get((rid, item), ())
                if row["scope_start_utc"] <= day <= row["scope_end_utc"]),
               key=lambda row: _clock(row["observed_at"]), default=None)


def _check_clock(rows, field):
    values = {item[field] for item in rows if item[field]}
    return next(iter(values)) if len(values) == 1 else ""


def validate_state_confirmation(check, anchor_day: str, day: str, rows) -> list[dict[str, str]]:
    """Project a confirmed unchanged block with its own acquisition clock."""
    if anchor_day > day or any(not _check_clock(rows, field) for field in _STATE_CLOCK_FIELDS):
        raise ValueError("State confirmation requires an admissible dated block")
    if anchor_day == day and any(_check_clock(rows, field) != check[field] for field in _STATE_CLOCK_FIELDS):
        raise ValueError("State confirmation disagrees with the same-day acquisition")
    return [{**item, **{field: check[field] for field in _STATE_CLOCK_FIELDS if item[field]}} for item in rows]


def read_state_at(root, day, rid, *, source: str = "observed", confirmed: bool = False,
                  daily_rows=None, state_cache=None, dates=None, family=None, range_index=None):
    """Select state vectors with direct or range-backed date evidence."""
    date = _day(day).isoformat()
    rid = str(rid)
    check_metric = _STATE_CHECK[source]
    physical = read_physical(root, date) if daily_rows is None else daily_rows
    observations = expand_state_confirmations(physical, _day(date)) if source == "observed" else physical
    requested = {family} if isinstance(family, str) else family
    checks = {item["item"]: item for item in observations
              if item["metric"] == check_metric and item["repository_id"] == rid
              and (requested is None or item["item"] in requested)}
    for check in checks.values():
        _validate_row(check, _day(date))
    if state_cache is None:
        state_cache = {}

    def load(anchor):
        key = rid, anchor
        if key not in state_cache:
            state_cache[key] = read_state(root, rid, anchor)
        return state_cache[key]

    allowed = _RECONSTRUCTED if source == "reconstructed" else STATE_FAMILIES
    if requested is not None:
        allowed = allowed & requested

    ranges = {}
    if source == "reconstructed" and confirmed:
        if range_index is None:
            range_index = reconstruction_ranges(root, first=date, last=date)
        ranges = {name: proof for name in allowed
                  if (proof := reconstruction_range(range_index, rid, name, date)) is not None}

    def select(anchor, family, block):
        proof = ranges.get(family)
        if family in checks:
            block = validate_state_confirmation(checks[family], anchor, date, block)
        elif anchor < date and proof:
            clock = _check_clock(block, "observed_at")
            if clock and _clock(proof["observed_at"]) > _clock(clock):
                block = validate_state_confirmation(proof, anchor, date, block)
        if proof and proof["reason"]:
            block = [{**item, "reason": proof["reason"]}
                     if item["metric"] == "coverage.stock_text" and item["status"] in {"partial", "unavailable"}
                     and not _is_material(item) else item for item in block]
        return anchor, block

    result = {name: select(date, name, block) for (origin, name), block in load(date).items()
              if origin == source and name in allowed}
    needed = (checks.keys() | ranges.keys() if confirmed else allowed) - result.keys()
    if needed:
        for anchor in reversed(state_dates(root, rid) if dates is None else dates):
            if anchor >= date:
                continue
            for (origin, family), block in load(anchor).items():
                if origin == source and family in needed:
                    result[family] = select(anchor, family, block)
                    needed.remove(family)
            if not needed:
                break
    if (checks.keys() | ranges.keys()) - result.keys():
        raise ValueError("State confirmation has no earlier block")
    return result


def _matching_state(prior, new) -> bool:
    fields = ("repository_id", "metric", *MATERIAL_AXES, "item", "value", "status", "expected")
    return len(prior) == len(new) and all(
        all(before[field] == after[field] for field in fields)
        and all(bool(before[field]) == bool(after[field]) for field in _STATE_CLOCK_FIELDS)
        for before, after in zip(prior, new)
    )


def state_confirmations(root, *, source: str, after: str = "") -> dict:
    """Index compact confirmations once for a chronological repair."""
    metric = _STATE_CHECK[source]
    result = defaultdict(list)
    for day in list_days(root):
        if day > after:
            rows = read_physical(root, day)
            if source == "observed":
                rows = expand_state_confirmations(rows, _day(day))
            for item in rows:
                if item["metric"] == metric:
                    result[item["repository_id"], item["item"]].append((day, item))
    return result


def merge_state(root, day, rows, *, source: str = "observed",
                confirmation_index=None) -> tuple[list[Path], list[dict[str, str]]]:
    """Merge entire submitted state families and return their unchanged confirmations."""
    date = _day(day)
    iso = date.isoformat()
    check_metric = _STATE_CHECK[source]
    by_repository = defaultdict(lambda: defaultdict(list))
    for item in rows:
        if source == "reconstructed" and item["observed_at"]:
            item = {**item, "time_basis": "git_reconstruction"}
        by_repository[item["repository_id"]][state_family(item)].append(item)
    writes = {}
    checks = []
    later_days = None
    for rid, families in by_repository.items():
        admitted = {family: _validate_state(block, date, source, family) for family, block in families.items()}
        dates = state_dates(root, rid)
        base = read_state(root, rid, iso)
        blocks = dict(base)
        earlier = [anchor for anchor in dates if anchor < iso]
        prior = (read_state_at(root, earlier[-1], rid, source=source, daily_rows=[], dates=earlier,
                               family=admitted.keys())
                 if earlier else {})
        for family, block in admitted.items():
            key = source, family
            previous = prior.get(family)
            label = _check_clock(families[family], "repository")
            clock, time_basis = (_check_clock(block, field) for field in _STATE_CLOCK_FIELDS)
            if (key not in base and previous and clock and time_basis
                    and _matching_state(previous[1], block)
                    and _check_clock(previous[1], "observed_at") and _check_clock(previous[1], "time_basis")):
                checks.append(row(check_metric, rid, item=family, status="complete", repository=label,
                                  observed_at=clock, time_basis=time_basis))
                continue
            blocks[key] = block
            old = base.get(key) or (previous[1] if previous else None)
            if old and not _matching_state(old, block):
                if confirmation_index is not None:
                    future_checks = ((later, check) for later, check in confirmation_index.get((rid, family), ())
                                     if later > iso)
                else:
                    if later_days is None:
                        later_days = [later for later in list_days(root) if later > iso]

                    def later_rows(later):
                        rows = read_physical(root, later)
                        return expand_state_confirmations(rows, _day(later)) if source == "observed" else rows

                    future_checks = ((later, check) for later in later_days for check in later_rows(later)
                                     if (check["metric"], check["repository_id"], check["item"])
                                     == (check_metric, rid, family))
                next_check = next(future_checks, None)
                if next_check is not None:
                    later, check = next_check
                    _preserve_confirmation(root, iso, later, check, rid, key, old, dates, writes)
        if blocks != base:
            writes[body_path(root, rid, iso)] = blocks
    changed = []
    for path, blocks in sorted(writes.items()):
        _write_bytes(path, encode_state(blocks))
        changed.append(path)
    return changed, checks


def _preserve_confirmation(root, day, later, check, rid, key, old, state_days, writes):
    # Keep a later confirmation tied to its previous value after an earlier correction.
    if any(key in read_state(root, rid, anchor) for anchor in state_days if day < anchor <= later):
        return
    path = body_path(root, rid, later)
    if path not in writes:
        writes[path] = read_state(root, rid, later)
    writes[path][key] = _validate_state(validate_state_confirmation(check, day, later, old),
                                        _day(later), *key)


def _discovered_members(rows: list[dict[str, str]]) -> dict[str, str] | None:
    discovery = [item for item in rows if item["metric"] == "coverage.discovery"]
    if len(discovery) != 1 or discovery[0]["status"] != "complete":
        return None
    present = [item for item in rows if item["metric"] == "repository_present" and item["value"] == "1"]
    members = {item["repository_id"]: item["repository"] for item in present}
    if len(present) != len(members) or discovery[0]["value"] != str(len(members)):
        return None
    return members


def compact_state_confirmations(
    rows: list[dict[str, str]], *, root: str | Path, date: dt.date,
) -> list[dict[str, str]]:
    """Share unchanged-state evidence within one completed discovery cohort."""
    cohorts = defaultdict(list)
    members = _discovered_members(rows)
    if not members:
        return rows
    same_day = {}
    for item in rows:
        rid, family = item["repository_id"], item["item"]
        if item["metric"] != "coverage.state" or members.get(rid) != item["repository"]:
            continue
        if rid not in same_day:
            same_day[rid] = read_state(root, rid, date)
        if ("observed", family) in same_day[rid]:
            continue
        cohorts[family, item["time_basis"]].append(item)

    groups = {}
    for (family, time_basis), items in sorted(cohorts.items()):
        if len(items) < 2 or family in groups and len(items) <= len(groups[family][1]):
            continue
        included = {item["repository_id"] for item in items}
        excluded = sorted(members.keys() - included, key=int)
        marker = row("coverage.state_cohort", item=family, status="complete", time_basis=time_basis,
                     observed_at=min((item["observed_at"] for item in items), key=_clock),
                     basis=",".join(excluded))
        if len(encode_day([marker])) < len(encode_day(items)):
            groups[family] = marker, items
    removed = {row_key(item) for _, items in groups.values() for item in items}
    return [*(item for item in rows if row_key(item) not in removed),
            *(marker for marker, _ in groups.values())]


def expand_state_confirmations(rows: Iterable[dict[str, str]], date: dt.date) -> list[dict[str, str]]:
    """Resolve portfolio confirmations to the exact IDs in their discovery scope."""
    if not isinstance(rows, list):
        rows = list(rows)
    cohorts = [item for item in rows if item["metric"] == "coverage.state_cohort"]
    if not cohorts:
        return rows
    observed = [item for item in rows if item["metric"] != "coverage.state_cohort"]
    members = _discovered_members(observed)
    if not members or any(not _REPOSITORY_ID.fullmatch(rid) for rid in members):
        raise ValueError("A state cohort requires complete same-day discovery")
    confirmations = {(item["repository_id"], item["item"]) for item in observed
                     if item["metric"] == "coverage.state"}
    families = set()
    for item in cohorts:
        _validate_row(item, date)
        family = item["item"]
        excluded = item["basis"].split(",") if item["basis"] else []
        if (family in families or any(rid not in members for rid in excluded)
                or excluded != sorted(set(excluded), key=int)):
            raise ValueError("Invalid state cohort exclusions or repeated family")
        included = members.keys() - set(excluded)
        if not included or any((rid, family) in confirmations for rid in included):
            raise ValueError("Empty or overlapping state confirmation cohort")
        families.add(family)
        observed.extend(row("coverage.state", rid, repository=members[rid], item=family, status="complete",
                            time_basis=item["time_basis"], observed_at=item["observed_at"])
                        for rid in sorted(included, key=int))
    return observed


def _empty_rows(marker: Mapping[str, str]) -> list[dict[str, str]]:
    text_disabled = marker["reason"] == "text_disabled"
    common = {field: marker[field] for field in ("repository", "channel", "observed_at", "time_basis")}
    rid = marker["repository_id"]
    controls = []
    for metric in _FLOW_CONTROLS:
        disabled = metric in _FLOW_TEXT and text_disabled
        controls.append(row(metric, rid, **common, basis=marker["basis"],
                            value=None if disabled else 0, status="not_observed" if disabled else "complete",
                            reason="text_disabled" if disabled else ""))
    return [*controls, row("unique_changed_paths", rid, **common, status="complete", value=0)]


def _check_empty_census(marker: Mapping[str, str], index: Mapping[tuple[str, ...], dict[str, str]]) -> None:
    rid, channel = marker["repository_id"], marker["channel"]
    count = _get(index, "commits", rid, channel=channel)
    census = _get(index, "coverage.history_channel", rid, channel=channel)
    control = _get(index, "coverage.history", rid)
    if (_amount(count) != 0 or marker["basis"] and (not census or census["basis"] != marker["basis"])
            or not control or control["status"] != "complete"):
        raise ValueError("Empty flow marker requires matching zero census evidence")


def _empty_candidate(scope: list[dict[str, str]], index: Mapping[tuple[str, ...], dict[str, str]]):
    if {item["metric"] for item in scope} != {*_FLOW_CONTROLS, "unique_changed_paths"}:
        return None
    controls = {item["metric"]: item for item in scope}
    root = controls["coverage.flow_operations"]
    rid, channel = root["repository_id"], root["channel"]
    count = _get(index, "commits", rid, channel=channel)
    if _amount(count) != 0 or not root["observed_at"]:
        return None
    reason = controls["coverage.flow_text_inserted"]["reason"]
    marker = row("flow.empty", rid, repository=root["repository"], channel=channel, basis=root["basis"],
                 reason=reason, observed_at=root["observed_at"], time_basis=root["time_basis"],
                 status="complete")
    return marker if sorted(_empty_rows(marker), key=row_key) == scope else None


def _empty_proof(marker):
    return row("coverage.history_channel", marker["repository_id"], channel=marker["channel"],
               basis=marker["basis"], status="complete",
               **{field: marker[field] for field in _REPEAT_FIELDS})


def _compact(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    flow = defaultdict(list)
    inline = []
    fused = set()
    index = {row_key(item): item for item in rows}
    for item in rows:
        if METRICS[item["metric"]].family == "flow":
            flow[item["repository_id"], item["channel"]].append(item)
        else:
            inline.append(item)
    for scope in flow.values():
        marker = _empty_candidate(scope, index)
        if marker is None:
            inline.extend(scope)
            continue
        proof = _empty_proof(marker)
        key = row_key(proof)
        if index.get(key) == proof:
            marker["metric"] = "history.empty"
            fused.add(key)
        inline.append(marker)
    sparse = {row_key(item) for item in _compact_scalar_zeros(rows)}
    # Compact forms replace their source rows, while quantities retain their
    # original logical clocks through their population control or channel proof.
    return [item for item in inline if row_key(item) not in fused
            and (item["metric"] in {"flow.empty", "history.empty"} or row_key(item) in sparse)]


def _validate_daily(rows, day: dt.date) -> list[dict[str, str]]:
    admitted = validate_day(rows, day)
    if any(state_family(item) for item in admitted):
        raise ValueError("State facts belong in dated repository partitions")
    return admitted


def _expand_flows(rows: list[dict[str, str]], date: dt.date):
    inline, markers = [], []
    for item in rows:
        metric = item["metric"]
        if metric in {"flow.empty", "history.empty"}:
            _validate_row(item, date)
            markers.append(item)
            if metric == "history.empty":
                inline.append(_empty_proof(item))
        else:
            inline.append(item)
    inline = _expand_scalar_zeros(inline)
    index = {row_key(item): item for item in inline}
    occupied = {(item["repository_id"], item["channel"]) for item in inline
                if METRICS[item["metric"]].family == "flow"}
    for marker in markers:
        _check_empty_census(marker, index)
        scope = marker["repository_id"], marker["channel"]
        if scope in occupied:
            raise ValueError("Duplicate compact flow scope")
        occupied.add(scope)
        inline.extend(_empty_rows(marker))
    return inline


def expand_day(rows: list[dict[str, str]], day: str | dt.date) -> list[dict[str, str]]:
    """Project validated calendar evidence from its physical storage forms."""
    date = _day(day)
    return _validate_daily(_expand_flows(expand_state_confirmations(rows, date), date), date)


def read_day(root: str | Path, day: str | dt.date) -> list[dict[str, str]]:
    date = _day(day)
    rows = read_physical(root, date)
    if not rows and not day_path(root, date).exists():
        return []
    return expand_day(rows, date)


def read_planning_rows(root: str | Path, day: str | dt.date, *, stock_checks: bool = False) -> list[dict[str, str]]:
    """Read sources and controls for planning without decoding stock or Linguist bodies."""
    date = _day(day)
    planning = {"coverage.history", "coverage.history_channel", "coverage.history_refresh", "coverage.reconstructed_range",
                "commits", "flow.empty", "history.empty", *_FLOW_CONTROLS}
    source = read_physical(root, date)
    if stock_checks:
        source = expand_state_confirmations(source, date)
        planning |= {"coverage.state", "coverage.state_reconstructed"}
    rows = [item for item in source if item["metric"] in planning and not _is_material(item)]
    observed = {}
    for item in _expand_flows(rows, date):
        if item["metric"] == "unique_changed_paths":
            continue
        _validate_row(item, date)
        key = row_key(item)
        if key in observed:
            raise ValueError("Duplicate observation planning key")
        observed[key] = item
    return [observed[key] for key in sorted(observed)]


def _write_bytes(path: Path, payload: bytes) -> None:
    _check_regular_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(payload)
            file.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def write_day(root: str | Path, day: str | dt.date, rows: Iterable[Mapping[str, Any]]) -> Path:
    """Write admitted calendar evidence, independently of repository state."""
    date = _day(day)
    physical = compact_state_confirmations(_compact(_validate_daily(rows, date)), root=root, date=date)
    path = day_path(root, date)
    payload = encode_day(physical)
    _check_regular_path(path)
    if not path.exists() or path.read_bytes() != payload:
        _write_bytes(path, payload)
    return path


def family_rows(
    rows: Iterable[Mapping[str, str]], repository_id: str, family: str, *, channel: str = "",
) -> list[Mapping[str, str]]:
    if family not in FAMILIES or channel and (channel not in CHANNELS or family not in ("history", "flow")):
        raise ValueError("Unknown observation scope")
    return [item for item in rows if item["repository_id"] == str(repository_id)
            and METRICS[item["metric"]].family == family and (not channel or item["channel"] == channel)]


def replace_family(
    rows: Iterable[Mapping[str, str]], repository_id: str, family: str,
    replacement: Iterable[Mapping[str, str]], *, channel: str = "",
) -> list[Mapping[str, str]]:
    current, submitted = list(rows), list(replacement)
    if len(family_rows(submitted, repository_id, family, channel=channel)) != len(submitted):
        raise ValueError("An observation replacement exceeds its source scope")
    old_keys = {row_key(item) for item in family_rows(current, repository_id, family, channel=channel)}
    return [item for item in current if row_key(item) not in old_keys] + submitted
