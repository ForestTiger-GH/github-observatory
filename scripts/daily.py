"""Canonical encoding and admission for one closed UTC observation day."""

from __future__ import annotations

import csv
import datetime as dt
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
    elif item:
        raise ValueError("Item coordinate is inapplicable to this metric")
    _validate_time(observation, day, metric.temporal)

    value, status = observation["value"], observation["status"]
    if status and status not in STATUSES:
        raise ValueError("Invalid observation status")
    if value and not _NUMBER.fullmatch(value):
        raise ValueError("Observation values must be nonnegative decimal integers")
    if value and status and status not in _MEASURED:
        raise ValueError("An unmeasured observation cannot carry a numeric value")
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
        elif family in ("views", "clones"):
            count = _get(index, family, rid)
            control = _get(index, f"coverage.traffic_{family}", rid)
            _check_traffic_pair(count, _get(index, "unique_" + family, rid))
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


def _check_traffic_pair(count, unique) -> None:
    total, distinct = _amount(count), _amount(unique)
    if (total is None) != (distinct is None) or (total is not None and total < distinct):
        raise ValueError("Traffic needs paired count and valid unique count")
    if total is not None and any(count[key] != unique[key] for key in ("status", "observed_at", "time_basis")):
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


def _read_rows(path: Path):
    try:
        file = path.open("r", encoding="utf-8", newline="")
    except FileNotFoundError:
        return
    with file:
        reader = csv.DictReader(file, strict=True)
        try:
            if tuple(reader.fieldnames or ()) != DAILY_FIELDS:
                raise ValueError("Unexpected observation CSV header")
            for item in reader:
                if None in item or None in item.values():
                    raise ValueError("Observation field count does not match the header")
                yield item
        except csv.Error as exc:
            raise ValueError("Invalid observation CSV encoding") from exc


def read_day(root: str | Path, day: str | dt.date) -> list[dict[str, str]]:
    path = day_path(root, day)
    return validate_day(_read_rows(path), day) if path.exists() else []


def read_planning_rows(root: str | Path, day: str | dt.date) -> list[dict[str, str]]:
    """Read only the census and enclosing flow controls for recovery planning."""
    date = _day(day)
    observed = {}
    for item in _read_rows(day_path(root, date)):
        metric = item["metric"]
        if metric not in ("coverage.history", "commits") and (
            not metric.startswith("coverage.flow_") or _is_material(item)
        ):
            continue
        _validate_row(item, date)
        key = row_key(item)
        if key in observed:
            raise ValueError("Duplicate observation planning key")
        observed[key] = item
    return list(observed.values())


def write_day(root: str | Path, day: str | dt.date, rows: Iterable[Mapping[str, Any]]) -> Path:
    validated = validate_day(rows, day)
    path = day_path(root, day)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            writer = csv.DictWriter(file, DAILY_FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(validated)
            file.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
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
