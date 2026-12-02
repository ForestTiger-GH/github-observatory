"""Measure pinned Git materials without publishing path or object evidence."""
from __future__ import annotations

import base64
import datetime as dt
import difflib
import os
import pathlib
import re
import subprocess
import time
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from classification import DIMENSIONS, load_rules
from github_api import GitHubAPIError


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
OID = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})\Z")
LFS_MAX_BYTES = 1024


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _repo_parts(repo: Any) -> tuple[str, str]:
    def field(name: str) -> Any:
        return repo.get(name) if isinstance(repo, dict) else getattr(repo, name, None)

    full_name = field("full_name") or field("repository_full_name")
    return str(field("id") or field("repository_id")), str(full_name)


def _deadline(context: dict) -> float:
    return min(context.get("deadline", float("inf")), time.monotonic() + context.get("max_native_seconds", 120))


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
        return TreeResult(tuple(entries[:max_entries]), complete, "" if complete else "budget_exhausted")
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
                return TreeResult(tuple(result), False, error.code)
            cache[tree_oid] = subtree
        subtree = cache[tree_oid]
        if subtree["truncated"]:
            return TreeResult(tuple(result), False, "tree_incomplete")
        for entry in subtree["tree"]:
            if len(result) >= max_entries:
                return TreeResult(tuple(result), False, "budget_exhausted")
            path = prefix + entry["path"]
            result.append({**entry, "path": path})
            if entry["type"] == "tree":
                queue.append((path + "/", entry["sha"]))
    return TreeResult(tuple(result), True)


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
        return read_complete_tree(client, repo, tree_oid, max_entries=context.get("max_tree_entries", 1_000_000))
    except GitHubAPIError as error:
        return TreeResult((), False, error.code)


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


class GitObjects:
    """Run bounded, read-only Git object operations against a pinned temporary repository."""

    def __init__(self, path: pathlib.Path, context: dict):
        self.path = path
        self.deadline = _deadline(context)
        self.promisor = context.get("native_promisor", False)
        base_env = context.get("native_env") or os.environ
        self.env = {key: value for key, value in base_env.items() if not key.startswith("GIT_")}
        if "GIT_ASKPASS" in base_env:
            self.env["GIT_ASKPASS"] = base_env["GIT_ASKPASS"]
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1",
                        GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
        self.base = ["git", "-c", f"core.hooksPath={os.devnull}", "-c", f"core.attributesFile={os.devnull}",
                     "-c", "protocol.allow=never", "-c", "protocol.https.allow=always",
                     "-c", "credential.helper=", "-C", str(path)]

    def run(self, args: list[str], input_data: bytes | None = None) -> bytes:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError("native_budget_exhausted")
        try:
            result = subprocess.run(self.base + args, input=input_data, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, env=self.env, timeout=remaining, check=False)
        except (OSError, subprocess.TimeoutExpired):
            raise RuntimeError("native_unavailable") from None
        if result.returncode:
            raise RuntimeError("native_git_failed")
        return result.stdout

    def sizes(self, oids: Iterable[str]) -> dict[str, int]:
        requested = set(oids)
        if not requested:
            return {}
        data = self.run(["cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)"],
                        ("\n".join(sorted(requested)) + "\n").encode())
        sizes = {}
        for line in data.splitlines():
            columns = line.decode("ascii").split()
            if len(columns) == 3 and columns[0] in requested and columns[1] == "blob" and columns[2].isdigit():
                sizes[columns[0]] = int(columns[2])
        return sizes

    def read_blobs(self, requested: dict[str, int]) -> dict[str, bytes]:
        oids = list(requested)
        result = {}
        for index in range(0, len(oids), 128):
            batch = oids[index:index + 128]
            try:
                if self.promisor:
                    missing = [oid for oid in batch if oid not in self.sizes(batch)]
                    if missing:
                        self.run(["fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "origin", *missing])
                output = self.run(["cat-file", "--batch"], ("\n".join(batch) + "\n").encode())
                result.update(_parse_blob_batch(output, {oid: requested[oid] for oid in batch}))
            except (RuntimeError, ValueError):
                continue
        return result


def _parse_blob_batch(output: bytes, requested: dict[str, int]) -> dict[str, bytes]:
    result = {}
    position = 0
    for oid in requested:
        newline = output.find(b"\n", position)
        if newline < 0:
            raise ValueError("invalid_native_blob")
        header = output[position:newline].split()
        position = newline + 1
        if header == [oid.encode(), b"missing"]:
            continue
        if len(header) != 3 or header[:2] != [oid.encode(), b"blob"] or not header[2].isdigit():
            raise ValueError("invalid_native_blob")
        length = int(header[2])
        end = position + length
        if length != requested[oid] or output[end:end + 1] != b"\n":
            raise ValueError("invalid_native_blob")
        result[oid] = output[position:end]
        position = end + 1
    if position != len(output):
        raise ValueError("invalid_native_blob")
    return result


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
    if not requested or client is None:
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


def _http_blob(client: Any, repo: Any, oid: str, size: int) -> bytes | None:
    if client is None:
        return None
    _, full_name = _repo_parts(repo)
    try:
        blob = client.get(f"/repos/{full_name}/git/blobs/{oid}").data
        if (not isinstance(blob, dict) or blob.get("sha") != oid or blob.get("size") != size
                or blob.get("encoding") != "base64" or not isinstance(blob.get("content"), str)):
            return None
        contents = base64.b64decode("".join(blob["content"].splitlines()), validate=True)
        return contents if len(contents) == size else None
    except (ValueError, GitHubAPIError):
        return None


def _contents(client: Any, repo: Any, objects: GitObjects | None, entries: Iterable[dict], context: dict) -> dict[str, bytes]:
    cache = context.setdefault("blob_cache", {})
    budget = context.setdefault("blob_budget", {"used": 0, "objects": 0})
    maximum = context.get("max_content_bytes", 1_048_576)
    total = context.get("max_total_content_bytes", 25_000_000)
    max_objects = context.get("max_content_objects", 4000)
    requested = {}
    selected_bytes = 0
    found = {}
    for entry in entries:
        oid, size = entry["sha"], _size(entry)
        if oid in cache:
            found[oid] = cache[oid]
        elif oid not in requested and size is not None and size <= maximum:
            if budget["used"] + selected_bytes + size <= total and budget.get("objects", 0) + len(requested) < max_objects:
                requested[oid] = size
                selected_bytes += size
    if objects is not None:
        # CLI object arguments are limited to verified hex identifiers.
        fetched = objects.read_blobs({oid: size for oid, size in requested.items() if OID.fullmatch(oid)})
    else:
        fetched = {}
    if client is not None:
        # Prefer batch Git when available; the ordinary API path is budgeted separately.
        http_cap = context.get("max_http_content_objects", 500)
        fallback = [oid for oid in requested if oid not in fetched][:http_cap]
        for oid in fallback:
            if time.monotonic() >= context.get("deadline", float("inf")):
                break
            content = _http_blob(client, repo, oid, requested[oid])
            if content is not None:
                fetched[oid] = content
    budget["used"] += sum(len(content) for content in fetched.values())
    budget["objects"] = budget.get("objects", 0) + len(fetched)
    cache.update(fetched)
    return {**found, **fetched}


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

def _lf_lines(text: str) -> list[str]:
    parts = text.split("\n")
    return [line + "\n" for line in parts[:-1]] + (parts[-1:] if parts[-1] else [])


def collect_stock(client: Any, repo: Any, head_oid: str | None, context: dict) -> tuple[dict, list[dict]]:
    """Measure the source tree clock and a bounded eligible text population."""
    observed_at = context.get("head_observed_at") or context.get("head_observed_from") or now()
    classifier = context.get("classifier") or load_rules()
    tree = _stock_tree(client, repo, head_oid, context)
    measure_text = context.get("measure_text", True)
    inspect_lfs = context.get("inspect_lfs", False)
    blobs = [entry.copy() for entry in tree.entries if entry["type"] == "blob"]
    sizes = context.setdefault("blob_sizes", {})
    need_size = {entry["sha"] for entry in blobs if _size(entry) is None and entry["sha"] not in sizes}
    sizes.update(_remote_blob_sizes(client, repo, need_size))
    for entry in blobs:
        if _size(entry) is None and entry["sha"] in sizes:
            entry["size"] = sizes[entry["sha"]]
        elif _size(entry) is not None:
            sizes[entry["sha"]] = entry["size"]
    candidates = [entry for entry in blobs if measure_text or inspect_lfs and _size(entry) is not None
                  and _size(entry) < LFS_MAX_BYTES and _git_kind(entry) == "file"]
    native = None
    if candidates and any(_size(entry) is not None and _size(entry) <= context.get("max_content_bytes", 1_048_576)
                          for entry in candidates):
        if context.get("git_repository") is not None or context.get("native_factory") is not None:
            try:
                native = _open_git(repo, context, head_oid)
            except RuntimeError:
                pass
    contents = _contents(client, repo, native, candidates, context) if candidates else {}
    groups = {}
    totals: dict[str, Measure] = defaultdict(Measure)
    repository_id, _ = _repo_parts(repo)
    for entry in blobs:
        content = contents.get(entry["sha"])
        dims = classifier.classify(entry["path"], repository_id, git_entry_kind=_git_kind(entry), content=content)
        key = tuple(dims[dimension] for dimension in DIMENSIONS)
        _, units = groups.setdefault(key, (dims, defaultdict(Measure)))

        def add(metric: str, amount: int | None) -> None:
            for scope in (units, totals):
                if amount is None:
                    scope[metric].omit()
                else:
                    scope[metric].add(amount)

        add("files_present", 1)
        size = _size(entry)
        add("file_bytes_present", size)
        if measure_text and dims["git_kind"] == "file" and dims["content_kind"] in ("text", "unknown"):
            decoded = content.decode("utf-8") if dims["content_kind"] == "text" and content is not None else None
            if decoded is None:
                add("text_lines_present", None)
                add("text_characters_present", None)
            else:
                add("text_lines_present", decoded.count("\n") + int(bool(decoded) and not decoded.endswith("\n")))
                add("text_characters_present", len(decoded))
        if inspect_lfs and dims["git_kind"] == "file":
            if size is not None and size >= LFS_MAX_BYTES:
                add(STOCK_LFS, 0)
            elif content is not None:
                add(STOCK_LFS, _lfs_size(content) or 0)
            else:
                add(STOCK_LFS, None)
    if tree.complete or tree.entries:
        for metric, count in (
            ("directories_present", sum(entry["type"] == "tree" for entry in tree.entries)),
            ("symlinks_present", sum(entry["mode"] == "120000" for entry in blobs)),
            ("gitlinks_present", sum(entry["type"] == "commit" for entry in tree.entries)),
        ):
            totals[metric].add(count)
    fields = _amounts({"observed_at": observed_at}, totals, tree.complete, empty=not tree.entries)
    tree_status = "complete" if tree.complete else "partial" if tree.entries else "unavailable"
    fields["coverage"] = {
        "coverage.stock_tree": {"status": tree_status, "value": len(tree.entries) if tree.complete or tree.entries else ""},
        "coverage.stock_files_detail": totals["files_present"].coverage(tree.complete, empty=True),
        "coverage.stock_bytes": totals["file_bytes_present"].coverage(tree.complete, empty=not blobs),
        "coverage.stock_text": (totals["text_lines_present"].coverage(tree.complete, empty=not blobs)
                                if measure_text else {"status": "not_observed", "value": ""}),
        "coverage.stock_lfs": (totals[STOCK_LFS].coverage(tree.complete, empty=not blobs)
                               if inspect_lfs else {"status": "not_observed", "value": ""}),
    }
    if tree.complete and not blobs:
        for metric in ("files_present", "file_bytes_present", *(STOCK_TEXT if measure_text else ()), *((STOCK_LFS,) if inspect_lfs else ())):
            fields[metric], fields["statuses"][metric] = 0, "complete"
    required = ["coverage.stock_tree", "coverage.stock_files_detail", "coverage.stock_bytes"]
    if measure_text:
        required.append("coverage.stock_text")
    if inspect_lfs:
        required.append("coverage.stock_lfs")
    complete = all(fields["coverage"][scope]["status"] in ("complete", "not_applicable") for scope in required)
    fields["stock_status"] = "complete" if complete else tree_status if not tree.complete else "partial"
    fields["limitation_code"] = tree.limitation_code or ("" if complete else "incomplete_measurement")
    return fields, [_amounts(dims, units, tree.complete) for dims, units in groups.values()]


def _parse_raw(data: bytes) -> list[dict]:
    tokens = data.split(b"\0")
    if tokens[-1]:
        raise ValueError("invalid_native_raw")
    records, index = [], 0
    while index < len(tokens) - 1:
        header = tokens[index].decode("ascii").split()
        index += 1
        if len(header) != 5 or not header[0].startswith(":"):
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
            if mode == "000000" and set(oid) == {"0"}:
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
            return records, processed, "parent_unavailable"
        comparison = [f"{oid}^1", oid] if parents else ["--root", oid]
        try:
            changes = _parse_raw(objects.run(["diff-tree", *options, *comparison, "--"]))
        except (RuntimeError, ValueError):
            return records, processed, "native_diff_unavailable"
        if len(records) + len(changes) > limit:
            return records, processed, "native_budget_exhausted"
        records.extend(changes)
    return records, len(nodes), ""


def _edit_plan(before: str, after: str, context: dict) -> tuple[tuple[int, int, int], tuple[int, int, int]] | None:
    if before == after:
        return (0, 0, 0), (0, 0, 0)
    if time.monotonic() >= context.get("deadline", float("inf")):
        return None
    left, right = _lf_lines(before), _lf_lines(after)
    pair_cells = len(left) * len(right)
    cost = max(pair_cells, len(left) + len(right))
    work = context.setdefault("text_work", {"used": 0})
    if pair_cells > context.get("max_text_diff_cells", 4_000_000) or work["used"] + cost > context.get("max_total_text_diff_cells", 30_000_000):
        return None
    work["used"] += cost
    removed = [0, 0, 0]
    inserted = [0, 0, 0]
    for op, a, b, c, d in difflib.SequenceMatcher(None, left, right, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        for changes, begin, end, lines in ((removed, a, b, left), (inserted, c, d, right)):
            segment = "".join(lines[begin:end])
            changes[0] += end - begin
            changes[1] += len(segment)
            changes[2] += len(segment.encode("utf-8"))
    return tuple(removed), tuple(inserted)


def collect_flow(client: Any, repo: Any, commits: Iterable[dict], context: dict) -> tuple[dict, list[dict]]:
    """Measure one root/ordinary or merge-first-parent channel from the same Git policy."""
    nodes = list(commits)
    kinds = {_history_kind(node) for node in nodes}
    channel = context.get("history_kind") or (next(iter(kinds)) if len(kinds) == 1 else "non_merge")
    if channel not in CHANNELS or kinds - {channel}:
        raise ValueError("Material flow must have a single history channel")
    classifier = context.get("classifier") or load_rules()
    measure_text = context.get("measure_text", True)
    limitation = ""
    changes, processed, objects = [], 0, None
    if nodes:
        try:
            objects = _open_git(repo, context, context.get("head_oid"))
            changes, processed, limitation = _native_changes(objects, nodes, context)
        except RuntimeError:
            limitation = "native_unavailable"
    entries = [record[side] for record in changes for side in ("before", "after")
               if record[side] is not None and _git_kind(record[side]) != "gitlink"]
    sizes = context.setdefault("blob_sizes", {})
    wanted = {entry["sha"] for entry in entries if entry["sha"] not in sizes}
    if wanted and objects is not None:
        try:
            sizes.update(objects.sizes(wanted))
        except RuntimeError:
            pass
    sizes.update(_remote_blob_sizes(client, repo, wanted - sizes.keys()))
    for entry in entries:
        entry["size"] = sizes.get(entry["sha"])
    contents = _contents(client, repo, objects, entries, context) if measure_text else {}
    closed = processed == len(nodes) and context.get("history_complete", True)
    repository_id, _ = _repo_parts(repo)
    groups = {}
    distinct = set()
    dimensions = {}
    totals: dict[str, Measure] = defaultdict(Measure)
    for record in changes:
        def group(entry: dict) -> dict[str, Measure]:
            identity = (entry["path"], entry["sha"], entry["mode"])
            if identity not in dimensions:
                dimensions[identity] = classifier.classify(entry["path"], repository_id, git_entry_kind=_git_kind(entry),
                                                           content=contents.get(entry["sha"]))
            dims = dimensions[identity]
            key = tuple(dims[column] for column in DIMENSIONS)
            return groups.setdefault(key, (dims, defaultdict(Measure)))[1]

        def add(units: dict[str, Measure], metric: str, amount: int | None) -> None:
            for scope in (units, totals):
                if amount is None:
                    scope[metric].omit()
                else:
                    scope[metric].add(amount)

        primary = record["after"] or record["before"]
        primary_units = group(primary)
        add(primary_units, OPERATIONS.get(record["status"], "files_unknown"), 1)
        add(primary_units, "file_change_occurrences", 1)
        distinct.add(primary["path"])
        decoded = {}
        text_units = {}
        for side in ("before", "after"):
            entry = record[side]
            if entry is None:
                decoded[side] = ""
                continue
            units = group(entry)
            kind = dimensions[(entry["path"], entry["sha"], entry["mode"])]["content_kind"]
            if _git_kind(entry) != "gitlink":
                add(units, FLOW_BYTES[side], _size(entry))
            if measure_text:
                if _git_kind(entry) != "file":
                    decoded[side] = ""
                elif kind == "text":
                    decoded[side] = contents[entry["sha"]].decode("utf-8")
                    text_units[side] = units
                elif kind == "unknown":
                    decoded[side] = None
                    text_units[side] = units
                else:
                    decoded[side] = ""  # Known non-text endpoints own no text measures.
        if text_units:
            left, right = decoded["before"], decoded["after"]
            plan = _edit_plan(left, right, context) if left is not None and right is not None else None
            for index, side in enumerate(("before", "after")):
                if side in text_units:
                    for part, name in enumerate(FLOW_TEXT[side]):
                        add(text_units[side], name, plan[index][part] if plan is not None else None)

    fields = _amounts({"observed_at": now()}, totals, closed)
    fields["coverage"] = {
        "coverage.flow_operations": totals["file_change_occurrences"].coverage(closed, empty=True),
        "coverage.flow_paths": totals["file_change_occurrences"].coverage(closed, empty=True),
    }
    if closed or distinct:
        status = "complete" if closed else "partial"
        fields["unique_changed_paths"], fields["statuses"]["unique_changed_paths"] = len(distinct), status
        fields["coverage"]["coverage.flow_paths"]["value"] = len(distinct)
    for side in ("before", "after"):
        byte_metric = FLOW_BYTES[side]
        fields["coverage"][FLOW_BYTE_COVERAGE[side]] = totals[byte_metric].coverage(closed, empty=True)
        if closed and not totals[byte_metric].observed and not totals[byte_metric].missing:
            fields[byte_metric], fields["statuses"][byte_metric] = 0, "complete"
        text_metrics = FLOW_TEXT[side]
        text_measure = totals[text_metrics[0]]
        text_summary = text_measure.coverage(closed, empty=not changes)
        if not measure_text:
            text_summary = {"status": "not_observed", "value": ""}
        elif closed and not changes:
            for metric in text_metrics:
                fields[metric], fields["statuses"][metric] = 0, "complete"
        fields["coverage"][FLOW_TEXT_COVERAGE[side]] = text_summary
    if closed and "file_change_occurrences" not in fields:
        fields["file_change_occurrences"], fields["statuses"]["file_change_occurrences"] = 0, "complete"
    if closed:
        for operation in (*OPERATIONS.values(), "files_unknown"):
            if operation not in fields:
                fields[operation], fields["statuses"][operation] = 0, "complete"
    complete = closed and all(scope["status"] in ("complete", "not_applicable", "not_observed")
                              for scope in fields["coverage"].values())
    fields["flow_status"] = "complete" if complete else "partial" if processed or closed else "unavailable"
    fields["limitation_code"] = limitation or ("" if complete else "incomplete_measurement")
    return fields, [_amounts(dims, units, closed) for dims, units in groups.values() if units]
