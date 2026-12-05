"""Publish an admitted daily candidate and acknowledge checkpoints after remote confirmation."""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import time
from collections.abc import Iterable
from dataclasses import dataclass
from functools import partial

import daily
import metadata
from metrics import METRICS
from state import _atomic_json, _unique, acknowledge_publication

ADMITTED = {0: "complete", 1: "degraded_required", 3: "source_unavailable", 4: "complete_with_limits"}
OBSERVATORY_REMOTE = "https://github.com/ForestTiger-GH/github-observatory"
TARGET_REF = "refs/heads/main"
MANIFEST_NAME = "publication.json"
METADATA_PATH = "metadata/repositories.csv"
MANIFEST_FIELDS = {
    "mode", "publication_id", "run_id",
    "outcome", "base_commit", "candidate_commit",
    "start_date", "end_date", "files", "diagnostics",
}
DIAGNOSTIC_MAPS = {"http_requests", "limitations"}
DIAGNOSTIC_COUNTS = {
    "native_bytes", "native_objects", "elapsed_seconds", "pending_count",
    "oldest_pending_days", "oldest_pending_runs",
}
BASE_DEPENDENCIES = ("observations", "metadata", "classification", "scripts", ".github/workflows")
ANALYTICAL_RULES = frozenset(f"classification/{name}.json" for name in (
    "languages", "format_groups", "repository_groups",
))
GIT_OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
RUN_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
PARTITION = re.compile(r"([0-9]{4})/([0-9]{4}-[0-9]{2}-[0-9]{2})\.csv")
DIGEST = re.compile(r"[0-9a-f]{64}")
DIAGNOSTIC_LABEL = re.compile(r"[a-z0-9][a-z0-9_.-]{0,95}")


class PublicationError(RuntimeError):
    """A bounded failure code suitable for operational output."""


@dataclass(frozen=True)
class Publication:
    outcome: str
    commit: str
    checkpoint: str


@dataclass(frozen=True)
class CandidateFiles:
    changes: dict[str, str]
    required: dict[str, str]


def _git(
    arguments: list[str], repository: pathlib.Path, *, publish_token: str | None = None,
) -> bytes:
    env = {
        key: value for key, value in os.environ.items()
        if key not in {"GITHUB_TOKEN", "GH_TOKEN"}
        and not key.startswith(("OBSERVATORY_", "GIT_TRACE", "GIT_CONFIG"))
        and key not in {"GIT_CURL_VERBOSE", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"}
    }
    env["GIT_TERMINAL_PROMPT"] = "0"
    if publish_token:
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        if arguments[0] in {"fetch", "push"}:
            basic = base64.b64encode(f"x-access-token:{publish_token}".encode("utf-8")).decode("ascii")
            env.update(
                GIT_CONFIG_COUNT="3",
                GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
                GIT_CONFIG_VALUE_0=f"AUTHORIZATION: basic {basic}",
                GIT_CONFIG_KEY_1="http.followRedirects",
                GIT_CONFIG_VALUE_1="false",
                GIT_CONFIG_KEY_2="credential.helper",
                GIT_CONFIG_VALUE_2="",
            )
    deadline = os.environ.get("OBSERVATORY_JOB_DEADLINE_UNIX")
    timeout = min(120, float(deadline) - time.time()) if deadline else 120
    if timeout <= 0:
        raise PublicationError(f"git_{arguments[0]}_timed_out")
    separate_group = os.name == "posix"
    with subprocess.Popen(
        ["git", "-c", f"core.hooksPath={os.devnull}", *arguments],
        cwd=repository, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        start_new_session=separate_group,
    ) as process:
        try:
            output, _ = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            try:
                if separate_group:
                    os.killpg(process.pid, signal.SIGKILL)
                else:
                    process.kill()
            except ProcessLookupError:
                pass
            process.communicate()
            raise PublicationError(f"git_{arguments[0]}_timed_out") from exc
    if process.returncode:
        # Git diagnostics may contain credential-bearing URLs or private paths.
        raise PublicationError(f"git_{arguments[0]}_failed")
    return output


def _checked_ref(raw: bytes) -> str:
    value = raw.decode("ascii").strip()
    if not GIT_OID.fullmatch(value):
        raise PublicationError("invalid_git_commit")
    return value


def capture_base(repository: pathlib.Path | None = None) -> str:
    """Capture the checkout identity before source acquisition."""
    return _checked_ref(_git(["rev-parse", "--verify", "HEAD"], repository or pathlib.Path.cwd()))


def observation_tree(commit: str, repository: pathlib.Path | None = None, *, git=None) -> str:
    """Identify the canonical observation archive in a confirmed Git commit."""
    if not GIT_OID.fullmatch(commit):
        raise PublicationError("invalid_git_commit")
    entry = (git or _git)(["ls-tree", "-z", f"{commit}^{{commit}}", "--", "observations"],
                          repository or pathlib.Path.cwd())
    details, _, path = entry.partition(b"\t")
    mode, separator, oid = details.partition(b" tree ")
    if not separator or mode != b"040000" or path != b"observations\0":
        raise PublicationError("invalid_observation_tree")
    return _checked_ref(oid)


def _date(value: object) -> str:
    if not isinstance(value, str) or not DAY.fullmatch(value):
        raise PublicationError("invalid_partition_date")
    try:
        dt.date.fromisoformat(value)
    except ValueError as exc:
        raise PublicationError("invalid_partition_date") from exc
    return value


def _day_from_relative(relative: str) -> str:
    match = PARTITION.fullmatch(relative)
    if not match or match[1] != match[2][:4]:
        raise PublicationError("invalid_partition_layout")
    return _date(match[2])


def _partition_path(data_root: pathlib.Path, relative: str) -> pathlib.Path:
    _day_from_relative(relative)
    path = data_root / relative
    if any(item.is_symlink() for item in (data_root, path.parent, path)):
        raise PublicationError("invalid_observation_path")
    if not path.is_file():
        raise PublicationError("missing_candidate_partition")
    return path


def _state_path(data_root: pathlib.Path, relative: str) -> pathlib.Path:
    if not daily.is_body_path(relative):
        raise PublicationError("invalid_body_path")
    path = data_root / relative
    parts = pathlib.PurePosixPath(relative).parts
    if any((data_root.joinpath(*parts[:index])).is_symlink() for index in range(len(parts) + 1)):
        raise PublicationError("invalid_body_path")
    if not path.is_file():
        raise PublicationError("missing_candidate_body")
    return path


def validate_observations(data_root: pathlib.Path) -> int:
    """Validate the corpus and return the number of unreferenced blocks."""
    if data_root.is_symlink() or not data_root.is_dir():
        raise PublicationError("daily_root_missing")
    found = False
    blocks, referenced = set(), set()
    for path in sorted(data_root.rglob("*")):
        relative = path.relative_to(data_root).as_posix()
        if path.is_symlink():
            raise PublicationError("invalid_observation_path")
        if path.is_dir() and re.fullmatch(r"[0-9]{4}|repositories(?:/[1-9][0-9]*)?", relative):
            continue
        if not path.is_file():
            raise PublicationError("unexpected_observation_path")
        if daily.is_body_path(relative):
            blocks.update((relative, family, digest)
                          for family, (digest, _) in daily.decode_state(relative, path.read_bytes()).items())
            continue
        day = _day_from_relative(relative)
        if not daily.read_day(data_root, day):
            raise PublicationError("empty_observation_partition")
        referenced.update(daily.body_references(data_root, day))
        found = True
    if not found:
        raise PublicationError("daily_partitions_missing")
    validate_metadata(data_root)
    return len(blocks - referenced)


def validate_metadata(data_root: pathlib.Path) -> None:
    metadata.read(_metadata_path(data_root))


def check_contract(data_root: pathlib.Path) -> None:
    """Verify the active codec on the most recent partition before acquisition."""
    days = daily.list_days(data_root)
    if not days or not daily.read_day(data_root, days[-1]):
        raise PublicationError("daily_partitions_missing")
    validate_metadata(data_root)


def _validate_diagnostics(diagnostics: object) -> None:
    def integer(value: object) -> bool:
        return type(value) is int and 0 <= value < 2**63

    if not isinstance(diagnostics, dict) or set(diagnostics) - DIAGNOSTIC_MAPS - DIAGNOSTIC_COUNTS:
        raise PublicationError("invalid_collection_diagnostics")
    if any(not integer(value) for key, value in diagnostics.items() if key in DIAGNOSTIC_COUNTS):
        raise PublicationError("invalid_collection_diagnostics")
    for key in DIAGNOSTIC_MAPS & diagnostics.keys():
        values = diagnostics[key]
        if (not isinstance(values, dict) or len(values) > 128
                or any(not isinstance(label, str) or not DIAGNOSTIC_LABEL.fullmatch(label) or GIT_OID.fullmatch(label)
                       or not integer(value)
                       for label, value in values.items())):
            raise PublicationError("invalid_collection_diagnostics")


def _validate_manifest(value: object) -> dict:
    if not isinstance(value, dict) or set(value) != MANIFEST_FIELDS:
        raise PublicationError("publication_manifest_missing_or_invalid")
    mode = value["mode"]
    if mode not in ("collect", "backfill"):
        raise PublicationError("publication_mode_invalid")
    if any(not isinstance(value[k], str) or not RUN_ID.fullmatch(value[k])
           for k in ("publication_id", "run_id")):
        raise PublicationError("publication_id_invalid")
    if type(value["outcome"]) is not int or value["outcome"] not in ADMITTED:
        raise PublicationError("collection_not_publishable")
    _validate_diagnostics(value["diagnostics"])
    base, candidate = value["base_commit"], value["candidate_commit"]
    if not isinstance(base, str) or not GIT_OID.fullmatch(base):
        raise PublicationError("publication_base_invalid")
    if candidate is not None and (not isinstance(candidate, str) or not GIT_OID.fullmatch(candidate)):
        raise PublicationError("publication_candidate_commit_invalid")
    start, end = _date(value["start_date"]), _date(value["end_date"])
    if (
        start > end
        or (mode == "collect" and start != end)
        or (dt.date.fromisoformat(end) - dt.date.fromisoformat(start)).days >= 366
    ):
        raise PublicationError("publication_date_range_invalid")
    files = value["files"]
    if not isinstance(files, dict):
        raise PublicationError("publication_paths_invalid")
    for relative, entry in files.items():
        if relative == METADATA_PATH:
            if mode != "collect":
                raise PublicationError("backfill_metadata_change")
        elif daily.is_body_path(relative):
            if mode != "collect":
                raise PublicationError("backfill_state_change")
            if pathlib.PurePosixPath(relative).stem != end:
                raise PublicationError("candidate_state_outside_scope")
        else:
            day = _day_from_relative(relative)
            if day > end or (mode == "backfill" and day < start):
                raise PublicationError("candidate_partition_outside_scope")
        if not isinstance(entry, dict) or set(entry) != {"size", "sha256"}:
            raise PublicationError("publication_file_entry_invalid")
        if type(entry["size"]) is not int or entry["size"] < 1:
            raise PublicationError("publication_size_invalid")
        if not isinstance(entry["sha256"], str) or not DIGEST.fullmatch(entry["sha256"]):
            raise PublicationError("publication_digest_invalid")
    return value


def write_manifest(
    data_root: pathlib.Path, state_root: pathlib.Path, *,
    publication_id: str, run_id: str, mode: str, outcome: int, changed_days: Iterable[str],
    base_commit: str, start_date: str, end_date: str, metadata_path: pathlib.Path | None = None,
    diagnostics: dict | None = None,
) -> None:
    """Admit completed candidate files with exact hashes as the last collection step."""
    if state_root.resolve().is_relative_to(data_root.resolve()):
        raise PublicationError("protected_state_inside_observations")
    files = {}
    referenced = set()
    for day in sorted(set(changed_days)):
        relative = daily.day_path("", _date(day)).as_posix()
        content = _partition_path(data_root, relative).read_bytes()
        files[relative] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        referenced.update(path for path, _, _ in daily.body_references(data_root, day))
    if referenced:
        checkout = data_root.resolve().parent
        pending = _pending_changes(_git, checkout, base_commit)
        for relative in sorted(referenced):
            if f"observations/{relative}" in pending:
                content = _state_path(data_root, relative).read_bytes()
                files[relative] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    if metadata_path is not None:
        if metadata_path.absolute() != metadata.path_for(data_root).absolute():
            raise PublicationError("invalid_metadata_path")
        content = _metadata_path(data_root).read_bytes()
        files[METADATA_PATH] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    candidate = _validate_manifest({
        "mode": mode, "publication_id": publication_id, "run_id": run_id, "outcome": outcome,
        "base_commit": base_commit, "candidate_commit": None, "start_date": start_date,
        "end_date": end_date, "files": files, "diagnostics": diagnostics or {},
    })
    _atomic_json(state_root / MANIFEST_NAME, candidate)


def _read_manifest(state_root: pathlib.Path) -> dict:
    path = state_root / MANIFEST_NAME
    try:
        if path.is_symlink():
            raise PublicationError("publication_manifest_missing_or_invalid")
        return _validate_manifest(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique))
    except (OSError, ValueError) as exc:
        raise PublicationError("publication_manifest_missing_or_invalid") from exc


def _load_manifest(state_root: pathlib.Path, outcome: int) -> dict:
    candidate = _read_manifest(state_root)
    if candidate["outcome"] != outcome:
        raise PublicationError("collection_exit_mismatch")
    expected_run = os.environ.get("OBSERVATORY_RUN_ID")
    if expected_run and candidate["run_id"] != expected_run:
        raise PublicationError("collection_attempt_mismatch")
    expected_mode = os.environ.get("OBSERVATORY_MODE")
    if expected_mode and candidate["mode"] != expected_mode:
        raise PublicationError("collection_mode_mismatch")
    return candidate


def resume_candidate(
    data_root: pathlib.Path, state_root: pathlib.Path, *,
    run_id: str, mode: str, base_commit: str, start_date: str, end_date: str,
) -> int | None:
    """Reuse the completed candidate for the exact attempt without acquiring again."""
    path = state_root / MANIFEST_NAME
    if not path.exists() and not path.is_symlink():
        checkout = data_root.absolute().parent
        if data_root.name == "observations" and (checkout / ".git").exists():
            if _pending_changes(_git, checkout, base_commit):
                raise PublicationError("incomplete_candidate_requires_clean_checkout")
        return None
    candidate = _read_manifest(state_root)
    if any(candidate[key] != value for key, value in {
        "run_id": run_id, "mode": mode, "start_date": start_date, "end_date": end_date,
    }.items()) or base_commit != (candidate["candidate_commit"] or candidate["base_commit"]):
        raise PublicationError("unfinished_publication_candidate")
    _verify_files(data_root, candidate)
    return candidate["outcome"]


def _git_paths(raw: bytes) -> set[str]:
    return {os.fsdecode(name) for name in raw.split(b"\0") if name}


def _pending_changes(git, checkout: pathlib.Path, base: str | None = None) -> set[str]:
    paths = ("observations", "metadata")
    revision = [base] if base else []
    changes = _git_paths(git(["diff", "--no-renames", "--name-only", "-z", *revision, "--", *paths], checkout))
    changes |= _git_paths(git(["ls-files", "--others", "-z", "--", *paths], checkout))
    return changes


def _metadata_path(data_root: pathlib.Path) -> pathlib.Path:
    path = metadata.path_for(data_root)
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        raise PublicationError("invalid_metadata_path")
    return path


def _verify_files(data_root: pathlib.Path, manifest: dict) -> CandidateFiles:
    expected, required = {}, {}
    referenced, state_files = set(), set()
    for relative, entry in manifest["files"].items():
        is_metadata = relative == METADATA_PATH
        if is_metadata:
            path = _metadata_path(data_root)
        elif daily.is_body_path(relative):
            path = _state_path(data_root, relative)
            state_files.add(relative)
        else:
            path = _partition_path(data_root, relative)
        content = path.read_bytes()
        if len(content) != entry["size"] or hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise PublicationError("candidate_digest_mismatch")
        if is_metadata:
            metadata.read(path)
        elif relative not in state_files:
            if not daily.read_day(data_root, path.stem):
                raise PublicationError("empty_candidate_file")
            referenced.update(target for target, _, _ in daily.body_references(data_root, path.stem))
        expected[relative if is_metadata else f"observations/{relative}"] = entry["sha256"]
    if not state_files <= referenced:
        raise PublicationError("unreferenced_candidate_body")
    for relative in referenced:
        path = _state_path(data_root, relative)
        git_path = f"observations/{relative}"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if expected.get(git_path, digest) != digest:
            raise PublicationError("candidate_digest_mismatch")
        required[git_path] = digest
    return CandidateFiles(expected, {**expected, **required})


def _verify_git_files(git, checkout: pathlib.Path, staged: set[str], files: CandidateFiles, *, revision: str | None = None) -> None:
    if not staged <= files.changes.keys():
        raise PublicationError("unexpected_staged_path")
    if not files.required:
        return
    algorithm = git(["rev-parse", "--show-object-format"], checkout).decode("ascii").strip()
    if algorithm not in {"sha1", "sha256"}:
        raise PublicationError("unexpected_git_object_format")
    entries = _git_blobs(git, checkout, files.required, revision)
    if not files.required.keys() <= entries.keys():
        raise PublicationError("unexpected_staged_file_mode")
    for path, digest in sorted(files.required.items()):
        content = (checkout / path).read_bytes()
        object_id = hashlib.new(algorithm, f"blob {len(content)}\0".encode("ascii") + content).hexdigest()
        if hashlib.sha256(content).hexdigest() != digest or object_id != entries[path]:
            raise PublicationError("staged_digest_mismatch")


def _git_blobs(git, checkout: pathlib.Path, paths: Iterable[str], revision: str | None) -> dict[str, str]:
    """Locate regular blobs in the pinned tree or in the stage-zero index."""
    entries = {}
    paths = sorted(set(paths))
    for offset in range(0, len(paths), 128):
        command = ["ls-tree", "-z", revision] if revision else ["ls-files", "--stage", "-z"]
        for item in git([*command, "--", *paths[offset:offset + 128]], checkout).split(b"\0"):
            if not item:
                continue
            info, raw_path = item.split(b"\t", 1)
            if revision:
                mode, kind, oid = info.split()
            else:
                mode, oid, stage = info.split()
                kind = b"blob" if stage == b"0" else b"unmerged"
            if mode != b"100644" or kind != b"blob":
                raise PublicationError("unexpected_staged_file_mode")
            entries[os.fsdecode(raw_path)] = oid.decode("ascii")
    return entries


def verify_state_transition(
    repository: pathlib.Path, base: str, changes: set[str], *,
    candidate: str | None = None, git=None, allow_removal: bool = False,
) -> None:
    """Verify current snapshot bodies and their links in the staged or committed archive."""
    git = git or _git
    state_paths = {path for path in changes if path.startswith("observations/repositories/")}
    if not state_paths:
        return
    anchors = {}
    for path in sorted(state_paths):
        if not daily.is_body_path(path.removeprefix("observations/")):
            raise PublicationError("invalid_body_path")
        day = pathlib.PurePosixPath(path).stem
        anchors[path] = daily.day_path("observations", day).as_posix()
    base_blobs = _git_blobs(git, repository, state_paths, base)
    candidate_blobs = _git_blobs(git, repository, state_paths | (set(anchors.values()) & changes), candidate)
    anchor_references = {}
    retired = set()
    for path, anchor in anchors.items():
        relative = path.removeprefix("observations/")
        previous = daily.decode_state(relative, git(["cat-file", "blob", base_blobs[path]], repository)) if path in base_blobs else {}
        blocks = (daily.decode_state(relative, git(["cat-file", "blob", candidate_blobs[path]], repository))
                  if path in candidate_blobs else {})
        if not allow_removal and previous.keys() - blocks.keys():
            raise PublicationError("candidate_body_removed")
        rid, day = pathlib.PurePosixPath(path).parent.name, pathlib.PurePosixPath(path).stem
        retired.update((rid, f"snapshot.{family}", f"{day}@{digest}")
                       for family, (digest, body) in previous.items() if blocks.get(family) != (digest, body))
        changed = {family: digest for family, (digest, body) in blocks.items()
                   if previous.get(family) != (digest, body)}
        if not changed:
            continue
        if anchor not in candidate_blobs:
            raise PublicationError("unreferenced_candidate_block")
        if anchor not in anchor_references:
            physical = daily.decode_day(git(["cat-file", "blob", candidate_blobs[anchor]], repository))
            anchor_references[anchor] = {
                (item["repository_id"], item["metric"], item["item"]) for item in physical
                if item["metric"].startswith("snapshot.")
            }
        if any((rid, f"snapshot.{family}", f"{day}@{digest}") not in anchor_references[anchor]
               for family, digest in changed.items()):
            raise PublicationError("unreferenced_candidate_block")
    if retired:
        earliest = min(item[2].split("@", 1)[0] for item in retired)
        command = (["ls-tree", "-r", "--name-only", "-z", candidate] if candidate else ["ls-files", "-z"])
        paths = _git_paths(git([*command, "--", "observations"], repository))
        partitions = {path for path in paths
                      if (match := PARTITION.fullmatch(path.removeprefix("observations/"))) and match[2] >= earliest}
        for blob in set(_git_blobs(git, repository, partitions, candidate).values()):
            physical = daily.decode_day(git(["cat-file", "blob", blob], repository))
            if any((item["repository_id"], item["metric"], item["item"]) in retired for item in physical):
                raise PublicationError("retired_snapshot_still_referenced")


def _verify_snapshot_scope(
    git, checkout: pathlib.Path, changes: set[str], base: str, manifest: dict, candidate: str | None,
) -> None:
    def day_evidence(blobs: dict[str, str], path: str) -> list[dict[str, str]]:
        if path not in blobs:
            return []
        rows = daily.decode_day(git(["cat-file", "blob", blobs[path]], checkout))
        return sorted(
            (item for item in rows if METRICS[item["metric"]].temporal in ("snapshot", "rolling")),
            key=daily.row_key,
        )

    daily_paths = set()
    for path in changes:
        if not path.startswith("observations/"):
            continue
        relative = path.removeprefix("observations/")
        if daily.is_body_path(relative):
            continue
        day = _day_from_relative(relative)
        if manifest["mode"] == "backfill" or day < manifest["end_date"]:
            daily_paths.add(path)
    if not daily_paths:
        return
    previous = _git_blobs(git, checkout, daily_paths, base)
    current = _git_blobs(git, checkout, daily_paths, candidate)
    for path in sorted(daily_paths):
        if day_evidence(previous, path) != day_evidence(current, path):
            raise PublicationError("historical_snapshot_changed")


def _fetch(git, repository: pathlib.Path) -> str:
    git(["fetch", "--no-tags", "origin", TARGET_REF], repository)
    return _checked_ref(git(["rev-parse", "--verify", "FETCH_HEAD"], repository))


def _reachable(git, repository: pathlib.Path, head: str, remote: str) -> bool:
    if head == remote:
        return True
    try:
        git(["merge-base", "--is-ancestor", head, remote], repository)
    except PublicationError:
        return False
    return True


def _publishing_git(repository: pathlib.Path):
    publish_token = os.environ.get("OBSERVATORY_PUBLISH_TOKEN")
    if os.environ.get("GITHUB_ACTIONS") == "true" and not publish_token:
        raise PublicationError("publisher_token_missing")
    if publish_token:
        git = partial(_git, publish_token=publish_token)
        for arguments in (["remote", "get-url", "--all", "origin"], ["remote", "get-url", "--push", "--all", "origin"]):
            url = git(arguments, repository).decode("utf-8").strip()
            if url not in (OBSERVATORY_REMOTE, OBSERVATORY_REMOTE + ".git"):
                raise PublicationError("unexpected_publication_remote")
        return git
    return _git


def _can_rebase(git, checkout: pathlib.Path, base: str, remote: str) -> bool:
    if not _reachable(git, checkout, base, remote):
        return False
    changed = _git_paths(git(
        ["diff", "--no-renames", "--name-only", "-z", base, remote, "--", *BASE_DEPENDENCIES], checkout,
    ))
    return not changed - ANALYTICAL_RULES


def _candidate_commit(git, checkout: pathlib.Path, state_root: pathlib.Path, base: str, files: CandidateFiles, manifest: dict) -> str:
    if not files.changes:
        return base
    git(["add", "--", *sorted(files.changes)], checkout)
    staged = _git_paths(git(["diff", "--cached", "--no-renames", "--name-only", "-z"], checkout))
    _verify_git_files(git, checkout, staged, files)
    verify_state_transition(checkout, base, staged, git=git)
    _verify_snapshot_scope(git, checkout, staged, base, manifest, None)
    if not staged:
        return base
    first, last = manifest["start_date"], manifest["end_date"]
    dates = last if first == last else f"{first} to {last}"
    verb = "Backfill" if manifest["mode"] == "backfill" else "Collect"
    git(["commit", "--message", f"{verb} repository observations {dates}"], checkout)
    head = _checked_ref(git(["rev-parse", "--verify", "HEAD"], checkout))
    manifest["candidate_commit"] = head
    _atomic_json(state_root / MANIFEST_NAME, manifest)
    return head


def _verify_candidate_commit(git, checkout: pathlib.Path, head: str, base: str, files: CandidateFiles, manifest: dict) -> None:
    parents = git(["rev-list", "--parents", "--max-count=1", head], checkout).decode("ascii").split()
    if parents != [head, base]:
        raise PublicationError("publication_candidate_commit_invalid")
    changes = _git_paths(git(["diff", "--no-renames", "--name-only", "-z", base, head], checkout))
    _verify_git_files(git, checkout, changes, files, revision=head)
    verify_state_transition(checkout, base, changes, candidate=head, git=git)
    _verify_snapshot_scope(git, checkout, changes, base, manifest, head)


def _rebase_candidate(git, checkout: pathlib.Path, state_root: pathlib.Path, remote: str, files: CandidateFiles, manifest: dict) -> str:
    git(["rebase", "--no-autostash", "--onto", remote, manifest["base_commit"]], checkout)
    head = _checked_ref(git(["rev-parse", "--verify", "HEAD"], checkout))
    _verify_candidate_commit(git, checkout, head, remote, files, manifest)
    manifest.update(base_commit=remote, candidate_commit=head)
    _atomic_json(state_root / MANIFEST_NAME, manifest)
    return head


def _confirmed(
    state_root: pathlib.Path, checkpoint_root: pathlib.Path | None, manifest: dict,
    outcome: str, commit: str, *, repository: pathlib.Path, git, checkpoint_current: bool = True,
) -> Publication:
    if not checkpoint_current:
        return Publication(outcome, commit, "skipped_advanced")
    try:
        count = acknowledge_publication(
            state_root, manifest["publication_id"], commit, checkpoint_root=checkpoint_root,
            observation_tree=observation_tree(commit, repository, git=git),
        )
    except (OSError, ValueError, PublicationError):
        return Publication(outcome, commit, "failed")
    return Publication(outcome, commit, "advanced" if count else "unchanged")


def publish(
    data_root: pathlib.Path, state_root: pathlib.Path, collection_exit: int, *,
    repository: pathlib.Path | None = None, checkpoint_root: pathlib.Path | None = None, git=None,
) -> Publication:
    """Stage only admitted paths and publish one fast-forward commit on main."""
    repository = (repository or pathlib.Path.cwd()).resolve()
    if data_root.is_symlink() or data_root.resolve() != repository / "observations":
        raise PublicationError("invalid_observations_root")
    data_root = repository / "observations"
    if state_root.is_symlink():
        raise PublicationError("state_root_not_protected")
    state_root = state_root.resolve()
    if state_root.is_relative_to(repository) or repository.is_relative_to(state_root):
        raise PublicationError("state_root_not_protected")
    manifest = _load_manifest(state_root, collection_exit)
    files = _verify_files(data_root, manifest)
    git = git or _publishing_git(repository)
    checkpoint_setting = checkpoint_root or os.environ.get("OBSERVATORY_CHECKPOINT_ROOT")
    checkpoint_root = pathlib.Path(checkpoint_setting).resolve() if checkpoint_setting else None
    if checkpoint_root is not None and (
        checkpoint_root.is_relative_to(repository) or repository.is_relative_to(checkpoint_root)
        or checkpoint_root.is_relative_to(state_root) or state_root.is_relative_to(checkpoint_root)
    ):
        raise PublicationError("checkpoint_root_not_protected")
    if git(["symbolic-ref", "HEAD"], repository).strip() != TARGET_REF.encode("ascii"):
        raise PublicationError("unexpected_publication_branch")
    base = manifest["base_commit"]
    head = _checked_ref(git(["rev-parse", "--verify", "HEAD"], repository))
    if head != (manifest["candidate_commit"] or base):
        raise PublicationError("checkout_changed_retry_collection")
    if git(["diff", "--cached", "--no-renames", "--name-only", "-z"], repository):
        raise PublicationError("unexpected_staged_path")
    pending = _pending_changes(git, repository)
    if not pending <= files.changes.keys():
        raise PublicationError("unexpected_observation_change")
    remote = _fetch(git, repository)

    if manifest["candidate_commit"]:
        _verify_candidate_commit(git, repository, head, base, files, manifest)
        if _reachable(git, repository, head, remote):
            return _confirmed(state_root, checkpoint_root, manifest, "already_published", head,
                              repository=repository, git=git, checkpoint_current=remote == head)
    if remote != base and not _can_rebase(git, repository, base, remote):
        raise PublicationError("remote_changed_retry_collection")

    if not manifest["candidate_commit"]:
        head = _candidate_commit(git, repository, state_root, base, files, manifest)
        if head == base:
            return _confirmed(state_root, checkpoint_root, manifest, "unchanged", remote, repository=repository, git=git)
        _verify_candidate_commit(git, repository, head, base, files, manifest)
    rebased = remote != base
    if rebased:
        head = _rebase_candidate(git, repository, state_root, remote, files, manifest)
        base = remote
    while True:
        try:
            # The direct parent check guarantees a fast-forward. The lease also rejects a ref rewind.
            git(["push", f"--force-with-lease={TARGET_REF}:{base}", "origin", f"{head}:{TARGET_REF}"], repository)
        except PublicationError as error:
            try:
                remote = _fetch(git, repository)
            except PublicationError:
                raise error from None
            if _reachable(git, repository, head, remote):
                return _confirmed(state_root, checkpoint_root, manifest, "already_published", head,
                                  repository=repository, git=git, checkpoint_current=remote == head)
            if rebased or remote == base or not _can_rebase(git, repository, base, remote):
                raise error
            head = _rebase_candidate(git, repository, state_root, remote, files, manifest)
            base, rebased = remote, True
        else:
            return _confirmed(state_root, checkpoint_root, manifest, "committed", head, repository=repository, git=git)


def _write_step_output(values: dict) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with pathlib.Path(output).open("a", encoding="utf-8") as handle:
            for name, value in values.items():
                handle.write(f"{name}={value}\n")


def _report(state_root: pathlib.Path | None) -> int:
    raw_exit = os.environ.get("COLLECTION_EXIT", "")
    collection = ADMITTED.get(int(raw_exit), "fatal") if raw_exit.isdecimal() else "not_started"
    publication = os.environ.get("PUBLICATION_RESULT") or "not_started"
    manifest = None
    if state_root is not None:
        try:
            manifest = _read_manifest(state_root)
        except PublicationError:
            pass
    mode = os.environ.get("OBSERVATORY_MODE", "")
    lines = [f"### Observatory {mode} execution", "", f"- Collection: {collection}", f"- Publication: {publication}"]
    fields = {
        "OBSERVATORY_RUN_ID": "Attempt",
        "EVENT_COMMIT": "Event commit",
        "CHECKOUT_COMMIT": "Checkout commit",
        "PUBLISHED_COMMIT": "Confirmed commit",
        "PUBLICATION_ERROR": "Publication failure",
        "CHECKPOINT_RESTORE": "Checkpoint restore",
        "CHECKPOINT_STATUS": "Checkpoint admission",
        "CHECKPOINT_SAVE": "Checkpoint storage",
    }
    for key, label in fields.items():
        if value := os.environ.get(key):
            lines.append(f"- {label}: {value}")
    if manifest:
        first, last = manifest["start_date"], manifest["end_date"]
        lines.append(f"- Target (UTC): {first}" + (f" to {last}" if first != last else ""))
        lines.append(f"- Admitted date files: {sum(bool(PARTITION.fullmatch(path)) for path in manifest['files'])}")
        lines.append(f"- Admitted dated state files: {sum(daily.is_body_path(path) for path in manifest['files'])}")
        names = {
            "http_requests": "HTTP attempts by resource", "limitations": "Limitation counts",
            "native_bytes": "Native bytes read", "native_objects": "Native objects read",
            "elapsed_seconds": "Collection seconds", "pending_count": "Pending flow units",
            "oldest_pending_days": "Oldest pending age in days", "oldest_pending_runs": "Oldest pending age in runs",
        }
        for key, value in sorted(manifest["diagnostics"].items()):
            text = ", ".join(f"{label}={count}" for label, count in sorted(value.items())) if isinstance(value, dict) else value
            lines.append(f"- {names[key]}: {text}")
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with pathlib.Path(summary).open("a", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
    return 0 if collection in ("complete", "complete_with_limits") and publication in (
        "committed", "already_published", "unchanged",
    ) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=pathlib.Path, default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")))
    parser.add_argument("--state-root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_STATE_ROOT"))
    parser.add_argument("--checkpoint-root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_CHECKPOINT_ROOT"))
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--collection-exit", type=int, choices=tuple(ADMITTED))
    command.add_argument("--validate-all", action="store_true")
    command.add_argument("--check-contract", action="store_true")
    command.add_argument("--report", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.report:
            return _report(args.state_root)
        if args.validate_all:
            unreferenced = validate_observations(args.data_root)
            print(f"Observation corpus validated. Unreferenced state blocks: {unreferenced}.")
            return 0
        if args.check_contract:
            check_contract(args.data_root)
            return 0
        if not args.state_root:
            raise PublicationError("publication_state_required")
        manifest = _load_manifest(args.state_root, args.collection_exit)
        _write_step_output({
            "target_start": manifest["start_date"], "target_end": manifest["end_date"],
            "base_commit": manifest["base_commit"],
            "changed_days": sum(bool(PARTITION.fullmatch(path)) for path in manifest["files"]),
        })
        result = publish(args.data_root, args.state_root, args.collection_exit, checkpoint_root=args.checkpoint_root)
        _write_step_output({
            "published_commit": result.commit, "publication_result": result.outcome, "checkpoint_status": result.checkpoint,
        })
    except (PublicationError, OSError, ValueError, csv.Error) as exc:
        code = str(exc) if isinstance(exc, PublicationError) else "publication_validation_failed"
        _write_step_output({"error_code": code, "publication_result": "failed"})
        print(code, file=sys.stderr)
        return 2
    print(f"publication={result.outcome} commit={result.commit} checkpoint={result.checkpoint}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
