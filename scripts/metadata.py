"""Latest admitted descriptive repository observations."""

from __future__ import annotations

import csv
import datetime as dt
import io
import os
import pathlib
import re
import tempfile
from collections.abc import Iterable, Mapping

FIELDS = (
    "repository_id", "repository", "description", "created_at", "visibility",
    "archived", "fork", "observed_at", "time_basis",
)
ID = re.compile(r"[1-9][0-9]*")
LABEL = re.compile(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z")
CLOCKS = frozenset({"source_observation", "run_start_proxy"})
VISIBILITIES = frozenset({"public", "private", "internal"})
DESCRIPTIVE_FIELDS = FIELDS[1:7]
HISTORY_FIELDS = ("date_utc", *FIELDS, "source_commit")
HISTORY_PATH = re.compile(r"metadata/history/([1-9][0-9]*)/([0-9]{4})\.csv")
GIT_COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")


def path_for(root: str | pathlib.Path) -> pathlib.Path:
    return pathlib.Path(root).parent / "metadata" / "repositories.csv"


def _cell(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (str, int)):
        return str(value)
    raise ValueError("Invalid metadata cell type")


def _stamp(value: str) -> dt.datetime:
    if not UTC.fullmatch(value):
        raise ValueError("Invalid metadata acquisition time")
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def row(repository_id: str | int, **fields: object) -> dict[str, str]:
    if set(fields) - set(FIELDS[1:]):
        raise ValueError("Unknown metadata field")
    source = {"repository_id": repository_id, **fields}
    result = {field: _cell(source.get(field)) for field in FIELDS}
    _validate_row(result)
    return result


def _validate_row(value: Mapping[str, str]) -> None:
    if set(value) != set(FIELDS) or any(not isinstance(cell, str) for cell in value.values()):
        raise ValueError("Invalid repository metadata row")
    label = value["repository"]
    if not ID.fullmatch(value["repository_id"]) or not LABEL.fullmatch(label) or label.split("/")[1] in (".", ".."):
        raise ValueError("Invalid metadata repository identity")
    description = value["description"]
    if len(description) > 2048 or any(ord(char) < 32 and char not in "\t\n\r" for char in description):
        raise ValueError("Invalid repository description")
    if value["visibility"] not in VISIBILITIES:
        raise ValueError("Invalid repository visibility")
    if any(value[field] not in ("true", "false", "") for field in ("archived", "fork")):
        raise ValueError("Invalid metadata flag")
    if value["created_at"]:
        _stamp(value["created_at"])
    if value["observed_at"]:
        _stamp(value["observed_at"])
        if value["time_basis"] not in CLOCKS:
            raise ValueError("Missing or invalid metadata clock basis")
    elif value["time_basis"]:
        raise ValueError("Metadata clock basis requires a time")


def validate(rows: Iterable[Mapping[str, str]]) -> list[dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for value in rows:
        _validate_row(value)
        repository_id = value["repository_id"]
        if repository_id in result:
            raise ValueError("Duplicate repository metadata identity")
        result[repository_id] = dict(value)
    return [result[repository_id] for repository_id in sorted(result, key=int)]


def _check_path(path: pathlib.Path) -> None:
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Metadata paths must not be symbolic links")


def read(path: str | pathlib.Path) -> list[dict[str, str]]:
    path = pathlib.Path(path)
    _check_path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Unexpected repository metadata header")
        return validate(reader)


def write(path: str | pathlib.Path, rows: Iterable[Mapping[str, str]]) -> pathlib.Path:
    path = pathlib.Path(path)
    values = validate(rows)
    return _write(path, FIELDS, values)


def _write(path: pathlib.Path, fields: tuple[str, ...], rows: Iterable[Mapping[str, str]]) -> pathlib.Path:
    _check_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False,
        ) as stream:
            name = stream.name
            writer = csv.DictWriter(stream, fields, lineterminator="\n", quoting=csv.QUOTE_ALL)
            writer.writeheader()
            writer.writerows(rows)
        os.chmod(name, 0o644)
        os.replace(name, path)
    finally:
        if name is not None:
            pathlib.Path(name).unlink(missing_ok=True)
    return path


def is_history_path(relative: str | pathlib.Path) -> bool:
    path = relative.as_posix() if isinstance(relative, pathlib.PurePath) else relative
    match = HISTORY_PATH.fullmatch(path)
    return bool(match and int(match[2]) > 0)


def _history_record(record: Mapping[str, str], rid: str, year: str) -> str:
    if set(record) != set(HISTORY_FIELDS) or any(not isinstance(value, str) for value in record.values()):
        raise ValueError("Invalid metadata history row")
    day, commit = record["date_utc"], record["source_commit"]
    if (dt.date.fromisoformat(day).isoformat() != day or day[:4] != year or record["repository_id"] != rid
            or commit and not GIT_COMMIT.fullmatch(commit)
            or record["time_basis"] != ("run_start_proxy" if commit else "source_observation")
            or _stamp(record["observed_at"]).date().isoformat() <= day):
        raise ValueError("Invalid metadata history observation")
    _validate_row({field: record[field] for field in FIELDS})
    return day


def read_history_bytes(relative: str | pathlib.Path, content: bytes) -> list[dict[str, str]]:
    path = relative.as_posix() if isinstance(relative, pathlib.PurePath) else relative
    if not is_history_path(path):
        raise ValueError("Invalid metadata history path")
    rid, year = HISTORY_PATH.fullmatch(path).groups()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8"), newline=""), strict=True)
    if tuple(reader.fieldnames or ()) != HISTORY_FIELDS:
        raise ValueError("Invalid metadata history header")
    last = ""
    rows = []
    for row in reader:
        day = _history_record(row, rid, year)
        if day <= last:
            raise ValueError("Metadata history dates must be unique and ordered")
        rows.append(row)
        last = day
    if not rows:
        raise ValueError("Empty metadata history partition")
    return rows


def read_history(data_root: str | pathlib.Path) -> dict[str, dict[str, dict[str, str]]]:
    owner = path_for(data_root).parent.parent
    history_root = owner / "metadata" / "history"
    if (history_root.is_symlink() or history_root.parent.is_symlink()
            or history_root.exists() and not history_root.is_dir()):
        raise ValueError("Invalid metadata history root")
    history: dict[str, dict[str, dict[str, str]]] = {}
    for path in sorted(history_root.rglob("*")):
        if path.is_symlink():
            raise ValueError("Metadata history paths cannot be symbolic links")
        if path.parent == history_root and path.is_dir() and ID.fullmatch(path.name):
            continue
        if not path.is_file():
            raise ValueError("Unexpected metadata history path")
        try:
            records = read_history_bytes(path.relative_to(owner), path.read_bytes())
        except (OSError, ValueError, csv.Error) as error:
            error._observatory_archive_context = {"partition": path.relative_to(owner).as_posix()}
            raise
        for record in records:
            history.setdefault(record["repository_id"], {})[record["date_utc"]] = record
    return history


def _descriptive_vector(row: Mapping[str, str]) -> tuple[str, ...]:
    return tuple(row[field] for field in DESCRIPTIVE_FIELDS)


def merge_history(data_root, changes, *, revise_live: bool = False) -> tuple[list[pathlib.Path], int]:
    """Admit descriptive change points by stable ID and closed reporting date."""
    root = path_for(data_root).parent / "history"
    known = read_history(data_root)
    paths = []
    additions = 0
    for rid, incoming in sorted(changes.items()):
        existing = known.setdefault(rid, {})
        previous_vector = None
        changed_years = set()
        for day in sorted(existing.keys() | incoming.keys()):
            before, current = existing.get(day), incoming.get(day)
            if current is not None:
                if not ID.fullmatch(rid) or _history_record(current, rid, day[:4]) != day:
                    raise ValueError("Invalid incoming metadata history")
                vector = _descriptive_vector(current)
                is_new_change = before is None and vector != previous_vector
                is_live_revision = (
                    revise_live and before is not None and not before["source_commit"] and not current["source_commit"]
                    and _stamp(current["observed_at"]) > _stamp(before["observed_at"])
                    and vector != _descriptive_vector(before)
                )
                if is_new_change or is_live_revision:
                    existing[day] = current
                    changed_years.add(day[:4])
                    additions += 1
            if day in existing:
                previous_vector = _descriptive_vector(existing[day])
        for year in sorted(changed_years):
            rows = [existing[day] for day in sorted(existing) if day[:4] == year]
            paths.append(_write(root / rid / f"{year}.csv", HISTORY_FIELDS, rows))
    return paths, additions


def record_history(data_root: str | pathlib.Path, day: str, records: Iterable[Mapping[str, str]]) -> list[pathlib.Path]:
    """Admit changed descriptive evidence observed during normal collection."""
    changes = {row["repository_id"]: {day: {"date_utc": day, **row, "source_commit": ""}}
               for row in validate(records)}
    return merge_history(data_root, changes, revise_live=True)[0]
