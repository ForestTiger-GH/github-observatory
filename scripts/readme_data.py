"""Read the admitted statistics used by the README dashboard."""

from __future__ import annotations

import calendar
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import analytics
import daily
import metadata
from classification import FILE_ROLES, RULES_ROOT, read_json
from portfolio import load_repository_groups


_DAY = timedelta(days=1)
_START = date(2026, 1, 1)
_TABULARIUM_ID = "1375017353"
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
class Dashboard:
    as_of: date | None
    repository_count: int
    sector_labels: Mapping[str, str]
    role_labels: Mapping[str, str]
    rows: Mapping[str, Row]
    totals: Row
    roles: tuple[Point, ...]
    viewers: tuple[Point, ...]
    languages: tuple[tuple[str, int, bool], ...]
    language_total: Point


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
    known = complete = expected = 0
    for period in periods:
        monthly = _aggregate(
            (scope for day in _days(period) for scope in commits_by_day[day]
             if day >= applicable_from[scope.repository_id]),
            lambda _: "portfolio",
        )
        complete += monthly.complete_scopes
        expected += monthly.expected_scopes
        amount = monthly.total
        if amount is None:
            points.append(Point({}, complete, expected))
        else:
            known += amount
            points.append(Point({"portfolio": known}, complete, expected))
    return tuple(points)


def _file_activity(
    context: analytics.ReadContext, periods: tuple[Period, ...], repositories: tuple[str, ...],
    applicable_from: Mapping[str, date], category: Callable[[str], str], metrics: tuple[str, ...],
) -> tuple[Point, ...]:
    by_day: dict[date, list[analytics.Scope]] = defaultdict(list)
    for metric in metrics:
        evidence = analytics.query(
            context.root, metric, periods[0].start, periods[-1].end - _DAY, repository_ids=repositories,
            channel="non_merge", operator="path_days" if metric == "unique_changed_paths" else None,
            context=context,
        )
        for scope in evidence.scopes:
            day = date.fromisoformat(scope.day)
            if day >= applicable_from[scope.repository_id]:
                by_day[day].append(scope)
    return tuple(_aggregate(by_day[period.start], category) for period in periods)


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
        return Dashboard(None, 0, taxonomy.sector_labels, role_labels, rows, empty, (), (), (), Point({}, 0, 0))

    periods = reporting_periods(as_of)
    repository_ids = set(repositories)
    created = {row["repository_id"]: date.fromisoformat(row["created_at"][:10])
               for row in metadata.read(metadata.path_for(root))
               if row["created_at"] and row["repository_id"] in repository_ids}
    history_start = _history_start(root, as_of, repositories, created)
    total_periods = _periods(history_start, as_of + _DAY, lambda day: _shift_month(day.replace(day=1), 1))
    start = min(history_start, *(row[0].start for row in periods.values()))
    context = analytics.ReadContext(root, start, as_of)

    applicable_from = {rid: created.get(rid, history_start) for rid in repositories}
    commits_by_day: dict[date, list[analytics.Scope]] = defaultdict(list)
    for scope in analytics.query(root, "commits", start, as_of, repository_ids=repositories, context=context).scopes:
        day = date.fromisoformat(scope.day)
        commits_by_day[day].append(scope)
        if isinstance(scope.value, int) and day < applicable_from[scope.repository_id]:
            applicable_from[scope.repository_id] = day

    stock_periods = (total_periods, periods["monthly"], periods["weekly"])
    stock_dates = sorted({period.end - _DAY for row in stock_periods for period in row})
    stock: dict[date, dict[str, Point]] = {}
    for day in stock_dates:
        eligible = tuple(rid for rid in repositories if created.get(rid, date.min) <= day)
        stock[day] = {}
        for metric in ("files_present", "file_bytes_present"):
            evidence = analytics.query(root, metric, day, repository_ids=eligible,
                                       snapshot_source="reconstructed", context=context)
            stock[day][metric] = _aggregate(evidence.scopes, taxonomy.sector)

    def period_commits(row: tuple[Period, ...]) -> tuple[Point, ...]:
        return tuple(_aggregate((scope for day in _days(period) for scope in commits_by_day[day]), taxonomy.sector)
                     for period in row)

    def stock_row(row: tuple[Period, ...], commits: tuple[Point, ...]) -> Row:
        return Row(
            row,
            commits,
            tuple(stock[period.end - _DAY]["files_present"] for period in row),
            tuple(stock[period.end - _DAY]["file_bytes_present"] for period in row),
        )

    rows = {key: stock_row(periods[key], period_commits(periods[key])) for key in ("monthly", "weekly")}
    daily_periods = periods["daily"]
    rows["daily"] = Row(
        daily_periods, period_commits(daily_periods),
        _file_activity(context, daily_periods, repositories, applicable_from, taxonomy.sector, ("unique_changed_paths",)),
        _file_activity(context, daily_periods, repositories, applicable_from, taxonomy.sector,
                       ("file_bytes_before", "file_bytes_after")),
    )
    totals = stock_row(total_periods, _cumulative_commits(total_periods, commits_by_day, applicable_from))
    viewers = tuple(
        _aggregate(analytics.query(root, "unique_views", period.start, repository_ids=(_TABULARIUM_ID,),
                                   context=context).scopes,
                   lambda _: "tabularium")
        for period in daily_periods
    )
    languages, language_total = _languages(context, as_of, repositories)
    return Dashboard(as_of, len(repositories), taxonomy.sector_labels, role_labels, rows, totals,
                     _role_series(context, periods["monthly"], repositories), viewers, languages, language_total)
