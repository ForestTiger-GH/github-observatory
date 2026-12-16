"""Read the admitted statistics used by the README dashboard."""

from __future__ import annotations

import calendar
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import analytics
import daily
import metadata
from classification import FILE_ROLES, RULES_ROOT, read_json
from portfolio import RepositoryGroups, load_repository_groups


_DAY = timedelta(days=1)
_START = date(2026, 1, 1)
TABULARIUM_ID = "1375017353"
PORTFOLIO_LEADER_LIMIT = 8
_ROLE_GROUPS = {
    "implementation": ("Implementation", {"implementation"}),
    "documentation": ("Docs & research", {"documentation", "research", "knowledge", "specification"}),
    "data": ("Data", {"data", "collected_data"}),
    "engineering_support": ("Engineering support", {"automation", "build", "configuration", "tests"}),
    "assets": ("Assets", {"assets"}),
    "other": ("Other", {"other"}),
    "unknown": ("Unknown", {"unknown"}),
}


@dataclass(frozen=True)
class Period:
    """One UTC interval, with the right edge excluded."""

    start: date
    end: date


@dataclass(frozen=True)
class Point:
    """Known nonnegative amounts and coverage for a single period and measure."""

    totals: Mapping[str, int]
    complete_scopes: int
    expected_scopes: int

    @property
    def total(self) -> int | None:
        return sum(self.totals.values()) if self.totals else None

    @property
    def complete(self) -> bool:
        return bool(self.totals) and self.complete_scopes == self.expected_scopes


@dataclass(frozen=True)
class Row:
    periods: tuple[Period, ...]
    commits: tuple[Point, ...]
    files: tuple[Point, ...]
    volume: tuple[Point, ...]


@dataclass(frozen=True)
class RepositoryVolume:
    """One repository's weekly changed bytes and independently observed size."""

    repository_id: str
    name: str
    sector: str
    activity: tuple[Point | None, ...]
    observed: analytics.Scope
    remainder_only: bool = False


@dataclass(frozen=True)
class PortfolioSegment:
    """A fixed repository or the residual group over all complete checkpoints."""

    name: str
    repository_id: str | None
    values: tuple[int | None, ...]


@dataclass(frozen=True)
class Dashboard:
    as_of: date | None
    repository_count: int
    taxonomy: RepositoryGroups
    role_labels: Mapping[str, str]
    rows: Mapping[str, Row]
    totals: Row
    roles: tuple[Point, ...]
    viewers: tuple[Point, ...]
    languages: tuple[tuple[str, int, bool], ...]
    language_total: Point
    repository_volume: tuple[RepositoryVolume, ...]
    observed_stock_days: frozenset[date] = frozenset()


def _shift_month(value: date, months: int) -> date:
    year, month = divmod(value.year * 12 + value.month - 1 + months, 12)
    month += 1
    return date(year, month, min(value.day, calendar.monthrange(year, month)[1]))


def _periods(first: date, end: date, advance: Callable[[date], date]) -> tuple[Period, ...]:
    periods = []
    while first < end:
        following = min(advance(first), end)
        periods.append(Period(first, following))
        first = following
    return tuple(periods)


def reporting_periods(as_of: date) -> dict[str, tuple[Period, ...]]:
    """Build the fixed monthly, reporting-year weekly and six-month daily rows."""
    if as_of < _START:
        return {name: () for name in ("monthly", "weekly", "daily")}
    end = as_of + _DAY
    return {
        "monthly": _periods(_START, end, lambda day: _shift_month(day, 1)),
        "weekly": _periods(date(as_of.year, 1, 1), end, lambda day: day + (7 - day.weekday()) * _DAY),
        "daily": _periods(_shift_month(end, -6), end, lambda day: day + _DAY),
    }


def _days(period: Period) -> Iterable[date]:
    return (period.start + index * _DAY for index in range((period.end - period.start).days))


def _confirmed_portfolio(root: Path, through: date) -> tuple[date | None, tuple[str, ...]]:
    for value in reversed(daily.list_days(root)):
        day = date.fromisoformat(value)
        if day > through:
            continue
        if day < _START:
            break
        rows = daily.read_day(root, day)
        if any(row["metric"] == "coverage.discovery" and row["status"] == "complete" for row in rows):
            repositories = tuple(row["repository_id"] for row in rows
                                 if row["metric"] == "repository_present" and row["value"] == "1")
            return day, repositories
    return None, ()


def _aggregate(scopes: Iterable[analytics.Scope], category: Callable[[str], str]) -> Point:
    totals: dict[str, int] = defaultdict(int)
    complete = expected = 0
    for scope in scopes:
        if scope.status == "not_applicable":
            continue
        expected += 1
        if isinstance(scope.value, int):
            totals[category(scope.repository_id)] += scope.value
            complete += scope.status == "complete"
    return Point(dict(totals), complete, expected)


def _history_start(root: Path, as_of: date, repositories: tuple[str, ...], created: Mapping[str, date]) -> date:
    first_partition = date.fromisoformat(daily.list_days(root)[0])
    ranges = daily.reconstruction_ranges(root, last=as_of.isoformat())
    range_starts = (date.fromisoformat(item["scope_start_utc"])
                    for rid in repositories for family in ("history", "flow")
                    for item in ranges.get((rid, family), ()))
    return min(first_partition, min(created.values(), default=as_of), min(range_starts, default=as_of))


def _cumulative_commits(
    periods: tuple[Period, ...], commits_by_day: Mapping[date, list[analytics.Scope]],
    applicable_from: Mapping[str, date],
) -> tuple[Point, ...]:
    points = []
    known: dict[str, int] = defaultdict(int)
    complete = expected = 0
    for period in periods:
        monthly = _aggregate(
            (scope for day in _days(period) for scope in commits_by_day[day]
             if day >= applicable_from[scope.repository_id]),
            lambda rid: rid,
        )
        complete += monthly.complete_scopes
        expected += monthly.expected_scopes
        for rid, amount in monthly.totals.items():
            known[rid] += amount
        points.append(Point(dict(known) if monthly.totals else {}, complete, expected))
    return tuple(points)


def portfolio_segments(
    points: Sequence[Point], repositories: Sequence[RepositoryVolume],
) -> tuple[int | None, tuple[PortfolioSegment, ...]]:
    """Rank one metric at its last complete checkpoint, then keep those IDs across time."""
    latest = next((i for i in reversed(range(len(points))) if points[i].complete), None)
    if latest is None:
        return None, ()
    totals = points[latest].totals
    # Apply exclusions before ranking so the full portfolio still contributes to the total.
    labels = {row.repository_id: row.name for row in repositories if not row.remainder_only}
    leaders = sorted((rid for rid, value in totals.items() if value > 0 and rid in labels),
                     key=lambda rid: (-totals[rid], int(rid)))[:PORTFOLIO_LEADER_LIMIT]
    segments = [
        PortfolioSegment(labels[rid], rid, tuple(point.totals.get(rid, 0) if point.complete else None
                                                 for point in points))
        for rid in leaders
    ]
    remainder = tuple(sum(value for rid, value in point.totals.items() if rid not in leaders)
                      if point.complete else None for point in points)
    if any(remainder):
        segments.append(PortfolioSegment("Other repositories", None, remainder))
    return latest, tuple(segments)


def _stock_checkpoint(
    context: analytics.ReadContext, day: date, repositories: tuple[str, ...],
) -> tuple[Point, Point, bool]:
    """Use one source for the whole checkpoint, with no carry-forward across dates."""
    def measure(metric: str, source: str) -> Point:
        evidence = analytics.query(context.root, metric, day, repository_ids=repositories,
                                   snapshot_source=source, context=context)
        return _aggregate(evidence.scopes, lambda rid: rid)

    files = measure("files_present", "reconstructed")
    volume = measure("file_bytes_present", "reconstructed")
    if not (files.complete and volume.complete):
        observed_files = measure("files_present", "observed")
        observed_volume = measure("file_bytes_present", "observed")
        if observed_files.complete and observed_volume.complete:
            return observed_files, observed_volume, True
    return files, volume, False


def _file_scopes_by_day(
    context: analytics.ReadContext, start: date, end: date, repositories: tuple[str, ...],
    applicable_from: Mapping[str, date], metrics: tuple[str, ...],
) -> Mapping[date, list[analytics.Scope]]:
    by_day: dict[date, list[analytics.Scope]] = defaultdict(list)
    for metric in metrics:
        evidence = analytics.query(
            context.root, metric, start, end, repository_ids=repositories,
            channel="non_merge", operator="path_days" if metric == "unique_changed_paths" else None,
            context=context,
        )
        for scope in evidence.scopes:
            day = date.fromisoformat(scope.day)
            if day >= applicable_from[scope.repository_id]:
                by_day[day].append(scope)
    return by_day


def _role_series(
    context: analytics.ReadContext, periods: tuple[Period, ...], repositories: tuple[str, ...],
) -> tuple[Point, ...]:
    if not periods:
        return ()
    totals: list[dict[str, int]] = [defaultdict(int) for _ in periods]
    period_by_day = {day.isoformat(): i for i, period in enumerate(periods) for day in _days(period)}
    scopes: list[set[tuple[str, str]]] = [set() for _ in periods]
    missing: list[set[tuple[str, str]]] = [set() for _ in periods]
    named_roles = set().union(*(roles for _, roles in _ROLE_GROUPS.values()))
    for group, (_, names) in _ROLE_GROUPS.items():
        names = names | (FILE_ROLES - named_roles) if group == "other" else names
        for name in sorted(names):
            evidence = analytics.query(
                context.root, "file_change_occurrences", periods[0].start, periods[-1].end - _DAY,
                repository_ids=repositories, channel="non_merge", dimensions={"role": name}, context=context,
            )
            for scope in evidence.scopes:
                if scope.status == "not_applicable":
                    continue
                index = period_by_day[scope.day]
                key = scope.day, scope.repository_id
                scopes[index].add(key)
                if isinstance(scope.value, int):
                    totals[index][group] += scope.value
                if scope.status != "complete" or scope.value is None:
                    missing[index].add(key)
    return tuple(Point(dict(values), len(expected - uncertain), len(expected))
                 for values, expected, uncertain in zip(totals, scopes, missing, strict=True))


def _languages(
    context: analytics.ReadContext, as_of: date, repositories: tuple[str, ...],
) -> tuple[tuple[tuple[str, int, bool], ...], Point]:
    def measure(language: str = "") -> Point:
        dimensions = {"role": "implementation"}
        if language:
            dimensions["language"] = language
        evidence = analytics.query(context.root, "files_present", as_of, repository_ids=repositories,
                                   dimensions=dimensions, context=context)
        return _aggregate(evidence.scopes, lambda _: "implementation")

    language_rules = read_json(RULES_ROOT / "languages.json")
    named = sorted(set(language_rules.values()) - {"none", "unknown"})
    measured = [(label, measure(label)) for label in named]
    ranked = sorted(((label, point.total, point.complete) for label, point in measured if point.total),
                    key=lambda entry: (-entry[1], entry[0]))
    languages = ranked[:10]
    if remainder := ranked[10:]:
        languages.append(("Other languages", sum(value for _, value, _ in remainder),
                          all(complete for _, _, complete in remainder)))
    for source, label in (("unknown", "Unknown"), ("none", "No language mapping")):
        point = measure(source)
        if point.total:
            languages.append((label, point.total, point.complete))
    return tuple(languages), measure()


def _repository_volume(
    context: analytics.ReadContext, periods: tuple[Period, ...], repositories: tuple[str, ...],
    applicable_from: Mapping[str, date], bytes_by_day: Mapping[date, list[analytics.Scope]],
    names: Mapping[str, str], taxonomy: RepositoryGroups,
) -> tuple[RepositoryVolume, ...]:
    activity: dict[str, list[Point | None]] = {rid: [] for rid in repositories}
    for period in periods:
        scopes_by_repository: dict[str, list[analytics.Scope]] = defaultdict(list)
        for day in _days(period):
            for scope in bytes_by_day.get(day, ()):
                if day >= applicable_from[scope.repository_id]:
                    scopes_by_repository[scope.repository_id].append(scope)
        for rid in repositories:
            # Imported history may start before the repository's creation date.
            activity[rid].append(
                None if period.end - _DAY < applicable_from[rid]
                else _aggregate(scopes_by_repository[rid], lambda repository_id: repository_id)
            )

    observed = analytics.query(
        context.root, "file_bytes_present", periods[-1].end - _DAY, repository_ids=repositories,
        snapshot_source="observed", context=context,
    )
    rows = []
    for scope in observed.scopes:
        rid = scope.repository_id
        name = names.get(rid, rid)
        label = taxonomy.reference_labels.get(rid, name)
        remainder_only = any(value.casefold().startswith(taxonomy.remainder_prefixes) for value in (name, label))
        rows.append(RepositoryVolume(rid, label, taxonomy.sector(rid), tuple(activity[rid]), scope, remainder_only))
    group_order = {sector: index for index, sector in enumerate(taxonomy.sector_labels)}
    return tuple(sorted(rows, key=lambda row: (
        group_order[row.sector],
        not isinstance(row.observed.value, int),
        -row.observed.value if isinstance(row.observed.value, int) else 0,
        row.name.casefold(), int(row.repository_id),
    )))


def read_dashboard(repo_root: Path, *, through: date | None = None) -> Dashboard:
    """Derive a single portfolio report from a checked-out observations archive."""
    repo_root = Path(repo_root)
    root = repo_root / "observations"
    taxonomy_path = repo_root / "classification" / "repository_groups.json"
    taxonomy = load_repository_groups(taxonomy_path if taxonomy_path.is_file() else None)
    role_labels = {key: label for key, (label, _) in _ROLE_GROUPS.items()}
    yesterday = datetime.now(timezone.utc).date() - _DAY
    as_of, repositories = _confirmed_portfolio(root, min(yesterday, through) if through else yesterday)
    if as_of is None:
        empty = Row((), (), (), ())
        rows = dict.fromkeys(("monthly", "weekly", "daily"), empty)
        return Dashboard(None, 0, taxonomy, role_labels, rows, empty, (), (), (), Point({}, 0, 0), ())

    periods = reporting_periods(as_of)
    repository_ids = set(repositories)
    descriptions = {row["repository_id"]: row for row in metadata.read(metadata.path_for(root))
                    if row["repository_id"] in repository_ids}
    created = {rid: date.fromisoformat(row["created_at"][:10])
               for rid, row in descriptions.items() if row["created_at"]}
    names = {rid: row["repository"].rsplit("/", 1)[-1] for rid, row in descriptions.items() if row["repository"]}
    history_start = _history_start(root, as_of, repositories, created)
    first_chart_day = min(row[0].start for row in periods.values())
    start = min(history_start, first_chart_day)
    context = analytics.ReadContext(root, start, as_of)

    applicable_from = {rid: created.get(rid, history_start) for rid in repositories}
    commits_by_day: dict[date, list[analytics.Scope]] = defaultdict(list)
    for scope in analytics.query(root, "commits", start, as_of, repository_ids=repositories, context=context).scopes:
        day = date.fromisoformat(scope.day)
        commits_by_day[day].append(scope)
        if isinstance(scope.value, int) and day < applicable_from[scope.repository_id]:
            applicable_from[scope.repository_id] = day

    paths_by_day = _file_scopes_by_day(
        context, first_chart_day, as_of, repositories, applicable_from, ("unique_changed_paths",),
    )
    bytes_by_day = _file_scopes_by_day(
        context, first_chart_day, as_of, repositories, applicable_from, ("file_bytes_before", "file_bytes_after"),
    )

    def period_points(row: tuple[Period, ...], by_day: Mapping[date, list[analytics.Scope]]) -> tuple[Point, ...]:
        return tuple(_aggregate((scope for day in _days(period) for scope in by_day.get(day, ())), taxonomy.sector)
                     for period in row)

    rows = {
        key: Row(row, period_points(row, commits_by_day), period_points(row, paths_by_day),
                 period_points(row, bytes_by_day))
        for key, row in periods.items()
    }

    total_periods = periods["monthly"]
    files, volume = [], []
    observed_stock_days = set()
    for period in total_periods:
        day = period.end - _DAY
        eligible = tuple(rid for rid in repositories if created.get(rid, date.min) <= day)
        count, size, observed = _stock_checkpoint(context, day, eligible)
        files.append(count)
        volume.append(size)
        if observed:
            observed_stock_days.add(day)

    totals = Row(
        total_periods, _cumulative_commits(total_periods, commits_by_day, applicable_from),
        tuple(files), tuple(volume),
    )
    viewers = tuple(
        _aggregate(analytics.query(root, "unique_views", period.start, repository_ids=(TABULARIUM_ID,),
                                   context=context).scopes,
                   lambda _: "tabularium")
        for period in periods["daily"]
    )
    languages, language_total = _languages(context, as_of, repositories)
    return Dashboard(as_of, len(repositories), taxonomy, role_labels, rows, totals,
                     _role_series(context, periods["monthly"], repositories), viewers, languages, language_total,
                     _repository_volume(context, periods["weekly"], repositories, applicable_from,
                                        bytes_by_day, names, taxonomy), frozenset(observed_stock_days))
