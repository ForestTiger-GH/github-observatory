"""Protected, disposable optimization state; never a source-event ledger."""
from __future__ import annotations

import json
import os
import pathlib
import re
import tempfile
from collections.abc import Mapping
from typing import Any

CHECKPOINT_FIELDS = frozenset((
    "repository_id", "measurement_policy", "authorization_scope", "flow_membership",
    "pending_ranges", "published_commit", "publication_id",
))
JOURNAL_FIELDS = frozenset(("run_id", "mode", "started_at", "finished_at", "status", "publication_id", "published_commit", "data_date_utc", "limitation_code"))


def _id(value: str | int) -> str:
    value = str(value)
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", value): raise ValueError("Unsafe service identity")
    return value


def _atomic_json(path: pathlib.Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, prefix=".state-", delete=False) as handle:
            name = handle.name
            os.chmod(name, 0o600)
            json.dump(value, handle, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            handle.write("\n"); handle.flush(); os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if name and os.path.exists(name): os.unlink(name)


def _load(path: pathlib.Path) -> dict[str, Any] | None:
    if not path.exists(): return None
    with path.open(encoding="utf-8") as handle: value = json.load(handle)
    if not isinstance(value, dict): raise ValueError("Invalid protected state shape")
    return value


def load_checkpoint(root: str | pathlib.Path | None, repoid: str | int) -> dict[str, Any] | None:
    if root is None: return None
    value = _load(pathlib.Path(root) / "checkpoints" / (_id(repoid) + ".json"))
    if value is not None:
        if set(value) - CHECKPOINT_FIELDS or str(value.get("repository_id")) != str(repoid): raise ValueError("Invalid checkpoint ownership")
    return value


def stage_checkpoint(root: str | pathlib.Path | None, repoid: str | int, data: Mapping[str, Any], publication_id: str) -> None:
    """Stage prospective progress; it becomes reusable only after acknowledgment."""
    if root is None: return
    if set(data) - CHECKPOINT_FIELDS: raise ValueError("Unsupported checkpoint fields")
    value = dict(data, repository_id=str(repoid), publication_id=_id(publication_id))
    ranges = value.get("pending_ranges", [])
    if not isinstance(ranges, list) or any(not isinstance(r, (list, tuple)) or len(r) != 2 for r in ranges): raise ValueError("Pending work must be compact date ranges")
    _atomic_json(pathlib.Path(root) / "pending" / _id(publication_id) / (_id(repoid) + ".json"), value)


def acknowledge_publication(
    root: str | pathlib.Path | None, publication_id: str, published_commit: str, *,
    checkpoint_root: str | pathlib.Path | None = None,
) -> int:
    """Caller must first prove the candidate publication is durably remote."""
    if root is None: return 0
    if not re.fullmatch(r"[0-9a-f]{40,64}", published_commit): raise ValueError("Expected publication commit ID")
    directory = pathlib.Path(root) / "pending" / _id(publication_id)
    if not directory.exists(): return 0
    count = 0
    for path in sorted(directory.glob("*.json")):
        value = _load(path)
        if value is None or value.get("publication_id") != publication_id: raise ValueError("Publication state mismatch")
        repoid = _id(value["repository_id"])
        value["published_commit"] = published_commit
        destination = pathlib.Path(checkpoint_root if checkpoint_root is not None else root)
        _atomic_json(destination / "checkpoints" / (repoid + ".json"), value)
        path.unlink(); count += 1
    directory.rmdir()
    return count


def pending_publications(root: str | pathlib.Path | None) -> list[str]:
    if root is None: return []
    path = pathlib.Path(root) / "pending"
    return sorted(p.name for p in path.iterdir() if p.is_dir()) if path.exists() else []


def journal_attempt(root: str | pathlib.Path | None, runid: str, data: Mapping[str, Any]) -> None:
    if root is None: return
    if set(data) - JOURNAL_FIELDS: raise ValueError("Unsupported attempt journal fields")
    value = dict(data, run_id=_id(runid))
    started = str(value.get("started_at", ""))
    if not re.match(r"\d{4}-\d{2}-\d{2}T", started): raise ValueError("Attempt needs actual start date")
    path = pathlib.Path(root) / "attempts" / started[:4] / started[5:7] / (_id(runid) + ".json")
    prior = _load(path) or {}
    _atomic_json(path, dict(prior, **value))


def interrupted_attempts(root: str | pathlib.Path | None) -> list[dict[str, Any]]:
    if root is None: return []
    return [v for path in sorted((pathlib.Path(root) / "attempts").glob("*/*/*.json")) if (v := _load(path)) and v.get("status") in (None, "", "running")]
