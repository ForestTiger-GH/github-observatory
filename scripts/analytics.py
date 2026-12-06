"""Read admitted evidence with explicit population, time and reduction semantics."""

from __future__ import annotations

import datetime as dt
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

import daily
from classification import RULES_ROOT, read_json
from metrics import CHANNELS, MATERIAL_AXES, METRICS, OPERATIONS, Metric, coverage_key

if TYPE_CHECKING:
    from portfolio import RepositoryGroups

Row = Mapping[str, str]
Value = int | str
_MATERIAL_GROUP_FILES = {"language": "languages.json", "format_group": "format_groups.json"}
_MATERIAL_GROUP_AXES = {**dict.fromkeys(_MATERIAL_GROUP_FILES, "file_type"), "role_group": "role"}
_ROLE_GROUPS = {"data": "Data", "collected_data": "Data"}


@dataclass(frozen=True)
class Scope:
    day: str
    repository_id: str
    channel: str
    value: Value | None
    status: str
    observed_at: str = ""
    time_basis: str = ""
    reason: str = ""
    verified_at: str = ""
    coverage_measured: int | None = None
    coverage_expected: int | None = None
    state_day: str = ""
    provenance: str = ""
    state_carried: bool = False


@dataclass(frozen=True)
class Result:
    """An exact answer or known subtotal, with explicit denominator and evidence scopes."""

    exact: Value | None
    subtotal: Value | None
    status: str
    measured_scopes: int
    expected_scopes: int | None
    scopes: tuple[Scope, ...]


@dataclass(frozen=True)
class SourceItems:
    """One bounded source list, with its level of coverage and acquisition clock."""

    items: tuple[tuple[str, int], ...]
    status: str
    observed_at: str
    time_basis: str
    window_start_utc: str
    window_end_utc: str


class _Partition:
    def __init__(self, rows: Iterable[Row]) -> None:
        self.keys = {}
        self.groups = defaultdict(list)
        for row in rows:
            self.keys[daily.row_key(row)] = row
            self.groups[(row["repository_id"], row["metric"], row["channel"])].append(row)

    def rows(self, repository: str, metric: str, channel: str = "") -> list[Row]:
        return self.groups.get((repository, metric, channel), [])

    def control(self, repository: str, metric: str, channel: str = "") -> Row:
        rows = self.rows(repository, metric, channel)
        return rows[0] if rows else {}

    def coverage(self, row: Row, *, material: bool = False) -> Row:
        return self.keys.get(coverage_key(row, material=material), {})


def _day(value: str | dt.date) -> dt.date:
    if isinstance(value, dt.date) and not isinstance(value, dt.datetime):
        return value
    if isinstance(value, str):
        day = dt.date.fromisoformat(value)
        if day.isoformat() == value:
            return day
    raise ValueError("Use an ISO YYYY-MM-DD partition date")


class ReadContext:
    """Share validated inputs across queries of one immutable checkout and date window."""

    def __init__(self, root: Path | str, first: str | dt.date, last: str | dt.date) -> None:
        self.root = Path(root).resolve()
        self.first = _day(first)
        self.last = _day(last)
        if self.first > self.last:
            raise ValueError("Read context range must be ordered")
        self._partitions: dict[str, tuple[list[dict[str, str]], _Partition]] = {}
        self._ranges = None
        self._state_dates: dict[str, list[str]] = {}
        self._state_cache: dict = {}

    def _partition(self, day: str) -> tuple[list[dict[str, str]], _Partition]:
        if day not in self._partitions:
            rows = daily.read_day(self.root, day)
            self._partitions[day] = rows, _Partition(rows)
        return self._partitions[day]

    def _reconstruction_ranges(self) -> dict:
        if self._ranges is None:
            self._ranges = daily.reconstruction_ranges(
                self.root, first=self.first.isoformat(), last=self.last.isoformat(),
            )
        return self._ranges


def _instant(value: str | dt.datetime) -> dt.datetime:
    instant = dt.datetime.fromisoformat(value) if isinstance(value, str) else value
    if not isinstance(instant, dt.datetime) or instant.tzinfo is None:
        raise ValueError("An aware UTC comparison instant is required")
    return instant.astimezone(dt.timezone.utc)


def _repository_id(value: str | int) -> str:
    text = str(value)
    if not text.isascii() or not text.isdecimal() or text.startswith("0"):
        raise ValueError("Use stable positive decimal GitHub repository IDs")
    return text


def _descriptor(metric: str) -> Metric:
    descriptor = METRICS.get(metric)
    if descriptor is None or descriptor.control or descriptor.reduction == "form":
        raise ValueError("Select a known statistical measure")
    return descriptor


def _axes(descriptor: Metric) -> tuple[str, ...]:
    if descriptor.material:
        return (*MATERIAL_AXES, *_MATERIAL_GROUP_AXES)
    if descriptor.grain in ("language", "item"):
        return ("item",)
    return ()


def _material_groups(dimensions: Mapping[str, str]) -> dict[str, dict[str, str]]:
    groups = {}
    for axis, filename in _MATERIAL_GROUP_FILES.items():
        if axis not in dimensions:
            continue
        mapping = read_json(RULES_ROOT / filename)
        if any(not key or not isinstance(label, str) or not label.strip() for key, label in mapping.items()):
            raise ValueError(f"Invalid file type grouping in {filename}")
        groups[axis] = mapping
    return groups


def _dimension(row: Row, axis: str, material_groups: Mapping[str, Mapping[str, str]]) -> str:
    if axis == "role_group":
        role = row["role"]
        return _ROLE_GROUPS.get(role, role)
    if axis in material_groups:
        return material_groups[axis].get(row["file_type"], "unknown")
    return row[axis]


def _number(row: Row) -> int | None:
    value = row.get("value", "")
    return int(value) if value != "" else None


def _choices(
    descriptor: Metric, metric: str, channel: str | None, operator: str | None,
) -> tuple[str, ...]:
    if channel is not None and channel not in CHANNELS:
        raise ValueError("Unknown Git channel")
    if descriptor.channel:
        if channel is not None:
            channels = (channel,)
        elif metric == "commits":
            channels = CHANNELS
        else:
            raise ValueError("Select one material-change channel explicitly")
    elif channel is not None:
        raise ValueError("This measure does not have a Git channel")
    else:
        channels = ("",)

    if operator == "path_days" and descriptor.reduction != "path_days":
        raise ValueError("Path-days require a distinct-path measure")
    if operator == "sum" and descriptor.reduction not in ("additive", "selection", "identity"):
        raise ValueError("This measure cannot be summed")
    if operator not in (None, "sum", "path_days"):
        raise ValueError("Unknown statistical reducer")
    return channels


def _scope(
    day: str, repository: str, channel: str, source: Row | None = None, *,
    status: str | None = None, value: Value | None = None, reason: str = "",
) -> Scope:
    source = source or {}
    return Scope(
        day, repository, channel, value, status or source.get("status", "not_observed"),
        source.get("observed_at", ""), source.get("time_basis", ""), reason,
    )


def _merge_status(scopes: Iterable[str], base: str) -> str:
    if base != "complete":
        return base
    return "complete" if set(scopes) <= {"complete", "not_applicable"} else "partial"


def _occurrences(index: _Partition, repository: str, channel: str) -> list[Row]:
    explicit = {
        tuple(row[axis] for axis in MATERIAL_AXES): row
        for row in index.rows(repository, "file_change_occurrences", channel)
    }
    by_tuple = defaultdict(list)
    for operation in OPERATIONS:
        for fact in index.rows(repository, operation, channel):
            by_tuple[tuple(fact[axis] for axis in MATERIAL_AXES)].append(fact)
    output = list(explicit.values())
    for coordinates, facts in by_tuple.items():
        if coordinates in explicit:
            continue
        numbers = [int(fact["value"]) for fact in facts if fact["value"]]
        values = {**facts[0], "metric": "file_change_occurrences"}
        values["value"] = str(sum(numbers)) if numbers else ""
        statuses = {fact["status"] for fact in facts}
        if statuses - {"", "complete", "not_applicable"}:
            values["status"] = "partial" if numbers else "not_observed"
        output.append(values)
    return output


def _vector_scope(
    index: _Partition, day: str, repository: str, metric: str, descriptor: Metric,
    channel: str, dimensions: Mapping[str, str], rows: list[Row],
    shared: Row, require_resolved: bool, material_groups: Mapping[str, Mapping[str, str]],
) -> Scope:
    archetype = {"metric": metric, "repository_id": repository, "channel": channel, **dimensions}
    full_tuple = descriptor.material and dimensions.keys() == set(MATERIAL_AXES)
    requested = index.coverage(archetype, material=True) if full_tuple else {}
    parent = requested or shared
    base = parent.get("status", "not_observed")
    status_checks = []
    observed_values = []
    unresolved = False

    def selected(row: Row, *, allow_unknown: bool = False) -> bool:
        for axis, expected in dimensions.items():
            actual = _dimension(row, axis, material_groups)
            if actual != expected and not (allow_unknown and actual == "unknown"):
                return False
        return True

    for row in rows:
        if not selected(row):
            if require_resolved:
                unresolved |= selected(row, allow_unknown=True) and _number(row) != 0
            continue
        own = index.coverage(row, material=True) if descriptor.material else {}
        status = row["status"] or (own or parent).get("status", "not_observed")
        status_checks.append(status)
        if own:
            status_checks.append(own["status"])
        value = _number(row)
        if value is not None:
            observed_values.append(value)

    if descriptor.material and not full_tuple:
        for control in index.rows(repository, descriptor.coverage, channel):
            if control is shared or not all(control[axis] for axis in MATERIAL_AXES):
                continue
            if selected(control):
                status_checks.append(control["status"])

    settled = _merge_status(status_checks, base)
    if unresolved and settled == "complete":
        settled = "partial"
    if observed_values:
        value = sum(observed_values)
        return _scope(
            day, repository, channel, parent, value=value,
            status="complete" if settled == "complete" else "partial",
            reason="unresolved_classification" if unresolved else "",
        )
    if settled == "complete" and not unresolved:
        return _scope(day, repository, channel, parent, status="complete", value=0)
    return _scope(
        day, repository, channel, parent, status=settled,
        reason="unresolved_classification" if unresolved else "",
    )


def _canonical_status(
    index: _Partition, repository: str, channel: str, descriptor: Metric, evidence: Row,
    history_after: dt.datetime | None, verified_at: str,
) -> str:
    if descriptor.family not in ("history", "flow"):
        return ""
    census = index.control(repository, "coverage.history")
    if not census or census["status"] != "complete" or not census["observed_at"]:
        return "history_not_verified"
    if history_after is not None and (not verified_at or _instant(verified_at) < history_after):
        return "history_outside_requested_reconciliation"
    if descriptor.family == "flow":
        basis = evidence.get("basis")
        proof = index.control(repository, "coverage.history_channel", channel)
        if not basis and evidence.get("observed_at"):
            return ""
        if not basis or basis != proof.get("basis"):
            return "flow_basis_not_verified"
    return ""


def _refresh_ranges(root, first: str, last: str) -> dict[str, list[Row]]:
    ranges: dict[str, list[Row]] = defaultdict(list)
    for day in daily.list_days(root):
        if day < first:
            continue
        for row in daily.read_planning_rows(root, day):
            if (row["metric"] == "coverage.history_refresh" and row["scope_end_utc"] >= first
                    and row["scope_start_utc"] <= last):
                ranges[row["repository_id"]].append(row)
    return ranges


def _history_clock(
    index: _Partition, day: str, repository: str, channel: str, ranges: list[Row],
    flow_evidence: Row | None = None,
) -> str:
    census = index.control(repository, "coverage.history")
    if census.get("status") != "complete":
        return ""
    proof = index.control(repository, "coverage.history_channel", channel)
    basis = proof.get("basis")
    if flow_evidence is not None and (not basis or flow_evidence.get("basis") != basis):
        return ""
    direct = proof.get("observed_at") or census["observed_at"]
    if not basis:
        return direct
    return _latest_verification(day, direct, ranges)


def _latest_verification(day: str, direct: str, ranges: Iterable[Row]) -> str:
    return max((direct, *(row["observed_at"] for row in ranges
                          if row["scope_start_utc"] <= day <= row["scope_end_utc"])), key=_instant)


def _evaluate(
    index: _Partition, day: str, repository: str, metric: str, descriptor: Metric,
    channel: str, dimensions: Mapping[str, str], history_after: dt.datetime | None,
    require_resolved: bool, material_groups: Mapping[str, Mapping[str, str]], verified_at: str = "",
) -> Scope:
    archetype = {"metric": metric, "repository_id": repository, "channel": channel}
    shared = index.coverage(archetype)
    error = _canonical_status(index, repository, channel, descriptor, shared, history_after, verified_at)
    if error:
        status = shared.get("status", "not_observed")
        if status in ("complete", "partial") or error == "history_outside_requested_reconciliation":
            status = "not_observed"
        return _scope(day, repository, channel, shared, status=status, reason=error)

    rows = (
        _occurrences(index, repository, channel)
        if metric == "file_change_occurrences"
        else index.rows(repository, metric, channel)
    )
    if descriptor.material:
        scalars = [row for row in rows if not any(row[axis] for axis in MATERIAL_AXES)]
        if not dimensions and scalars:
            scalar = scalars[0]
            number = _number(scalar)
            if scalar["status"] == "complete":
                return _scope(day, repository, channel, scalar, value=number)
        else:
            scalar = {}
        result = _vector_scope(
            index, day, repository, metric, descriptor, channel, dimensions,
            [row for row in rows if any(row[axis] for axis in MATERIAL_AXES)],
            shared, require_resolved, material_groups,
        )
        if result.value is None and _number(scalar) is not None:
            return _scope(day, repository, channel, scalar, value=_number(scalar))
        return result

    if descriptor.grain == "language":
        return _vector_scope(
            index, day, repository, metric, descriptor, channel, dimensions,
            rows, shared, require_resolved, material_groups,
        )

    if descriptor.grain == "item":
        rows = [row for row in rows if row["item"] == dimensions["item"]]
        if not rows:
            return _scope(
                day, repository, channel, shared,
                status="not_observed" if shared.get("status") == "complete" else None,
                reason="item_not_admitted",
            )

    if rows:
        row = rows[0]
        status = row["status"] or shared.get("status", "not_observed")
        value = (row["value"] or None) if descriptor.unit == "instant" else _number(row)
        if descriptor.reduction == "path_days" and shared.get("status") == "partial" and value is not None:
            status = "partial"
        source = row if row["observed_at"] else shared
        return _scope(day, repository, channel, source, status=status, value=value)

    if metric == "symlinks_present":
        return _evaluate(
            index, day, repository, "files_present", METRICS["files_present"],
            channel, {"kind": "symlink"}, history_after, require_resolved, material_groups,
        )

    status = shared.get("status", "not_observed")
    return _scope(
        day, repository, channel, shared,
        status=status if status != "complete" else "not_observed",
    )


def _aggregation(scopes: list[Scope], *, known_population: bool) -> Result:
    applicable = [scope for scope in scopes if scope.status != "not_applicable"]
    measured = [scope for scope in applicable if scope.value is not None]
    count = len(measured)
    expected = len(applicable) if known_population else None
    total = measured[0].value if count == 1 else sum(
        scope.value for scope in measured if isinstance(scope.value, int)
    )

    if scopes and not applicable:
        return Result(None, None, "not_applicable", 0, 0, tuple(scopes))
    if known_population and count == expected and all(scope.status == "complete" for scope in applicable):
        return Result(total, None, "complete", count, expected, tuple(scopes))
    if count:
        status = "last_known" if known_population and count == expected and all(
            scope.status == "last_known" for scope in applicable
        ) else "partial"
        return Result(None, total, status, count, expected, tuple(scopes))
    states = {scope.status for scope in applicable}
    status = states.pop() if len(states) == 1 else "not_observed"
    return Result(None, None, status, count, expected, tuple(scopes))


def _measured_state(rows: list[Row]) -> bool:
    return any(row["value"] or row["status"] == "complete" for row in rows)


def _state_evidence(root, day: str, repository: str, family: str, source: str, *,
                    last_known: bool, daily_rows, state_cache, dates, range_index):
    options = dict(source=source, family=family, state_cache=state_cache, dates=dates, range_index=range_index)
    anchor, rows = daily.read_state_at(
        root, day, repository, confirmed=True, daily_rows=daily_rows, **options,
    ).get(family, ("", []))
    if not last_known or _measured_state(rows):
        return anchor, rows, False

    before = day
    while before > "0001-01-01":
        prior = (_day(before) - dt.timedelta(days=1)).isoformat()
        old_anchor, old_rows = daily.read_state_at(root, prior, repository, **options).get(family, ("", []))
        if not old_anchor:
            break
        if _measured_state(old_rows):
            return old_anchor, old_rows, True
        before = old_anchor
    return anchor, rows, False


def query(
    root, metric: str, start: str | dt.date, end: str | dt.date | None = None, *,
    repository_ids: Iterable[str | int] | None = None, channel: str | None = None,
    dimensions: Mapping[str, str] | None = None, sectors: Iterable[str] = (),
    cohorts: Iterable[str] = (), taxonomy: RepositoryGroups | None = None,
    snapshot: str = "partition", snapshot_source: str = "observed", operator: str | None = None,
    history_after: str | dt.datetime | None = None, require_resolved: bool = False,
    context: ReadContext | None = None,
) -> Result:
    """Query inclusive UTC partitions, binding the expected scope before reducing.

    An omitted repository list requests the discovery cohort of each partition.
    Use an explicit repository list to query reconstructed history independently
    of discovery. By default a stock query requires confirmed observed evidence
    on the requested reporting date. Select `snapshot_source="reconstructed"`
    to query the corresponding reconstruction. `snapshot="as_of"` admits a
    prior state as last known on a single date. A wholly failed attempt leaves
    the previous measured family available to this explicit policy. A partially
    measured family keeps its own coverage. An interval requires an explicit
    first or latest per-repository policy over confirmed states.

    A history watermark requests verification at or after a known reconciliation
    instant. Flow quantities without a membership basis can be read without a
    watermark if they have recorded coverage.

    Material queries can filter by file_type, role and kind or by the read-time
    language, format_group and role_group labels. GitHub Linguist uses its own item labels.
    A read context reuses inputs while the archive is held unchanged.
    """
    descriptor = _descriptor(metric)
    first, last = _day(start), _day(end if end is not None else start)
    if first > last:
        raise ValueError("Query range must be ordered")
    if context is not None and (Path(root).resolve() != context.root or first < context.first or last > context.last):
        raise ValueError("Query lies outside its read context")
    if snapshot not in ("partition", "as_of", "first_per_repository", "latest_per_repository"):
        raise ValueError("Unknown snapshot selection")
    if snapshot_source not in ("observed", "reconstructed"):
        raise ValueError("Unknown snapshot source")
    state_family = daily.state_family(metric) if descriptor.temporal == "snapshot" else None
    if not state_family and (snapshot != "partition" or snapshot_source != "observed"):
        raise ValueError("Snapshot selection and provenance only apply to stocks")
    if state_family and first != last and snapshot in ("partition", "as_of"):
        raise ValueError("Select a common partition or an explicit per-repository stock policy")
    if descriptor.temporal == "rolling" and (first != last or operator is not None):
        raise ValueError("Select one rolling source observation without aggregation")

    if dimensions is None:
        dimensions = {}
    if set(dimensions) - set(_axes(descriptor)) or any(not isinstance(value, str) or not value for value in dimensions.values()):
        raise ValueError("Invalid dimension for this metric")
    if descriptor.grain == "item" and "item" not in dimensions:
        raise ValueError("Select a source item or use read_items")
    material_groups = _material_groups(dimensions)
    # A redundant read-side filter must preserve access to joint coverage.
    dimensions = {
        axis: label for axis, label in dimensions.items()
        if _MATERIAL_GROUP_AXES.get(axis) not in dimensions or _dimension(dimensions, axis, material_groups) != label
    }
    channels = _choices(descriptor, metric, channel, operator)
    watermark = None if history_after is None else _instant(history_after)
    if watermark is not None and descriptor.family not in ("history", "flow"):
        raise ValueError("History watermark only applies to canonical Git quantities")

    if isinstance(repository_ids, str):
        raise ValueError("Supply repository IDs as an iterable of separate IDs")
    explicit = None if repository_ids is None else {_repository_id(value) for value in repository_ids}
    one_repository = explicit is not None and len(explicit) == 1
    if descriptor.unit == "instant" and (first != last or not one_repository or operator is not None):
        raise ValueError("A timestamp requires one explicit repository and day without aggregation")
    if (descriptor.reduction == "unique" or descriptor.grain == "item") and (first != last or not one_repository):
        raise ValueError("Audience uniques and rolling items require one explicit repository and day")
    if descriptor.reduction == "path_days" and operator is None and (first != last or not one_repository):
        raise ValueError("Use operator='path_days' to aggregate distinct path observations")

    if isinstance(sectors, str) or isinstance(cohorts, str):
        raise ValueError("Supply sector or cohort IDs as an iterable")
    selected_sectors, selected_cohorts = tuple(sectors), tuple(cohorts)
    cohort_members = None
    if selected_sectors or selected_cohorts:
        if taxonomy is None:
            from portfolio import load_repository_groups

            taxonomy = load_repository_groups()
        if set(selected_sectors) - set(taxonomy.sector_labels):
            raise ValueError("Unknown portfolio sector")
        if selected_cohorts:
            cohort_members = taxonomy.cohort_members(*selected_cohorts)

    def included(repository: str) -> bool:
        return (
            (cohort_members is None or repository in cohort_members)
            and (not selected_sectors or taxonomy.sector(repository) in selected_sectors)
        )

    scopes = []
    known_population = True
    state_choices = defaultdict(list)
    state_dates = {} if context is None else context._state_dates
    state_cache = {} if context is None else context._state_cache
    select_range_state = snapshot in ("first_per_repository", "latest_per_repository")
    is_history = descriptor.family in ("history", "flow")
    refresh = _refresh_ranges(root, first.isoformat(), last.isoformat()) if watermark is not None else {}
    range_index = {}
    if is_history or snapshot_source == "reconstructed":
        range_index = (daily.reconstruction_ranges(root, first=first.isoformat(), last=last.isoformat())
                       if context is None else context._reconstruction_ranges())
    for offset in range((last - first).days + 1):
        day = (first + dt.timedelta(days=offset)).isoformat()
        if context is None:
            daily_rows = daily.read_day(root, day)
            index = _Partition(daily_rows)
        else:
            daily_rows, index = context._partition(day)
        repositories = explicit
        if repositories is None:
            discovery = index.control("", "coverage.discovery")
            repositories = {
                repository for repository, code, scope_channel in index.groups
                if code == "repository_present"
                and index.control(repository, code, scope_channel)["value"] == "1"
            }
            if discovery.get("status") != "complete":
                known_population = False
                scopes.append(_scope(day, "", "", discovery, reason="discovery_cohort_unverified"))
        for repository in sorted(repositories, key=int):
            if not included(repository):
                continue
            evidence = index
            state_day = ""
            carried = False
            if state_family:
                if repository not in state_dates:
                    state_dates[repository] = daily.state_dates(root, repository)
                state_day, state_rows, carried = _state_evidence(
                    root, day, repository, state_family, snapshot_source, last_known=snapshot == "as_of",
                    daily_rows=daily_rows, state_cache=state_cache, dates=state_dates[repository], range_index=range_index,
                )
                if len(state_cache) > 256:
                    for cached_key in tuple(state_cache)[:-128]:
                        del state_cache[cached_key]
                evidence = _Partition(state_rows)
            interval = None
            if is_history and not index.control(repository, "coverage.history"):
                interval = daily.reconstruction_range(range_index, repository, "flow", day)
                if descriptor.family == "history" and interval is None:
                    interval = daily.reconstruction_range(range_index, repository, "history", day)
            for scope_channel in channels:
                common = evidence.control(repository, descriptor.coverage, scope_channel)
                if interval is not None and not common:
                    verified = _latest_verification(day, interval["observed_at"], refresh.get(repository, ()))
                    eligible = watermark is None or _instant(verified) >= watermark
                    scope = _scope(day, repository, scope_channel, interval, value=0 if eligible else None,
                                   status="complete" if eligible else "not_observed",
                                   reason="" if eligible else "history_outside_requested_reconciliation")
                    scopes.append(replace(scope, verified_at=verified, provenance="reconstructed",
                                          coverage_measured=0, coverage_expected=0))
                    continue
                verified = _history_clock(
                    index, day, repository, scope_channel, refresh.get(repository, []),
                    flow_evidence=common if descriptor.family == "flow" else None,
                ) if is_history else ""
                scope = _evaluate(
                    evidence, day, repository, metric, descriptor, scope_channel,
                    dimensions, watermark, require_resolved, material_groups, verified,
                )
                coordinate = {"metric": metric, "repository_id": repository, "channel": scope_channel, **dimensions}
                detail = evidence.coverage(coordinate, material=True) if dimensions.keys() == set(MATERIAL_AXES) else {}
                coverage = detail or common
                expected = coverage.get("expected")
                scope = replace(
                    scope, verified_at=verified,
                    reason=scope.reason or coverage.get("reason", "") or ("state_not_confirmed" if carried else ""),
                    coverage_measured=_number(coverage),
                    coverage_expected=int(expected) if expected else None,
                    status="last_known" if carried and scope.status == "complete" else scope.status,
                    state_day=state_day, provenance=snapshot_source if state_day else "", state_carried=carried,
                )
                if select_range_state:
                    state_choices[repository].append((_measured_state(state_rows), scope))
                else:
                    scopes.append(scope)
    select = min if snapshot == "first_per_repository" else max
    for candidates in state_choices.values():
        observed = [scope for measured, scope in candidates if measured]
        scopes.append(select(observed or [scope for _, scope in candidates], key=lambda scope: scope.day))

    if not scopes and (descriptor.reduction == "unique" or descriptor.grain == "item"):
        return Result(None, None, "not_applicable", 0, 0, ())
    return _aggregation(scopes, known_population=known_population)


def read_items(root, metric: str, day: str | dt.date, repository_id: str | int) -> SourceItems:
    """Return one observed rolling list. A missing item is never an inferred zero."""
    descriptor = _descriptor(metric)
    if descriptor.grain != "item":
        raise ValueError("Select an itemized rolling measure")
    date, repository = _day(day).isoformat(), _repository_id(repository_id)
    index = _Partition(daily.read_day(root, date))
    control = index.control(repository, descriptor.coverage)
    rank_metric = "referrer_rank" if descriptor.family == "referrers" else "path_rank"
    ranks = {
        row["item"]: int(row["value"])
        for row in index.rows(repository, rank_metric) if row["value"]
    }
    rows = sorted(
        index.rows(repository, metric),
        key=lambda row: (ranks.get(row["item"], float("inf")), row["item"]),
    )
    return SourceItems(
        tuple((row["item"], int(row["value"])) for row in rows if row["value"]),
        control.get("status", "not_observed"), control.get("observed_at", ""),
        control.get("time_basis", ""), control.get("window_start_utc", ""),
        control.get("window_end_utc", ""),
    )
