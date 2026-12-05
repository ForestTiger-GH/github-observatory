"""Canonical encoding and admission for one closed UTC observation day."""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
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
from metrics import CHANNELS, FAMILIES, MATERIAL_AXES, METRICS, OPERATIONS, STATUSES, coverage_key, observation_key

DAILY_FIELDS = (
    "repository_id", "repository", "metric", *MATERIAL_AXES, "channel", "item",
    "value", "status", "observed_at", "window_start_utc", "window_end_utc", "time_basis",
    "basis", "measurement_profile", "scope_start_utc", "scope_end_utc", "reason", "expected",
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
_TIME_BASES = ("source_observation", "run_start_proxy")
_MEASURED = ("complete", "partial")
_REQUIRED_SCOPES = frozenset(("discovery", "history", "languages", "paths", "referrers"))
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
_PROFILE = re.compile(r"(?P<method>[a-z-]+)-v2-(?P<classifier>[0-9a-f]{16})\Z")
TRANSFERRED_PROFILE = "transferred-v1"
LINGUIST_PROFILE = "linguist-api-v1"
_BODY_FIELDS = ("metric", *MATERIAL_AXES, "value", "status", "reason", "expected")
_REPEAT_FIELDS = ("repository", "observed_at", "time_basis")
_REPEAT = "="
_BODY_SPEC = {
    "stock_tree": ("stock", "coverage.stock_tree"),
    "languages": ("languages", "coverage.github_languages"),
}
_STOCK_REACHABILITY = frozenset({"reachable_commits", "coverage.stock_reachable"})
_FLOW_METHODS = {
    "coverage.flow_operations": "operations",
    "coverage.flow_paths": "operations",
    "coverage.flow_before": "bytes",
    "coverage.flow_after": "bytes",
    "coverage.flow_text_inserted": "text",
    "coverage.flow_text_removed": "text",
}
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
        "language": rules.language_categories,
        "extension": rules.extension_categories,
        "format": rules.format_categories,
        "material_type": classification.MATERIAL_TYPES,
        "origin": classification.ORIGINS,
        "generation": classification.GENERATIONS,
        "git_kind": classification.GIT_KINDS,
        "content_kind": classification.CONTENT_KINDS,
    }


def _is_material(observation: Mapping[str, str]) -> bool:
    return bool(observation.get("extension"))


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


def _profile_method(profile: str) -> str:
    match = _PROFILE.fullmatch(profile)
    return match["method"] if match else ""


def _validate_evidence(observation: dict[str, str], day: dt.date) -> None:
    metric = observation["metric"]
    basis, profile = (observation[field] for field in ("basis", "measurement_profile"))
    start, end = (observation[field] for field in ("scope_start_utc", "scope_end_utc"))
    reason = observation["reason"]
    common = not _is_material(observation)
    flow_method = _FLOW_METHODS.get(metric) if common else None
    if basis and (not _DIGEST.fullmatch(basis) or not (
        flow_method or metric in ("coverage.history_channel", "flow.empty")
    )):
        raise ValueError("Membership basis is invalid for this observation")
    if metric == "coverage.history_channel" and (observation["status"] != "complete"
                                                   or not observation["observed_at"]):
        raise ValueError("A census channel control requires a complete dated observation")
    if profile:
        method = _profile_method(profile)
        accepted = (
            flow_method and (method == flow_method or flow_method == "text" and method == "text-disabled")
            or metric in ("snapshot.stock_tree", "coverage.stock_tree") and method == "stock"
            or metric == "snapshot.languages" and profile == LINGUIST_PROFILE
            or metric == "flow.empty" and method in ("empty", "empty-text-disabled")
            or profile == TRANSFERRED_PROFILE and (
                flow_method or metric in ("flow.empty", "snapshot.stock_tree", "coverage.stock_tree")
            )
        )
        if not accepted:
            raise ValueError("Measurement profile is invalid for this observation")
        if flow_method and profile != TRANSFERRED_PROFILE and not basis:
            raise ValueError("Current flow profile requires its census channel basis")
    if flow_method and basis and not profile:
        raise ValueError("Flow basis requires a measurement profile")
    if metric == "coverage.history_refresh":
        if (not start or not end or _day(start) > _day(end) or _day(end) > day
                or observation["status"] != "complete" or observation["time_basis"] != "source_observation"):
            raise ValueError("History refresh requires a verified closed UTC date range")
    elif start or end:
        raise ValueError("A closed-date scope is only applicable to history refresh")
    if reason and (reason not in _LIMIT_REASONS or not METRICS[metric].control
                   or observation["status"] == "complete"):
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
    if metric.grain == "portfolio":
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
        if metric.family == "stock" and observation["git_kind"] == "gitlink":
            raise ValueError("Gitlinks are separate from blob stock")
        if (observation["git_kind"] == "gitlink") != (observation["content_kind"] == "not_applicable"):
            raise ValueError("Content kind must agree with Git entry kind")
    elif metric.grain == "language":
        if any(dimensions[1:]) or not safe_provider_language(dimensions[0]):
            raise ValueError("Invalid provider language coordinate")
    elif any(dimensions):
        raise ValueError("Material dimensions are inapplicable to this metric")
    channel = observation["channel"]
    if (metric.channel and channel not in CHANNELS) or (not metric.channel and channel):
        raise ValueError("Metric has an invalid channel coordinate")
    item = observation["item"]
    if metric.grain == "item":
        valid = safe_traffic_path(item, label) if metric.family == "paths" else safe_referrer_label(item)
        if not valid:
            raise ValueError("Unsafe Traffic item")
    elif metric.unit == "reference":
        if not _DIGEST.fullmatch(item):
            raise ValueError("Snapshot reference requires a content digest")
    elif item:
        raise ValueError("Item coordinate is inapplicable to this metric")
    _validate_time(observation, day, metric.temporal)
    _validate_evidence(observation, day)

    value, status = observation["value"], observation["status"]
    if status and status not in STATUSES:
        raise ValueError("Invalid observation status")
    if value and not _NUMBER.fullmatch(value):
        raise ValueError("Observation values must be nonnegative decimal integers")
    if value and status and status not in _MEASURED:
        raise ValueError("An unmeasured observation cannot carry a numeric value")
    expected = observation["expected"]
    if expected and (not metric.control or metric.unit == "status" or not _NUMBER.fullmatch(expected)
                     or value and int(expected) < int(value)
                     or status == "complete" and expected != value):
        raise ValueError("A known coverage denominator must bound its measured count")
    if metric.reduction == "form":
        if (value or status != "complete" or not observation["observed_at"]
                or not observation["measurement_profile"] or (metric.unit == "marker" and not observation["basis"])):
            raise ValueError("Incomplete compact observation form")
        return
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
    items = {item["language" if language_list else "item"] for item in details}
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
    return Path(root) / "daily" / f"{date.year:04d}" / f"{date.isoformat()}.csv"


def list_days(root: str | Path) -> list[str]:
    base = Path(root)
    return sorted(path.stem for path in (base / "daily").glob("*/*.csv")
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


def _read_rows(path: Path):
    _check_regular_path(path)
    try:
        file = path.open("r", encoding="utf-8", newline="")
    except FileNotFoundError:
        return
    with file:
        yield from _daily_cells(_csv_rows(file, DAILY_FIELDS), encode=False)


def _daily_cells(rows: Iterable[dict[str, str]], *, encode: bool):
    prior = defaultdict(dict)
    for observation in rows:
        item = dict(observation)
        previous = prior[item["repository_id"]]
        for field in _REPEAT_FIELDS:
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


def body_path(root: str | Path, family: str, digest: str) -> Path:
    if family not in _BODY_SPEC or not _DIGEST.fullmatch(digest):
        raise ValueError("Invalid snapshot body address")
    return Path(root) / "state" / family / digest[:2] / f"{digest}.csv"


def is_body_path(path: str | Path) -> bool:
    parts = Path(path).parts
    if len(parts) != 4 or parts[0] != "state" or not parts[3].endswith(".csv"):
        return False
    try:
        return body_path("", parts[1], parts[3][:-4]).parts == parts
    except ValueError:
        return False


def _body_digest(reference: Mapping[str, str], payload: bytes) -> str:
    identity = "\0".join(("observatory-state-v1", reference["metric"], reference["repository_id"],
                           reference["measurement_profile"], ""))
    return hashlib.sha256(identity.encode("ascii") + payload).hexdigest()


def _snapshot_family(reference: Mapping[str, str]) -> str:
    return reference["metric"].removeprefix("snapshot.")


def _tree_family(candidate: Mapping[str, str], family: str) -> bool:
    return (METRICS[candidate["metric"]].family == _BODY_SPEC[family][0]
            and candidate["metric"] not in _STOCK_REACHABILITY
            and METRICS[candidate["metric"]].reduction != "form")


def _snapshot_rows(reference: Mapping[str, str], entries: list[dict[str, str]]) -> list[dict[str, str]]:
    family = _snapshot_family(reference)
    control = _BODY_SPEC[family][1]
    if any(entry["metric"] not in METRICS or not _tree_family(entry, family) for entry in entries):
        raise ValueError("Snapshot body includes an observation outside its family")
    complete = {entry["metric"] for entry in entries if entry["status"] == "complete" and not _is_material(entry)}
    if control not in complete or family == "stock_tree" and not {
        "coverage.stock_files_detail", "coverage.stock_bytes",
    }.issubset(complete):
        raise ValueError("Snapshot body lacks the complete family controls")
    result = []
    for entry in entries:
        name = entry["metric"]
        clock = {} if METRICS[name].grain == "language" or _is_material(entry) else {
            field: reference[field] for field in ("repository", "observed_at", "time_basis")
        }
        profile = reference["measurement_profile"] if name == "coverage.stock_tree" else ""
        result.append(row(name, reference["repository_id"], **{
            field: entry[field] for field in _BODY_FIELDS if field != "metric"
        }, **clock, measurement_profile=profile))
    return result


def _body_rows(root: str | Path, reference: Mapping[str, str]) -> list[dict[str, str]]:
    path = body_path(root, _snapshot_family(reference), reference["item"])
    _check_regular_path(path)
    try:
        payload = path.read_bytes()
    except FileNotFoundError as exc:
        raise ValueError("Referenced snapshot body is missing") from exc
    if _body_digest(reference, payload) != reference["item"]:
        raise ValueError("Snapshot body digest does not match its daily reference")
    entries = list(_csv_rows(io.StringIO(payload.decode("utf-8"), newline=""), _BODY_FIELDS))
    rows = _snapshot_rows(reference, entries)
    if _csv_bytes(_BODY_FIELDS, sorted(rows, key=row_key)) != payload:
        raise ValueError("Snapshot body is outside canonical encoding")
    return rows


def _empty_rows(marker: Mapping[str, str]) -> list[dict[str, str]]:
    profile = marker["measurement_profile"]
    parsed = _PROFILE.fullmatch(profile)
    text_disabled = bool(parsed and parsed["method"] == "empty-text-disabled")
    common = {field: marker[field] for field in ("repository", "channel", "observed_at", "time_basis")}
    rid = marker["repository_id"]
    controls = []
    for metric, method in _FLOW_METHODS.items():
        disabled = method == "text" and text_disabled
        if disabled:
            method = "text-disabled"
        control_profile = f"{method}-v2-{parsed['classifier']}" if parsed else TRANSFERRED_PROFILE
        controls.append(row(metric, rid, **common, basis=marker["basis"], measurement_profile=control_profile,
                            value=None if disabled else 0, status="not_observed" if disabled else "complete",
                            reason="text_disabled" if disabled else ""))
    return [*controls, row("unique_changed_paths", rid, **common, status="complete", value=0)]


def _check_empty_census(marker: Mapping[str, str], index: Mapping[tuple[str, ...], dict[str, str]]) -> None:
    rid, channel = marker["repository_id"], marker["channel"]
    count = _get(index, "commits", rid, channel=channel)
    census = _get(index, "coverage.history_channel", rid, channel=channel)
    control = _get(index, "coverage.history", rid)
    if (_amount(count) != 0 or not census or census["basis"] != marker["basis"]
            or not control or control["status"] != "complete"):
        raise ValueError("Empty flow marker requires matching zero census evidence")


def _snapshot_candidate(scope: list[dict[str, str]], family: str):
    control = next((item for item in scope if item["metric"] == _BODY_SPEC[family][1]), None)
    if not control or not control["observed_at"] or control["status"] != "complete":
        return None
    profile = control["measurement_profile"] if family == "stock_tree" else LINGUIST_PROFILE
    if not profile:
        return None
    reference = row(f"snapshot.{family}", control["repository_id"], repository=control["repository"],
                    status="complete", observed_at=control["observed_at"], time_basis=control["time_basis"],
                    measurement_profile=profile)
    entries = [{field: item[field] for field in _BODY_FIELDS} for item in scope]
    try:
        expanded = _snapshot_rows(reference, entries)
    except ValueError:
        return None
    if expanded != scope:
        return None
    payload = _csv_bytes(_BODY_FIELDS, scope)
    reference["item"] = _body_digest(reference, payload)
    return reference, payload


def _empty_candidate(scope: list[dict[str, str]], index: Mapping[tuple[str, ...], dict[str, str]]):
    if {item["metric"] for item in scope} != {*_FLOW_METHODS, "unique_changed_paths"}:
        return None
    controls = {item["metric"]: item for item in scope}
    root = controls["coverage.flow_operations"]
    rid, channel = root["repository_id"], root["channel"]
    count = _get(index, "commits", rid, channel=channel)
    if _amount(count) != 0 or not root["basis"] or not root["observed_at"]:
        return None
    profile = root["measurement_profile"]
    parsed = _PROFILE.fullmatch(profile)
    if parsed:
        mode = "empty-text-disabled" if controls["coverage.flow_text_inserted"]["status"] == "not_observed" else "empty"
        profile = f"{mode}-v2-{parsed['classifier']}"
    marker = row("flow.empty", rid, repository=root["repository"], channel=channel, basis=root["basis"],
                 measurement_profile=profile, observed_at=root["observed_at"], time_basis=root["time_basis"],
                 status="complete")
    return marker if sorted(_empty_rows(marker), key=row_key) == scope else None


def _compact(rows: list[dict[str, str]]):
    candidates: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
    inline = []
    for item in rows:
        metric = item["metric"]
        family = METRICS[metric].family
        if family in ("stock", "languages") and metric not in _STOCK_REACHABILITY:
            candidates[(item["repository_id"], "stock_tree" if family == "stock" else family, "")].append(item)
        elif family == "flow":
            candidates[(item["repository_id"], family, item["channel"])].append(item)
        else:
            inline.append(item)
    index = {row_key(item): item for item in rows}
    bodies = []
    for (_, family, _), scope in candidates.items():
        if family == "flow":
            marker = _empty_candidate(scope, index)
            inline.extend([marker] if marker else scope)
        else:
            snapshot = _snapshot_candidate(scope, family)
            if snapshot:
                reference, payload = snapshot
                inline.append(reference)
                bodies.append((reference, payload))
            else:
                inline.extend(scope)
    return sorted(inline, key=row_key), bodies


def _expand(root: str | Path, rows: list[dict[str, str]], day: dt.date) -> list[dict[str, str]]:
    references = {}
    markers = {}
    inline = []
    for item in rows:
        metric = METRICS.get(item["metric"])
        if not metric or metric.reduction != "form":
            inline.append(item)
            continue
        _validate_row(item, day)
        if metric.unit == "marker":
            members = markers
            key = item["repository_id"], item["channel"]
        else:
            members = references
            key = item["repository_id"], _snapshot_family(item)
        if key in members:
            raise ValueError("Duplicate compact observation scope")
        members[key] = item

    for item in inline:
        name = item["metric"]
        descriptor = METRICS.get(name)
        if not descriptor:
            continue
        rid, family = item["repository_id"], descriptor.family
        snapshot_family = "stock_tree" if family == "stock" else family
        if (rid, snapshot_family) in references and _tree_family(item, snapshot_family):
            raise ValueError("Inline scope conflicts with a snapshot reference")
        if family == "flow" and (rid, item["channel"]) in markers:
            raise ValueError("Inline flow conflicts with an empty marker")

    index = {row_key(item): item for item in inline}
    for marker in markers.values():
        _check_empty_census(marker, index)
        inline.extend(_empty_rows(marker))
    for reference in references.values():
        inline.extend(_body_rows(root, reference))
    return inline


def read_day(root: str | Path, day: str | dt.date) -> list[dict[str, str]]:
    date = _day(day)
    path = day_path(root, date)
    _check_regular_path(path)
    if not path.exists():
        return []
    return validate_day(_expand(root, list(_read_rows(path)), date), date)


def body_references(root: str | Path, day: str | dt.date) -> set[str]:
    """List physical snapshot targets. Full semantic admission uses read_day."""
    date = _day(day)
    paths = set()
    for item in _read_rows(day_path(root, date)):
        if item["metric"].startswith("snapshot."):
            _validate_row(item, date)
            paths.add(body_path("", _snapshot_family(item), item["item"]).as_posix())
    return paths


def read_planning_rows(root: str | Path, day: str | dt.date) -> list[dict[str, str]]:
    """Read sources and controls for planning without decoding stock or Linguist bodies."""
    date = _day(day)
    observed = {}
    markers = []
    for item in _read_rows(day_path(root, date)):
        metric = item["metric"]
        if metric not in (
            "coverage.history", "coverage.history_channel", "coverage.history_refresh", "commits",
            "snapshot.stock_tree", "snapshot.languages", "flow.empty",
        ) and (metric not in _FLOW_METHODS or _is_material(item)):
            continue
        _validate_row(item, date)
        if metric == "flow.empty":
            markers.append(item)
        for value in _empty_rows(item)[:-1] if metric == "flow.empty" else (item,):
            key = row_key(value)
            if key in observed:
                raise ValueError("Duplicate observation planning key")
            observed[key] = value
    for marker in markers:
        _check_empty_census(marker, observed)
    return [observed[key] for key in sorted(observed)]


def _write_snapshot(path: Path, payload: bytes) -> None:
    _check_regular_path(path)
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError("An immutable snapshot body cannot be replaced")
        return
    _write_bytes(path, payload, immutable=True)


def _write_bytes(path: Path, payload: bytes, *, immutable: bool = False) -> None:
    _check_regular_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(payload)
            file.close()
            if immutable:
                try:
                    os.link(temporary, path)
                except FileExistsError:
                    _check_regular_path(path)
                    if path.read_bytes() != payload:
                        raise ValueError("An immutable snapshot body cannot be replaced") from None
            else:
                os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def write_day(root: str | Path, day: str | dt.date, rows: Iterable[Mapping[str, Any]]) -> Path:
    validated = validate_day(rows, day)
    physical, bodies = _compact(validated)
    path = day_path(root, day)
    payload = _csv_bytes(DAILY_FIELDS, _daily_cells(physical, encode=True))
    for reference, body in bodies:
        _write_snapshot(body_path(root, _snapshot_family(reference), reference["item"]), body)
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
