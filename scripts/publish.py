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
import tempfile
import time
from collections.abc import Iterable
from contextlib import contextmanager
from dataclasses import dataclass
from functools import partial

import classification
import daily
import metadata
from metrics import METRICS
from state import _atomic_json, _unique, acknowledge_publication

ADMITTED = {0: "complete", 1: "degraded_required", 3: "source_unavailable", 4: "complete_with_limits"}
OBSERVATORY_REMOTE = "https://github.com/ForestTiger-GH/github-observatory"
TARGET_REF = "refs/heads/main"
MANIFEST_NAME = "publication.json"
RECONSTRUCTION_MANIFEST = "reconstruction.json"
VERIFICATION_RECEIPT = "verification.json"
RECONSTRUCTION_FAMILIES = {"history", "flow", "stock"}
METADATA_PATH = "metadata/repositories.csv"
MANIFEST_FIELDS = {
    "mode", "publication_id", "run_id",
    "outcome", "base_commit", "candidate_commit",
    "start_date", "end_date", "files", "diagnostics",
}
DIAGNOSTIC_MAPS = {"http_requests", "limitations"}
DIAGNOSTIC_COUNTS = {
    "native_bytes", "native_objects", "elapsed_seconds", "pending_count",
    "oldest_pending_days", "oldest_pending_runs", "accessible_repositories", "known_repositories",
    "complete_history_repositories", "new_empty_history_ranges", "stock_recovery_repositories",
    "view_buckets_missing", "view_buckets_invalid", "view_buckets_recovered",
}
BASE_DEPENDENCIES = ("observations", "metadata", "classification", "scripts", ".github/workflows", ".gitattributes")
ANALYTICAL_RULES = frozenset(f"classification/{name}.json" for name in (
    "languages", "format_groups", "repository_groups",
))
GIT_OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
RUN_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
PARTITION = re.compile(r"([0-9]{4})/([0-9]{4}-[0-9]{2}-[0-9]{2})\.csv")
DIGEST = re.compile(r"[0-9a-f]{64}")
DIAGNOSTIC_LABEL = re.compile(r"[a-z0-9][a-z0-9_.-]{0,95}")
STATE_CHECK_SOURCES = {"coverage.state": "observed", "coverage.state_reconstructed": "reconstructed"}


class PublicationError(RuntimeError):
    """A bounded failure code suitable for operational output."""


@dataclass(frozen=True)
class Publication:
    outcome: str
    commit: str
    checkpoint: str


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
        raise PublicationError("invalid_state_path")
    path = data_root / relative
    parts = pathlib.PurePosixPath(relative).parts
    if any((data_root.joinpath(*parts[:index])).is_symlink() for index in range(len(parts) + 1)):
        raise PublicationError("invalid_state_path")
    if not path.is_file():
        raise PublicationError("missing_candidate_state")
    return path


@contextmanager
def _archive_context(**fields):
    """Attach public archive coordinates without changing exception type or message."""
    try:
        yield
    except Exception as error:
        error._observatory_archive_context = {**fields, **getattr(error, "_observatory_archive_context", {})}
        raise


def validate_observations(data_root: pathlib.Path) -> int:
    """Validate the corpus and return the number of dated state files."""
    if data_root.is_symlink() or not data_root.is_dir():
        raise PublicationError("daily_root_missing")
    days, states = set(), {}
    for path in sorted(data_root.rglob("*")):
        relative = path.relative_to(data_root).as_posix()
        with _archive_context(partition="observations/" + relative):
            if path.is_symlink():
                raise PublicationError("invalid_observation_path")
            if path.is_dir() and re.fullmatch(r"[0-9]{4}|repositories(?:/[1-9][0-9]*(?:/[0-9]{4})?)?", relative):
                continue
            if not path.is_file():
                raise PublicationError("unexpected_observation_path")
            if daily.is_body_path(relative):
                states.setdefault(path.stem, []).append(path)
                continue
            days.add(_day_from_relative(relative))
    if not days:
        raise PublicationError("daily_partitions_missing")
    anchors = {}
    first_anchors = {}
    for day in sorted(days | states.keys()):
        for path in states.get(day, ()):
            rid = path.parent.parent.name
            with _archive_context(partition="observations/" + path.relative_to(data_root).as_posix(),
                                  date=day, repository_id=rid):
                for (source, family), block in daily.decode_state(path.relative_to(data_root), path.read_bytes()).items():
                    key = rid, source, family
                    first_anchors.setdefault(key, day)
                    anchors[key] = day, block
        if day in days:
            with _archive_context(partition=f"observations/{day[:4]}/{day}.csv", date=day):
                rows = daily.read_day(data_root, day)
                if not rows:
                    raise PublicationError("empty_observation_partition")
                for key, check in _state_checks(rows):
                    with _archive_context(repository_id=key[0], family=key[2]):
                        if key not in anchors:
                            raise PublicationError("state_check_has_no_prior_state")
                        anchor, block = anchors[key]
                        daily.validate_state_confirmation(check, anchor, day, block)
                for item in rows:
                    if item["metric"] == "coverage.reconstructed_range" and item["item"] in {"stock_tree", "stock_reachable"}:
                        key = item["repository_id"], "reconstructed", item["item"]
                        with _archive_context(repository_id=key[0], family=key[2]):
                            if key not in first_anchors or first_anchors[key] > item["scope_start_utc"]:
                                raise PublicationError("reconstructed_range_has_no_prior_state")
    validate_metadata(data_root)
    return sum(map(len, states.values()))


def validate_metadata(data_root: pathlib.Path, *, history: bool = True) -> None:
    with _archive_context(partition="metadata/repositories.csv"):
        metadata.read(_metadata_path(data_root))
    if history:
        with _archive_context(partition="metadata/history"):
            metadata.read_history(data_root)


def _state_checks(rows: Iterable[dict[str, str]]) -> Iterable[tuple[tuple[str, str, str], dict[str, str]]]:
    for item in rows:
        if source := STATE_CHECK_SOURCES.get(item["metric"]):
            yield (item["repository_id"], source, item["item"]), item


def _verify_state_checks(data_root: pathlib.Path, day: str, rows: list[dict[str, str]]) -> None:
    for rid, source in sorted({(rid, source) for (rid, source, _), _ in _state_checks(rows)}):
        daily.read_state_at(data_root, day, rid, source=source, confirmed=True, daily_rows=rows)


def check_contract(data_root: pathlib.Path) -> None:
    """Verify the active codec on the most recent partition before acquisition."""
    days = daily.list_days(data_root)
    if not days or not (rows := daily.read_day(data_root, days[-1])):
        raise PublicationError("daily_partitions_missing")
    _verify_state_checks(data_root, days[-1], rows)
    validate_metadata(data_root, history=False)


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
    if mode != "collect":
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
    if start != end:
        raise PublicationError("publication_date_range_invalid")
    files = value["files"]
    if not isinstance(files, dict):
        raise PublicationError("publication_paths_invalid")
    for relative, entry in files.items():
        if daily.is_body_path(relative):
            if pathlib.PurePosixPath(relative).stem != end:
                raise PublicationError("candidate_state_outside_scope")
        elif metadata.is_history_path(relative):
            if pathlib.PurePosixPath(relative).stem != end[:4]:
                raise PublicationError("candidate_metadata_history_outside_scope")
        elif relative != METADATA_PATH:
            day = _day_from_relative(relative)
            if day > end:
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
    changed_states: Iterable[str | pathlib.Path] = (),
    changed_metadata_history: Iterable[str | pathlib.Path] = (), diagnostics: dict | None = None,
) -> None:
    """Admit completed candidate files with exact hashes as the last collection step."""
    if state_root.resolve().is_relative_to(data_root.resolve()):
        raise PublicationError("protected_state_inside_observations")
    files = {}
    for day in sorted(set(changed_days)):
        relative = daily.day_path("", _date(day)).as_posix()
        content = _partition_path(data_root, relative).read_bytes()
        files[relative] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    for relative in sorted({path.as_posix() if isinstance(path, pathlib.Path) else path for path in changed_states}):
        content = _state_path(data_root, relative).read_bytes()
        files[relative] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    if metadata_path is not None:
        if metadata_path.absolute() != metadata.path_for(data_root).absolute():
            raise PublicationError("invalid_metadata_path")
        content = _metadata_path(data_root).read_bytes()
        files[METADATA_PATH] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    for relative in sorted({path.as_posix() if isinstance(path, pathlib.Path) else path for path in changed_metadata_history}):
        content = _metadata_history_path(data_root, relative).read_bytes()
        files[relative] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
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


def _metadata_history_path(data_root: pathlib.Path, relative: str) -> pathlib.Path:
    if not metadata.is_history_path(relative):
        raise PublicationError("invalid_metadata_history_path")
    path = data_root.parent / relative
    if any(item.is_symlink() for item in (path, path.parent, path.parent.parent, path.parent.parent.parent)):
        raise PublicationError("invalid_metadata_history_path")
    if not path.is_file():
        raise PublicationError("missing_candidate_metadata_history")
    return path


def _verify_files(data_root: pathlib.Path, manifest: dict) -> dict[str, str]:
    expected = {}
    state_days, rows_by_day = set(), {}
    for relative, entry in manifest["files"].items():
        is_metadata = relative == METADATA_PATH
        is_history = metadata.is_history_path(relative)
        is_state = daily.is_body_path(relative)
        if is_metadata:
            path = _metadata_path(data_root)
        elif is_history:
            path = _metadata_history_path(data_root, relative)
        elif is_state:
            path = _state_path(data_root, relative)
        else:
            path = _partition_path(data_root, relative)
        content = path.read_bytes()
        if len(content) != entry["size"] or hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise PublicationError("candidate_digest_mismatch")
        if is_metadata:
            metadata.read(path)
        elif is_history:
            metadata.read_history_bytes(relative, content)
        elif is_state:
            daily.decode_state(relative, content)
            state_days.add(path.stem)
        else:
            rows = daily.read_day(data_root, path.stem)
            if not rows:
                raise PublicationError("empty_candidate_file")
            rows_by_day[path.stem] = rows
        expected[relative if is_metadata or is_history else f"observations/{relative}"] = entry["sha256"]
    for day in sorted(state_days | rows_by_day.keys()):
        rows = rows_by_day[day] if day in rows_by_day else daily.read_day(data_root, day)
        _verify_state_checks(data_root, day, rows)
    return expected


def _verify_git_files(git, checkout: pathlib.Path, staged: set[str], files: dict[str, str], *, revision: str | None = None) -> None:
    if not staged <= files.keys():
        raise PublicationError("unexpected_staged_path")
    if not files:
        return
    algorithm = git(["rev-parse", "--show-object-format"], checkout).decode("ascii").strip()
    if algorithm not in {"sha1", "sha256"}:
        raise PublicationError("unexpected_git_object_format")
    entries = _git_blobs(git, checkout, files, revision)
    if not files.keys() <= entries.keys():
        raise PublicationError("unexpected_staged_file_mode")
    for path, digest in sorted(files.items()):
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


def _verify_state_transition(
    repository: pathlib.Path, base: str, changes: set[str], *,
    candidate: str | None = None, git=None,
) -> None:
    """A collection can refine observed state and must retain independent evidence."""
    git = git or _git
    state_paths = {path for path in changes if path.startswith("observations/repositories/")}
    if not state_paths:
        return
    base_blobs = _git_blobs(git, repository, state_paths, base)
    candidate_blobs = _git_blobs(git, repository, state_paths, candidate)
    for path in sorted(state_paths):
        relative = path.removeprefix("observations/")
        if not daily.is_body_path(relative):
            raise PublicationError("invalid_state_path")
        previous = (daily.decode_state(relative, git(["cat-file", "blob", base_blobs[path]], repository))
                    if path in base_blobs else {})
        current = (daily.decode_state(relative, git(["cat-file", "blob", candidate_blobs[path]], repository))
                  if path in candidate_blobs else {})
        if previous.keys() - current.keys():
            raise PublicationError("candidate_state_family_removed")
        if any(key[0] != "observed" and previous.get(key) != current.get(key) for key in current):
            raise PublicationError("candidate_independent_state_changed")


def _verify_metadata_history_transition(
    git, checkout: pathlib.Path, changes: set[str], base: str, day: str, candidate: str | None,
) -> None:
    paths = {path for path in changes if metadata.is_history_path(path)}
    if not paths:
        return
    previous = _git_blobs(git, checkout, paths, base)
    current = _git_blobs(git, checkout, paths, candidate)

    def rows(blobs, path):
        if path not in blobs:
            return {}
        return {row["date_utc"]: row for row in metadata.read_history_bytes(
            path, git(["cat-file", "blob", blobs[path]], checkout),
        )}

    for path in sorted(paths):
        before, after = rows(previous, path), rows(current, path)
        for date in before.keys() | after.keys():
            old, new = before.get(date), after.get(date)
            if old == new:
                continue
            if date != day or new is None or new["source_commit"] or new["time_basis"] != "source_observation":
                raise PublicationError("candidate_independent_metadata_history_changed")
            if old and (old["source_commit"] or metadata._stamp(new["observed_at"]) <= metadata._stamp(old["observed_at"])):
                raise PublicationError("candidate_independent_metadata_history_changed")


def _only_view_recoveries(before: list[dict], after: list[dict], day: str, target: str,
                          source_clocks: dict[str, str]) -> bool:
    """Allow only verified late views pairs and preserve all other dated evidence."""
    previous = {row["repository_id"]: row for row in before if row["metric"] == "coverage.traffic_views"}
    recovered = set()
    for row in after:
        rid = row["repository_id"]
        if (row["metric"] == "coverage.traffic_views" and row["status"] == "complete"
                and row["time_basis"] == "source_observation" and row["observed_at"] == source_clocks.get(rid)
                and daily.recoverable_views(previous.get(rid), day, target, row["observed_at"])
                and row["repository"] == previous[rid]["repository"]):
            recovered.add(rid)

    def protected(rows):
        return [row for row in rows
                if row["repository_id"] not in recovered or METRICS[row["metric"]].family != "views"]

    return bool(recovered) and protected(before) == protected(after)


def _verify_dated_scope(
    git, checkout: pathlib.Path, changes: set[str], base: str, manifest: dict, candidate: str | None,
) -> None:
    independent_state = {"coverage.state_reconstructed", "coverage.reconstructed_range"}
    traffic = {"views", "clones", "paths", "referrers"}

    def day_evidence(blobs: dict[str, str], path: str) -> list[dict[str, str]]:
        if path not in blobs:
            return []
        date = _day_from_relative(path.removeprefix("observations/"))
        physical = daily.decode_day(git(["cat-file", "blob", blobs[path]], checkout))
        rows = daily.expand_day(physical, date)
        return sorted(
            (item for item in rows if item["metric"] in STATE_CHECK_SOURCES or item["metric"] in independent_state
             or METRICS[item["metric"]].family in traffic),
            key=daily.row_key,
        )

    target_path = daily.day_path("observations", manifest["end_date"]).as_posix()
    daily_paths = {path for path in changes if path.startswith("observations/")
                   and not daily.is_body_path(path.removeprefix("observations/"))}
    if not daily_paths:
        return
    previous = _git_blobs(git, checkout, daily_paths, base)
    current = _git_blobs(git, checkout, daily_paths, candidate)
    # Read the target first. A late pair must share that repository's new views acquisition.
    view_clocks = {}
    for path in sorted(daily_paths, key=lambda p: (p != target_path, p)):
        before, after = day_evidence(previous, path), day_evidence(current, path)
        earlier = {daily.row_key(row) for row in before}
        after = [row for row in after if not (
            row["metric"] == "coverage.reconstructed_range" and row["item"] in {"history", "flow"}
            and row["scope_end_utc"] <= manifest["end_date"] and daily.row_key(row) not in earlier
        )]
        if path == target_path:
            if ([row for row in before if row["metric"] in independent_state]
                    != [row for row in after if row["metric"] in independent_state]):
                raise PublicationError("candidate_independent_state_changed")
            complete = {(row["repository_id"], METRICS[row["metric"]].family) for row in before
                        if METRICS[row["metric"]].family in traffic
                        and METRICS[row["metric"]].control and row["status"] == "complete"}

            def settled(rows):
                return [row for row in rows if (row["repository_id"], METRICS[row["metric"]].family) in complete]

            if settled(before) != settled(after):
                raise PublicationError("candidate_complete_traffic_changed")
            previous_views = {row["repository_id"]: row for row in before if row["metric"] == "coverage.traffic_views"}
            view_clocks = {
                row["repository_id"]: row["observed_at"] for row in after
                if row["metric"] == "coverage.traffic_views" and row["time_basis"] == "source_observation"
                and (row["status"] == "complete" or
                     (row["status"] == "not_observed" and row["reason"] == "bucket_omitted"))
                and row != previous_views.get(row["repository_id"])
            }
            continue
        if before != after and not _only_view_recoveries(
                before, after, pathlib.PurePosixPath(path).stem, manifest["end_date"], view_clocks):
            raise PublicationError("historical_dated_evidence_changed")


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


def _candidate_commit(git, checkout: pathlib.Path, state_root: pathlib.Path, base: str, files: dict[str, str], manifest: dict) -> str:
    if not files:
        return base
    git(["add", "--", *sorted(files)], checkout)
    staged = _git_paths(git(["diff", "--cached", "--no-renames", "--name-only", "-z"], checkout))
    _verify_git_files(git, checkout, staged, files)
    _verify_state_transition(checkout, base, staged, git=git)
    _verify_dated_scope(git, checkout, staged, base, manifest, None)
    _verify_metadata_history_transition(git, checkout, staged, base, manifest["end_date"], None)
    if not staged:
        return base
    git(["commit", "--message", f"Collect repository observations {manifest['end_date']}"], checkout)
    head = _checked_ref(git(["rev-parse", "--verify", "HEAD"], checkout))
    manifest["candidate_commit"] = head
    _atomic_json(state_root / MANIFEST_NAME, manifest)
    return head


def _verify_candidate_commit(git, checkout: pathlib.Path, head: str, base: str, files: dict[str, str], manifest: dict) -> None:
    parents = git(["rev-list", "--parents", "--max-count=1", head], checkout).decode("ascii").split()
    if parents != [head, base]:
        raise PublicationError("publication_candidate_commit_invalid")
    changes = _git_paths(git(["diff", "--no-renames", "--name-only", "-z", base, head], checkout))
    _verify_git_files(git, checkout, changes, files, revision=head)
    _verify_state_transition(checkout, base, changes, candidate=head, git=git)
    _verify_dated_scope(git, checkout, changes, base, manifest, head)
    _verify_metadata_history_transition(git, checkout, changes, base, manifest["end_date"], head)


def _rebase_candidate(git, checkout: pathlib.Path, state_root: pathlib.Path, remote: str, files: dict[str, str], manifest: dict) -> str:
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
    if not pending <= files.keys():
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


def _reconstruction_path(relative: str) -> tuple[str, str, str]:
    if relative.startswith("observations/"):
        path = relative.removeprefix("observations/")
        if daily.is_body_path(path):
            parts = path.split("/")
            return "state", parts[1], _day_from_relative("/".join(parts[2:]))
        return "day", "", _day_from_relative(path)
    if relative == METADATA_PATH or metadata.is_history_path(relative):
        return "metadata", "", ""
    raise PublicationError("invalid_reconstruction_path")


def _candidate_content(candidate: pathlib.Path, relative: str) -> bytes | None:
    _reconstruction_path(relative)
    path = candidate / relative
    if any(item.is_symlink() for item in (path, *path.parents) if item == candidate or item.is_relative_to(candidate)):
        raise PublicationError("invalid_reconstruction_path")
    if path.exists():
        if not path.is_file():
            raise PublicationError("invalid_reconstruction_path")
        return path.read_bytes()
    return None


def _reconstruction_changes(candidate: pathlib.Path, repository: pathlib.Path, base: str, *, git=_git) -> dict:
    tree = git(["ls-tree", "-r", "-z", f"{base}^{{commit}}", "--", "observations", "metadata"], repository)
    original = {}
    for record in tree.split(b"\0"):
        if not record:
            continue
        entry, name = record.split(b"\t", 1)
        mode, kind, oid = entry.decode("ascii").split()
        relative = os.fsdecode(name)
        _reconstruction_path(relative)
        if mode not in {"100644", "100755"} or kind != "blob":
            raise PublicationError("invalid_reconstruction_base_tree")
        original[relative] = oid
    object_format = git(["rev-parse", "--show-object-format"], repository).decode("ascii").strip()
    changes = {}
    for directory in ("observations", "metadata"):
        root = candidate / directory
        if root.is_symlink() or not root.is_dir():
            raise PublicationError("invalid_reconstruction_path")
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise PublicationError("invalid_reconstruction_path")
            if path.is_dir():
                continue
            relative = path.relative_to(candidate).as_posix()
            payload = _candidate_content(candidate, relative)
            git_digest = hashlib.new(object_format)
            git_digest.update(f"blob {len(payload)}\0".encode("ascii"))
            git_digest.update(payload)
            if git_digest.hexdigest() != original.pop(relative, None):
                changes[relative] = hashlib.sha256(payload).hexdigest()
    return {**changes, **dict.fromkeys(original)}


def _validate_reconstruction_manifest(manifest: object) -> dict:
    if not isinstance(manifest, dict) or set(manifest) != {"base_commit", "scopes", "files", "measurement_rules"}:
        raise PublicationError("invalid_reconstruction_manifest")
    base, scopes, files, rules = (manifest[name] for name in ("base_commit", "scopes", "files", "measurement_rules"))
    if (not isinstance(base, str) or not GIT_OID.fullmatch(base) or not isinstance(scopes, list)
            or not scopes or not isinstance(files, dict) or not isinstance(rules, str) or not DIGEST.fullmatch(rules)):
        raise PublicationError("invalid_reconstruction_manifest")
    for scope in scopes:
        if not isinstance(scope, dict) or set(scope) != {"repository_id", "head_oid", "family", "start", "end"}:
            raise PublicationError("invalid_reconstruction_scope")
        if any(not isinstance(value, str) for value in scope.values()):
            raise PublicationError("invalid_reconstruction_scope")
        if (not metadata.ID.fullmatch(scope["repository_id"]) or scope["family"] not in RECONSTRUCTION_FAMILIES
                or scope["head_oid"] and not GIT_OID.fullmatch(scope["head_oid"])
                or _date(scope["start"]) > _date(scope["end"])
                or scope["end"] >= dt.datetime.now(dt.timezone.utc).date().isoformat()):
            raise PublicationError("invalid_reconstruction_scope")
    if len({tuple(sorted(scope.items())) for scope in scopes}) != len(scopes):
        raise PublicationError("repeated_reconstruction_scope")
    for relative, digest in files.items():
        if not isinstance(relative, str) or _reconstruction_path(relative)[0] == "metadata":
            raise PublicationError("invalid_reconstruction_path")
        if digest is not None and (not isinstance(digest, str) or not DIGEST.fullmatch(digest)):
            raise PublicationError("invalid_reconstruction_digest")
    return manifest


def write_reconstruction_manifest(candidate: pathlib.Path, repository: pathlib.Path,
                                  base_commit: str, scopes: list[dict], *, measurement_rules: str) -> None:
    """Record the complete Git-only candidate delta in the protected output."""
    if not GIT_OID.fullmatch(base_commit) or candidate.is_symlink():
        raise PublicationError("invalid_reconstruction_base")
    files = _reconstruction_changes(candidate, repository, base_commit)
    manifest = _validate_reconstruction_manifest({
        "base_commit": base_commit, "scopes": scopes, "files": files, "measurement_rules": measurement_rules,
    })
    (candidate / VERIFICATION_RECEIPT).unlink(missing_ok=True)
    _atomic_json(candidate / RECONSTRUCTION_MANIFEST, manifest)


def read_reconstruction_manifest(candidate: pathlib.Path, *, repository: pathlib.Path | None = None) -> dict:
    """Read the reconstruction scope and bind it to the candidate contents."""
    path = candidate / RECONSTRUCTION_MANIFEST
    if candidate.is_symlink() or path.is_symlink():
        raise PublicationError("invalid_reconstruction_manifest")
    manifest = _validate_reconstruction_manifest(json.loads(path.read_bytes(), object_pairs_hook=_unique))
    for relative, expected in manifest["files"].items():
        payload = _candidate_content(candidate, relative)
        if (hashlib.sha256(payload).hexdigest() if payload is not None else None) != expected:
            raise PublicationError("candidate_digest_mismatch")
    if repository is not None and _reconstruction_changes(candidate, repository, manifest["base_commit"]) != manifest["files"]:
        raise PublicationError("reconstruction_manifest_delta_mismatch")
    return manifest


def _reconstruction_receipt(candidate, manifest):
    path = candidate / VERIFICATION_RECEIPT
    if path.is_symlink() or not path.is_file():
        raise PublicationError("reconstruction_full_verification_required")
    receipt = json.loads(path.read_bytes(), object_pairs_hook=_unique)
    digest = hashlib.sha256((candidate / RECONSTRUCTION_MANIFEST).read_bytes()).hexdigest()
    if receipt != {"manifest_sha256": digest, "level": "full", "issues": [], "verified_scopes": manifest["scopes"]}:
        raise PublicationError("reconstruction_full_verification_required")


def _observed_groups(payload: bytes | None, day: str) -> dict:
    groups = {}
    rows = daily.expand_day(daily.decode_day(payload), day) if payload is not None else []
    for row in rows:
        metric, rid, item = (row[field] for field in ("metric", "repository_id", "item"))
        family = METRICS[metric].family
        if metric == "coverage.discovery" and row["status"] == "not_observed":
            # The placeholder can coexist with dated evidence but is not a discovery measurement.
            key = "placeholder", "", ""
        elif family in {"history", "flow"}:
            key = "git", rid, ""
        elif metric in {"coverage.reconstructed_range", "coverage.state_reconstructed"}:
            key = metric, rid, item
        else:
            key = "independent", rid, family
        groups.setdefault(key, []).append(row)
    return {key: sorted(rows, key=daily.row_key) for key, rows in groups.items()}


def _in_scope(scopes, rid, families, start, end):
    return any(scope["repository_id"] == rid and scope["family"] in families
               and scope["start"] <= end and scope["end"] >= start for scope in scopes)


def _allowed_day_change(key, before, after, day, scopes):
    kind, rid, item = key
    if kind == "placeholder":
        return any(scope["start"] <= day <= scope["end"] for scope in scopes) or bool(before) and not after
    if kind == "git":
        old, new = ({daily.row_key(row): row for row in rows} for rows in (before, after))
        families = {METRICS[(old.get(key) or new[key])["metric"]].family
                    for key in old.keys() | new.keys() if old.get(key) != new.get(key)}
        # A Flow census and its population proof are inseparable. History-only work
        # can retain existing Flow evidence but cannot claim to have measured it.
        return all(_in_scope(scopes, rid, {"flow"} if family == "flow" else {"flow", "history"}, day, day)
                   for family in families)
    if kind == "coverage.state_reconstructed":
        return _in_scope(scopes, rid, {"stock"}, day, day)
    if kind == "coverage.reconstructed_range":
        family = "stock" if item in {"stock_tree", "stock_reachable"} else item
        if not after and family == "stock":
            return all(_in_scope(scopes, rid, {family}, row["scope_start_utc"], row["scope_end_utc"])
                       for row in before)
        if family == "stock":
            # A clipped old interval can keep its original proof on an unaffected prefix or suffix.
            return any(scope["repository_id"] == rid and scope["family"] == family for scope in scopes)
        return all(_in_scope(scopes, rid, {family}, row["scope_start_utc"], row["scope_end_utc"])
                   for row in before + after)
    return False


def _merge_reconstruction_file(worktree, relative, before, submitted, remote, scopes):
    kind, rid, day = _reconstruction_path(relative)
    destination = worktree / relative
    if kind == "state":
        state_path = relative.removeprefix("observations/")
        decode = lambda content: daily.decode_state(state_path, content) if content is not None else {}
        base, local, current = (decode(content) for content in (before, submitted, remote))
        allowed = lambda key: key[0] == "reconstructed" and any(
            scope["repository_id"] == rid and scope["family"] == "stock" and scope["start"] <= day for scope in scopes
        )
    else:
        base, local, current = (_observed_groups(content, day) for content in (before, submitted, remote))
        allowed = lambda key: _allowed_day_change(key, base.get(key, []), local.get(key, []), day, scopes)
    merged = dict(current)
    for key in base.keys() | local.keys():
        old, new, head = (entries.get(key) for entries in (base, local, current))
        if old == new:
            continue
        if not allowed(key):
            raise PublicationError("reconstruction_independent_evidence_changed")
        if kind == "day" and key[0] == "placeholder" and any(scope[2] == "discovery" for scope in current):
            continue
        if head != old and head != new:
            raise PublicationError("reconstruction_publication_conflict")
        if new is not None:
            merged[key] = new
        else:
            merged.pop(key, None)
    if merged == current:
        return
    if not merged:
        destination.unlink(missing_ok=True)
    elif kind == "state":
        daily._write_bytes(destination, daily.encode_state(merged))
    else:
        daily.write_day(worktree / "observations", day, [row for rows in merged.values() for row in rows])


def _check_concurrent_stock(candidate, repository, base, remote, scopes, files, git):
    stock = {scope["repository_id"] for scope in scopes if scope["family"] == "stock"}
    if not stock or base == remote:
        return
    paths = _git_paths(git(["diff", "--no-renames", "--name-only", "-z", base, remote, "--", "observations"], repository))
    previous, current = (_git_blobs(git, repository, paths, commit) for commit in (base, remote))

    def stock_groups(relative, content):
        kind, rid, day = _reconstruction_path(relative)
        if not content:
            return {}
        if kind == "state":
            return {key: block for key, block in daily.decode_state(relative.removeprefix("observations/"), content).items()
                    if key[0] == "reconstructed" and rid in stock}
        return {key: rows for key, rows in _observed_groups(content, day).items() if key[1] in stock
                and (key[0] == "coverage.state_reconstructed" or key[0] == "coverage.reconstructed_range"
                     and key[2] in {"stock_tree", "stock_reachable"})}

    for relative in paths:
        if _reconstruction_path(relative)[0] == "state" and _reconstruction_path(relative)[1] not in stock:
            continue
        before, after = (stock_groups(relative, git(["cat-file", "blob", blobs[relative]], repository))
                         if relative in blobs else {} for blobs in (previous, current))
        if before != after and (relative not in files or stock_groups(
                relative, _candidate_content(candidate, relative)) != after):
            raise PublicationError("reconstruction_concurrent_stock_conflict")


def _verify_stock_boundaries(candidate, worktree, files, scopes):
    """An out-of-scope body can only anchor already confirmed Stock evidence."""
    root = worktree / "observations"
    ranges = None
    for relative in files:
        kind, rid, day = _reconstruction_path(relative)
        if kind != "state" or _in_scope(scopes, rid, {"stock"}, day, day):
            continue
        state_path = relative.removeprefix("observations/")
        previous, after = (daily.decode_state(state_path, payload) if payload is not None else {}
                           for payload in (_candidate_content(worktree, relative), _candidate_content(candidate, relative)))
        for key in previous.keys() | after.keys():
            if key[0] != "reconstructed" or previous.get(key) == after.get(key):
                continue
            if ranges is None:
                ranges = daily.reconstruction_ranges(root)
            known = daily.read_state_at(root, day, rid, source="reconstructed", confirmed=True, family=key[1],
                                        range_index=ranges)
            if key in previous or key not in after or key[1] not in known or not daily._matching_state(known[key[1]][1], after[key]):
                raise PublicationError("reconstruction_stock_boundary_changed")


def publish_reconstruction(candidate: pathlib.Path, *, repository: pathlib.Path | None = None, git=None) -> Publication:
    """Apply a verified reconstruction to the current main and push one direct child."""
    repository = (repository or pathlib.Path.cwd()).resolve()
    if candidate.is_symlink():
        raise PublicationError("invalid_reconstruction_path")
    candidate = candidate.resolve()
    if any(candidate.is_relative_to(repository / name) for name in ("observations", "metadata", ".git")):
        raise PublicationError("invalid_reconstruction_path")
    git = git or _publishing_git(repository)
    manifest = read_reconstruction_manifest(candidate)
    _reconstruction_receipt(candidate, manifest)
    validate_observations(candidate / "observations")
    base, scopes, files = (manifest[key] for key in ("base_commit", "scopes", "files"))
    if _reconstruction_changes(candidate, repository, base, git=git) != files:
        raise PublicationError("reconstruction_manifest_delta_mismatch")
    original = _git_blobs(git, repository, files, base)
    remote = _fetch(git, repository)
    if not _reachable(git, repository, base, remote):
        raise PublicationError("reconstruction_base_not_on_main")
    rule_paths = {name: f"classification/{name}" for name in classification.MEASUREMENT_RULE_FILES}
    rule_blobs = _git_blobs(git, repository, rule_paths.values(), remote)
    remote_rules = {name: git(["cat-file", "blob", rule_blobs[path]], repository) if path in rule_blobs else None
                    for name, path in rule_paths.items()}
    if classification.measurement_rules_digest(remote_rules) != manifest["measurement_rules"]:
        raise PublicationError("reconstruction_measurement_rules_changed")
    _check_concurrent_stock(candidate, repository, base, remote, scopes, files, git)
    with _publication_worktree(repository, remote, git) as worktree:
        _verify_stock_boundaries(candidate, worktree, files, scopes)
        # Write state bodies first so the calendar encoder sees the merged anchors.
        for relative in sorted(files, key=lambda path: (_reconstruction_path(path)[0] == "day", path)):
            before = git(["cat-file", "blob", original[relative]], repository) if relative in original else None
            submitted = _candidate_content(candidate, relative)
            if (hashlib.sha256(submitted).hexdigest() if submitted is not None else None) != files[relative]:
                raise PublicationError("candidate_digest_mismatch")
            current = _candidate_content(worktree, relative)
            _merge_reconstruction_file(worktree, relative, before, submitted, current, scopes)
        validate_observations(worktree / "observations")
        pending = _pending_changes(git, worktree)
        if not pending <= files.keys():
            raise PublicationError("unexpected_observation_change")
        return _push_verified_workspace(repository, worktree, remote, pending, "Publish verified repository history", git)


@contextmanager
def _publication_worktree(repository, remote, git):
    with tempfile.TemporaryDirectory(prefix="observatory-publish-") as temporary:
        worktree = pathlib.Path(temporary) / "main"
        git(["worktree", "add", "--detach", os.fspath(worktree), remote], repository)
        try:
            yield worktree
        finally:
            git(["worktree", "remove", "--force", os.fspath(worktree)], repository)


def _push_verified_workspace(repository, worktree, remote, pending, message, git):
    if not pending:
        return Publication("unchanged", remote, "unchanged")
    git(["add", "-A", "--", "observations", "metadata"], worktree)
    git(["commit", "--message", message], worktree)
    head = _checked_ref(git(["rev-parse", "--verify", "HEAD"], worktree))
    if git(["rev-list", "--parents", "-1", head], worktree).decode("ascii").split() != [head, remote]:
        raise PublicationError("publication_candidate_commit_invalid")
    if _fetch(git, repository) != remote:
        raise PublicationError("observatory_main_advanced_retry_publication")
    try:
        git(["push", "origin", f"{head}:{TARGET_REF}"], worktree)
    except PublicationError:
        if not _reachable(git, repository, head, _fetch(git, repository)):
            raise
        return Publication("already_published", head, "unchanged")
    return Publication("committed", head, "unchanged")


def publish_archive(start: str, end: str, *, repository: pathlib.Path | None = None, git=None) -> Publication:
    """Regenerate admissible provider evidence from the sealed archive against current main."""
    from metadata_archive import recover

    repository = (repository or pathlib.Path.cwd()).resolve()
    git = git or _publishing_git(repository)
    remote = _fetch(git, repository)
    with _publication_worktree(repository, remote, git) as worktree:
        with tempfile.TemporaryDirectory(prefix="observatory-archive-") as temporary:
            candidate = pathlib.Path(temporary) / "archive"
            recover(repository, worktree / "observations", candidate, _date(start), _date(end))
            changes = _reconstruction_changes(candidate, repository, remote, git=git)
            if METADATA_PATH in changes:
                raise PublicationError("archive_latest_metadata_changed")
            for relative, digest in changes.items():
                contents = _candidate_content(candidate, relative)
                if contents is None or hashlib.sha256(contents).hexdigest() != digest:
                    raise PublicationError("invalid_archive_candidate_change")
                daily._write_bytes(worktree / relative, contents)
        validate_observations(worktree / "observations")
        pending = _pending_changes(git, worktree)
        if pending != changes.keys():
            raise PublicationError("archive_unexpected_observation_change")
        return _push_verified_workspace(repository, worktree, remote, pending, "Recover sealed GitHub observations", git)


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
        lines.append(f"- Admitted descriptive history files: {sum(metadata.is_history_path(path) for path in manifest['files'])}")
        names = {
            "http_requests": "HTTP attempts by resource", "limitations": "Limitation counts",
            "native_bytes": "Native bytes read", "native_objects": "Native objects read",
            "elapsed_seconds": "Collection seconds", "pending_count": "Pending flow units",
            "oldest_pending_days": "Oldest pending age in days", "oldest_pending_runs": "Oldest pending age in runs",
            "accessible_repositories": "Accessible repositories", "known_repositories": "Known repositories",
            "complete_history_repositories": "Repositories with complete history", "new_empty_history_ranges": "New empty history ranges",
            "stock_recovery_repositories": "Repositories with historical Stock gaps",
            "view_buckets_missing": "Repositories missing target-day views",
            "view_buckets_invalid": "Invalid late views buckets skipped",
            "view_buckets_recovered": "Omitted daily views buckets recovered",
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
    command.add_argument("--reconstruction", type=pathlib.Path)
    command.add_argument("--archive", action="store_true", help="Recover sealed provider observations into current main")
    command.add_argument("--validate-all", action="store_true")
    command.add_argument("--check-contract", action="store_true")
    command.add_argument("--report", action="store_true")
    parser.add_argument("--start", help="First archive date, YYYY-MM-DD UTC")
    parser.add_argument("--end", help="Last archive date, YYYY-MM-DD UTC")
    args = parser.parse_args(argv)
    if args.archive and not (args.start and args.end) or not args.archive and (args.start or args.end):
        parser.error("--start and --end are required together with --archive")
    try:
        if args.report:
            return _report(args.state_root)
        if args.validate_all:
            state_files = validate_observations(args.data_root)
            print(f"Observation corpus validated. Dated state files: {state_files}.")
            return 0
        if args.reconstruction or args.archive:
            result = publish_archive(args.start, args.end) if args.archive else publish_reconstruction(args.reconstruction)
            print(f"publication={result.outcome} commit={result.commit}")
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
        if isinstance(exc, PublicationError):
            code = str(exc)
        elif isinstance(exc, daily.CanonicalStateEncodingError):
            code = "noncanonical_dated_state_encoding"
        else:
            code = "publication_validation_failed"
        _write_step_output({"error_code": code, "publication_result": "failed"})
        print(code, file=sys.stderr)
        return 2
    print(f"publication={result.outcome} commit={result.commit} checkpoint={result.checkpoint}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
