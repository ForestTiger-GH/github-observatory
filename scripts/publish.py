"""Publish validated observations and acknowledge checkpoints only after push."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
from typing import Callable


class PublicationError(RuntimeError):
    """A safe, bounded failure code suitable for operational output."""


def _git(arguments: list[str], repository: pathlib.Path) -> str:
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", *arguments],
        cwd=repository,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        # Git diagnostics may contain credential-bearing URLs or private paths.
        raise PublicationError("git_" + arguments[0] + "_failed")
    return result.stdout.strip()


def validate_observations(data_root: pathlib.Path) -> None:
    from daily import read_day, validate_day

    for path in data_root.rglob("*"):
        if path.is_symlink():
            raise PublicationError("invalid_observation_path")
        if not path.is_file():
            continue
        relative = path.relative_to(data_root).as_posix()
        allowed = (
            relative == "repositories.csv"
            or re.fullmatch(r"daily/\d{4}/\d{4}-\d{2}-\d{2}\.csv", relative)
            or re.fullmatch(r"_collection/\d{4}/\d{2}/(?:runs|sources)\.csv", relative)
        )
        if not allowed:
            raise PublicationError("unexpected_observation_file")
    daily_root = data_root / "daily"
    if not daily_root.is_dir():
        raise PublicationError("daily_root_missing")
    found = False
    for path in sorted(daily_root.rglob("*.csv")):
        found = True
        if path.is_symlink() or not path.resolve().is_relative_to(data_root.resolve()):
            raise PublicationError("invalid_observation_path")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", path.stem):
            raise PublicationError("invalid_partition_name")
        if path.parent.name != path.stem[:4] or path.parent.parent != daily_root:
            raise PublicationError("invalid_partition_layout")
        validate_day(read_day(data_root, path.stem), path.stem)
    if not found:
        raise PublicationError("daily_partitions_missing")


def _acknowledge(state_root: pathlib.Path, publication_id: str, commit: str) -> None:
    from state import acknowledge_publication

    acknowledge_publication(state_root, publication_id, commit)


def _manifest(state_root: pathlib.Path | None) -> str | None:
    if state_root is None:
        return None
    try:
        value = json.loads((state_root / "publication.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PublicationError("publication_manifest_missing_or_invalid") from exc
    publication_id = value.get("publication_id")
    if not isinstance(publication_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", publication_id):
        raise PublicationError("publication_id_invalid")
    if value.get("outcome") not in (0, 1, "complete", "degraded"):
        raise PublicationError("collection_not_publishable")
    return publication_id


def publish(
    data_root: pathlib.Path,
    state_root: pathlib.Path | None,
    message: str,
    *,
    branch: str = "main",
    repository: pathlib.Path | None = None,
    git: Callable[[list[str], pathlib.Path], str] = _git,
) -> str:
    """Fast-forward publish; fail rather than merge simultaneous data writers."""
    repository = (repository or pathlib.Path.cwd()).resolve()
    data_root = data_root.resolve()
    if not data_root.is_relative_to(repository) or data_root == repository:
        raise PublicationError("output_outside_repository")
    if state_root is not None:
        state_root = state_root.resolve()
        if state_root.is_relative_to(data_root):
            raise PublicationError("protected_state_inside_observations")
    if not branch or branch.startswith("-") or "\n" in branch:
        raise PublicationError("invalid_branch")
    publication_id = _manifest(state_root)
    validate_observations(data_root)
    relative_root = data_root.relative_to(repository).as_posix()
    # Refuse to mix observations with another actor's staged code or source data.
    git(["add", "--", relative_root], repository)
    staged = git(["diff", "--cached", "--name-only", "-z"], repository)
    staged_paths = [name for name in staged.split("\0") if name]
    if any(not name.startswith(relative_root + "/") for name in staged_paths):
        raise PublicationError("unrelated_staged_changes")
    git(["fetch", "--no-tags", "origin", "refs/heads/" + branch], repository)
    head = git(["rev-parse", "HEAD"], repository)
    remote = git(["rev-parse", "FETCH_HEAD"], repository)
    if head != remote:
        raise PublicationError("remote_changed_retry_collection")
    if staged_paths:
        git(["commit", "--message", message], repository)
        head = git(["rev-parse", "HEAD"], repository)
        git(["push", "origin", "HEAD:refs/heads/" + branch], repository)
    # No-change observations already exist at the fetched remote HEAD.
    if state_root is not None and publication_id is not None:
        _acknowledge(state_root, publication_id, head)
    return head


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=pathlib.Path, default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")))
    parser.add_argument("--state-root", type=pathlib.Path, default=pathlib.Path(os.environ["OBSERVATORY_STATE_ROOT"]) if os.environ.get("OBSERVATORY_STATE_ROOT") else None)
    parser.add_argument("--message", required=True)
    parser.add_argument("--branch", default="main")
    args = parser.parse_args(argv)
    try:
        publish(args.data_root, args.state_root, args.message, branch=args.branch)
    except (PublicationError, OSError, ValueError) as exc:
        code = str(exc) if isinstance(exc, PublicationError) else "publication_validation_failed"
        print(code, file=sys.stderr)
        return 2
    print("Observations published; protected checkpoints acknowledged.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
