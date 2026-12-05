"""Convert a clean source revision to a separate, verified dated-state corpus."""

from __future__ import annotations

import argparse
import io
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path

import analytics
import daily
import publish
from portfolio import load_repository_groups


_SNAPSHOTS = {"snapshot.stock_tree": "stock_tree", "snapshot.languages": "languages"}
_UNCHANGED = ("classification", "metadata")


def _read_corpus(root: Path) -> dict:
    observations = root / "observations"
    partitions = {day: daily.read_day(observations, day) for day in daily.list_days(observations)}
    taxonomy = load_repository_groups(root / "classification" / "repository_groups.json")
    selections = {}
    selected_metrics = ("files_present", "github_language_bytes", "unique_views")
    for day in reversed(partitions):
        for item in partitions[day]:
            metric = item["metric"]
            if metric in selected_metrics and metric not in selections and item["value"]:
                selections[metric] = (day, item)
        if len(selections) == len(selected_metrics):
            break

    views = {}
    for metric, (day, item) in selections.items():
        rid = item["repository_id"]
        dimensions = {"language": item["language"]} if metric == "github_language_bytes" else None
        views[metric] = asdict(analytics.query(observations, metric, day,
                                               repository_ids=[rid], dimensions=dimensions))
        if metric == "github_language_bytes":
            views["portfolio_language"] = asdict(analytics.query(
                observations, metric, day, dimensions=dimensions,
                sectors=[taxonomy.sector(rid)], taxonomy=taxonomy,
            ))
    return {
        "fields": list(daily.DAILY_FIELDS),
        "days": {day: [[row[field] for field in daily.DAILY_FIELDS] for row in rows]
                 for day, rows in partitions.items()},
        "views": views,
    }


def _check_source_revision(source: Path, base: str) -> None:
    git = ["git", "-C", str(source)]
    root, head = subprocess.check_output([*git, "rev-parse", "--show-toplevel", "HEAD"], text=True).splitlines()
    status = subprocess.check_output([*git, "status", "--porcelain", "--untracked-files=all"], text=True)
    if Path(root).resolve() != source or head != base or status:
        raise ValueError("The source must be a clean checkout at the exact base commit")


def _read_source(source: Path) -> dict:
    worker = """
import json
import runpy
import sys
from pathlib import Path

source = Path(sys.argv[1])
sys.path.insert(0, str(source / 'scripts'))
import publish

publish.validate_observations(source / 'observations')
reader = runpy.run_path(sys.argv[2])['_read_corpus']
print(json.dumps(reader(source), separators=(',', ':')))
"""
    script = str(Path(__file__).resolve())
    payload = subprocess.check_output([sys.executable, "-B", "-c", worker, str(source), script],
                                      cwd=source)
    return json.loads(payload)


def _copy_context(source: Path, target: Path) -> None:
    for name in _UNCHANGED:
        original = source / name
        copy = target / name
        if original.is_symlink() or any(path.is_symlink() for path in original.rglob("*")):
            raise ValueError(f"Migration context uses a symbolic link under {name}")
        shutil.copytree(original, copy)
        source_files = {path.relative_to(original): path.read_bytes()
                        for path in original.rglob("*") if path.is_file()}
        target_files = {path.relative_to(copy): path.read_bytes()
                        for path in copy.rglob("*") if path.is_file()}
        if source_files != target_files:
            raise ValueError(f"Migration changed {name} bytes")


def _convert_days(source: Path, target: Path, days: dict) -> dict:
    latest = {}
    blocks = defaultdict(dict)
    previous_digests = set()
    expected_references = defaultdict(set)
    repetitions = 0
    counts = Counter()
    for day in sorted(days):
        original = daily.day_path(source, day).read_bytes()
        physical = list(daily._csv_rows(io.StringIO(original.decode("utf-8"), newline=""), daily.DAILY_FIELDS))
        counts["physical_rows"] += len(physical)
        updated = []
        for row in physical:
            family = _SNAPSHOTS.get(row["metric"])
            if family is None:
                updated.append(row)
                continue
            counts["references"] += 1
            rid, digest = row["repository_id"], row["item"]
            anchor, previous = latest.get((rid, family), (day, ""))
            if digest != previous:
                anchor = day
                before = source / "state" / family / digest[:2] / f"{digest}.csv"
                relative = daily.body_path("", rid, anchor).as_posix()
                blocks[relative][family, digest] = (row["measurement_profile"], before.read_bytes())
                identity = rid, family, digest
                if identity in previous_digests:
                    repetitions += 1
                previous_digests.add(identity)
                latest[rid, family] = anchor, digest
            relative = daily.body_path("", rid, anchor).as_posix()
            expected_references[day].add((relative, family, digest))
            updated.append({**row, "item": f"{anchor}@{digest}"})

        candidate = daily.day_path(target, day)
        candidate.parent.mkdir(parents=True, exist_ok=True)
        if day in expected_references:
            rewritten = daily._csv_bytes(daily.DAILY_FIELDS, updated)
            encoded = daily._csv_rows(io.StringIO(rewritten.decode("utf-8"), newline=""), daily.DAILY_FIELDS)
            original_cells = [{**value, "item": prior["item"]} if prior["metric"] in _SNAPSHOTS else value
                              for prior, value in zip(physical, encoded, strict=True)]
            if original_cells != physical:
                raise ValueError(f"Migration changed a non-address cell in {day}")
            candidate.write_bytes(rewritten)
            counts["rewritten_partitions"] += 1
        else:
            candidate.write_bytes(original)
            counts["untouched_partitions"] += 1

    actual_blocks = set()
    family_counts = Counter()
    for relative, members in sorted(blocks.items()):
        path = target / relative
        content = daily.state_bytes(members)
        if daily.decode_state(relative, content) != members:
            raise ValueError(f"State block mismatch at {relative}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        for family, digest in members:
            actual_blocks.add((relative, family, digest))
            family_counts[family] += 1

    active_blocks = set()
    for day in days:
        active = daily.body_references(target, day)
        if active != expected_references[day]:
            raise ValueError(f"State reference mismatch in {day}")
        active_blocks.update(active)
    if active_blocks != actual_blocks:
        raise ValueError("Migration state files and active references do not correspond")
    return {
        **counts,
        "state_files": len(blocks),
        "state_blocks": dict(sorted(family_counts.items())),
        "returned_digests": repetitions,
        "unreferenced_blocks": 0,
    }


def _size(root: Path, family: str) -> dict:
    files = list((root / family).rglob("*.csv"))
    return {"files": len(files), "bytes": sum(path.stat().st_size for path in files)}


def migrate(source: Path, target: Path, base: str) -> dict:
    source = source.resolve(strict=True)
    if target.is_symlink():
        raise ValueError("The candidate path must be an unused directory beside the source")
    target = target.resolve()
    if target.exists() or target.is_relative_to(source) or source.is_relative_to(target):
        raise ValueError("The candidate path must be unused and separate from the source")
    _check_source_revision(source, base)
    source_corpus = _read_source(source)
    source_data = source / "observations"
    if source_corpus["fields"] != list(daily.DAILY_FIELDS):
        raise ValueError("Source and candidate daily field contracts differ")

    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".dated-state-") as temporary:
        staged = Path(temporary) / "candidate"
        staged.mkdir()
        candidate_data = staged / "observations"
        _copy_context(source, staged)
        stats = _convert_days(source_data, candidate_data, source_corpus["days"])
        if publish.validate_observations(candidate_data) != 0:
            raise ValueError("The candidate contains a state block without an active reference")
        candidate_corpus = _read_corpus(staged)
        for day in sorted(source_corpus["days"].keys() | candidate_corpus["days"].keys()):
            if source_corpus["days"].get(day) != candidate_corpus["days"].get(day):
                raise ValueError(f"Expanded observation fields differ in {day}")
        normalized = json.loads(json.dumps(candidate_corpus["views"]))
        if normalized != source_corpus["views"]:
            raise ValueError("Analytical query values or coverage differ after migration")

        result = {
            "base_commit": base,
            "partitions": len(source_corpus["days"]),
            "expanded_rows": sum(map(len, source_corpus["days"].values())),
            **stats,
            "analytical_checks": sorted(normalized),
            "source": {family: _size(source_data, family) for family in ("daily", "state")},
            "candidate": {family: _size(candidate_data, family) for family in ("daily", "state")},
        }
        _check_source_revision(source, base)
        if target.exists() or target.is_symlink():
            raise ValueError("The candidate path was created during migration")
        staged.rename(target)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="Clean checkout with its original codec")
    parser.add_argument("--base", required=True, help="Exact source commit ID")
    parser.add_argument("--candidate", required=True, type=Path, help="Unused output directory")
    args = parser.parse_args()
    try:
        report = migrate(args.source, args.candidate, args.base)
    except (ValueError, OSError, publish.PublicationError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Migration failed: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
