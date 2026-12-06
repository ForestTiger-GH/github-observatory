"""Measure pinned Git materials without publishing path or object evidence."""
from __future__ import annotations

import base64
import codecs
import datetime as dt
import hashlib
import os
import pathlib
import re
import io
import tempfile
import time
from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from typing import Any, BinaryIO

from classification import CONTROL_CHARACTERS, DIMENSIONS, ENCODING_MARKS, load_rules, measured_content_kind, text_encoding
from github_api import GitHubAPIError
from native_work import FETCH_SECONDS, GIB, MIB, OID, check_disk, git_process, isolated_env


CHANNELS = ("non_merge", "merge_first_parent")
OPERATIONS = {
    "A": "files_added", "M": "files_modified", "D": "files_deleted",
    "R": "files_renamed", "C": "files_copied", "T": "files_type_changed",
}
FLOW_TEXT = {
    "before": ("lines_deleted", "characters_deleted", "text_bytes_deleted"),
    "after": ("lines_added", "characters_added", "text_bytes_added"),
}
FLOW_BYTES = {"before": "file_bytes_before", "after": "file_bytes_after"}
FLOW_TEXT_COVERAGE = {"before": "coverage.flow_text_removed", "after": "coverage.flow_text_inserted"}
FLOW_BYTE_COVERAGE = {"before": "coverage.flow_before", "after": "coverage.flow_after"}
STOCK_TEXT = ("text_lines_present", "text_characters_present")
STOCK_LFS = "lfs_declared_payload_bytes_present"
FILE_MODES = {"100644", "100755", "120000"}
LFS_MAX_BYTES = 1024
MAX_BLOB_BYTES = 100 * MIB
MAX_REPO_BLOB_BYTES = GIB
MAX_REPO_BLOBS = 100_000
STREAM_BLOCK = MIB
_IMPLEMENTATION_FINGERPRINT = hashlib.sha256(
    pathlib.Path(__file__).read_bytes() + pathlib.Path(__file__).with_name("classification.py").read_bytes(),
).hexdigest()


def _cache_fingerprint(context: dict, *settings: int | bool) -> str:
    classifier = context.get("classifier") or load_rules()
    inputs = (_IMPLEMENTATION_FINGERPRINT, classifier.fingerprint, *settings)
    return hashlib.sha256(repr(inputs).encode("ascii")).hexdigest()


def stock_fingerprint(context: dict) -> str:
    """Bind private stock reuse to its effective measurement inputs."""
    return _cache_fingerprint(context, context.get("max_content_bytes", MAX_BLOB_BYTES),
                              context.get("measure_text", True), context.get("inspect_lfs", False))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _repo_parts(repo: Any) -> tuple[str, str]:
    def field(name: str) -> Any:
        return repo.get(name) if isinstance(repo, dict) else getattr(repo, name, None)

    full_name = field("full_name") or field("repository_full_name")
    return str(field("id") or field("repository_id")), str(full_name)


def _deadline(context: dict) -> float:
    return min(context.get("deadline", float("inf")), time.monotonic() + context.get("max_native_seconds", FETCH_SECONDS))


@dataclass(frozen=True)
class TreeResult:
    entries: tuple[dict, ...]
    complete: bool
    limitation_code: str = ""


def _validate_tree(data: Any, oid: str, *, recursive: bool) -> None:
    if (not isinstance(data, dict) or data.get("sha") != oid or not isinstance(data.get("tree"), list)
            or not isinstance(data.get("truncated"), bool)):
        raise GitHubAPIError(None, "invalid_payload")
    seen = set()
    for entry in data["tree"]:
        path = entry.get("path") if isinstance(entry, dict) else None
        if not isinstance(path, str) or "\0" in path or path in seen:
            raise GitHubAPIError(None, "invalid_payload")
        if any(part in ("", ".", "..") for part in path.split("/")) or (not recursive and "/" in path):
            raise GitHubAPIError(None, "invalid_payload")
        modes = {"blob": FILE_MODES, "tree": {"040000"}, "commit": {"160000"}}
        if entry.get("mode") not in modes.get(entry.get("type"), ()) or not isinstance(entry.get("sha"), str) or not entry["sha"]:
            raise GitHubAPIError(None, "invalid_payload")
        size = entry.get("size")
        if size is not None and (type(size) is not int or size < 0):
            raise GitHubAPIError(None, "invalid_payload")
        seen.add(path)


def read_complete_tree(client: Any, repo: Any, oid: str | None, *, max_entries: int = 1_000_000) -> TreeResult:
    """Read the pinned tree, expanding truncated responses by immutable subtrees."""
    if oid is None:
        return TreeResult((), True)
    _, full_name = _repo_parts(repo)
    base = f"/repos/{full_name}/git/trees/"
    data = client.get(base + oid, {"recursive": "1"}).data
    _validate_tree(data, oid, recursive=True)
    if not data["truncated"]:
        entries = data["tree"]
        complete = len(entries) <= max_entries
        return TreeResult(tuple(entries[:max_entries]), complete, "" if complete else "tree_truncated")
    result: list[dict] = []
    queue = [("", oid)]
    cache: dict[str, dict] = {}
    while queue:
        prefix, tree_oid = queue.pop()
        if tree_oid not in cache:
            try:
                subtree = client.get(base + tree_oid).data
                _validate_tree(subtree, tree_oid, recursive=False)
            except GitHubAPIError as error:
                return TreeResult(tuple(result), False, _source_reason(error, "tree_truncated"))
            cache[tree_oid] = subtree
        subtree = cache[tree_oid]
        if subtree["truncated"]:
            return TreeResult(tuple(result), False, "tree_truncated")
        for entry in subtree["tree"]:
            if len(result) >= max_entries:
                return TreeResult(tuple(result), False, "tree_truncated")
            path = prefix + entry["path"]
            result.append({**entry, "path": path})
            if entry["type"] == "tree":
                queue.append((path + "/", entry["sha"]))
    return TreeResult(tuple(result), True)


def _source_reason(error: GitHubAPIError, fallback: str) -> str:
    if error.code == "rate_limited":
        return "source_rate_limited"
    if error.code == "invalid_payload":
        return "source_invalid"
    if error.status in (401, 403, 404):
        return "source_permission"
    return "run_budget" if error.code in {"budget_exhausted", "deadline_exhausted"} else fallback


def _stock_tree(client: Any, repo: Any, head_oid: str | None, context: dict) -> TreeResult:
    tree_oid = context.get("head_tree_oid")
    _, full_name = _repo_parts(repo)
    try:
        if head_oid is not None and tree_oid is None:
            data = client.get(f"/repos/{full_name}/git/commits/{head_oid}").data
            tree = data.get("tree") if isinstance(data, dict) else None
            if (not isinstance(tree, dict) or data.get("sha") != head_oid
                    or not isinstance(tree.get("sha"), str) or not tree["sha"]):
                raise GitHubAPIError(None, "invalid_payload")
            tree_oid = tree["sha"]
        cache = context.setdefault("tree_cache", {})
        if tree_oid in cache:
            return cache[tree_oid]
        limit = context.get("max_tree_entries", 1_000_000)
        if tree_oid and context.get("native_stock"):
            try:
                result = _native_tree(_open_git(repo, context, head_oid), tree_oid, limit)
            except (RuntimeError, ValueError):
                if client is None:
                    return TreeResult((), False, "tree_truncated")
                result = read_complete_tree(client, repo, tree_oid, max_entries=limit)
        else:
            result = read_complete_tree(client, repo, tree_oid, max_entries=limit)
        if result.complete:
            cache.clear()
            cache[tree_oid] = result
        return result
    except GitHubAPIError as error:
        return TreeResult((), False, _source_reason(error, "tree_truncated"))


def _native_tree(objects: GitObjects, oid: str, limit: int) -> TreeResult:
    if not OID.fullmatch(oid):
        raise ValueError("Invalid native tree identity")
    output = objects.run(["ls-tree", "-r", "-t", "-z", "--full-tree", oid, "--"])
    records = output.split(b"\0")
    if records.pop():
        raise ValueError("Invalid native tree structure")
    entries = []
    expected_type = {**dict.fromkeys(FILE_MODES, "blob"), "040000": "tree", "160000": "commit"}
    for record in records[:limit]:
        header, path = record.split(b"\t", 1)
        mode, kind, object_id = header.decode("ascii").split()
        if expected_type.get(mode) != kind or not OID.fullmatch(object_id) or not path:
            raise ValueError("Invalid native tree entry")
        entries.append({"mode": mode, "type": kind, "sha": object_id,
                        "path": path.decode("utf-8", "surrogateescape")})
    complete = len(records) <= limit
    return TreeResult(tuple(entries), complete, "" if complete else "tree_truncated")


def _size(entry: dict) -> int | None:
    size = entry.get("size")
    return size if type(size) is int and size >= 0 else None


def _git_kind(entry: dict) -> str:
    if entry["mode"] == "160000":
        return "gitlink"
    return "symlink" if entry["mode"] == "120000" else "file"


@dataclass
class Measure:
    """Admitted subtotal and independently known work coverage."""

    value: int = 0
    observed: int = 0
    missing: int = 0

    def add(self, amount: int) -> None:
        self.value += amount
        self.observed += 1

    def omit(self) -> None:
        self.missing += 1

    def status(self, closed: bool, *, empty: bool = False) -> str:
        if self.observed:
            return "complete" if closed and not self.missing else "partial"
        if self.missing:
            return "partial" if closed else "unavailable"
        if closed:
            return "complete" if empty else "not_applicable"
        return "unavailable"

    def quantity(self, closed: bool, *, empty: bool = False) -> int | str:
        return self.value if self.observed or closed and not self.missing and empty else ""

    def coverage(self, closed: bool, *, empty: bool = False) -> dict:
        status = self.status(closed, empty=empty)
        return {
            "status": status,
            "value": self.observed if status == "complete" or self.observed else "",
        }


def _amounts(group: dict, metrics: dict[str, Measure], closed: bool, *, empty: bool = False) -> dict:
    result = {**group, "statuses": {}}
    for metric, measure in metrics.items():
        value = measure.quantity(closed, empty=empty)
        if value != "":
            result[metric] = value
            result["statuses"][metric] = measure.status(closed, empty=empty)
    return result


@dataclass(frozen=True)
class BlobReading:
    """Whole-blob observations from verified input bytes."""

    kind: str
    size: int
    lines: int
    characters: int
    encoding: str
    lfs_bytes: int
    path: pathlib.Path | None = None
    oid: str = ""

    @property
    def text_amounts(self) -> tuple[int, int, int]:
        return self.lines, self.characters, self.size


def _inspect_blob(source: BinaryIO, size: int, path: pathlib.Path | None = None, *,
                  default_encoding: str = "utf-8") -> BlobReading:
    prefix_limit = LFS_MAX_BYTES if size < LFS_MAX_BYTES else 256
    prefix = source.read(min(size, prefix_limit))
    if len(prefix) != min(size, prefix_limit):
        raise ValueError("invalid_native_blob")
    encoding = text_encoding(prefix, default_encoding)
    decoder = codecs.getincrementaldecoder(encoding)("strict")
    valid = True
    has_nul = last_lf = False
    characters = lines = controls = 0

    def feed(sink: BinaryIO | None) -> None:
        nonlocal valid, has_nul, last_lf, characters, lines, controls
        remaining = size
        chunk = prefix
        while True:
            if sink is not None:
                sink.write(chunk)
            remaining -= len(chunk)
            if encoding in ("utf-8", "cp1251") and b"\0" in chunk:
                has_nul = True
            if valid:
                try:
                    decoded = decoder.decode(chunk, final=remaining == 0)
                    if decoded:
                        last_lf = decoded.endswith("\n")
                        has_nul = has_nul or "\0" in decoded
                        lines += decoded.count("\n")
                    characters += len(decoded)
                    if not decoded.isprintable():
                        controls += sum(1 for _ in CONTROL_CHARACTERS.finditer(decoded))
                except UnicodeDecodeError:
                    valid = False
            if not remaining:
                break
            chunk = source.read(min(remaining, STREAM_BLOCK))
            if not chunk:
                raise ValueError("invalid_native_blob")

    if path is None:
        feed(None)
    else:
        with path.open("wb") as sink:
            feed(sink)
    classification_points = characters - int(any(prefix.startswith(mark) for mark, _ in ENCODING_MARKS))
    kind = measured_content_kind(prefix, has_nul and (valid or encoding in ("utf-8", "cp1251")),
                                 valid, classification_points, controls)
    if path is not None and kind != "text":
        path.unlink()
        path = None
    return BlobReading(kind, size, lines + int(characters > 0 and not last_lf), characters, encoding,
                       _lfs_size(prefix) or 0 if size < LFS_MAX_BYTES else 0, path)


class GitObjects:
    """Run bounded, read-only Git operations against a pinned temporary repository."""

    def __init__(self, path: pathlib.Path, context: dict):
        self.path = path
        self.deadline = _deadline(context)
        self.promisor = context.get("native_promisor", False)
        base_env = context.get("native_env") or os.environ
        self.env = isolated_env(base_env)
        if "GIT_ASKPASS" in base_env:
            self.env["GIT_ASKPASS"] = base_env["GIT_ASKPASS"]
        self.disk = path if self.promisor and context.get("git_repository") is None else None
        self.disk_limits = context.get("native_disk_limits")
        self.stop = context.get("native_stop")
        if self.disk_limits is not None:
            self.disk = context.get("native_disk_root", path)
        self.base = ["git", "-c", f"core.hooksPath={os.devnull}", "-c", f"core.attributesFile={os.devnull}",
                     "-c", "protocol.allow=never", "-c", "protocol.https.allow=always",
                     "-c", "credential.helper=", "-C", str(path)]

    def run(self, args: list[str], input_data: bytes | None = None, *, seconds: int = 60,
            verify_comparison: bool = False) -> bytes:
        deadline = min(self.deadline, time.monotonic() + seconds)
        try:
            with git_process(self.base + args, env=self.env, deadline=deadline, input_data=input_data,
                             disk=self.disk, disk_limits=self.disk_limits, stop=self.stop) as (process, errors):
                data = process.stdout.read(128 * MIB + 1)
                if len(data) > 128 * MIB:
                    raise RuntimeError("run_budget")
                if process.wait():
                    raise RuntimeError("native_git_failed")
                if verify_comparison:
                    errors.seek(0)
                    if errors.read(65536):
                        raise RuntimeError("graph_incomplete")
        except OSError:
            raise RuntimeError("disk_budget") from None
        return data

    def sizes(self, oids: Iterable[str]) -> dict[str, int]:
        requested = set(oids)
        if not requested:
            return {}
        data = self.run(["cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)"],
                        ("\n".join(sorted(requested)) + "\n").encode())
        sizes = {}
        for line in data.splitlines():
            columns = line.split()
            if len(columns) == 3 and columns[1] == b"blob" and columns[2].isdigit():
                oid = columns[0].decode("ascii")
                if oid in requested:
                    sizes[oid] = int(columns[2])
        return sizes

    def acquire_sizes(self, oids: Iterable[str], sizes: dict[str, int]) -> None:
        """Complete missing size metadata from individually pinned promisor objects."""
        wanted = sorted({oid for oid in oids if OID.fullmatch(oid)})
        for offset in range(0, len(wanted), 64):
            batch = wanted[offset:offset + 64]
            self.fetch_blobs(batch)
            sizes.update(self.sizes(batch))

    def fetch_blobs(self, oids: list[str]) -> None:
        # A partial clone may advertise commits whose reachable blobs it does not hold.
        self.run(["fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--refetch", "--no-filter", "origin", *oids],
                 seconds=FETCH_SECONDS)

    def read_blobs(self, requested: dict[str, int], storage: pathlib.Path | None, stats: dict,
                   encoding: str = "utf-8", saved: Callable[[str, BlobReading], None] | None = None
                   ) -> tuple[dict[str, BlobReading], dict[str, str]]:
        result, limitations = {}, {}
        args = ["cat-file", "--batch"]
        for batch in _blob_batches(requested):
            received = {}
            try:
                if self.promisor:
                    local = self.sizes(batch)
                    missing = [oid for oid in batch if oid not in local]
                    if missing:
                        self.fetch_blobs(missing)
                if storage is not None:
                    check_disk(self.disk or storage, incoming=sum(requested[oid] for oid in batch), limits=self.disk_limits)
                with git_process(self.base + args, env=self.env, deadline=self.deadline,
                                 disk=self.disk, disk_limits=self.disk_limits, stop=self.stop,
                                 input_data=("\n".join(batch) + "\n").encode()) as (process, _):
                    source = process.stdout
                    for oid in batch:
                        header = source.readline(256).split()
                        if header == [oid.encode(), b"missing"]:
                            limitations[oid] = "blob_fetch_failed"
                            continue
                        if header != [oid.encode(), b"blob", str(requested[oid]).encode()]:
                            raise ValueError("invalid_native_blob")
                        path = storage / f"{oid}-{encoding}" if storage is not None else None
                        reading = _inspect_blob(source, requested[oid], path, default_encoding=encoding)
                        stats["native_blob_bytes"] = stats.get("native_blob_bytes", 0) + reading.size
                        stats["native_blob_objects"] = stats.get("native_blob_objects", 0) + 1
                        if source.read(1) != b"\n":
                            raise ValueError("invalid_native_blob")
                        received[oid] = replace(reading, oid=oid)
                    if source.read(1) or process.wait():
                        raise ValueError("invalid_native_blob")
                result.update(received)
            except (RuntimeError, ValueError, OSError) as exc:
                reason = "disk_budget" if isinstance(exc, OSError) else _native_reason(exc, "blob_fetch_failed")
                if reason in {"run_budget", "disk_budget"}:
                    result.update(received)
                    if saved is not None:
                        for oid, reading in received.items():
                            saved(oid, reading)
                    for oid in requested:
                        if oid not in result:
                            limitations.setdefault(oid, reason)
                    break
                limitations.update({oid: reason for oid in batch})
            if saved is not None:
                for oid in received.keys() & result.keys():
                    saved(oid, received[oid])
        return result, limitations

    def materialize_blob(self, reading: BlobReading, destination: pathlib.Path, deadline: float) -> None:
        """Spool a known blob for a new comparison without redoing its metrics."""
        if not OID.fullmatch(reading.oid):
            raise RuntimeError("blob_fetch_failed")
        check_disk(self.disk or destination.parent, incoming=reading.size, limits=self.disk_limits)
        with git_process(self.base + ["cat-file", "blob", reading.oid], env=self.env,
                         deadline=min(self.deadline, deadline), disk=self.disk, disk_limits=self.disk_limits,
                         timeout_code="text_diff_timeout", stop=self.stop) as (process, _):
            remaining = reading.size
            with destination.open("wb") as target:
                while remaining:
                    block = process.stdout.read(min(remaining, STREAM_BLOCK))
                    if not block:
                        raise RuntimeError("blob_fetch_failed")
                    target.write(block)
                    remaining -= len(block)
            if process.stdout.read(1) or process.wait():
                raise RuntimeError("blob_fetch_failed")


def _native_reason(error: Exception, fallback: str) -> str:
    code = str(error)
    return code if code in {
        "run_budget", "disk_budget", "graph_incomplete", "blob_size_limit", "text_diff_timeout", "text_memory_limit",
    } else fallback


def _blob_batches(requested: dict[str, int]) -> Iterable[list[str]]:
    batch, size = [], 0
    for oid, amount in requested.items():
        if batch and (len(batch) == 64 or size + amount > 32 * MIB):
            yield batch
            batch, size = [], 0
        batch.append(oid)
        size += amount
    if batch:
        yield batch


def _open_git(repo: Any, context: dict, head_oid: str | None) -> GitObjects:
    path = context.get("git_repository")
    if path is None:
        factory = context.get("native_factory")
        if factory is None or head_oid is None:
            raise RuntimeError("native_unavailable")
        path = factory(repo, head_oid)
    return GitObjects(pathlib.Path(path), context)


def _remote_blob_sizes(client: Any, repo: Any, oids: Iterable[str]) -> dict[str, int]:
    requested = sorted(set(oids))
    repository_id, full_name = _repo_parts(repo)
    if not requested or client is None or getattr(client, "token", None) == "":
        return {}
    owner, name = full_name.split("/", 1)
    sizes = {}
    for position in range(0, len(requested), 50):
        batch = requested[position:position + 50]
        object_keys = {f"o{i}": oid for i, oid in enumerate(batch)}
        declarations = ["$owner:String!", "$name:String!", *(f"${key}:GitObjectID!" for key in object_keys)]
        selection = " ".join(f"{key}:object(oid:${key}){{...on Blob{{oid byteSize}}}}" for key in object_keys)
        query = "query(" + ",".join(declarations) + "){repository(owner:$owner,name:$name){databaseId " + selection + "}}"
        try:
            data = client.graphql(query, {"owner": owner, "name": name, **object_keys}).get("repository")
        except GitHubAPIError as error:
            if error.code in ("budget_exhausted", "deadline_exhausted", "rate_limited"):
                break
            continue
        if not isinstance(data, dict) or str(data.get("databaseId", "")) != repository_id:
            continue
        for key, oid in object_keys.items():
            entry = data.get(key)
            if isinstance(entry, dict) and entry.get("oid") == oid and type(entry.get("byteSize")) is int and entry["byteSize"] >= 0:
                sizes[oid] = entry["byteSize"]
    return sizes


def _http_blob(client: Any, repo: Any, oid: str, size: int) -> tuple[bytes | None, str]:
    _, full_name = _repo_parts(repo)
    try:
        blob = client.get(f"/repos/{full_name}/git/blobs/{oid}").data
        if (not isinstance(blob, dict) or blob.get("sha") != oid or blob.get("size") != size
                or blob.get("encoding") != "base64" or not isinstance(blob.get("content"), str)):
            return None, "blob_fetch_failed"
        contents = base64.b64decode("".join(blob["content"].splitlines()), validate=True)
        return (contents, "") if len(contents) == size else (None, "blob_fetch_failed")
    except GitHubAPIError as error:
        return None, _source_reason(error, "blob_fetch_failed")
    except ValueError:
        return None, "blob_fetch_failed"


def _blob_key(entry: dict, classifier: Any, repository_id: str) -> tuple[str, str]:
    return entry["sha"], classifier.encoding(entry["path"], repository_id)


def _contents(client: Any, repo: Any, objects: GitObjects | None, entries: Iterable[dict], context: dict,
              storage: pathlib.Path | None = None) -> tuple[dict[tuple[str, str], BlobReading], dict[tuple[str, str], str]]:
    budget = context.setdefault("blob_budget", {"used": 0, "objects": 0})
    maximum = context.get("max_content_bytes", MAX_BLOB_BYTES)
    total = context.get("max_total_content_bytes", MAX_REPO_BLOB_BYTES)
    max_objects = context.get("max_content_objects", MAX_REPO_BLOBS)
    stats = context.setdefault("native_stats", {})
    requested, limitations = {}, {}
    selected_bytes = 0
    cached = context.get("stock_blob_cache") if storage is None else None
    persistent = context.get("measurement_cache")
    classifier = context.get("classifier") or load_rules()
    repository_id, _ = _repo_parts(repo)
    reused: dict[tuple[str, str], BlobReading] = {}

    def save(oid: str, encoding: str, reading: BlobReading) -> None:
        persistent.put("blob", (repository_id, oid, encoding, _IMPLEMENTATION_FINGERPRINT), [
            reading.kind, reading.size, reading.lines, reading.characters, reading.encoding, reading.lfs_bytes,
        ])

    for entry in entries:
        key, size = _blob_key(entry, classifier, repository_id), _size(entry)
        oid, encoding = key
        if key in requested or key in reused or key in limitations:
            continue
        if cached is not None and key in cached:
            reused[key] = cached[key]
            continue
        if persistent is not None:
            previous = persistent.get("blob", repository_id, oid, encoding, _IMPLEMENTATION_FINGERPRINT)
            if previous is not None and previous[1] == size:
                reused[key] = BlobReading(*previous, oid=oid)
                continue
        if size is None:
            limitations[key] = "blob_fetch_failed"
        elif size > maximum:
            limitations[key] = "blob_size_limit"
        elif budget["used"] + selected_bytes + size > total or budget.get("objects", 0) + len(requested) >= max_objects:
            limitations[key] = "run_budget"
        else:
            requested[key] = size
            selected_bytes += size
    fetched = {}
    if objects is not None:
        by_encoding = defaultdict(dict)
        for (oid, encoding), size in requested.items():
            if OID.fullmatch(oid):
                by_encoding[encoding][oid] = size
        for encoding, objects_in_encoding in by_encoding.items():
            callback = (lambda oid, reading: save(oid, encoding, reading)) if persistent is not None else None
            read, native_limits = objects.read_blobs(objects_in_encoding, storage, stats, encoding, callback)
            fetched.update({(oid, encoding): reading for oid, reading in read.items()})
            limitations.update({(oid, encoding): reason for oid, reason in native_limits.items()})
    if client is not None:
        http_cap = context.get("max_http_content_objects", 500)
        fallback = [key for key, size in requested.items() if key not in fetched and size <= 9 * MIB][:http_cap]
        for index, key in enumerate(fallback):
            oid, encoding = key
            if time.monotonic() >= context.get("deadline", float("inf")):
                limitations.update({remaining: "run_budget" for remaining in fallback[index:]})
                break
            if limitations.get(key) in {"run_budget", "disk_budget"}:
                continue
            content, reason = _http_blob(client, repo, oid, requested[key])
            if content is None:
                limitations[key] = reason
            else:
                path = storage / f"{oid}-{encoding}" if storage is not None and OID.fullmatch(oid) else None
                try:
                    if path is not None:
                        check_disk(objects.disk if objects and objects.disk is not None else storage,
                                   incoming=len(content), limits=context.get("native_disk_limits"))
                    reading = _inspect_blob(io.BytesIO(content), len(content), path, default_encoding=encoding)
                    fetched[key] = replace(reading, oid=oid)
                except (OSError, RuntimeError):
                    limitations[key] = "disk_budget"
                else:
                    if persistent is not None:
                        save(oid, encoding, reading)
    budget["used"] += sum(reading.size for reading in fetched.values())
    budget["objects"] = budget.get("objects", 0) + len(fetched)
    if cached is not None:
        cached.update(fetched)
    return {**reused, **fetched}, {
        **{key: limitations.get(key, "blob_fetch_failed") for key in requested if key not in fetched},
        **{key: reason for key, reason in limitations.items() if key not in fetched},
    }


def _lfs_size(content: bytes) -> int | None:
    if len(content) >= LFS_MAX_BYTES or not content.endswith(b"\n") or b"\r" in content or b"\x00" in content:
        return None
    if not content.startswith(b"version https://git-lfs.github.com/spec/v1\n"):
        return None
    fields = {b"version": b"https://git-lfs.github.com/spec/v1"}
    priorities = set()
    for line in content[:-1].split(b"\n")[1:]:
        key, separator, value = line.partition(b" ")
        if not separator or not value or value.startswith(b" ") or key in fields or not re.fullmatch(rb"[a-z0-9.-]+", key):
            return None
        if key.startswith(b"ext-"):
            extension = re.fullmatch(rb"ext-([0-9]+)-[a-z0-9.-]+", key)
            if not extension or not re.fullmatch(rb"sha256:[0-9a-f]{64}", value):
                return None
            priority = int(extension.group(1))
            if priority in priorities:
                return None
            priorities.add(priority)
        fields[key] = value
    size = fields.get(b"size", b"")
    if not re.fullmatch(rb"(0|[1-9][0-9]{0,18})", size) or not re.fullmatch(rb"sha256:[0-9a-f]{64}", fields.get(b"oid", b"")):
        return None
    amount = int(size)
    return amount if amount <= 2**63 - 1 else None

STOCK_CONTROLS = {
    "files_present": "coverage.stock_files_detail",
    "file_bytes_present": "coverage.stock_bytes",
    "text_lines_present": "coverage.stock_text",
    "text_characters_present": "coverage.stock_text",
    STOCK_LFS: "coverage.stock_lfs",
}
RETRYABLE_BLOB_LIMITS = {"run_budget", "blob_fetch_failed", "disk_budget", "source_rate_limited", "source_permission"}


def _record_limitation(limits: dict, control: str, reason: str) -> None:
    # A missing input anywhere in the control still requires another measurement.
    if limits.get(control) in (None, "unsupported_encoding"):
        limits[control] = reason


def _restore_groups(encoded: list) -> tuple[dict, dict]:
    groups, limits = {}, {}
    for coordinates, metrics, coverage_limits in encoded:
        units = defaultdict(Measure, {metric: Measure(*values) for metric, values in metrics.items()})
        groups[tuple(coordinates)] = (dict(zip(DIMENSIONS, coordinates, strict=True)), units)
        limits.update(coverage_limits)
    return groups, limits


def _encode_groups(groups: dict, limits: dict) -> list:
    encoded = [[list(coordinates),
                {metric: [measure.value, measure.observed, measure.missing] for metric, measure in units.items()},
                {}]
               for coordinates, (_, units) in sorted(groups.items())]
    if encoded:
        encoded[0][2] = dict(limits)
    return encoded


def _sum_units(destination: dict, source: dict) -> None:
    for metric, measure in source.items():
        total = destination[metric]
        total.value += measure.value
        total.observed += measure.observed
        total.missing += measure.missing


def _sum_groups(destination: dict, source: dict) -> None:
    for key, (dimensions, units) in source.items():
        _, current = destination.setdefault(key, (dimensions, defaultdict(Measure)))
        _sum_units(current, units)


def _stock_prefix(context: dict, tree: TreeResult, length: int) -> tuple[dict, str, int, dict, dict]:
    progress = context.get("stock_progress")
    tree_oid = context.get("head_tree_oid")
    if not isinstance(progress, dict) or not tree.complete or not tree_oid or not OID.fullmatch(tree_oid):
        return {}, "", 0, {}, {}
    fingerprint = stock_fingerprint(context)
    position, groups, limits = 0, {}, {}
    if (progress.get("tree_oid") == tree_oid and progress.get("fingerprint") == fingerprint
            and 0 <= progress.get("position", -1) < length):
        position = progress["position"]
        groups, limits = _restore_groups(progress["groups"])
    return progress, fingerprint, position, groups, limits


def _save_stock_prefix(progress: dict, fingerprint: str, tree_oid: str, position: int,
                       groups: dict, limits: dict) -> None:
    progress.clear()
    progress.update(tree_oid=tree_oid, fingerprint=fingerprint, position=position, groups=_encode_groups(groups, limits))


def _classify(classifier: Any, entry: dict, repository_id: str, reading: BlobReading | None) -> dict:
    kind = _git_kind(entry)
    return classifier.classify(entry["path"], repository_id, git_entry_kind=kind,
                               inspected_kind=reading.kind if reading is not None else None)


def collect_stock(client: Any, repo: Any, head_oid: str | None, context: dict) -> tuple[dict, list[dict]]:
    """Measure pinned structure and text independently, retaining a resumable aggregate prefix."""
    observed_at = context.get("head_observed_at") or context.get("head_observed_from") or now()
    classifier = context.get("classifier") or load_rules()
    repository_id, _ = _repo_parts(repo)
    tree_oid = context.get("head_tree_oid")
    cache = context.get("measurement_cache")
    cache_key = None
    if cache is not None and tree_oid and OID.fullmatch(tree_oid):
        cache_key = repository_id, tree_oid, _cache_fingerprint(
            context, context.get("measure_text", True), context.get("inspect_lfs", False),
        )
    if cache is not None and cache_key is not None:
        cached = cache.get("tree", *cache_key)
        if cached is not None:
            fields, details = cached
            return {**fields, "observed_at": observed_at}, details
    tree = _stock_tree(client, repo, head_oid, context)
    measure_text = context.get("measure_text", True)
    inspect_lfs = context.get("inspect_lfs", False)
    blobs = sorted((entry.copy() for entry in tree.entries if entry["type"] == "blob"), key=lambda entry: entry["path"])
    sizes = context.setdefault("blob_sizes", {})
    need_size = {entry["sha"] for entry in blobs if _size(entry) is None and entry["sha"] not in sizes}
    native = None
    if need_size and context.get("native_stock"):
        try:
            native = _open_git(repo, context, head_oid)
            sizes.update(native.sizes(need_size))
        except RuntimeError:
            pass
    sizes.update(_remote_blob_sizes(client, repo, need_size - sizes.keys()))
    size_limit = ""
    if native is not None and native.promisor and native.disk_limits is not None:
        try:
            native.acquire_sizes(need_size - sizes.keys(), sizes)
        except RuntimeError as error:
            size_limit = _native_reason(error, "blob_fetch_failed")
    for entry in blobs:
        if _size(entry) is None and entry["sha"] in sizes:
            entry["size"] = sizes[entry["sha"]]
        elif _size(entry) is not None:
            sizes[entry["sha"]] = entry["size"]
    progress, fingerprint, position, groups, limitations = (
        _stock_prefix(context, tree, len(blobs)) if measure_text else ({}, "", 0, {}, {})
    )
    candidates = [entry for entry in blobs[position:] if _git_kind(entry) == "file" and (
        measure_text or inspect_lfs and _size(entry) is not None and _size(entry) < LFS_MAX_BYTES)]
    acquisition_limit = ""
    if native is None and any(_size(entry) is not None and _size(entry) <= context.get("max_content_bytes", MAX_BLOB_BYTES)
                              for entry in candidates):
        if context.get("git_repository") is not None or context.get("native_factory") is not None:
            try:
                native = _open_git(repo, context, head_oid)
            except RuntimeError as error:
                acquisition_limit = _native_reason(error, "blob_fetch_failed")
    contents, blob_limits = _contents(client, repo, native, candidates, context) if candidates else ({}, {})
    totals: dict[str, Measure] = defaultdict(Measure)
    for _, units in groups.values():
        _sum_units(totals, units)
    save_progress = context.get("save_stock_progress")
    prefix_saved = False
    for index, entry in enumerate(blobs[position:], position):
        blob_key = _blob_key(entry, classifier, repository_id)
        content = contents.get(blob_key)
        size = _size(entry)
        blob_limit = blob_limits.get(blob_key, "")
        if blob_limit == "blob_fetch_failed":
            blob_limit = size_limit or acquisition_limit or blob_limit
        if fingerprint and not prefix_saved and (size is None or blob_limit in RETRYABLE_BLOB_LIMITS):
            if index:
                _save_stock_prefix(progress, fingerprint, context["head_tree_oid"], index, groups, limitations)
            else:
                progress.clear()
            if save_progress is not None:
                save_progress(progress)
            prefix_saved = True
        dims = _classify(classifier, entry, repository_id, content)
        key = tuple(dims[dimension] for dimension in DIMENSIONS)
        _, units = groups.setdefault(key, (dims, defaultdict(Measure)))

        def add(metric: str, amount: int | None, reason: str = "blob_fetch_failed") -> None:
            if amount is None:
                _record_limitation(limitations, STOCK_CONTROLS[metric], reason)
                for scope in (units, totals):
                    scope[metric].omit()
            else:
                for scope in (units, totals):
                    scope[metric].add(amount)

        add("files_present", 1)
        add("file_bytes_present", size, size_limit or "blob_fetch_failed")
        if measure_text and dims["kind"] in ("text", "unknown"):
            reason = "unsupported_encoding" if content is not None else blob_limit or "blob_fetch_failed"
            measured = content is not None and content.kind == "text"
            add("text_lines_present", content.lines if measured else None, reason)
            add("text_characters_present", content.characters if measured else None, reason)
        if inspect_lfs and dims["kind"] in ("text", "binary", "unknown"):
            if size is not None and size >= LFS_MAX_BYTES:
                add(STOCK_LFS, 0)
            elif content is not None:
                add(STOCK_LFS, content.lfs_bytes)
            else:
                add(STOCK_LFS, None, blob_limit or "blob_fetch_failed")
        if (fingerprint and save_progress is not None and not prefix_saved and (index + 1) % 256 == 0
                and index + 1 < len(blobs)):
            _save_stock_prefix(progress, fingerprint, tree_oid, index + 1, groups, limitations)
            save_progress(progress)
    if fingerprint and not prefix_saved:
        progress.clear()
        if save_progress is not None:
            save_progress(progress)
    if tree.complete or tree.entries:
        for metric, count in (
            ("directories_present", sum(entry["type"] == "tree" for entry in tree.entries)),
            ("symlinks_present", sum(entry["mode"] == "120000" for entry in blobs)),
            ("gitlinks_present", sum(entry["type"] == "commit" for entry in tree.entries)),
        ):
            totals[metric].add(count)
    fields = _amounts({"observed_at": observed_at}, totals, tree.complete, empty=not tree.entries)
    tree_status = "complete" if tree.complete else "partial" if tree.entries else "unavailable"
    measure_by_control = {STOCK_CONTROLS[metric]: totals[metric]
                          for metric in ("files_present", "file_bytes_present", "text_lines_present", STOCK_LFS)}
    fields["coverage"] = {
        "coverage.stock_tree": {"status": tree_status, "value": len(tree.entries) if tree.complete or tree.entries else ""},
        **{control: measure.coverage(tree.complete, empty=not blobs)
           for control, measure in measure_by_control.items()},
    }
    fields["coverage"]["coverage.stock_files_detail"] = totals["files_present"].coverage(tree.complete, empty=True)
    for enabled, control, status in (
        (measure_text, "coverage.stock_text", "not_observed"),
        (inspect_lfs, "coverage.stock_lfs", "not_applicable"),
    ):
        if not enabled:
            fields["coverage"][control] = {"status": status, "value": ""}
    if tree.complete and not blobs:
        for metric in ("files_present", "file_bytes_present", *(STOCK_TEXT if measure_text else ()), *((STOCK_LFS,) if inspect_lfs else ())):
            fields[metric], fields["statuses"][metric] = 0, "complete"
    active = {control for control, item in fields["coverage"].items() if item["status"] in {"partial", "unavailable"}}
    fields["stock_status"] = ("complete" if not active else tree_status if not tree.complete else "partial")
    if not tree.complete:
        for control in active:
            _record_limitation(limitations, control, tree.limitation_code or "blob_fetch_failed")
    fields["limitations"] = {control: limitations.get(control, tree.limitation_code or "blob_fetch_failed") for control in active}
    fields["expected"] = {control: measure.observed + measure.missing for control, measure in measure_by_control.items()
                          if tree.complete and fields["coverage"][control]["status"] not in {"not_observed", "not_applicable"}}
    fields["limitation_code"] = tree.limitation_code or next(iter(sorted(fields["limitations"].values())), "")
    details = [_amounts(dims, units, tree.complete) for dims, units in groups.values()]
    if cache is not None and cache_key is not None and fields["stock_status"] == "complete":
        cache.put("tree", cache_key, [{key: value for key, value in fields.items() if key != "observed_at"}, details])
    return fields, details


def _parse_raw(data: bytes) -> list[dict]:
    tokens = data.split(b"\0")
    if tokens[-1]:
        raise ValueError("invalid_native_raw")
    records, index = [], 0
    while index < len(tokens) - 1:
        header = tokens[index].decode("ascii").split()
        index += 1
        if (len(header) != 5 or not header[0].startswith(":")
                or not re.fullmatch(r"[AMDRCTUXB](?:[0-9]{1,3})?", header[4])):
            raise ValueError("invalid_native_raw")
        old_mode, new_mode, old_oid, new_oid, status = header[0][1:], header[1], header[2], header[3], header[4][:1]
        if index >= len(tokens) - 1 or not tokens[index] or not status:
            raise ValueError("invalid_native_raw")
        old_path = tokens[index].decode("utf-8", "surrogateescape")
        index += 1
        path = old_path
        if status in ("R", "C"):
            if index >= len(tokens) - 1 or not tokens[index]:
                raise ValueError("invalid_native_raw")
            path = tokens[index].decode("utf-8", "surrogateescape")
            index += 1

        def side(mode: str, oid: str, name: str) -> dict | None:
            if mode == "000000" and OID.fullmatch(oid) and set(oid) == {"0"}:
                return None
            if not OID.fullmatch(oid) or mode not in FILE_MODES | {"160000"}:
                raise ValueError("invalid_native_raw")
            return {"mode": mode, "sha": oid, "path": name}

        before, after = side(old_mode, old_oid, old_path), side(new_mode, new_oid, path)
        if before is None and after is None:
            raise ValueError("invalid_native_raw")
        records.append({"status": status, "before": before, "after": after})
    return records


def _parents(node: dict) -> list[str]:
    return node.get("parents", [])


def _history_kind(node: dict) -> str:
    return "merge_first_parent" if node.get("parent_count", len(_parents(node))) > 1 else "non_merge"


def _native_changes(objects: GitObjects, nodes: list[dict], context: dict) -> tuple[list[dict], int, str]:
    """Apply one exact rename/copy policy for all closed commits."""
    options = [
        "--no-commit-id", "--no-abbrev", "-r", "-z", "--raw",
        "--no-ext-diff", "--no-textconv", "--ignore-submodules=none",
        "-M100%", "-C100%", "--find-copies-harder",
    ]
    records = []
    limit = context.get("max_native_changes", 100_000)
    for processed, node in enumerate(nodes):
        oid, parents = node["oid"], _parents(node)
        if not OID.fullmatch(oid) or (parents and not OID.fullmatch(parents[0])) or (node.get("parent_count") and not parents):
            return records, processed, "graph_incomplete"
        comparison = [parents[0] + "^{tree}", oid + "^{tree}"] if parents else ["--root", oid]
        try:
            changes = _parse_raw(objects.run(["diff-tree", *options, *comparison, "--"], verify_comparison=True))
        except (RuntimeError, ValueError) as error:
            return records, processed, _native_reason(error, "graph_incomplete")
        if len(records) + len(changes) > limit:
            return records, processed, "run_budget"
        records.extend(changes)
    return records, len(nodes), ""


HUNK = re.compile(rb"@@ -([0-9]+)(?:,([0-9]+))? \+([0-9]+)(?:,([0-9]+))? @@(?:[^\n]*)(?:\n|$)")
ZERO_TEXT = (0, 0, 0)


class TextRanges:
    """Read LF segments in increasing order without allocating an unbounded line."""

    def __init__(self, source: BinaryIO, deadline: float, encoding: str):
        self.source = source
        self.deadline = deadline
        self.encoding = encoding
        self.position = 1

    def _line(self, measured: bool) -> tuple[int, int]:
        decoder = codecs.getincrementaldecoder("utf-8")("strict") if measured else None
        size = characters = 0
        while True:
            data = self.source.readline(STREAM_BLOCK)
            end = len(data) < STREAM_BLOCK or data.endswith(b"\n")
            if decoder is not None:
                text = decoder.decode(data, final=end)
                characters += len(text)
                size += len(data) if self.encoding == "utf-8" else len(text.encode(self.encoding))
            else:
                size += len(data)
            if end:
                break
            if time.monotonic() >= self.deadline:
                raise RuntimeError("text_diff_timeout")
        if self.position % 4096 == 0 and time.monotonic() >= self.deadline:
            raise RuntimeError("text_diff_timeout")
        if not size:
            raise ValueError("invalid_native_text_range")
        self.position += 1
        return characters, size

    def read(self, start: int, count: int) -> tuple[int, int, int]:
        if not count:
            return ZERO_TEXT
        if start < self.position:
            raise ValueError("invalid_native_text_range")
        while self.position < start:
            self._line(False)
        characters = size = 0
        for _ in range(count):
            line_chars, line_bytes = self._line(True)
            characters += line_chars
            size += line_bytes
        return count, characters, size


def _patch_hunks(source: BinaryIO) -> Iterable[tuple[tuple[int, int], tuple[int, int]]]:
    remaining = None
    while prefix := source.readline(4096):
        if prefix.startswith(b"@@"):
            match = HUNK.fullmatch(prefix)
            if match is None or remaining and any(remaining):
                raise ValueError("invalid_native_text_range")
            old_start, old_length, new_start, new_length = match.groups()
            remaining = [int(old_length or 1), int(new_length or 1)]
            yield (int(old_start), remaining[0]), (int(new_start), remaining[1])
        elif remaining is not None:
            if prefix.startswith((b"-", b"+")):
                side = int(prefix.startswith(b"+"))
                remaining[side] -= 1
                if remaining[side] < 0:
                    raise ValueError("invalid_native_text_range")
            elif prefix != b"\\ No newline at end of file\n":
                raise ValueError("invalid_native_text_range")
        while prefix and not prefix.endswith(b"\n"):
            prefix = source.readline(4096)
    if remaining and any(remaining):
        raise ValueError("invalid_native_text_range")


def _comparison_file(reading: BlobReading, destination: pathlib.Path, storage: pathlib.Path,
                     disk: pathlib.Path, context: dict, deadline: float,
                     objects: GitObjects | None) -> None:
    original = reading.path
    if original is None:
        if objects is None:
            raise RuntimeError("blob_fetch_failed")
        original = storage / f"{reading.oid}-{reading.encoding}.source"
        if not original.exists():
            budget = context["blob_budget"]
            if reading.size > context.get("max_content_bytes", MAX_BLOB_BYTES):
                raise RuntimeError("blob_size_limit")
            if (budget["used"] + reading.size > context.get("max_total_content_bytes", MAX_REPO_BLOB_BYTES)
                    or budget.get("objects", 0) >= context.get("max_content_objects", MAX_REPO_BLOBS)):
                raise RuntimeError("run_budget")
            try:
                objects.materialize_blob(reading, original, deadline)
            except BaseException:
                original.unlink(missing_ok=True)
                raise
            budget["used"] += reading.size
            budget["objects"] = budget.get("objects", 0) + 1
    if reading.encoding == "utf-8":
        try:
            os.link(original, destination)
            return
        except OSError:
            pass
    limits = context.get("native_disk_limits")
    with original.open("rb") as source, destination.open("wb") as target:
        decoder = codecs.getincrementaldecoder(reading.encoding)("strict")
        while chunk := source.read(STREAM_BLOCK):
            if time.monotonic() >= deadline:
                raise RuntimeError("text_diff_timeout")
            encoded = decoder.decode(chunk).encode("utf-8")
            check_disk(disk, incoming=len(encoded), limits=limits)
            target.write(encoded)
        target.write(decoder.decode(b"", final=True).encode("utf-8"))


def _edit_plan(before: BlobReading | None, after: BlobReading | None, context: dict,
               storage: pathlib.Path, disk: pathlib.Path, objects: GitObjects | None,
               repository_id: str) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    if before is None:
        return ZERO_TEXT, after.text_amounts if after is not None else ZERO_TEXT
    if after is None:
        return before.text_amounts, ZERO_TEXT
    if before.oid and before.oid == after.oid and before.encoding == after.encoding:
        return ZERO_TEXT, ZERO_TEXT
    cache = context.get("measurement_cache")
    key = repository_id, before.oid, after.oid, before.encoding, after.encoding, _IMPLEMENTATION_FINGERPRINT
    if cache is not None:
        previous = cache.get("diff", *key)
        if previous is not None:
            return tuple(previous[0]), tuple(previous[1])
    run_deadline = min(context.get("deadline", float("inf")), context.get("text_deadline", float("inf")))
    deadline = min(run_deadline, time.monotonic() + context.get("max_text_diff_seconds", 60))
    options = ["diff", "--no-index", "--text", "--no-ext-diff", "--no-textconv", "--no-renames",
               "--diff-algorithm=myers", "--no-indent-heuristic", "--no-color", "--unified=0",
               "--inter-hunk-context=0", "--", "before", "after"]
    amounts = [[0, 0, 0], [0, 0, 0]]
    stats = context.setdefault("native_stats", {})
    stats["text_diff_pairs"] = stats.get("text_diff_pairs", 0) + 1
    try:
        with tempfile.TemporaryDirectory(prefix="pair-", dir=storage) as directory:
            pair = pathlib.Path(directory)
            disk_limits = context.get("native_disk_limits")
            left_path, right_path = pair / "before", pair / "after"
            _comparison_file(before, left_path, storage, disk, context, deadline, objects)
            _comparison_file(after, right_path, storage, disk, context, deadline, objects)
            env = isolated_env()
            env.pop("OBSERVATORY_NATIVE_TOKEN", None)
            env["GIT_CEILING_DIRECTORIES"] = str(storage)
            with (left_path.open("rb") as left, right_path.open("rb") as right,
                  git_process(["git", "--no-pager", *options], env=env, deadline=deadline, cwd=pair, disk=disk,
                              disk_limits=disk_limits, memory=context.get("max_text_diff_memory_bytes", 512 * MIB),
                              timeout_code="text_diff_timeout", stop=context.get("native_stop")) as (process, errors)):
                readers = TextRanges(left, deadline, before.encoding), TextRanges(right, deadline, after.encoding)
                for hunk in _patch_hunks(process.stdout):
                    if time.monotonic() >= deadline:
                        raise RuntimeError("text_diff_timeout")
                    for counts, reader, span in zip(amounts, readers, hunk, strict=True):
                        for index, value in enumerate(reader.read(*span)):
                            counts[index] += value
                code = process.wait()
                if code not in (0, 1):
                    errors.seek(0)
                    message = errors.read(4096).lower()
                    if b"out of memory" in message or b"cannot allocate memory" in message:
                        raise RuntimeError("text_memory_limit")
                    raise RuntimeError("text_diff_failed")
                if bool(amounts[0][0] or amounts[1][0]) != bool(code):
                    raise RuntimeError("text_diff_failed")
    except (OSError, ValueError) as error:
        raise RuntimeError("disk_budget" if isinstance(error, OSError) else "text_diff_failed") from None
    if cache is not None:
        cache.put("diff", key, amounts)
    return tuple(amounts[0]), tuple(amounts[1])


@dataclass
class FlowProgress:
    """Reusable completed operation ranges bound to membership and measurement inputs."""

    checkpoint: dict
    basis: str
    fingerprint: str
    total: int
    done: set[int]
    groups: dict

    @classmethod
    def load(cls, context: dict, closed: bool, total: int) -> FlowProgress | None:
        checkpoint = context.get("flow_progress")
        basis = context.get("flow_basis", "")
        if not context.get("measure_text", True) or not closed or not isinstance(checkpoint, dict):
            return None
        if not re.fullmatch(r"[a-f0-9]{64}", basis) or not total:
            checkpoint.clear()
            return None
        fingerprint = _cache_fingerprint(context, context.get("max_content_bytes", MAX_BLOB_BYTES))
        if (checkpoint.get("basis"), checkpoint.get("fingerprint"), checkpoint.get("total")) != (basis, fingerprint, total):
            checkpoint.clear()
        done = {index for start, stop in checkpoint.get("ranges", ()) for index in range(start, stop)}
        groups, _ = _restore_groups(checkpoint.get("groups", ()))
        return cls(checkpoint, basis, fingerprint, total, done, groups)

    def save(self) -> None:
        self.checkpoint.clear()
        if not 0 < len(self.done) < self.total:
            return
        ranges = []
        for index in sorted(self.done):
            if ranges and ranges[-1][1] == index:
                ranges[-1][1] += 1
            else:
                ranges.append([index, index + 1])
        self.checkpoint.update(basis=self.basis, fingerprint=self.fingerprint, total=self.total,
                               ranges=ranges, groups=_encode_groups(self.groups, {}))


def collect_flow(client: Any, repo: Any, commits: Iterable[dict], context: dict) -> tuple[dict, list[dict]]:
    """Measure one root/ordinary or merge-first-parent channel from the same Git policy."""
    nodes = sorted(commits, key=lambda node: node["oid"])
    kinds = {_history_kind(node) for node in nodes}
    channel = context.get("history_kind") or (next(iter(kinds)) if len(kinds) == 1 else "non_merge")
    if channel not in CHANNELS or kinds - {channel}:
        raise ValueError("Material flow must have a single history channel")
    changes, processed, objects = [], 0, None
    limitation = ""
    measure_text = context.get("measure_text", True)
    head_oid, basis = context.get("head_oid"), context.get("flow_basis", "")
    prepared = context.get("prepared_flow")
    prepared_key = (head_oid, basis) if head_oid and OID.fullmatch(head_oid) and re.fullmatch(r"[a-f0-9]{64}", basis) else None
    reused = bool(prepared_key and measure_text and prepared is not None and prepared.get("key") == prepared_key)
    if reused:
        changes, processed = prepared["changes"], len(nodes)
        prepared.clear()
    if nodes:
        try:
            objects = _open_git(repo, context, head_oid)
            if not reused:
                changes, processed, limitation = _native_changes(objects, nodes, context)
        except RuntimeError as error:
            limitation = _native_reason(error, "blob_fetch_failed" if reused else "graph_incomplete")
    closed = processed == len(nodes) and context.get("history_complete", True)
    source_limit = limitation or ("" if closed else "graph_incomplete")
    progress = FlowProgress.load(context, closed, len(changes))
    unresolved = (record for index, record in enumerate(changes) if progress is None or index not in progress.done)
    entries = [record[side] for record in unresolved for side in ("before", "after")
               if record[side] is not None and _git_kind(record[side]) != "gitlink"]
    sizes = context.setdefault("blob_sizes", {})
    sizes.update({entry["sha"]: _size(entry) for entry in entries if _size(entry) is not None})
    wanted = {entry["sha"] for entry in entries if entry["sha"] not in sizes}
    if wanted and objects is not None:
        try:
            sizes.update(objects.sizes(wanted))
        except RuntimeError:
            pass
    sizes.update(_remote_blob_sizes(client, repo, wanted - sizes.keys()))
    if objects is not None and objects.promisor and objects.disk_limits is not None:
        try:
            objects.acquire_sizes(wanted - sizes.keys(), sizes)
        except RuntimeError as error:
            limitation = limitation or _native_reason(error, "blob_fetch_failed")
            source_limit = source_limit or limitation
    for entry in entries:
        entry["size"] = sizes.get(entry["sha"])
    if not measure_text and prepared is not None and prepared_key and closed and 0 < len(changes) <= 256:
        path_bytes = sum(len(endpoint["path"].encode("utf-8", "surrogateescape"))
                         for change in changes for side in ("before", "after") if (endpoint := change[side]) is not None)
        if path_bytes <= 128 * 1024:
            prepared.update(key=prepared_key, changes=changes, byte_size=path_bytes)
    can_read = measure_text and any(_git_kind(entry) == "file" for entry in entries)
    if can_read:
        disk = objects.disk if objects is not None else None
        try:
            with tempfile.TemporaryDirectory(prefix="materials-", dir=disk) as directory:
                storage = pathlib.Path(directory)
                files = (entry for entry in entries if _git_kind(entry) == "file")
                readings, blob_limits = _contents(client, repo, objects, files, context, storage)
                return _measure_changes(repo, changes, context, closed, source_limit, readings, blob_limits,
                                        progress, storage, disk or storage, objects,
                                        missing_reason=limitation or "blob_fetch_failed")
        except OSError:
            return _measure_changes(repo, changes, context, closed, source_limit, {}, {}, progress, missing_reason="disk_budget")
    return _measure_changes(repo, changes, context, closed, source_limit, {}, {}, progress)


def _measure_changes(repo: Any, changes: list[dict], context: dict, closed: bool, source_limit: str,
                     readings: dict[tuple[str, str], BlobReading], blob_limits: dict[tuple[str, str], str],
                     progress: FlowProgress | None, storage: pathlib.Path | None = None,
                     disk: pathlib.Path | None = None, objects: GitObjects | None = None, *,
                     missing_reason: str = "blob_fetch_failed") -> tuple[dict, list[dict]]:
    classifier = context.get("classifier") or load_rules()
    measure_text = context.get("measure_text", True)
    repository_id, _ = _repo_parts(repo)
    groups = {}
    distinct = {(record["after"] or record["before"])["path"] for record in changes}
    limitations = {}
    totals: dict[str, Measure] = defaultdict(Measure)
    save_progress = context.get("save_flow_progress")
    if progress is not None:
        _sum_groups(groups, progress.groups)
    for index, record in enumerate(changes):
        if progress is not None and index in progress.done:
            continue
        dimensions, record_groups = {}, {}
        incomplete = False
        def group(entry: dict) -> dict[str, Measure]:
            identity = (entry["path"], entry["sha"], entry["mode"])
            if identity not in dimensions:
                blob_key = _blob_key(entry, classifier, repository_id)
                dimensions[identity] = _classify(classifier, entry, repository_id, readings.get(blob_key))
            dims = dimensions[identity]
            key = tuple(dims[column] for column in DIMENSIONS)
            return record_groups.setdefault(key, (dims, defaultdict(Measure)))[1]

        def add(units: dict[str, Measure], metric: str, amount: int | None) -> None:
            nonlocal incomplete
            if amount is None:
                units[metric].omit()
                incomplete = True
            else:
                units[metric].add(amount)

        primary = record["after"] or record["before"]
        primary_units = group(primary)
        add(primary_units, OPERATIONS.get(record["status"], "files_unknown"), 1)
        add(primary_units, "file_change_occurrences", 1)
        text = {}
        text_units = {}
        reasons = []
        for side in ("before", "after"):
            entry = record[side]
            if entry is None:
                continue
            units = group(entry)
            kind = dimensions[(entry["path"], entry["sha"], entry["mode"])]["kind"]
            if kind != "gitlink":
                add(units, FLOW_BYTES[side], _size(entry))
            if not measure_text:
                continue
            blob_key = _blob_key(entry, classifier, repository_id)
            if kind == "text":
                text[side] = readings[blob_key]
                text_units[side] = units
            elif kind == "unknown":
                reasons.append("unsupported_encoding" if blob_key in readings else blob_limits.get(blob_key, missing_reason))
                text_units[side] = units
        if text_units:
            reason = min(reasons, key=lambda item: item == "unsupported_encoding", default="")
            plan = None
            if not reason:
                try:
                    plan = _edit_plan(text.get("before"), text.get("after"), context, storage, disk, objects, repository_id)
                except RuntimeError as error:
                    reason = _native_reason(error, "text_diff_failed")
            for side_index, side in enumerate(("before", "after")):
                if side in text_units:
                    for part, name in enumerate(FLOW_TEXT[side]):
                        add(text_units[side], name, plan[side_index][part] if plan is not None else None)
                    if reason:
                        _record_limitation(limitations, FLOW_TEXT_COVERAGE[side], reason)
        _sum_groups(groups, record_groups)
        if progress is not None and not incomplete:
            progress.done.add(index)
            _sum_groups(progress.groups, record_groups)
            if save_progress is not None and len(progress.done) % 256 == 0 and len(progress.done) < progress.total:
                progress.save()
                save_progress(progress.checkpoint)

    if progress is not None:
        progress.save()
        if save_progress is not None:
            save_progress(progress.checkpoint)
    for _, units in groups.values():
        _sum_units(totals, units)
    fields = _amounts({"observed_at": now()}, totals, closed)
    fields["coverage"] = {
        "coverage.flow_operations": totals["file_change_occurrences"].coverage(closed, empty=True),
        "coverage.flow_paths": totals["file_change_occurrences"].coverage(closed, empty=True),
    }
    expected = {}
    if closed or distinct:
        status = "complete" if closed else "partial"
        fields["unique_changed_paths"], fields["statuses"]["unique_changed_paths"] = len(distinct), status
        fields["coverage"]["coverage.flow_paths"]["value"] = len(distinct)
    if closed:
        expected.update({"coverage.flow_operations": len(changes), "coverage.flow_paths": len(distinct)})
    for side in ("before", "after"):
        byte_metric = FLOW_BYTES[side]
        byte_measure = totals[byte_metric]
        fields["coverage"][FLOW_BYTE_COVERAGE[side]] = byte_measure.coverage(closed, empty=True)
        if closed:
            expected[FLOW_BYTE_COVERAGE[side]] = byte_measure.observed + byte_measure.missing
        if closed and not byte_measure.observed and not byte_measure.missing:
            fields[byte_metric], fields["statuses"][byte_metric] = 0, "complete"
        text_metrics = FLOW_TEXT[side]
        text_measure = totals[text_metrics[0]]
        text_summary = text_measure.coverage(closed, empty=not changes)
        if not measure_text:
            text_summary = {"status": "not_observed", "value": ""}
        elif closed:
            if not changes:
                for metric in text_metrics:
                    fields[metric], fields["statuses"][metric] = 0, "complete"
            if text_summary["status"] != "not_applicable":
                expected[FLOW_TEXT_COVERAGE[side]] = text_measure.observed + text_measure.missing
        fields["coverage"][FLOW_TEXT_COVERAGE[side]] = text_summary
    if closed and "file_change_occurrences" not in fields:
        fields["file_change_occurrences"], fields["statuses"]["file_change_occurrences"] = 0, "complete"
    if closed:
        for operation in (*OPERATIONS.values(), "files_unknown"):
            if operation not in fields:
                fields[operation], fields["statuses"][operation] = 0, "complete"
    active = {control for control, item in fields["coverage"].items() if item["status"] in {"partial", "unavailable"}}
    fields["flow_status"] = ("complete" if not active else "partial" if changes or closed else "unavailable")
    if not closed:
        for control in active:
            _record_limitation(limitations, control, source_limit or "graph_incomplete")
    fields["limitations"] = {control: limitations.get(control, source_limit or "blob_fetch_failed") for control in active}
    fields["expected"] = expected
    fields["limitation_code"] = source_limit or next(iter(sorted(fields["limitations"].values())), "")
    return fields, [_amounts(dims, units, closed) for dims, units in groups.values() if units]
