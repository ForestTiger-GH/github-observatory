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
import subprocess
import sys
from collections.abc import Iterable
from functools import partial

import daily
import metadata
from state import _atomic_json, acknowledge_publication

ADMITTED = {0: "complete", 1: "degraded", 3: "source_unavailable"}
OBSERVATORY_REMOTE = "https://github.com/ForestTiger-GH/github-observatory"
TARGET_REF = "refs/heads/main"
MANIFEST_NAME = "publication.json"
METADATA_PATH = "metadata/repositories.csv"
MANIFEST_FIELDS = {
    "mode", "publication_id", "run_id",
    "outcome", "base_commit", "candidate_commit",
    "start_date", "end_date", "files",
}
GIT_OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
RUN_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
PARTITION = re.compile(r"daily/([0-9]{4})/([0-9]{4}-[0-9]{2}-[0-9]{2})\.csv")
DIGEST = re.compile(r"[0-9a-f]{64}")


class PublicationError(RuntimeError):
    """A bounded failure code suitable for operational output."""


def _git(
    arguments: list[str], repository: pathlib.Path, *, publish_token: str | None = None,
) -> bytes:
    env = {
        key: value for key, value in os.environ.items()
        if key not in {"OBSERVATORY_TOKEN", "OBSERVATORY_PUBLISH_TOKEN", "GITHUB_TOKEN", "GH_TOKEN"}
        and not key.startswith(("GIT_TRACE", "GIT_CONFIG"))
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
    try:
        result = subprocess.run(
            ["git", "-c", f"core.hooksPath={os.devnull}", *arguments],
            cwd=repository, env=env, capture_output=True, timeout=120, check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PublicationError(f"git_{arguments[0]}_timed_out") from exc
    if result.returncode:
        # Git diagnostics may contain credential-bearing URLs or private paths.
        raise PublicationError(f"git_{arguments[0]}_failed")
    return result.stdout


def _checked_ref(raw: bytes) -> str:
    value = raw.decode("ascii").strip()
    if not GIT_OID.fullmatch(value):
        raise PublicationError("invalid_git_commit")
    return value


def capture_base(repository: pathlib.Path | None = None) -> str:
    """Capture the checkout identity before source acquisition."""
    return _checked_ref(_git(["rev-parse", "--verify", "HEAD"], repository or pathlib.Path.cwd()))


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
    if any(item.is_symlink() for item in (data_root, data_root / "daily", path.parent, path)):
        raise PublicationError("invalid_observation_path")
    if not path.is_file():
        raise PublicationError("missing_candidate_partition")
    return path


def validate_observations(data_root: pathlib.Path) -> None:
    """Validate the entire corpus and its physical layout explicitly."""
    if data_root.is_symlink() or not (data_root / "daily").is_dir():
        raise PublicationError("daily_root_missing")
    found = False
    for path in sorted(data_root.rglob("*")):
        relative = path.relative_to(data_root).as_posix()
        if path.is_symlink():
            raise PublicationError("invalid_observation_path")
        if path.is_dir() and (relative == "daily" or re.fullmatch(r"daily/[0-9]{4}", relative)):
            continue
        if not path.is_file():
            raise PublicationError("unexpected_observation_path")
        day = _day_from_relative(relative)
        if not daily.read_day(data_root, day):
            raise PublicationError("empty_observation_partition")
        found = True
    if not found:
        raise PublicationError("daily_partitions_missing")
    validate_metadata(data_root)


def validate_metadata(data_root: pathlib.Path) -> None:
    metadata.read(_metadata_path(data_root))


def check_contract(data_root: pathlib.Path) -> None:
    """Verify the active codec on the most recent partition before acquisition."""
    days = daily.list_days(data_root)
    if not days or not daily.read_day(data_root, days[-1]):
        raise PublicationError("daily_partitions_missing")
    validate_metadata(data_root)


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
) -> None:
    """Admit completed candidate files with exact hashes as the last collection step."""
    if state_root.resolve().is_relative_to(data_root.resolve()):
        raise PublicationError("protected_state_inside_observations")
    files = {}
    for day in sorted(set(changed_days)):
        relative = f"daily/{_date(day)[:4]}/{day}.csv"
        content = _partition_path(data_root, relative).read_bytes()
        files[relative] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    if metadata_path is not None:
        if metadata_path.absolute() != metadata.path_for(data_root).absolute():
            raise PublicationError("invalid_metadata_path")
        content = _metadata_path(data_root).read_bytes()
        files[METADATA_PATH] = {"size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    candidate = _validate_manifest({
        "mode": mode, "publication_id": publication_id, "run_id": run_id, "outcome": outcome,
        "base_commit": base_commit, "candidate_commit": None, "start_date": start_date,
        "end_date": end_date, "files": files,
    })
    _atomic_json(state_root / MANIFEST_NAME, candidate)


def _read_manifest(state_root: pathlib.Path) -> dict:
    path = state_root / MANIFEST_NAME
    try:
        if path.is_symlink():
            raise PublicationError("publication_manifest_missing_or_invalid")
        return _validate_manifest(json.loads(path.read_text(encoding="utf-8")))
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


def _verify_files(data_root: pathlib.Path, manifest: dict) -> dict[str, str]:
    expected = {}
    for relative, entry in manifest["files"].items():
        is_metadata = relative == METADATA_PATH
        path = _metadata_path(data_root) if is_metadata else _partition_path(data_root, relative)
        content = path.read_bytes()
        if len(content) != entry["size"] or hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise PublicationError("candidate_digest_mismatch")
        rows = metadata.read(path) if is_metadata else daily.read_day(data_root, path.stem)
        if not rows and not is_metadata:
            raise PublicationError("empty_candidate_file")
        expected[relative if is_metadata else f"observations/{relative}"] = entry["sha256"]
    return expected


def _verify_staged(staged: set[str], expected: dict[str, str], read_blob) -> None:
    if not staged <= expected.keys():
        raise PublicationError("unexpected_staged_path")
    for path in staged:
        if hashlib.sha256(read_blob(path)).hexdigest() != expected[path]:
            raise PublicationError("staged_digest_mismatch")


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


def publish(
    data_root: pathlib.Path, state_root: pathlib.Path, collection_exit: int, *,
    repository: pathlib.Path | None = None, checkpoint_root: pathlib.Path | None = None, git=None,
) -> str:
    """Stage only admitted paths and publish one fast-forward commit on main."""
    repository = (repository or pathlib.Path.cwd()).resolve()
    if data_root.is_symlink() or data_root.resolve() != repository / "observations":
        raise PublicationError("invalid_observations_root")
    data_root = repository / "observations"
    state_root = state_root.resolve()
    if state_root.is_relative_to(data_root):
        raise PublicationError("protected_state_inside_observations")
    manifest = _load_manifest(state_root, collection_exit)
    expected = _verify_files(data_root, manifest)
    git = git or _publishing_git(repository)
    checkpoint_setting = checkpoint_root or os.environ.get("OBSERVATORY_CHECKPOINT_ROOT")
    checkpoint_root = pathlib.Path(checkpoint_setting).resolve() if checkpoint_setting else None
    if checkpoint_root is not None and (checkpoint_root.is_relative_to(repository) or repository.is_relative_to(checkpoint_root)):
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
    if not pending <= expected.keys():
        raise PublicationError("unexpected_observation_change")
    remote = _fetch(git, repository)

    if manifest["candidate_commit"]:
        parent = _checked_ref(git(["rev-parse", "--verify", f"{head}^"], repository))
        if parent != base:
            raise PublicationError("publication_candidate_commit_invalid")
        changes = _git_paths(git(["diff", "--no-renames", "--name-only", "-z", base, head], repository))
        _verify_staged(changes, expected, lambda path: git(["show", f"{head}:{path}"], repository))
        if _reachable(git, repository, head, remote):
            if remote == head:
                acknowledge_publication(state_root, manifest["publication_id"], head, checkpoint_root=checkpoint_root)
            return head
    if remote != base:
        raise PublicationError("remote_changed_retry_collection")

    if not manifest["candidate_commit"] and expected:
        git(["add", "--", *sorted(expected)], repository)
        staged = _git_paths(git(["diff", "--cached", "--no-renames", "--name-only", "-z"], repository))
        _verify_staged(staged, expected, lambda path: git(["show", f":{path}"], repository))
        if staged:
            for path in staged:
                if not git(["ls-files", "--stage", "-z", "--", path], repository).startswith(b"100644 "):
                    raise PublicationError("unexpected_staged_file_mode")
            date_range = manifest["end_date"]
            if manifest["start_date"] != date_range:
                date_range = f"{manifest['start_date']} to {date_range}"
            verb = "Backfill" if manifest["mode"] == "backfill" else "Collect"
            git(["commit", "--message", f"{verb} repository observations {date_range}"], repository)
            head = _checked_ref(git(["rev-parse", "--verify", "HEAD"], repository))
            _atomic_json(state_root / MANIFEST_NAME, dict(manifest, candidate_commit=head))
    if head != base:
        if _checked_ref(git(["rev-parse", "--verify", f"{head}^"], repository)) != base:
            raise PublicationError("publication_candidate_commit_invalid")
        try:
            # The direct parent check guarantees a fast-forward. The lease also rejects a ref rewind.
            git(["push", f"--force-with-lease={TARGET_REF}:{base}", "origin", f"{head}:{TARGET_REF}"], repository)
        except PublicationError as exc:
            try:
                remote = _fetch(git, repository)
                confirmed = _reachable(git, repository, head, remote)
            except PublicationError:
                confirmed = False
            if not confirmed:
                raise exc
            if remote != head:
                return head
    acknowledge_publication(state_root, manifest["publication_id"], head, checkpoint_root=checkpoint_root)
    return head


def _write_step_output(values: dict) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with pathlib.Path(output).open("a", encoding="utf-8") as handle:
            for name, value in values.items():
                handle.write(f"{name}={value}\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=pathlib.Path, default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")))
    parser.add_argument("--state-root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_STATE_ROOT"))
    parser.add_argument("--checkpoint-root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_CHECKPOINT_ROOT"))
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--collection-exit", type=int, choices=tuple(ADMITTED))
    command.add_argument("--validate-all", action="store_true")
    command.add_argument("--check-contract", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.validate_all:
            validate_observations(args.data_root)
            print("Observation corpus validated.")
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
            "changed_days": sum(path != METADATA_PATH for path in manifest["files"]),
        })
        commit = publish(args.data_root, args.state_root, args.collection_exit, checkpoint_root=args.checkpoint_root)
        _write_step_output({"published_commit": commit})
    except (PublicationError, OSError, ValueError, csv.Error) as exc:
        code = str(exc) if isinstance(exc, PublicationError) else "publication_validation_failed"
        _write_step_output({"error_code": code})
        print(code, file=sys.stderr)
        return 2
    print(f"Published observations at {commit}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
