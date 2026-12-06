"""Recover dated provider evidence retained in Observatory's local Git history."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import re
from collections import Counter, defaultdict
from pathlib import Path

import daily
import metadata
from metrics import METRICS
from publish import GIT_OID, PublicationError, _git

ARCHIVE_COMMIT = "2900d6ed9f8500c7e3d9a0d4eca3628419c411bd"
ARCHIVE_PATH = re.compile(r"observations/daily/([0-9]{4})/([0-9]{4}-[0-9]{2}-[0-9]{2})\.csv")
PROVIDER_METRICS = ("github_repository_size_kb", "stars", "forks", "subscribers")
TRAFFIC_FAMILIES = {"views", "clones", "paths", "referrers"}
TRAFFIC_DETAILS = {"traffic_path": ("paths", "traffic_path"), "traffic_referrer": ("referrers", "referrer")}
TRAFFIC_FIELDS = frozenset({"family", "count", "uniques", "rank", "referrer", "traffic_path", "top_n_limit",
                            "window_basis", "window_start_utc", "window_end_utc", "limitation_code"})
ARCHIVE_FIELDS = frozenset({
    "schema_version", "date_utc", "record_type", "repository_id", "repository_full_name",
    "observed_at", "observation_basis", "metric_profile", "status", "pushed_at",
    "language", "github_language_bytes", "returned_count", *TRAFFIC_FIELDS, *PROVIDER_METRICS,
    *metadata.DESCRIPTIVE_FIELDS[1:],
})


def _date(value: str) -> str:
    if dt.date.fromisoformat(value).isoformat() != value:
        raise ValueError("An ISO UTC date is required")
    return value


def _clock(value: str) -> dt.datetime:
    if not metadata.UTC.fullmatch(value):
        raise ValueError("An exact UTC source timestamp is required")
    return dt.datetime.fromisoformat(value)


def archived_days(repository: Path, commit: str, start: str, end: str):
    if not GIT_OID.fullmatch(commit):
        raise ValueError("Archive source must be a full Git commit ID")
    if _date(start) > _date(end):
        raise ValueError("Archive dates are reversed")
    try:
        tree = _git(["ls-tree", "-r", "--name-only", "-z", commit, "--", "observations/daily"], repository)
    except PublicationError as exc:
        raise ValueError("The sealed archive commit must be available in the local Git checkout") from exc
    for path in tree.decode("utf-8").split("\0"):
        match = ARCHIVE_PATH.fullmatch(path)
        if not match:
            continue
        year, day = match.groups()
        if _date(day)[:4] != year:
            raise ValueError("Archived observation date is in the wrong year")
        if start <= day <= end:
            yield day, _git(["show", f"{commit}:{path}"], repository)


def _legacy_clock(record: dict[str, str], day: str, profile: str, *,
                  statuses: frozenset[str] = frozenset({"complete"})) -> dict[str, str]:
    if (record["status"] not in statuses or record["observation_basis"] != "legacy_run_start"
            or record["metric_profile"] != profile):
        raise ValueError("Invalid archived provider evidence")
    if _clock(record["observed_at"]).date().isoformat() <= day:
        raise ValueError("Archived acquisition must follow its reporting date")
    return {"observed_at": record["observed_at"], "time_basis": "run_start_proxy"}


def _count(value: str) -> str:
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)", value):
        raise ValueError("Invalid archived provider count")
    return value


def archived_evidence(content: bytes, day: str, selected: frozenset[str] = frozenset(), *, traffic: dict | None = None):
    reader = csv.DictReader(io.StringIO(content.decode("utf-8"), newline=""), strict=True)
    header = reader.fieldnames or []
    if not ARCHIVE_FIELDS <= set(header) or len(header) != len(set(header)):
        raise ValueError("Invalid archived observation header")
    metadata_rows, labels, language_controls = {}, {}, {}
    languages = defaultdict(dict)
    state_rows = {}
    traffic_controls, traffic_details = {}, defaultdict(dict)
    for record in reader:
        if None in record or None in record.values():
            raise ValueError("Invalid archived observation width")
        kind, rid = record["record_type"], record["repository_id"]
        is_traffic = kind in TRAFFIC_DETAILS or kind in {"traffic_daily", "traffic_top"}
        if selected and rid not in selected:
            continue
        if kind not in {"repository", "metadata", "github_languages", "github_language"} and (
            not is_traffic or traffic is None
        ):
            continue
        if not metadata.ID.fullmatch(rid) or record["schema_version"] != "daily-v2" or record["date_utc"] != day:
            raise ValueError("Invalid archived repository evidence")
        if is_traffic:
            if kind in TRAFFIC_DETAILS:
                family, field = TRAFFIC_DETAILS[kind]
                item = record[field]
                if item in traffic_details[rid, family]:
                    raise ValueError("Duplicate archived Traffic item")
                traffic_details[rid, family][item] = record
            else:
                family = record["family"]
                allowed = {"views", "clones"} if kind == "traffic_daily" else {"paths", "referrers"}
                if family not in allowed or (rid, family) in traffic_controls:
                    raise ValueError("Invalid archived Traffic family")
                traffic_controls[rid, family] = record
            continue
        if kind == "repository":
            if rid in labels:
                raise ValueError("Duplicate archived repository identity")
            labels[rid] = record["repository_full_name"]
            continue
        if kind == "github_languages":
            if rid in language_controls:
                raise ValueError("Duplicate archived provider language control")
            language_controls[rid] = record
            continue
        if kind == "github_language":
            language = record["language"]
            if not daily.safe_provider_language(language) or language in languages[rid]:
                raise ValueError("Invalid archived provider language")
            languages[rid][language] = _count(record["github_language_bytes"])
            continue
        if rid in metadata_rows:
            raise ValueError("Duplicate archived repository metadata")
        clock = _legacy_clock(record, day, "legacy_repository_snapshot")
        label = record["repository_full_name"]
        metadata_rows[rid] = metadata.row(
            rid, repository=label, **clock, **{field: record[field] for field in metadata.DESCRIPTIVE_FIELDS[1:]},
        )
        state_rows[rid, "metadata"] = [daily.row(metric, rid, value=_count(record[metric]), status="complete",
                                                repository=label, **clock) for metric in PROVIDER_METRICS]
        pushed_at = record["pushed_at"]
        if pushed_at:
            _clock(pushed_at)
            state_rows[rid, "github_push"] = [daily.row("github_pushed_at", rid, value=pushed_at, status="complete",
                                                       repository=label, **clock)]
    if languages.keys() - language_controls.keys():
        raise ValueError("Archived provider language measurements lack a source control")
    for rid, control in language_controls.items():
        items = languages[rid]
        if control["returned_count"] != str(len(items)):
            raise ValueError("Inconsistent archived provider language count")
        label = labels.get(rid) or metadata_rows.get(rid, {}).get("repository", "")
        common = {"repository": label, **_legacy_clock(control, day, "legacy_github_languages")}
        state_rows[rid, "languages"] = [
            daily.row("coverage.github_languages", rid, value=len(items), status="complete", **common),
            *(daily.row("github_language_bytes", rid, item=language, value=value, repository=label)
              for language, value in items.items()),
        ]
    if traffic is not None:
        traffic.update(_traffic_evidence(traffic_controls, traffic_details, day))
    return metadata_rows, state_rows


def _traffic_evidence(controls, details, day):
    groups = {}
    for (rid, family), control in controls.items():
        kind = control["record_type"]
        label = control["repository_full_name"]
        if kind == "traffic_daily":
            clock = _legacy_clock(control, day, "legacy_github_daily_traffic")
            count, unique = _count(control["count"]), _count(control["uniques"])
            if int(unique) > int(count):
                raise ValueError("Invalid archived Traffic bucket")
            groups[rid, family] = [
                daily.row(f"coverage.traffic_{family}", rid, status="complete", repository=label, **clock),
                daily.row(family, rid, value=count, repository=label),
                daily.row(f"unique_{family}", rid, value=unique, repository=label),
            ]
            continue
        status = control["status"]
        clock = _legacy_clock(control, day, "legacy_github_rolling_traffic",
                              statuses={"complete", "partial", "not_applicable"})
        items = details.pop((rid, family), {})
        declared = control["returned_count"]
        if status == "not_applicable":
            if items or declared or control["limitation_code"] != "private_navigation_suppressed":
                raise ValueError("Invalid archived private Traffic evidence")
        elif (control["visibility"] != "public" or control["top_n_limit"] != "10"
              or control["window_basis"] != "source_rolling_window" or declared != str(len(items))):
            raise ValueError("Invalid archived public Traffic list")
        rows = [daily.row(f"coverage.traffic_{family}", rid, status=status, value=declared, repository=label, **clock,
                          **{name: control[name] for name in ("window_start_utc", "window_end_utc")})]
        prefix = "path" if family == "paths" else "referrer"
        for item, detail in sorted(items.items()):
            for field, suffix in (("count", "views"), ("uniques", "unique_views"), ("rank", "rank")):
                value = detail[field]
                if value or field != "rank":
                    rows.append(daily.row(f"{prefix}_{suffix}", rid, item=item, value=_count(value), repository=label))
        groups[rid, family] = rows
    if details:
        raise ValueError("Archived Traffic details lack a source control")
    if groups:
        daily.validate_day([row for rows in groups.values() for row in rows], day)
    return groups


def inventory(repository: Path, start: str, end: str, selected: frozenset[str] = frozenset(), *,
              commit: str = ARCHIVE_COMMIT) -> dict[str, int]:
    """Count sealed source evidence by family before admitting it to current observations."""
    counts = Counter()
    for day, content in archived_days(repository, commit, start, end):
        traffic = {}
        descriptions, state = archived_evidence(content, day, selected, traffic=traffic)
        counts["days"] += 1
        counts["descriptions"] += len(descriptions)
        counts.update(family for _, family in state)
        counts.update(family for _, family in traffic)
        counts.update(f"{family}_items" for (_, family), rows in traffic.items()
                      if family in {"paths", "referrers"}
                      for item in {row["item"] for row in rows if row["item"]})
    return dict(counts)


def recover(repository: Path, data_root: Path, output: Path, start: str, end: str,
            selected: frozenset[str] = frozenset(), *, commit: str = ARCHIVE_COMMIT) -> dict[str, int]:
    from reconstruct import staged_archive

    if any(not metadata.ID.fullmatch(rid) for rid in selected):
        raise ValueError("Repository selections must be stable GitHub repository IDs")
    if _date(end) >= dt.datetime.now(dt.timezone.utc).date().isoformat():
        raise ValueError("Archive recovery requires closed UTC dates")

    changes = defaultdict(dict)
    archived_state, archived_traffic = {}, {}
    for day, content in archived_days(repository, commit, start, end):
        traffic = {}
        descriptions, state = archived_evidence(content, day, selected, traffic=traffic)
        for rid, record in descriptions.items():
            changes[rid][day] = {"date_utc": day, **record, "source_commit": commit}
        if state:
            archived_state[day] = state
        if traffic:
            archived_traffic[day] = traffic
    if not changes and not archived_state and not archived_traffic:
        raise ValueError("No archived repository evidence matches the selected scope")

    counts = Counter(descriptions=0, github_push=0, languages=0, metadata=0)
    original_state = {}
    original_dates = {}
    with staged_archive(data_root, output) as root:
        confirmations = daily.state_confirmations(root, source="observed", after=start)
        for day, state in sorted(archived_state.items()):
            admitted = []
            daily_rows = daily.read_physical(data_root, day)
            confirmed = {}
            for (rid, family), rows in state.items():
                if rid not in confirmed:
                    if rid not in original_dates:
                        original_dates[rid] = daily.state_dates(data_root, rid)
                    confirmed[rid] = daily.read_state_at(data_root, day, rid, confirmed=True, daily_rows=daily_rows,
                                                         state_cache=original_state, dates=original_dates[rid])
                if family not in confirmed[rid]:
                    admitted.extend(rows)
                    counts[family] += 1
            if admitted:
                _, checks = daily.merge_state(root, day, admitted, confirmation_index=confirmations)
                partition = daily.read_day(root, day)
                if not partition:
                    partition = [daily.row("coverage.discovery", status="not_observed")]
                if checks or not daily.day_path(root, day).exists():
                    daily.write_day(root, day, [*partition, *checks])
        for day, traffic in sorted(archived_traffic.items()):
            current = daily.read_day(root, day)
            settled = {(row["repository_id"], METRICS[row["metric"]].family) for row in current
                       if METRICS[row["metric"]].control and METRICS[row["metric"]].family in TRAFFIC_FAMILIES
                       and row["status"] in {"complete", "partial", "not_applicable"}}
            missing = traffic.keys() - settled
            if missing:
                retained = [row for row in current if (row["repository_id"], METRICS[row["metric"]].family) not in missing]
                for key in sorted(missing):
                    retained.extend(traffic[key])
                    counts[key[1]] += 1
                daily.write_day(root, day, retained)
        _, counts["descriptions"] = metadata.merge_history(root, changes)
    return dict(counts)


def main(argv: list[str] | None = None) -> int:
    repository = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=repository / "observations")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path, help="New directory for the candidate archive")
    mode.add_argument("--inventory", action="store_true", help="Count surviving source evidence without writing")
    parser.add_argument("--start", help="First reporting date, YYYY-MM-DD UTC")
    parser.add_argument("--end", help="Last reporting date, YYYY-MM-DD UTC")
    parser.add_argument("--repository-id", action="append", default=[], help="Limit to one or more stable repository IDs")
    args = parser.parse_args(argv)
    try:
        selected = frozenset(args.repository_id)
        if any(not metadata.ID.fullmatch(rid) for rid in selected):
            raise ValueError("Repository selections must be stable GitHub repository IDs")
        if args.inventory:
            last = (dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)).isoformat()
            counts = inventory(repository, args.start or "0001-01-01", args.end or last, selected)
            print(" ".join(f"{name}={amount}" for name, amount in sorted(counts.items())))
            return 0
        if not (args.start and args.end):
            parser.error("--output requires --start and --end")
        counts = recover(
            repository, args.data_root, args.output, args.start, args.end, frozenset(args.repository_id),
        )
    except (OSError, ValueError, csv.Error, PublicationError) as exc:
        parser.exit(1, f"Metadata archive recovery failed: {exc}\n")
    print(f"candidate={args.output.resolve()} " + " ".join(f"{name}={amount}" for name, amount in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
