"""Latest admitted descriptive repository observations."""

from __future__ import annotations

import csv
import datetime as dt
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
    _check_path(path)
    values = validate(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False,
        ) as stream:
            name = stream.name
            writer = csv.DictWriter(stream, FIELDS, lineterminator="\n", quoting=csv.QUOTE_ALL)
            writer.writeheader()
            writer.writerows(values)
        os.chmod(name, 0o644)
        os.replace(name, path)
    finally:
        if name is not None:
            pathlib.Path(name).unlink(missing_ok=True)
    return path
