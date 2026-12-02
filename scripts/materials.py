"""Transient Git material acquisition and jointly classified daily statistics.

No returned record contains a source path, blob OID, patch or file body.
"""
from __future__ import annotations

import base64
import datetime as dt
import difflib
import json
import os
import pathlib
import re
import subprocess
import time
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Iterable

from classification import content_kind as measured_content_kind, load_rules
from github_api import GitHubAPIError, next_link


API_PROFILE = "api-first-parent-v2"
try:
    _git_version_result = subprocess.run(["git", "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=5, check=False)
    _git_version = _git_version_result.stdout.strip().removeprefix("git version ") if _git_version_result.returncode == 0 else "unavailable"
except (OSError, subprocess.TimeoutExpired):
    _git_version = "unavailable"
GIT_PROFILE = "git-myers-M50-no-copy-v2-git-" + re.sub(r"[^A-Za-z0-9._-]", "-", _git_version)
DIMENSIONS = ("file_extension", "file_format", "language", "material_type", "material_origin", "git_entry_kind", "content_kind")
OPERATIONS = {"added": "files_added", "modified": "files_modified", "removed": "files_deleted", "renamed": "files_renamed", "copied": "files_copied", "changed": "files_type_changed"}
RAW_OPERATIONS = {"A": "added", "M": "modified", "D": "removed", "R": "renamed", "C": "copied", "T": "changed"}
OP_FIELDS = tuple(OPERATIONS.values()) + ("files_unknown",)
FLOW_COUNTERS = OP_FIELDS + ("file_change_occurrences", "binary_file_changes", "text_file_changes", "unknown_content_file_changes", "file_changes_processed", "unique_paths_occurrences_processed", "line_stats_eligible", "line_stats_measured", "line_stats_unknown", "size_sides_expected", "size_sides_measured", "size_sides_unknown", "operation_classification_units_known", "operation_classification_units_unknown", "side_classification_units_known", "side_classification_units_unknown", "content_occurrences_measured", "content_occurrences_unknown", "text_sides_expected", "text_sides_measured", "text_sides_unknown")
FLOW_VALUES = ("lines_added", "lines_deleted", "file_bytes_before", "file_bytes_after")
OPTIONAL_TEXT_VALUES = ("text_bytes_added", "text_bytes_deleted", "characters_added", "characters_deleted")
FLOW_STATUSES = ("operations_status", "unique_paths_status", "line_stats_status", "endpoint_bytes_status", "classification_status", "content_status", "text_churn_status")
CHANNELS = ("non_merge", "merge_first_parent")


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _attr(repo: Any, key: str, default: Any = "") -> Any:
    return repo.get(key, default) if isinstance(repo, dict) else getattr(repo, key, default)


def _full_name(repo: Any) -> str:
    value = _attr(repo, "full_name") or _attr(repo, "repository_full_name")
    if not value:
        value = f"{_attr(repo, 'owner', 'ForestTiger-GH')}/{_attr(repo, 'name')}"
    return str(value)


def _repo_id(repo: Any) -> str:
    return str(_attr(repo, "id") or _attr(repo, "repository_id"))


def _base(repo: Any, context: dict, record_type: str, profile: str, classifier: Any, start: str, end: str) -> dict:
    return {"record_type": record_type, "repository_id": _repo_id(repo), "date_utc": context["date_utc"], "run_id": context["run_id"], "source_revision": context.get("source_revision", ""), "metric_profile": profile, "classifier_version": classifier.version, "classifier_fingerprint": classifier.fingerprint, "observed_from": start, "observed_to": end, "observed_at": end, "observation_basis": "commit_time" if record_type == "material_flow" else "observed_head"}


def _provenance(context: dict, family: str, profile: str, classifier: Any, start: str, end: str, status: str) -> dict:
    return {f"{family}_run_id": context["run_id"], f"{family}_source_revision": context.get("source_revision", ""), f"{family}_metric_profile": profile, f"{family}_classifier_version": classifier.version, f"{family}_classifier_fingerprint": classifier.fingerprint, f"{family}_observed_from": start, f"{family}_observed_to": end, f"{family}_observed_at": end, f"{family}_status": status, f"{family}_basis": "commit_time" if family == "flow" else "observed_head"}


def _safe_code(exc: Exception) -> str:
    if isinstance(exc, GitHubAPIError):
        return exc.code
    return "source_unavailable"


def _limitation_label(codes: set[str]) -> str:
    label = "+".join(sorted(codes))
    return label if len(label) <= 160 else "multiple_source_limitations"


@dataclass(frozen=True)
class TreeResult:
    entries: tuple[dict, ...]
    complete: bool
    limitation_code: str = ""


def read_complete_tree(client: Any, repo: Any, oid: str | None, *, max_entries: int = 1_000_000) -> TreeResult:
    """Expand all paths, retrying a truncated recursive response by subtrees."""
    if oid is None:
        return TreeResult((), True)
    base = f"/repos/{_full_name(repo)}/git/trees/"
    data = client.get(base + oid, {"recursive": "1"}).data
    _validate_tree(data, oid)
    if data["truncated"] is False:
        entries = data["tree"]
        _validate_tree_entries(entries)
        if len(entries) > max_entries:
            return TreeResult(tuple(entries[:max_entries]), False, "budget_exhausted")
        return TreeResult(tuple(entries), True)
    result: list[dict] = []
    queue = [("", oid)]
    cache: dict[str, dict] = {}
    while queue:
        prefix, tree_oid = queue.pop()
        if tree_oid not in cache:
            try:
                cache[tree_oid] = client.get(base + tree_oid).data
                _validate_tree(cache[tree_oid], tree_oid)
                _validate_tree_entries(cache[tree_oid]["tree"], recursive=False)
            except Exception as exc:
                return TreeResult(tuple(result), False, _safe_code(exc))
        subtree = cache[tree_oid]
        if subtree["truncated"]:
            return TreeResult(tuple(result), False, "tree_incomplete")
        for item in subtree["tree"]:
            entry = {**item, "path": prefix + item["path"]}
            result.append(entry)
            if len(result) > max_entries:
                return TreeResult(tuple(result[:max_entries]), False, "budget_exhausted")
            if item["type"] == "tree":
                queue.append((entry["path"] + "/", item["sha"]))
    return TreeResult(tuple(result), True)


def _validate_tree(data: Any, oid: str) -> None:
    if not isinstance(data, dict) or data.get("sha") != oid or not isinstance(data.get("tree"), list) or not isinstance(data.get("truncated"), bool):
        raise GitHubAPIError(None, "invalid_payload")


def _validate_tree_entries(entries: list, *, recursive: bool = True) -> None:
    modes = {"blob": {"100644", "100755", "120000"}, "tree": {"040000"}, "commit": {"160000"}}
    seen = set()
    for item in entries:
        if not isinstance(item, dict) or item.get("mode") not in modes.get(item.get("type"), set()) or not isinstance(item.get("sha"), str) or not item["sha"]:
            raise GitHubAPIError(None, "invalid_payload")
        path, size = item.get("path"), item.get("size")
        if (not isinstance(path, str) or "\0" in path or any(part in ("", ".", "..") for part in path.split("/"))
                or (not recursive and "/" in path) or path in seen):
            raise GitHubAPIError(None, "invalid_payload")
        seen.add(path)
        if size is not None and (type(size) is not int or size < 0):
            raise GitHubAPIError(None, "invalid_payload")


def read_blob_metadata(client: Any, repo: Any, oids: Iterable[str]) -> dict[str, dict]:
    """Read immutable size/binary metadata in bounded GraphQL batches, no bodies."""
    oids = sorted(set(x for x in oids if x))
    owner, name = _full_name(repo).split("/", 1)
    result = {}
    for start in range(0, len(oids), 50):
        batch = oids[start:start + 50]
        declarations = ["$owner:String!", "$name:String!"] + [f"$o{i}:GitObjectID!" for i in range(len(batch))]
        fields = [f"b{i}:object(oid:$o{i}){{...on Blob{{oid byteSize isBinary}}}}" for i in range(len(batch))]
        query = "query(" + ",".join(declarations) + "){repository(owner:$owner,name:$name){" + " ".join(fields) + "}}"
        variables = {"owner": owner, "name": name, **{f"o{i}": oid for i, oid in enumerate(batch)}}
        try:
            data = client.graphql(query, variables).get("repository")
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        for i, oid in enumerate(batch):
            blob = data.get(f"b{i}")
            if isinstance(blob, dict) and blob.get("oid") == oid:
                size = blob.get("byteSize")
                if type(size) is int and size >= 0:
                    result[oid] = {"size": size, "binary": blob.get("isBinary") if isinstance(blob.get("isBinary"), bool) else None}
    return result


def _kind(entry: dict | None) -> str:
    if not entry:
        return "unknown"
    return "gitlink" if entry.get("type") == "commit" or entry.get("mode") == "160000" else "symlink" if entry.get("mode") == "120000" else "file"


def _tree(client: Any, repo: Any, oid: str | None, context: dict) -> TreeResult:
    cache = context.setdefault("tree_cache", {})
    key = _repo_id(repo), oid
    if key not in cache:
        try:
            result = read_complete_tree(client, repo, oid, max_entries=context.get("max_tree_entries", 1_000_000))
        except Exception as exc:
            result = TreeResult((), False, _safe_code(exc))
        cache_limit = context.get("max_cached_trees", 24)
        if result.complete and cache_limit > 0:
            if len(cache) >= cache_limit:
                del cache[next(iter(cache))]
            cache[key] = result
        return result
    return cache[key]


def _commit_tree(client: Any, repo: Any, commit_oid: str | None, tree_oid: str | None, context: dict) -> TreeResult:
    if commit_oid is not None and tree_oid is None:
        try:
            data = client.get(f"/repos/{_full_name(repo)}/git/commits/{commit_oid}").data
            tree = data.get("tree") if isinstance(data, dict) else None
            if not isinstance(tree, dict) or data.get("sha") != commit_oid or not isinstance(tree.get("sha"), str) or not tree["sha"]:
                raise GitHubAPIError(None, "invalid_payload")
            tree_oid = tree["sha"]
        except Exception as exc:
            return TreeResult((), False, _safe_code(exc))
    return _tree(client, repo, tree_oid, context)


def _classification(classifier: Any, repo: Any, path: str, info: dict | None) -> dict:
    dimensions = classifier.classify(path, _repo_id(repo), git_entry_kind=_kind(info), content=(info or {}).get("content"))
    if info and info.get("binary") is not None:
        dimensions["content_kind"] = "binary" if info["binary"] else "text"
    if _kind(info) == "gitlink":
        dimensions["content_kind"] = "not_applicable"
    return dimensions


def _class_known(dimensions: dict) -> bool:
    return all(dimensions.get(x) not in ("", "unknown", None) for x in ("file_format", "language", "material_type", "material_origin"))


def _blob_content(client: Any, repo: Any, info: dict, context: dict) -> bytes | None:
    budget = context.setdefault("content_budget", {"used": 0})
    maximum = context.get("max_content_bytes", 1_048_576)
    total = context.get("max_total_content_bytes", 25_000_000)
    size = info.get("size")
    if type(size) is not int or size < 0 or size > maximum:
        return None
    cache = context.setdefault("content_cache", {})
    key = _repo_id(repo), info["sha"]
    if key in cache:
        return cache[key]
    if budget["used"] + size > total:
        return None
    try:
        data = client.get(f"/repos/{_full_name(repo)}/git/blobs/{info['sha']}").data
        if not isinstance(data, dict) or data.get("sha") != info["sha"] or data.get("size") != size or data.get("encoding") != "base64" or not isinstance(data.get("content"), str):
            return None
        content = base64.b64decode("".join(data["content"].splitlines()), validate=True)
        if len(content) != size:
            return None
        budget["used"] += len(content)
        cache[key] = content
        return content
    except Exception:
        return None


def _decode(content: bytes | None) -> str | None:
    if content is None or b"\x00" in content:
        return None
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return None


def collect_stock(client: Any, repo: Any, head_oid: str | None, context: dict) -> tuple[dict, list[dict]]:
    start = context.get("head_observed_from") or now()
    classifier = context.get("classifier") or load_rules()
    profile = "github-tree-stock-v2" + ("+utf8-stock-lf-v1" if context.get("measure_text") else "") + ("+lfs-pointer-v1" if context.get("inspect_lfs") else "") + ("+blob-kind-v1" if context.get("inspect_content_kind") else "")
    tree = _commit_tree(client, repo, head_oid, context.get("head_tree_oid"), context)
    blobs = [entry for entry in tree.entries if entry["type"] == "blob"]
    metadata = read_blob_metadata(client, repo, (entry["sha"] for entry in blobs if context.get("inspect_content_kind") or entry.get("size") is None))
    groups: dict[tuple, dict] = {}
    sizes_known = 0
    for entry in blobs:
        info = dict(entry)
        _apply_blob_metadata(info, metadata)
        if context.get("measure_text") or context.get("inspect_lfs"):
            info["content"] = _blob_content(client, repo, info, context)
        dims = _classification(classifier, repo, entry["path"], info)
        key = tuple(dims[k] for k in DIMENSIONS)
        row = groups.setdefault(key, {**dims, "files_present": 0, "file_bytes_present": 0, "stock_files_processed": 0, "stock_size_files_measured": 0, "stock_size_files_unknown": 0, "stock_classification_units_known": 0, "stock_classification_units_unknown": 0, "stock_text_files_eligible": 0, "stock_text_files_measured": 0, "stock_text_files_unknown": 0, "_text_eligibility_unknown": False, "_text_lines": 0, "_text_chars": 0, "_lfs_count": 0, "_lfs_bytes": 0, "_lfs_payload": 0, "_lfs_inspected": 0})
        row["files_present"] += 1
        row["stock_files_processed"] += 1
        row["stock_classification_units_known" if _class_known(dims) else "stock_classification_units_unknown"] += 1
        size = info.get("size")
        if isinstance(size, int):
            row["file_bytes_present"] += size
            row["stock_size_files_measured"] += 1
            sizes_known += 1
        else:
            row["stock_size_files_unknown"] += 1
        if context.get("measure_text"):
            if dims["content_kind"] in ("text", "unknown"):
                text = _decode(info.get("content"))
                row["stock_text_files_eligible"] += 1
                if text is None:
                    row["stock_text_files_unknown"] += 1
                    if dims["content_kind"] == "unknown":
                        row["_text_eligibility_unknown"] = True
                else:
                    row["stock_text_files_measured"] += 1
                    row["_text_lines"] += text.count("\n") + int(bool(text) and not text.endswith("\n"))
                    row["_text_chars"] += len(text)
        if context.get("inspect_lfs") and info.get("content") is not None:
            row["_lfs_inspected"] += 1
            payload = _lfs_size(info["content"])
            if payload is not None:
                row["_lfs_count"] += 1
                row["_lfs_bytes"] += size
                row["_lfs_payload"] += payload
    end = now()
    count_status = "complete" if tree.complete else "partial" if tree.entries else "unavailable"
    byte_status = "complete" if tree.complete and sizes_known == len(blobs) else "partial" if sizes_known else "unavailable"
    rows = []
    for row in groups.values():
        row.update(_base(repo, context, "material_stock", profile, classifier, start, end))
        row.update({"stock_count_status": count_status, "stock_bytes_status": "complete" if tree.complete and not row["stock_size_files_unknown"] else "partial", "stock_files_expected": row["files_present"] if tree.complete else "", "tree_complete": str(tree.complete).lower(), "classification_status": "complete" if not row["stock_classification_units_unknown"] else "partial", "content_status": "complete" if row["content_kind"] != "unknown" else "not_observed", "stock_text_status": "not_observed", "lfs_status": "not_observed", "metric_status": byte_status, "limitation_code": tree.limitation_code})
        if not row["stock_size_files_measured"] and row["stock_size_files_unknown"]:
            row["file_bytes_present"] = ""
        if context.get("measure_text"):
            row["text_lines_present"] = row["_text_lines"] if row["stock_text_files_measured"] else ""
            row["text_characters_present"] = row["_text_chars"] if row["stock_text_files_measured"] else ""
            row["stock_text_status"] = "complete" if tree.complete and not row["stock_text_files_unknown"] else "partial"
            if row["_text_eligibility_unknown"]:
                row["stock_text_files_eligible"] = ""
            elif not row["stock_text_files_eligible"]:
                row["stock_text_status"] = "not_applicable"
        else:
            for name in ("stock_text_files_eligible", "stock_text_files_measured", "stock_text_files_unknown"):
                row[name] = ""
        if context.get("inspect_lfs"):
            row.update(lfs_pointer_files_present=row["_lfs_count"], lfs_pointer_bytes_present=row["_lfs_bytes"], lfs_declared_payload_bytes_present=row["_lfs_payload"], lfs_status="complete" if tree.complete and row["_lfs_inspected"] == row["files_present"] else "partial")
        rows.append({k: v for k, v in row.items() if not k.startswith("_")})
    fields = _provenance(context, "stock", profile, classifier, start, end, "complete" if count_status == byte_status == "complete" else "partial")
    fields.update(
        files_present=len(blobs) if tree.complete or blobs else "",
        file_bytes_present=sum(r["file_bytes_present"] for r in rows if type(r["file_bytes_present"]) is int) if sizes_known or (tree.complete and not blobs) else "",
        stock_count_status=count_status, stock_bytes_status=byte_status, tree_entries_processed=len(tree.entries),
        tree_complete=str(tree.complete).lower(), stock_files_expected=len(blobs) if tree.complete else "", stock_files_processed=len(blobs),
        stock_size_files_measured=sizes_known, stock_size_files_unknown=len(blobs) - sizes_known, limitation_code=tree.limitation_code,
    )
    for metric, subtotal in (
        ("directories_present", sum(x["type"] == "tree" for x in tree.entries)),
        ("gitlinks_present", sum(x["type"] == "commit" for x in tree.entries)),
        ("symlinks_present", sum(x["mode"] == "120000" for x in blobs)),
    ):
        fields[metric] = subtotal if tree.complete or subtotal else ""
    if count_status == "unavailable":
        fields["stock_status"] = "unavailable"
    for metric in ("stock_text_files_eligible", "stock_text_files_measured", "stock_text_files_unknown", "stock_classification_units_known", "stock_classification_units_unknown"):
        fields[metric] = sum(r[metric] for r in rows) if all(isinstance(r.get(metric), int) for r in rows) else ""
    fields["classification_status"] = "complete" if tree.complete and not fields["stock_classification_units_unknown"] else count_status if not tree.complete else "partial"
    fields["stock_text_status"] = "not_observed"
    fields["lfs_status"] = "not_observed"
    if context.get("measure_text"):
        for metric in ("text_lines_present", "text_characters_present"):
            measured = [r[metric] for r in rows if isinstance(r.get(metric), int)]
            fields[metric] = sum(measured) if measured or (tree.complete and not rows) else ""
        fields["stock_text_status"] = "complete" if tree.complete and all(r["stock_text_status"] in ("complete", "not_applicable") for r in rows) else "partial"
    if context.get("inspect_lfs"):
        for metric in ("lfs_pointer_files_present", "lfs_pointer_bytes_present", "lfs_declared_payload_bytes_present"):
            fields[metric] = sum(r.get(metric, 0) for r in rows)
        fields["lfs_status"] = "complete" if tree.complete and all(r["lfs_status"] == "complete" for r in rows) else "partial"
    return fields, rows


def _apply_blob_metadata(info: dict, metadata: dict) -> None:
    supplement = metadata.get(info["sha"])
    if supplement and info.get("size") in (None, supplement["size"]):
        info.update(supplement)


def _lfs_size(content: bytes) -> int | None:
    if len(content) > 1024:
        return None
    match = re.fullmatch(rb"version https://git-lfs.github.com/spec/v1\r?\noid sha256:[0-9a-f]{64}\r?\nsize ([0-9]+)\r?\n?", content)
    return int(match.group(1)) if match else None


def _parents(node: dict) -> list[str]:
    parents = node.get("parents", [])
    if isinstance(parents, dict):
        parents = parents.get("nodes", [])
    return [str(x.get("oid") or x.get("sha")) if isinstance(x, dict) else str(x) for x in parents]


def iter_commit_file_changes(client: Any, repo: Any, node: dict) -> tuple[list[dict], bool, str]:
    """Read a complete selected diff or explicitly report its hard source cap."""
    oid = node["oid"]
    parents = _parents(node)
    is_merge = node.get("parent_count", len(parents)) > 1
    if is_merge and not parents:
        return [], False, "parent_unavailable"
    if is_merge:
        data = client.get(f"/repos/{_full_name(repo)}/compare/{parents[0]}...{oid}", {"per_page": 100, "page": 1}).data
        if not isinstance(data, dict) or not isinstance(data.get("files"), list):
            return [], False, "merge_basis_unverified"
        base, merge_base, commits = data.get("base_commit"), data.get("merge_base_commit"), data.get("commits")
        if (not isinstance(base, dict) or base.get("sha") != parents[0]
                or not isinstance(merge_base, dict) or merge_base.get("sha") != parents[0]
                or not isinstance(commits, list) or data.get("status") != "ahead"
                or not any(isinstance(commit, dict) and commit.get("sha") == oid for commit in commits)):
            return [], False, "merge_basis_unverified"
        files = data["files"]
        try:
            _validate_file_records(files, set())
        except GitHubAPIError:
            return [], False, "invalid_payload"
        return files[:300], len(files) < 300, "commit_file_cap" if len(files) >= 300 else ""
    result = []
    seen = set()
    seen_links = set()
    url = f"/repos/{_full_name(repo)}/commits/{oid}"
    params = {"per_page": 100, "page": 1}
    expected = node.get("changedFilesIfAvailable")
    for _ in range(30):
        try:
            response = client.get(url, params)
        except Exception as exc:
            return result, False, _safe_code(exc)
        data = response.data
        if not isinstance(data, dict) or data.get("sha") != oid or not isinstance(data.get("files"), list):
            return result, False, "invalid_commit_payload"
        if not isinstance(data.get("parents"), list) or any(not isinstance(parent, dict) for parent in data["parents"]):
            return result, False, "invalid_commit_payload"
        source_parents = [x.get("sha") for x in data["parents"]]
        if source_parents != parents:
            return result, False, "parent_mismatch"
        chunk = data["files"]
        try:
            _validate_file_records(chunk, seen)
        except GitHubAPIError:
            return result, False, "invalid_payload"
        result.extend(chunk)
        url = next_link(response.headers)
        if len(result) >= 3000:
            if len(result) == expected == 3000 and not url:
                return result, True, ""
            return result[:3000], False, "commit_file_cap"
        if not url:
            return result, expected is None or expected == len(result), "file_count_mismatch" if expected is not None and expected != len(result) else ""
        if not chunk or url in seen_links:
            return result, False, "pagination_stalled"
        seen_links.add(url)
        params = None
    return result, False, "commit_file_cap"


def _validate_file_records(files: list, seen: set) -> None:
    for item in files:
        path = item.get("filename") if isinstance(item, dict) else None
        if not isinstance(path, str) or not path or "\0" in path or path in seen:
            raise GitHubAPIError(None, "invalid_payload")
        previous = item.get("previous_filename")
        if (previous is not None and (not isinstance(previous, str) or not previous or "\0" in previous)
                or item.get("status") in ("renamed", "copied") and previous is None):
            raise GitHubAPIError(None, "invalid_payload")
        if item.get("status") is not None and not isinstance(item["status"], str):
            raise GitHubAPIError(None, "invalid_payload")
        for field in ("additions", "deletions"):
            amount = item.get(field)
            if amount is not None and (type(amount) is not int or amount < 0):
                raise GitHubAPIError(None, "invalid_payload")
        seen.add(path)


def _empty_coverage() -> dict:
    return {channel: {"complete": True, "expected": 0, "expected_known": True, "attempted": 0, "processed": 0, "limitations": set()} for channel in CHANNELS}


def _api_records(client: Any, repo: Any, nodes: list[dict], context: dict) -> tuple[list[dict], dict]:
    records = []
    coverage = _empty_coverage()
    for node in nodes:
        parents = _parents(node)
        channel = "merge_first_parent" if node.get("parent_count", len(parents)) > 1 else "non_merge"
        cov = coverage[channel]
        expected = node.get("changedFilesIfAvailable")
        if type(expected) is int and channel == "non_merge":
            cov["expected"] += expected
        else:
            cov["expected_known"] = False
        try:
            files, complete, limitation = iter_commit_file_changes(client, repo, node)
        except Exception as exc:
            files, complete, limitation = [], False, _safe_code(exc)
        cov["complete"] &= complete
        cov["attempted"] += 1
        cov["processed"] += int(complete)
        if limitation:
            cov["limitations"].add(limitation)
        if not files:
            continue
        before_tree = _commit_tree(client, repo, parents[0] if parents else None, node.get("parent_tree_oid"), context)
        after_tree = _commit_tree(client, repo, node["oid"], node.get("tree_oid"), context)
        cov["limitations"].update(result.limitation_code for result in (before_tree, after_tree) if not result.complete)
        before_map = {x["path"]: x for x in before_tree.entries}
        after_map = {x["path"]: x for x in after_tree.entries}
        for item in files:
            status = item.get("status", "unknown")
            path = item["filename"]
            old_path = item.get("previous_filename") or path
            before = None if status == "added" or old_path not in before_map else dict(before_map[old_path])
            after = None if status == "removed" or path not in after_map else dict(after_map[path])
            records.append({"channel": channel, "status": status, "path": path, "old_path": old_path, "before": before, "after": after, "before_known": status == "added" or before is not None, "after_known": status == "removed" or after is not None, "additions": item.get("additions"), "deletions": item.get("deletions"), "patch": item.get("patch")})
    metadata = read_blob_metadata(client, repo, [info["sha"] for record in records for info in (record["before"], record["after"]) if info and info.get("type") == "blob"])
    for record in records:
        for side in ("before", "after"):
            info = record[side]
            if info:
                _apply_blob_metadata(info, metadata)
                if context.get("measure_text") and info.get("type") == "blob":
                    info["content"] = _blob_content(client, repo, info, context)
    return records, coverage


def collect_flow(client: Any, repo: Any, commits: Iterable[dict], context: dict) -> tuple[dict, list[dict]]:
    start = now()
    classifier = context.get("classifier") or load_rules()
    nodes = list(commits)
    native_mode = context.get("git_profile", "auto")
    profile = API_PROFILE
    requested_channel = context.get("history_kind")
    if requested_channel and (requested_channel not in CHANNELS or any(_history_kind(node) != requested_channel for node in nodes)):
        raise ValueError("Invalid material history channel")
    if not nodes:
        records, coverage = [], _empty_coverage()
        if native_mode == "always":
            profile = GIT_PROFILE
    elif native_mode == "always":
        path = context.get("git_repository")
        factory = context.get("native_factory")
        if not path and not factory:
            raise RuntimeError("native_unavailable")
        records, coverage = _native_records(path or factory(repo, context.get("head_oid")), nodes, context)
        profile = GIT_PROFILE
    else:
        records, coverage = _api_records(client, repo, nodes, context)
    if native_mode == "auto" and any(x["limitations"] & {"commit_file_cap", "merge_basis_unverified", "file_count_mismatch"} for x in coverage.values()):
        factory = context.get("native_factory")
        path = context.get("git_repository")
        if factory or path:
            try:
                path = path or factory(repo, context.get("head_oid"))
                records, coverage = _native_records(path, nodes, context)
                profile = GIT_PROFILE
            except Exception:
                # The API subtotal remains explicitly partial; source methods never blend.
                for cov in coverage.values():
                    if not cov["complete"]:
                        cov["limitations"].add("native_unavailable")
    if context.get("measure_text"):
        profile += "+utf8-lf-difflib-v2"
    fields, rows = _accumulate_flow(repo, records, coverage, nodes, context, classifier, profile, start, now())
    return fields, rows


def _history_kind(node: dict) -> str:
    return "merge_first_parent" if node.get("parent_count", len(_parents(node))) > 1 else "non_merge"


def _accumulate_flow(repo: Any, records: list[dict], coverage: dict, nodes: list[dict], context: dict, classifier: Any, profile: str, start: str, end: str) -> tuple[dict, list[dict]]:
    groups = {}
    paths = {"non_merge": set(), "merge_first_parent": set()}
    def group(channel: str, dims: dict) -> dict:
        key = (channel,) + tuple(dims[k] for k in DIMENSIONS)
        if key not in groups:
            groups[key] = {**_base(repo, context, "material_flow", profile, classifier, start, end), **dims, "history_kind": channel, **dict.fromkeys(FLOW_COUNTERS + FLOW_VALUES, 0), "_paths": set(), "_known_sides": defaultdict(int), "_unknown_sides": defaultdict(int), "_line_eligibility_unknown": False, "_size_eligibility_unknown": False, "_chars_measured": 0, "_chars_unknown": 0, "_text_bytes_added": 0, "_text_bytes_deleted": 0, "_characters_added": 0, "_characters_deleted": 0}
        return groups[key]
    for record in records:
        channel = record["channel"]
        before, after = record["before"], record["after"]
        status = record["status"]
        primary_path = record["old_path"] if status == "removed" else record["path"]
        primary_info = before if status == "removed" else after
        dims = _classification(classifier, repo, primary_path, primary_info)
        row = group(channel, dims)
        row[OPERATIONS.get(status, "files_unknown")] += 1
        row["file_change_occurrences"] += 1
        row["file_changes_processed"] += 1
        row["unique_paths_occurrences_processed"] += 1
        row["_paths"].add(primary_path)
        paths[channel].add(primary_path)
        row["operation_classification_units_known" if _class_known(dims) else "operation_classification_units_unknown"] += 1
        content = dims["content_kind"]
        row["binary_file_changes" if content == "binary" else "text_file_changes" if content == "text" else "unknown_content_file_changes"] += 1
        row["content_occurrences_unknown" if content == "unknown" else "content_occurrences_measured"] += 1
        for side, endpoint_path, amount_name, bytes_name in (("before", record["old_path"], "deletions", "file_bytes_before"), ("after", record["path"], "additions", "file_bytes_after")):
            info = record[side]
            if info is None and record[f"{side}_known"]:
                continue  # structurally absent side contributes an exact zero
            side_dims = _classification(classifier, repo, endpoint_path, info)
            target = group(channel, side_dims)
            target["side_classification_units_known" if _class_known(side_dims) else "side_classification_units_unknown"] += 1
            if _kind(info) == "gitlink":
                continue
            target["size_sides_expected"] += 1
            if info and isinstance(info.get("size"), int):
                target[bytes_name] += info["size"]
                target["size_sides_measured"] += 1
                target["_known_sides"][bytes_name] += 1
            else:
                target["size_sides_unknown"] += 1
                target["_unknown_sides"][bytes_name] += 1
                if info is None:
                    target["_size_eligibility_unknown"] = True
            amount = record[amount_name]
            binary = (info or {}).get("binary")
            if record.get("diff_binary"):
                continue
            if binary is True:
                continue
            target["line_stats_eligible"] += 1
            line_metric = "lines_deleted" if side == "before" else "lines_added"
            if type(amount) is int and amount >= 0 and (binary is False or record.get("diff_binary") is False or isinstance(record.get("patch"), str) or (record.get("additions") or 0) > 0 or (record.get("deletions") or 0) > 0):
                target[line_metric] += amount
                target["line_stats_measured"] += 1
                target["_known_sides"][line_metric] += 1
            else:
                target["line_stats_unknown"] += 1
                target["_unknown_sides"][line_metric] += 1
                if binary is None:
                    target["_line_eligibility_unknown"] = True
        if context.get("measure_text"):
            _accumulate_text(group, classifier, repo, record, context)
    rows = []
    for row in groups.values():
        cov = coverage[row["history_kind"]]
        complete = cov["complete"] and context.get("history_complete", True)
        row.update(unique_changed_paths=len(row["_paths"]), file_changes_expected=row["file_changes_processed"] if complete else "", operations_status="complete" if complete else "partial", unique_paths_status="complete" if complete else "partial", line_stats_status="complete" if complete and not row["line_stats_unknown"] else "partial", endpoint_bytes_status="complete" if complete and not row["size_sides_unknown"] else "partial", classification_status="complete" if complete and not row["operation_classification_units_unknown"] and not row["side_classification_units_unknown"] else "partial", content_status="complete" if complete and not row["content_occurrences_unknown"] else "partial", limitation_code=_limitation_label(cov["limitations"]))
        for metric in FLOW_VALUES:
            if row["_unknown_sides"][metric] and not row["_known_sides"][metric]:
                row[metric] = ""
        if row["_line_eligibility_unknown"]:
            row["line_stats_eligible"] = ""
        if not row["line_stats_eligible"] and not row["line_stats_unknown"]:
            row["lines_added"] = row["lines_deleted"] = ""
            row["line_stats_status"] = "not_applicable"
        if not row["size_sides_expected"]:
            row["file_bytes_before"] = row["file_bytes_after"] = ""
            row["endpoint_bytes_status"] = "not_applicable"
        if row["_size_eligibility_unknown"] or not complete:
            row["size_sides_expected"] = ""
        if not complete:
            row["line_stats_eligible"] = ""
        row["metric_status"] = "complete" if complete and row["line_stats_status"] in ("complete", "not_applicable") and row["endpoint_bytes_status"] in ("complete", "not_applicable") else "partial"
        if context.get("measure_text"):
            for name in ("text_bytes_added", "text_bytes_deleted", "characters_added", "characters_deleted"):
                row[name] = row["_" + name] if row["_chars_measured"] else ""
            row["text_churn_status"] = "complete" if complete and not row["text_sides_unknown"] else "partial"
            if not row["text_sides_expected"]:
                row["text_churn_status"] = "not_applicable"
        else:
            row["text_churn_status"] = "not_observed"
            for name in ("text_sides_expected", "text_sides_measured", "text_sides_unknown"):
                row[name] = ""
        if profile.startswith(GIT_PROFILE):
            row["files_copied"] = ""
        rows.append(row)
    all_complete = all(x["complete"] for x in coverage.values()) and context.get("history_complete", True)
    fields = _provenance(context, "flow", profile, classifier, start, end, "complete" if all_complete and all(x["metric_status"] == "complete" for x in rows) else "partial")
    channel_counts = {channel: sum(_history_kind(node) == channel for node in nodes) for channel in CHANNELS}
    fields.update(commits=len(nodes), non_merge_commits=channel_counts["non_merge"], merge_commits=channel_counts["merge_first_parent"], flow_currency="current" if context.get("history_complete", True) else "unknown")
    for channel, prefix in (("non_merge", ""), ("merge_first_parent", "merge_")):
        subset = [r for r in rows if r["history_kind"] == channel]
        cov = coverage[channel]
        complete = cov["complete"] and context.get("history_complete", True)
        fields[prefix + "commits_expected"] = channel_counts[channel] if context.get("history_complete", True) else ""
        fields[prefix + "commits_attempted"] = cov["attempted"]
        fields[prefix + "commits_processed"] = cov["processed"]
        fields[prefix + "limitation_code"] = _limitation_label(cov["limitations"])
        for name in FLOW_COUNTERS + FLOW_VALUES + OPTIONAL_TEXT_VALUES:
            known = [r[name] for r in subset if isinstance(r.get(name), int)]
            fields[prefix + name] = sum(known) if known or (complete and not subset) else ""
            if name in FLOW_VALUES and any(r["_unknown_sides"][name] for r in subset) and not any(r["_known_sides"][name] for r in subset):
                fields[prefix + name] = ""
            if name in ("line_stats_eligible", "size_sides_expected", "text_sides_expected") and any(r.get(name) == "" for r in subset):
                fields[prefix + name] = ""
            if name.startswith("text_sides_") and not context.get("measure_text"):
                fields[prefix + name] = ""
            if name in OPTIONAL_TEXT_VALUES and not context.get("measure_text"):
                fields[prefix + name] = ""
        if profile.startswith(GIT_PROFILE):
            fields[prefix + "files_copied"] = ""
        fields[prefix + "unique_changed_paths"] = len(paths[channel]) if complete else (len(paths[channel]) if paths[channel] else "")
        fields[prefix + "file_changes_expected"] = sum(r["file_changes_processed"] for r in subset) if complete else cov["expected"] if cov["expected_known"] else ""
        for name in FLOW_STATUSES:
            values = [r[name] for r in subset]
            if complete and values and all(value == "not_applicable" for value in values):
                fields[prefix + name] = "not_applicable"
            elif complete and all(value in ("complete", "not_applicable") for value in values):
                fields[prefix + name] = "complete"
            else:
                fields[prefix + name] = "partial" if subset or cov["processed"] else "unavailable"
            if name == "text_churn_status" and not context.get("measure_text"):
                fields[prefix + name] = "not_observed"
    requested = context.get("history_kind")
    if requested:
        prefix = "merge_" if requested == "merge_first_parent" else ""
        fields["limitation_code"] = fields[prefix + "limitation_code"]
        if fields[prefix + "operations_status"] == "unavailable":
            fields["flow_status"] = "unavailable"
    return fields, [{key: value for key, value in row.items() if not key.startswith("_")} for row in rows]


def _lf_lines(text: str) -> list[str]:
    parts = text.split("\n")
    return [line + "\n" for line in parts[:-1]] + (parts[-1:] if parts[-1] else [])


def _accumulate_text(group: Any, classifier: Any, repo: Any, record: dict, context: dict) -> None:
    if record.get("diff_binary"):
        return
    endpoints = {}
    eligible = {}
    for side, path in (("before", record["old_path"]), ("after", record["path"])):
        info = record[side]
        if info is None and record[f"{side}_known"]:
            endpoints[side] = ""
            continue
        dimensions = _classification(classifier, repo, path, info)
        if dimensions["content_kind"] in ("binary", "not_applicable"):
            endpoints[side] = None
            continue
        endpoints[side] = _decode((info or {}).get("content"))
        eligible[side] = group(record["channel"], dimensions)
    before, after = endpoints["before"], endpoints["after"]
    measurable = before is not None and after is not None and time.monotonic() < context.get("deadline", float("inf"))
    if measurable:
        left, right = _lf_lines(before), _lf_lines(after)
        measurable = len(left) * len(right) <= context.get("max_text_diff_cells", 4_000_000)
    for row in eligible.values():
        row["text_sides_expected"] += 1
        row["text_sides_measured" if measurable else "text_sides_unknown"] += 1
    if not measurable:
        return
    changes = {"before": [], "after": []}
    for operation, a, b, c, d in difflib.SequenceMatcher(None, left, right, autojunk=False).get_opcodes():
        if operation != "equal":
            changes["before"].extend(left[a:b])
            changes["after"].extend(right[c:d])
    for side, sign in (("before", "deleted"), ("after", "added")):
        if side not in eligible:
            continue
        row = eligible[side]
        row["_chars_measured"] += 1
        changed = "".join(changes[side])
        row["_text_bytes_" + sign] += len(changed.encode("utf-8"))
        row["_characters_" + sign] += len(changed)


def _git(path: Any, args: list[str], input_data: bytes | None = None, native_env: dict | None = None, timeout: float = 120) -> bytes:
    env = dict(native_env if native_env is not None else os.environ)
    for key in list(env):
        if key in ("GIT_EXTERNAL_DIFF", "GIT_DIFF_OPTS", "GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS") or key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")):
            env.pop(key, None)
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1")
    command = ["git", "-c", "core.hooksPath=" + os.devnull, "-c", "core.attributesFile=" + os.devnull, "-c", "diff.renames=true", "-C", str(path), *args]
    result = subprocess.run(command, input=input_data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=timeout, check=False)
    if result.returncode:
        raise RuntimeError("native_git_failed")
    return result.stdout


def _native_records(path: Any, nodes: list[dict], context: dict) -> tuple[list[dict], dict]:
    records = []
    deadline = min(context.get("deadline", float("inf")), time.monotonic() + context.get("max_native_seconds", 120))
    def run(args: list[str], input_data: bytes | None = None) -> bytes:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError("native_budget_exhausted")
        return _git(path, args, input_data, context.get("native_env"), min(remaining, 120))
    empty_tree = run(["hash-object", "-w", "-t", "tree", "--stdin"], b"").decode().strip()
    flags = ["--no-commit-id", "-r", "-z", "--diff-algorithm=myers", "--no-indent-heuristic", "--no-ext-diff", "--no-textconv", "--ignore-submodules=none", "-M50%", "-l0"]
    for node in nodes:
        parents = _parents(node)
        before = parents[0] if parents else empty_tree
        channel = "merge_first_parent" if node.get("parent_count", len(parents)) > 1 else "non_merge"
        raw = _parse_raw(run(["diff-tree", *flags, "--raw", before, node["oid"]]))
        numbers = _parse_numstat(run(["diff-tree", *flags, "--numstat", before, node["oid"]]))
        if len(records) + len(raw) > context.get("max_native_changes", 100_000):
            raise RuntimeError("native_budget_exhausted")
        if len(raw) != len(numbers):
            raise RuntimeError("native_diff_mismatch")
        for change in raw:
            pair = (change["old_path"], change["path"])
            if pair not in numbers:
                raise RuntimeError("native_diff_mismatch")
            add, delete = numbers[pair]
            change.update(channel=channel, additions=add, deletions=delete, diff_binary=add is None, before_known=True, after_known=True)
            records.append(change)
    oids = sorted(set(info["sha"] for record in records for info in (record["before"], record["after"]) if info and info["type"] == "blob"))
    data = run(["cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)"], ("\n".join(oids) + "\n").encode()) if oids else b""
    metadata = {}
    for line in data.splitlines():
        values = line.split()
        if len(values) != 3 or values[1] != b"blob":
            raise RuntimeError("native_blob_unavailable")
        metadata[values[0].decode()] = int(values[2])
    content_cache = {}
    budget = 0
    for record in records:
        for side in ("before", "after"):
            info = record[side]
            if info and info["type"] == "blob":
                info["size"] = metadata[info["sha"]]
                oid = info["sha"]
                if oid not in content_cache and info["size"] <= context.get("max_content_bytes", 1_048_576) and budget + info["size"] <= context.get("max_total_content_bytes", 25_000_000):
                    content_cache[oid] = run(["cat-file", "blob", oid])
                    budget += info["size"]
                content = content_cache.get(oid)
                if content is not None:
                    info["content"] = content
                    kind = measured_content_kind(content)
                    info["binary"] = True if kind == "binary" else False if kind == "text" else None
    coverage = _empty_coverage()
    for channel, values in coverage.items():
        values["expected"] = sum(record["channel"] == channel for record in records)
        values["processed"] = values["attempted"] = sum(_history_kind(node) == channel for node in nodes)
    return records, coverage


def _parse_raw(data: bytes) -> list[dict]:
    items = data.split(b"\x00")
    result, index = [], 0
    while index < len(items) and items[index]:
        header = items[index].decode("ascii").split()
        index += 1
        if len(header) != 5 or not header[0].startswith(":"):
            raise ValueError("invalid_native_raw")
        old_mode, new_mode, old_oid, new_oid, status = header[0][1:], header[1], header[2], header[3], header[4][0]
        old_path = items[index].decode("utf-8", "surrogateescape")
        index += 1
        path = old_path
        if status in ("R", "C"):
            path = items[index].decode("utf-8", "surrogateescape")
            index += 1
        def info(mode: str, oid: str) -> dict | None:
            return None if set(oid) == {"0"} or mode == "000000" else {"mode": mode, "sha": oid, "type": "commit" if mode == "160000" else "blob"}
        result.append({"status": RAW_OPERATIONS.get(status, "unknown"), "old_path": old_path, "path": path, "before": info(old_mode, old_oid), "after": info(new_mode, new_oid)})
    return result


def _parse_numstat(data: bytes) -> dict:
    items = data.split(b"\x00")
    result, index = {}, 0
    while index < len(items) and items[index]:
        added, deleted, path = items[index].split(b"\t", 2)
        index += 1
        if path:
            old = new = path.decode("utf-8", "surrogateescape")
        else:
            old = items[index].decode("utf-8", "surrogateescape")
            new = items[index + 1].decode("utf-8", "surrogateescape")
            index += 2
        result[(old, new)] = (None if added == b"-" else int(added), None if deleted == b"-" else int(deleted))
    return result
