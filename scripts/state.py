"""Protected, disposable optimization state; never a source-event ledger."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import sqlite3
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Mapping
from contextlib import contextmanager
from typing import Any

from daily import _LIMIT_REASONS, _material_vocabulary
from metrics import MATERIAL_AXES, METRICS

CHECKPOINT_FIELDS = frozenset((
    "repository_id", "authorization_scope", "membership_key_id", "census_membership",
    "accepted_head", "accepted_tree", "reachable_commits", "census_start", "census_end",
    "next_eligible_date", "pending_flow", "stock_snapshot", "stock_progress", "flow_progress", "stock_history_start",
    "published_commit", "observation_tree", "publication_id",
))
JOURNAL_FIELDS = frozenset(("run_id", "mode", "started_at", "finished_at", "status", "publication_id", "published_commit", "data_date_utc", "limitation_code"))
OBJECT_CONTEXT = "object-generation.json"
MAX_OBJECT_BYTES = 64 * 1024 * 1024
REPO_ID = re.compile(r"[1-9][0-9]{0,20}")
OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
DIGEST = re.compile(r"[0-9a-f]{64}")
DAY_CHANNEL = re.compile(r"(\d{4}-\d{2}-\d{2})/(non_merge|merge_first_parent)")
ETAG = re.compile(r'"[\x21\x23-\x7e]{1,256}"')


def _id(value: str | int) -> str:
    value = str(value)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", value):
        raise ValueError("Unsafe service identity")
    return value


def _repository_id(value: str | int) -> str:
    value = str(value)
    if not REPO_ID.fullmatch(value):
        raise ValueError("Invalid checkpoint repository identity")
    return value


def _day(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Invalid checkpoint date")
    return dt.date.fromisoformat(value).isoformat()


def _digest(value: object) -> bool:
    return isinstance(value, str) and DIGEST.fullmatch(value) is not None


def _count(value: object) -> bool:
    return type(value) is int and 0 <= value < 2**63


def _material_groups(groups: object, family: str) -> None:
    if not isinstance(groups, list) or len(groups) > 100_000:
        raise ValueError("Invalid protected material groups")
    vocabulary = _material_vocabulary()
    reduction = "selection" if family == "stock" else "additive"
    measures = {name for name, metric in METRICS.items()
                if metric.family == family and metric.material and metric.reduction == reduction}
    controls = {METRICS[name].coverage for name in measures}
    seen = set()
    for group in groups:
        if not isinstance(group, (list, tuple)) or len(group) != 3:
            raise ValueError("Invalid material progress group")
        coordinates, amounts, limits = group
        if (not isinstance(coordinates, (list, tuple)) or len(coordinates) != len(MATERIAL_AXES)
                or any(not isinstance(item, str) or item not in vocabulary[axis]
                       for axis, item in zip(MATERIAL_AXES, coordinates))
                or tuple(coordinates) in seen):
            raise ValueError("Invalid material progress coordinates")
        seen.add(tuple(coordinates))
        if (not isinstance(amounts, dict) or not amounts.keys() <= measures
                or any(not isinstance(stats, (list, tuple)) or len(stats) != 3 or not all(map(_count, stats))
                       for stats in amounts.values())
                or not isinstance(limits, dict) or not limits.keys() <= controls
                or any(not isinstance(reason, str) or reason not in _LIMIT_REASONS for reason in limits.values())):
            raise ValueError("Invalid material progress measure")


def _stock_progress(value: object) -> None:
    if (not isinstance(value, dict) or set(value) != {"tree_oid", "fingerprint", "position", "groups"}
            or not isinstance(value["tree_oid"], str) or not OID.fullmatch(value["tree_oid"])
            or not _digest(value["fingerprint"]) or not _count(value["position"]) or value["position"] > 1_000_000):
        raise ValueError("Invalid stock progress")
    _material_groups(value["groups"], "stock")


def _flow_progress(value: object) -> None:
    if not isinstance(value, dict):
        raise ValueError("Invalid flow progress")
    for scope, entry in value.items():
        match = DAY_CHANNEL.fullmatch(scope) if isinstance(scope, str) else None
        if (match is None or not isinstance(entry, dict)
                or set(entry) != {"basis", "fingerprint", "total", "ranges", "groups"}
                or not _digest(entry["basis"]) or not _digest(entry["fingerprint"])
                or not _count(entry["total"]) or not 1 <= entry["total"] <= 100_000
                or not isinstance(entry["ranges"], list) or not 1 <= len(entry["ranges"]) <= entry["total"]):
            raise ValueError("Invalid flow progress scope")
        _day(match[1])
        end = -1
        for pair in entry["ranges"]:
            if (not isinstance(pair, (list, tuple)) or len(pair) != 2 or not all(map(_count, pair))
                    or not end < pair[0] < pair[1] <= entry["total"]):
                raise ValueError("Invalid flow progress ranges")
            end = pair[1]
        _material_groups(entry["groups"], "flow")


def _checkpoint(value: Mapping[str, Any], repoid: str, *, accepted: bool) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) - CHECKPOINT_FIELDS or value.get("repository_id") != repoid:
        raise ValueError("Invalid checkpoint ownership or fields")
    if value.get("publication_id") != _id(value.get("publication_id", "")):
        raise ValueError("Invalid checkpoint publication identity")
    oid_fields = ("accepted_head", "accepted_tree", "published_commit", "observation_tree")
    for field in oid_fields:
        oid = value.get(field)
        if oid is not None and (not isinstance(oid, str) or not OID.fullmatch(oid)):
            raise ValueError("Invalid checkpoint commit or tree")
    if any(accepted != bool(value.get(field)) for field in ("published_commit", "observation_tree")):
        raise ValueError("Invalid checkpoint publication proof")
    for field in ("authorization_scope", "membership_key_id"):
        if field in value and not _digest(value[field]):
            raise ValueError("Invalid checkpoint authorization or membership key")
    if "reachable_commits" in value and not _count(value["reachable_commits"]):
        raise ValueError("Invalid reachable commit count")
    if value.get("accepted_head") and (not value.get("accepted_tree") or not value.get("reachable_commits")):
        raise ValueError("Incomplete checkpoint history pin")
    first, last = value.get("census_start"), value.get("census_end")
    if (first is not None or last is not None) and _day(first) > _day(last):
        raise ValueError("Invalid checkpoint census bounds")
    if value.get("next_eligible_date", "") != "":
        _day(value["next_eligible_date"])
    if value.get("stock_history_start", "") != "":
        _day(value["stock_history_start"])
    membership = value.get("census_membership", {})
    if not isinstance(membership, dict):
        raise ValueError("Invalid checkpoint census membership")
    for scope, entry in membership.items():
        match = DAY_CHANNEL.fullmatch(scope) if isinstance(scope, str) else None
        if (match is None or not isinstance(entry, dict) or set(entry) != {"fingerprint", "basis", "count"}
                or not _digest(entry["fingerprint"]) or not _digest(entry["basis"]) or not _count(entry["count"])):
            raise ValueError("Invalid checkpoint census entry")
        day = _day(match[1])
        if first is not None and not first <= day <= last:
            raise ValueError("Checkpoint membership outside census bounds")
    pending = value.get("pending_flow", {})
    if not isinstance(pending, dict):
        raise ValueError("Invalid pending flow")
    for scope, entry in pending.items():
        match = DAY_CHANNEL.fullmatch(scope) if isinstance(scope, str) else None
        if (match is None or not isinstance(entry, dict)
                or set(entry) != {"since", "runs", "last_attempted", "counted_on"}
                or not _count(entry["runs"])):
            raise ValueError("Invalid pending flow")
        _day(match[1])
        _day(entry["since"])
        if entry["last_attempted"] != "":
            _day(entry["last_attempted"])
        if entry["counted_on"] != "":
            _day(entry["counted_on"])
    if "stock_snapshot" in value:
        snapshot = value["stock_snapshot"]
        if (not isinstance(snapshot, dict) or set(snapshot) != {"day", "tree_oid", "fingerprint"}
                or not isinstance(snapshot["tree_oid"], str)
                or (snapshot["tree_oid"] and not OID.fullmatch(snapshot["tree_oid"]))
                or not _digest(snapshot["fingerprint"])):
            raise ValueError("Invalid stock snapshot binding")
        _day(snapshot["day"])
    if "stock_progress" in value:
        _stock_progress(value["stock_progress"])
    if "flow_progress" in value:
        _flow_progress(value["flow_progress"])
    return value


def _atomic_json(path: pathlib.Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, prefix=".state-", delete=False) as handle:
            name = handle.name
            os.chmod(name, 0o600)
            json.dump(value, handle, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if name and os.path.exists(name):
            os.unlink(name)


def _load(path: pathlib.Path) -> dict[str, Any] | None:
    if path.is_symlink():
        raise ValueError("Symbolic link in protected state")
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle, object_pairs_hook=_unique)
    if not isinstance(value, dict):
        raise ValueError("Invalid protected state shape")
    return value


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("Duplicate protected object member")
    return value


@contextmanager
def reconstruction_lock(workspace: pathlib.Path):
    """Release the workspace lock even when the process is interrupted."""
    path = workspace / "reconstruction.lock"
    if path.is_symlink():
        raise ValueError("Symbolic link in reconstruction workspace")
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise ValueError("Another process is using the reconstruction workspace") from None
        else:
            import fcntl

            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("Another process is using the reconstruction workspace") from None
        yield


class ReconstructionCache:
    """Persist only reusable quantitative summaries and interval checkpoints."""

    def __init__(self, path: pathlib.Path, *, namespace: str = ""):
        path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError("Symbolic link in reconstruction measurement storage")
        self.namespace = namespace
        self.lock = threading.Lock()
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA synchronous=NORMAL")
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS measurement (kind TEXT, identity TEXT, result TEXT, "
            "PRIMARY KEY (kind, identity)) WITHOUT ROWID"
        )

    def _identity(self, parts: tuple) -> str:
        return json.dumps([self.namespace, *parts], separators=(",", ":"), ensure_ascii=True)

    def get(self, kind: str, *parts: object) -> Any:
        with self.lock:
            row = self.connection.execute(
                "SELECT result FROM measurement WHERE kind = ? AND identity = ?",
                (kind, self._identity(parts)),
            ).fetchone()
        return json.loads(row[0]) if row else None

    def put(self, kind: str, parts: tuple, value: Any) -> None:
        with self.lock, self.connection:
            self.connection.execute(
                "INSERT INTO measurement VALUES (?, ?, ?) "
                "ON CONFLICT(kind, identity) DO UPDATE SET result=excluded.result",
                (kind, self._identity(parts), json.dumps(value, separators=(",", ":"), ensure_ascii=True)),
            )

    def __enter__(self) -> ReconstructionCache:
        return self

    def __exit__(self, *exc: object) -> None:
        self.connection.close()


def load_checkpoint(root: str | pathlib.Path | None, repoid: str | int) -> dict[str, Any] | None:
    if root is None:
        return None
    repoid = _repository_id(repoid)
    try:
        value = _load(pathlib.Path(root) / "checkpoints" / (repoid + ".json"))
        return _checkpoint(value, repoid, accepted=True) if value is not None else None
    except (OSError, ValueError, RecursionError):
        return None


def stage_checkpoint(root: str | pathlib.Path | None, repoid: str | int, data: Mapping[str, Any], publication_id: str) -> None:
    """Stage prospective progress; it becomes reusable only after acknowledgment."""
    if root is None:
        return
    repoid = _repository_id(repoid)
    attempt = _id(publication_id)
    value = _checkpoint(dict(data, repository_id=repoid, publication_id=attempt), repoid, accepted=False)
    _atomic_json(pathlib.Path(root) / "pending" / attempt / (repoid + ".json"), value)


def acknowledge_publication(
    root: str | pathlib.Path | None, publication_id: str, published_commit: str, *, observation_tree: str,
    checkpoint_root: str | pathlib.Path | None = None,
) -> int:
    """Caller must first prove the candidate publication is durably remote."""
    if root is None:
        return 0
    if not OID.fullmatch(published_commit) or not OID.fullmatch(observation_tree):
        raise ValueError("Expected publication commit and observation tree IDs")
    directory = pathlib.Path(root) / "pending" / _id(publication_id)
    if not directory.exists():
        return 0
    pending = {}
    for path in sorted(directory.glob("*.json")):
        value = _load(path)
        if value is None or value.get("publication_id") != publication_id:
            raise ValueError("Publication state mismatch")
        repoid = _repository_id(path.stem)
        _checkpoint(value, repoid, accepted=False)
        pending[path] = dict(value, published_commit=published_commit, observation_tree=observation_tree)
    destination = pathlib.Path(checkpoint_root if checkpoint_root is not None else root)
    for path, value in pending.items():
        _atomic_json(destination / "checkpoints" / path.name, value)
    for path in pending:
        path.unlink()
    directory.rmdir()
    return len(pending)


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


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _object_open(
    url: str, token: str, *, data: bytes | None = None, condition: Mapping[str, str] | None = None,
):
    location = urllib.parse.urlsplit(url)
    if (location.scheme != "https" or not location.hostname or location.username is not None
            or location.password is not None or not location.path or location.query or location.fragment
            or not token or any(ord(char) < 33 or ord(char) > 126 for char in token)):
        raise ValueError("Invalid checkpoint object connection")
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json", **(condition or {})}
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method="PUT" if data is not None else "GET")
    deadline = os.environ.get("OBSERVATORY_JOB_DEADLINE_UNIX")
    timeout = min(45, float(deadline) - time.time()) if deadline else 45
    if timeout <= 0:
        raise TimeoutError("Checkpoint object deadline expired")
    return urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout)


def restore_object(root: pathlib.Path, url: str, token: str) -> str:
    """Restore one authorized object and retain its conditional-write generation."""
    if not url and not token:
        return "cold_unconfigured"
    if (root / OBJECT_CONTEXT).exists() or any((root / "checkpoints").glob("*.json")):
        raise ValueError("Checkpoint object restore requires a fresh directory")
    object_id = hashlib.sha256(url.encode("utf-8")).hexdigest()
    try:
        with _object_open(url, token) as response:
            if response.status != 200:
                raise ValueError("Unexpected checkpoint object response")
            etag = response.headers.get("ETag", "")
            data = response.read(MAX_OBJECT_BYTES + 1)
        if not ETAG.fullmatch(etag):
            raise ValueError("Invalid checkpoint object generation")
    except urllib.error.HTTPError as error:
        try:
            if error.code == 404:
                _atomic_json(root / OBJECT_CONTEXT, {"etag": "", "object_id": object_id})
                return "cold_missing"
            return "cold_unavailable"
        finally:
            error.close()
    except (OSError, ValueError):
        return "cold_unavailable"

    try:
        if len(data) > MAX_OBJECT_BYTES:
            raise ValueError("Checkpoint object size limit")
        document = json.loads(data, object_pairs_hook=_unique)
        if (not isinstance(document, dict) or set(document) != {"checkpoints"}
                or not isinstance(document["checkpoints"], dict)):
            raise ValueError("Invalid checkpoint object contract")
        accepted = document["checkpoints"]
        for repoid, value in accepted.items():
            _checkpoint(value, _repository_id(repoid), accepted=True)
    except (ValueError, RecursionError):
        accepted = {}
        result = "cold_invalid"
    else:
        result = "restored" if accepted else "cold_empty"
    for repoid, value in accepted.items():
        _atomic_json(root / "checkpoints" / (repoid + ".json"), value)
    _atomic_json(root / OBJECT_CONTEXT, {"etag": etag, "object_id": object_id})
    return result


def save_object(root: pathlib.Path, url: str, token: str) -> str:
    """Write validated, remotely acknowledged state against the restored generation."""
    if not url and not token:
        return "unconfigured"
    context = _load(root / OBJECT_CONTEXT)
    if context is None:
        return "skipped_unavailable"
    etag = context.get("etag")
    if (set(context) != {"etag", "object_id"} or context["object_id"] != hashlib.sha256(url.encode("utf-8")).hexdigest()
            or not isinstance(etag, str) or (etag and not ETAG.fullmatch(etag))):
        raise ValueError("Invalid checkpoint object generation")
    accepted = {path.stem: value for path in sorted((root / "checkpoints").glob("*.json"))
                if (value := load_checkpoint(root, path.stem)) is not None}
    if not accepted:
        return "unchanged"
    document = {"checkpoints": accepted}
    data = (json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")
    if len(data) > MAX_OBJECT_BYTES:
        return "size_limit"
    condition = {"If-Match": etag} if etag else {"If-None-Match": "*"}
    try:
        with _object_open(url, token, data=data, condition=condition) as response:
            if response.status not in (200, 201, 204):
                return "failed"
    except urllib.error.HTTPError as error:
        try:
            return "conflict" if error.code in (409, 412) else "failed"
        finally:
            error.close()
    except (OSError, ValueError):
        return "failed"
    (root / OBJECT_CONTEXT).unlink()
    return "saved"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("restore", "save"))
    parser.add_argument("--root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_CHECKPOINT_ROOT"), required=False)
    args = parser.parse_args(argv)
    if args.root is None:
        parser.error("A protected checkpoint root is required")
    root = args.root.resolve()
    if root.is_relative_to(pathlib.Path.cwd()) or args.root.is_symlink():
        parser.error("Checkpoint root must be protected outside the checkout")
    url = os.environ.get("OBSERVATORY_CHECKPOINT_URL", "")
    token = os.environ.get("OBSERVATORY_CHECKPOINT_TOKEN", "")
    run = restore_object if args.command == "restore" else save_object
    try:
        result = run(root, url, token)
    except (OSError, ValueError):
        result = "cold_unavailable" if args.command == "restore" else "failed"
    key = "checkpoint_restore" if args.command == "restore" else "checkpoint_save"
    if output := os.environ.get("GITHUB_OUTPUT"):
        with pathlib.Path(output).open("a", encoding="utf-8") as handle:
            handle.write(f"{key}={result}\n")
    print(f"{key}={result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
