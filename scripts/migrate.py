"""One-time offline conversion of the sealed wide archive to the observation contract."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import pathlib
import tempfile
from collections import Counter, defaultdict

import daily
import metadata

REPOSITORY_METRICS = ("github_repository_size_kb", "stars", "forks", "subscribers")
HISTORICAL_ACTIVITY = {
    "commits": "legacy_observed_commits",
    "legacy_changed_file_occurrences": "legacy_changed_file_occurrences",
    "legacy_commits_with_unknown_changed_files": "legacy_commits_with_unknown_changed_files",
}
DESCRIPTIVE_FIELDS = ("description", "created_at", "visibility", "archived", "fork")
KEYS = {
    "day": (),
    "repository": ("repository_id",),
    "metadata": ("repository_id",),
    "stock_total": ("repository_id",),
    "coverage": ("repository_id", "coverage_kind"),
    "github_languages": ("repository_id",),
    "github_language": ("repository_id", "language"),
    "traffic_daily": ("repository_id", "family"),
    "traffic_top": ("repository_id", "family"),
    "traffic_path": ("repository_id", "traffic_path"),
    "traffic_referrer": ("repository_id", "referrer"),
    "legacy_activity": ("repository_id",),
    "collection_run": ("run_id",),
}
BASE = {"schema_version", "date_utc", "record_type", "repository_id"}
CLOCK = {"observed_at", "observation_basis", "status"}
LABEL = {"repository_name", "repository_full_name"}
ADMITTED_FIELDS = {
    "day": CLOCK | {"repositories_seen", "limitation_code"},
    "repository": CLOCK | LABEL | {"present_on_scan"},
    "metadata": CLOCK | LABEL | set(REPOSITORY_METRICS + DESCRIPTIVE_FIELDS)
        | {"metric_profile", "updated_at", "pushed_at"},
    "stock_total": CLOCK | {"metric_profile", "files_present", "canonical_commits_observed"},
    "coverage": {"status", "family", "coverage_kind"},
    "github_languages": CLOCK | {"metric_profile", "returned_count"},
    "github_language": {"language", "github_language_bytes"},
    "traffic_daily": CLOCK | {"metric_profile", "family", "count", "uniques"},
    "traffic_top": CLOCK | LABEL | {
        "metric_profile", "family", "returned_count", "top_n_limit", "visibility",
        "window_basis", "window_start_utc", "window_end_utc", "limitation_code",
    },
    "traffic_path": {"traffic_path", "traffic_title", "count", "uniques", "rank"},
    "traffic_referrer": {"referrer", "count", "uniques", "rank"},
    "legacy_activity": CLOCK | set(HISTORICAL_ACTIVITY) | {"metric_profile", "currency"},
    "collection_run": {
        "observation_basis", "metric_profile", "run_id", "mode", "attempt_role", "outcome",
        "started_at", "finished_at", "repositories_seen", "repositories_succeeded",
        "repositories_with_errors", "scope_start_utc", "scope_end_utc",
    },
}
REQUIRED_FIELDS = BASE | set().union(*ADMITTED_FIELDS.values())
PROFILE = {
    "metadata": "legacy_repository_snapshot",
    "stock_total": "legacy_tree_blob_count",
    "github_languages": "legacy_github_languages",
    "traffic_daily": "legacy_github_daily_traffic",
    "traffic_top": "legacy_github_rolling_traffic",
    "legacy_activity": "legacy_canonical_activity",
    "collection_run": "legacy_closed_history_collection",
}


def source_partitions(root: pathlib.Path) -> dict[str, pathlib.Path]:
    dates = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("The sealed archive cannot contain symbolic links")
        if path.is_dir():
            continue
        parts = path.relative_to(root).parts
        if len(parts) != 3 or parts[0] != "daily" or path.suffix != ".csv":
            raise ValueError("Unexpected file in the sealed archive")
        date = dt.date.fromisoformat(path.stem).isoformat()
        if path.stem != date or parts[1] != date[:4] or date in dates:
            raise ValueError("Incorrect or duplicate partition path in the sealed archive")
        dates[date] = path
    if not dates:
        raise ValueError("No wide daily partitions found")
    return dates


def read_source(path: pathlib.Path, date: str) -> dict[str, dict[tuple, dict[str, str]]]:
    index = {kind: {} for kind in KEYS}
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        header = reader.fieldnames or []
        if not REQUIRED_FIELDS <= set(header) or len(header) != len(set(header)):
            raise ValueError(f"{date}: invalid sealed source header")
        for record in reader:
            if None in record or None in record.values():
                raise ValueError(f"{date}: incorrect source row width")
            kind = record["record_type"]
            if kind not in KEYS or record["schema_version"] != "daily-v2" or record["date_utc"] != date:
                raise ValueError(f"{date}: unsupported sealed source row")
            fields = BASE | ADMITTED_FIELDS[kind]
            if extra := sorted(field for field, value in record.items() if value and field not in fields):
                raise ValueError(f"{date}: unhandled populated fields in {kind}: {', '.join(extra)}")
            if kind in PROFILE and record["metric_profile"] != PROFILE[kind]:
                raise ValueError(f"{date}: unsupported historical measurement basis for {kind}")
            key = tuple(record[name] for name in KEYS[kind])
            if not all(key) or key in index[kind]:
                raise ValueError(f"{date}: missing or duplicate source key for {kind}")
            index[kind][key] = record
    if set(index["day"]) != {()}:
        raise ValueError(f"{date}: exactly one old day control is required")
    identities = {key[0] for key in index["repository"]}
    for kind, records in index.items():
        if kind in ("day", "collection_run"):
            if any(record["repository_id"] for record in records.values()):
                raise ValueError(f"{date}: repo-scoped {kind}")
        elif any(record["repository_id"] not in identities for record in records.values()):
            raise ValueError(f"{date}: unbound repository for {kind}")
    if any(row["family"] != "stock" or row["coverage_kind"] not in ("stock_count", "stock_bytes", "stock_head_commits")
           for row in index["coverage"].values()):
        raise ValueError(f"{date}: unsupported historical stock coverage")
    if any((repo_id,) not in index["stock_total"] for repo_id, _ in index["coverage"]):
        raise ValueError(f"{date}: historical stock coverage has no matching stock")
    return index


def clock(source: dict[str, str]) -> dict[str, str]:
    observed_at = source.get("observed_at", "")
    basis = source.get("observation_basis", "")
    if not observed_at and not basis:
        return {}
    if not observed_at or basis != "legacy_run_start":
        raise ValueError("Unestablished acquisition clock in the sealed archive")
    return {"observed_at": observed_at, "time_basis": "run_start_proxy"}


def require_numeric_pair(record: dict[str, str]) -> None:
    def number(field: str) -> int:
        value = record[field]
        if not value.isascii() or not value.isdecimal() or value != str(int(value)):
            raise ValueError("Malformed source Traffic count")
        return int(value)
    if number("uniques") > number("count"):
        raise ValueError("Source Traffic uniques exceed count")


def project(index: dict, latest: dict, audit: Counter) -> list[dict[str, str]]:
    expected = {}
    labels = {
        repo_id: identity["repository_full_name"] or index["metadata"].get((repo_id,), {}).get("repository_full_name", "")
        for (repo_id,), identity in index["repository"].items()
    }

    def emit(metric: str, source: dict, value: str = "", *, acquired: dict | None = None, status: str | None = None, **coordinates):
        repo_id = source["repository_id"]
        row = daily.row(metric, repo_id, repository=labels.get(repo_id, ""), value=value,
                        status=source.get("status", "") if status is None else status,
                        **clock(source if acquired is None else acquired), **coordinates)
        key = daily.row_key(row)
        if key in expected:
            raise ValueError("Duplicate observation after projection")
        expected[key] = row
        audit[f"target_{metric}"] += 1
        if value == "0":
            audit[f"zero_{metric}"] += 1

    source = index["day"][()]
    emit("coverage.discovery", source, source["repositories_seen"])
    population = 0
    has_discovery = False
    for identity in index["repository"].values():
        presence = identity["present_on_scan"]
        if presence:
            if presence not in ("true", "false") or identity["status"] != "complete" or not identity["repository_full_name"]:
                raise ValueError("Invalid source repository sighting")
            has_discovery = True
            population += presence == "true"
            emit("repository_present", identity, "1" if presence == "true" else "0")
    if has_discovery and source["status"] != "complete":
        raise ValueError("Source sightings have no complete discovery control")
    if source["status"] == "complete" and str(population) != source["repositories_seen"]:
        raise ValueError("Source population does not match discovery")

    for (repo_id,), snapshot in index["metadata"].items():
        if snapshot["status"] != "complete" or any(not snapshot[name] for name in REPOSITORY_METRICS):
            raise ValueError("Incomplete legacy metadata snapshot")
        for metric in REPOSITORY_METRICS:
            emit(metric, snapshot, snapshot[metric])
        state = metadata.row(repo_id, repository=snapshot["repository_full_name"],
                             **{field: snapshot[field] for field in DESCRIPTIVE_FIELDS}, **clock(snapshot))
        prior = latest.get(repo_id)
        if prior is None:
            latest[repo_id] = state
        else:
            prior_time = dt.datetime.fromisoformat(prior["observed_at"])
            state_time = dt.datetime.fromisoformat(state["observed_at"])
            if prior_time == state_time and prior != state:
                raise ValueError("Inconsistent historical metadata at the same acquisition time")
            if prior_time < state_time:
                latest[repo_id] = state

    for (repo_id,), snapshot in index["stock_total"].items():
        known = index["coverage"].get((repo_id, "stock_count"), {})
        byte_status = index["coverage"].get((repo_id, "stock_bytes"), {}).get("status")
        head_status = index["coverage"].get((repo_id, "stock_head_commits"), {}).get("status")
        if known.get("status") != "complete" or not snapshot["files_present"] or byte_status != "not_observed":
            raise ValueError("Unsupported legacy stock measurement")
        head_count = snapshot["canonical_commits_observed"]
        # The old source defaulted a missing ref or totalCount to zero. A zero
        # therefore cannot establish an empty repository without head evidence.
        if head_count == "0":
            audit["unverified_head_zeros"] += 1
        elif head_count and head_status == "complete":
            emit("reachable_commits", snapshot, head_count, status="complete")
        else:
            raise ValueError("Unsupported legacy reachable-count measurement")
        if snapshot["files_present"] == "0" and head_count == "0":
            audit["unverified_tree_zeros"] += 1
        else:
            emit("files_present", snapshot, snapshot["files_present"], status="complete")
        emit("coverage.stock_files_detail", known, status="not_observed")
        emit("coverage.stock_bytes", index["coverage"][(repo_id, "stock_bytes")])

    for source in index["legacy_activity"].values():
        if source["status"] != "partial" or source["currency"] != "unknown" or any(not source[key] for key in HISTORICAL_ACTIVITY):
            raise ValueError("Unsupported legacy activity measurement")
        for old, metric in HISTORICAL_ACTIVITY.items():
            emit(metric, source, source[old])

    languages = defaultdict(list)
    for (repo_id, _), source in index["github_language"].items():
        languages[repo_id].append(source)
    for (repo_id,), snapshot in index["github_languages"].items():
        selected = languages.pop(repo_id, [])
        if snapshot["status"] != "complete" or snapshot["returned_count"] != str(len(selected)):
            raise ValueError("Inconsistent old GitHub Languages list")
        emit("coverage.github_languages", snapshot, snapshot["returned_count"])
        for source in selected:
            emit("github_language_bytes", source, source["github_language_bytes"], language=source["language"], acquired={})
    if languages:
        raise ValueError("GitHub Languages observation has no source control")

    for (_, family), source in index["traffic_daily"].items():
        if family not in ("views", "clones") or source["status"] != "complete":
            raise ValueError("Unsupported historical daily Traffic observation")
        require_numeric_pair(source)
        emit(family, source, source["count"])
        emit("unique_" + family, source, source["uniques"])

    traffic_items = defaultdict(list)
    for family, kind, key in (("paths", "traffic_path", "traffic_path"), ("referrers", "traffic_referrer", "referrer")):
        for (repo_id, _), source in index[kind].items():
            traffic_items[repo_id, family].append((source, source[key]))
    for (repo_id, family), snapshot in index["traffic_top"].items():
        selected = traffic_items.pop((repo_id, family), [])
        status = snapshot["status"]
        if family not in ("paths", "referrers"):
            raise ValueError("Unsupported historical rolling Traffic family")
        if status in ("complete", "partial"):
            if (snapshot["visibility"] != "public" or snapshot["returned_count"] != str(len(selected))
                    or snapshot["window_basis"] != "source_rolling_window" or snapshot["top_n_limit"] != "10"):
                raise ValueError("Inconsistent historical rolling Traffic snapshot")
        elif status != "not_applicable" or selected or snapshot["returned_count"]:
            raise ValueError("Unsupported historical rolling Traffic coverage")
        bounds = {field: snapshot[field] for field in ("window_start_utc", "window_end_utc")}
        emit("coverage.traffic_" + family, snapshot, snapshot["returned_count"], **bounds)
        item_kind = "path" if family == "paths" else "referrer"
        for source, item in selected:
            require_numeric_pair(source)
            for column, suffix in (("count", "views"), ("uniques", "unique_views"), ("rank", "rank")):
                if source[column]:
                    emit(f"{item_kind}_{suffix}", source, source[column], item=item, acquired={})

    if traffic_items:
        raise ValueError("Rolling Traffic item has no source control")
    audit["archived_attempts"] += len(index["collection_run"])
    return list(expected.values())


def migrate(source: str | pathlib.Path, output: str | pathlib.Path) -> dict:
    """Validate, project, and publish the complete offline result to a new directory."""
    source = pathlib.Path(source).resolve()
    output = pathlib.Path(output)
    if output.is_symlink():
        raise ValueError("Output cannot be a symbolic link")
    output = output.resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("Use separate source and output trees")
    if output.exists():
        raise FileExistsError("Output must be a new directory")
    partitions = source_partitions(source)
    latest = {}
    audit = Counter(day_files=len(partitions))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".migration-", dir=output.parent) as temp:
        staged = pathlib.Path(temp) / "output"
        observation_root = staged / "observations"
        digest = hashlib.sha256()
        for date, path in partitions.items():
            index = read_source(path, date)
            audit["input_rows"] += sum(map(len, index.values()))
            audit["input_bytes"] += path.stat().st_size
            rows = project(index, latest, audit)
            target = daily.write_day(observation_root, date, rows)
            reloaded = {daily.row_key(row): row for row in daily.read_day(observation_root, date)}
            if reloaded != {daily.row_key(row): row for row in rows}:
                raise ValueError(f"{date}: keyed reconciliation changed an admitted value")
            data = target.read_bytes()
            audit["output_rows"] += len(rows)
            audit["output_bytes"] += len(data)
            digest.update(date.encode("ascii") + b"\0" + hashlib.sha256(data).digest())
        catalog = staged / "metadata" / "repositories.csv"
        catalog.parent.mkdir()
        metadata.write(catalog, latest.values())
        if {row["repository_id"]: row for row in metadata.read(catalog)} != latest:
            raise ValueError("Catalog reconciliation changed an admitted state")
        audit["metadata_repositories"] = len(latest)
        audit["metadata_bytes"] = catalog.stat().st_size
        digest.update(hashlib.sha256(catalog.read_bytes()).digest())
        if output.exists():
            raise FileExistsError("Output was created during conversion")
        os.replace(staged, output)
    return {"counts": dict(sorted(audit.items())), "sha256": digest.hexdigest(), "reconciliation": "exact_by_observation_key"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=pathlib.Path, required=True, help="Wide archive's observations directory")
    parser.add_argument("--output", type=pathlib.Path, required=True, help="New directory for observations and metadata")
    args = parser.parse_args(argv)
    print(json.dumps(migrate(args.source, args.output), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
