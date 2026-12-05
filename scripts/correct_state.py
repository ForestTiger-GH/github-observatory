"""Preview or commit an explicitly scoped correction of dated state evidence."""
from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path

import daily
from publish import PublicationError, _git, capture_base, verify_state_transition


def _read_plan(path: Path) -> dict:
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("Duplicate field in correction plan")
        return result

    plan = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(plan, dict) or set(plan) != {"base_commit", "repository_id", "family", "evidence", "days"}:
        raise ValueError("Invalid correction plan fields")
    if not isinstance(plan["base_commit"], str) or not re.fullmatch(r"[0-9a-f]{40}", plan["base_commit"]):
        raise ValueError("A full base commit ID is required")
    if not isinstance(plan["repository_id"], str) or not re.fullmatch(r"[1-9][0-9]*", plan["repository_id"]):
        raise ValueError("Invalid repository ID")
    if plan["family"] not in ("stock_tree", "languages"):
        raise ValueError("Invalid correction family")
    evidence = plan["evidence"]
    if not isinstance(evidence, str) or not evidence.strip() or any(not char.isprintable() for char in evidence):
        raise ValueError("A public-safe, single-line evidence reference is required")
    if not isinstance(plan["days"], dict) or not plan["days"]:
        raise ValueError("At least one correction date is required")
    return plan


def _row_list(value: object) -> list:
    if not isinstance(value, list) or any(
        not isinstance(row, dict) or row.keys() != set(daily.DAILY_FIELDS)
        or any(not isinstance(cell, str) for cell in row.values())
        for row in value
    ):
        raise ValueError("Correction rows require all canonical fields as strings")
    return sorted(value, key=daily.row_key)


def _proposals(root: Path, plan: dict) -> dict:
    key = plan["repository_id"], plan["family"]
    proposals = {}
    first_anchor = {}
    for day, change in sorted(plan["days"].items()):
        if not isinstance(change, dict) or set(change) != {"expected", "rows"}:
            raise ValueError(f"{day}: invalid correction fields")
        before = daily.read_day(root, day)
        if not before:
            raise ValueError(f"{day}: correction requires an existing daily partition")
        evidence = daily.snapshot_evidence(daily.read_physical(root, day))
        physical = evidence.pop(key, [])
        compact = len(physical) == 1 and physical[0]["metric"] == f"snapshot.{key[1]}"
        prior_address = physical[0]["item"] if compact else ""
        actual = prior_address if compact else physical
        expected = change["expected"] if isinstance(change["expected"], str) else _row_list(change["expected"])
        if expected != actual:
            raise ValueError(f"{day}: expected state differs from the base")
        corrected = _row_list(change["rows"])
        submitted = daily.snapshot_evidence(corrected)
        if submitted.get(key, []) != corrected or any(
            row["metric"].startswith("snapshot.") for row in corrected
        ):
            raise ValueError(f"{day}: correction exceeds the declared repository and family")
        prior = daily.snapshot_evidence(before).get(key, [])
        if corrected == prior:
            continue
        old_keys = {daily.row_key(row) for row in prior}
        rows = daily.validate_day([row for row in before if daily.row_key(row) not in old_keys] + corrected, day)
        anchors = {}
        if not daily.same_snapshot_evidence(corrected, prior) and (snapshot := daily.snapshot_candidate(corrected, key[1])):
            digest = daily.snapshot_digest(*snapshot)
            anchors[key] = first_anchor.setdefault(digest, day)
        proposals[day] = rows, evidence, anchors
    return proposals


def _require_base(repository: Path, base: str) -> None:
    if capture_base(repository) != base:
        raise ValueError("Checkout differs from the declared base commit")
    if _git(["status", "--porcelain", "-z", "--untracked-files=all"], repository):
        raise ValueError("Correction requires a clean checkout")


def correct(repository: Path, plan_path: Path, *, apply: bool = False) -> str:
    """Validate a correction against a pinned checkout and optionally create one commit."""
    plan = _read_plan(plan_path)
    repository = Path(_git(["rev-parse", "--show-toplevel"], repository).decode().rstrip("\n"))
    base = plan["base_commit"]
    _require_base(repository, base)
    key = plan["repository_id"], plan["family"]
    with tempfile.TemporaryDirectory(prefix="observatory-correction-") as directory:
        candidate = Path(directory) / "candidate"
        _git(["worktree", "add", "--detach", str(candidate), base], repository)
        try:
            root = candidate / "observations"
            proposals = _proposals(root, plan)
            if not proposals:
                print("correction unchanged")
                return base
            paths = set()
            for day, (rows, evidence, anchors) in proposals.items():
                partition = daily.write_day(root, day, rows, anchors=anchors, allow_new_snapshots=bool(anchors))
                paths.add(partition.relative_to(candidate).as_posix())
                for anchor in anchors.values():
                    paths.add(daily.body_path(root, key[0], anchor).relative_to(candidate).as_posix())
                actual = daily.snapshot_evidence(daily.read_physical(root, day))
                actual.pop(key, None)
                if daily.read_day(root, day) != rows or actual != evidence:
                    raise ValueError(f"{day}: correction changed evidence outside its declared scope")
            _git(["add", "--", *sorted(paths)], candidate)
            staged = {path.decode() for path in _git(
                ["diff", "--cached", "--name-only", "-z", base], candidate,
            ).split(b"\0") if path}
            daily_paths = {daily.day_path(root, day).relative_to(candidate).as_posix() for day in proposals}
            if not daily_paths <= staged <= paths or any(
                _git(["show", f":{path}"], candidate) != (candidate / path).read_bytes() for path in staged
            ):
                raise ValueError("Staged correction differs from the validated candidate")
            verify_state_transition(candidate, base, staged)
            print(f"correction repository={key[0]} family={key[1]} days={','.join(proposals)}")
            for path in sorted(staged):
                print(path)
            if not apply:
                return base
            message = f"Correct Observatory {key[1]} evidence for repository {key[0]}"
            detail = f"Days: {', '.join(proposals)}\nEvidence: {plan['evidence']}"
            _git(["commit", "-m", message, "-m", detail], candidate)
            head = capture_base(candidate)
            if _git(["rev-parse", f"{head}^"], candidate).decode().strip() != base:
                raise ValueError("Correction commit does not directly extend its declared base")
            verify_state_transition(candidate, base, staged, candidate=head)
            _require_base(repository, base)
            _git(["merge", "--ff-only", head], repository)
            return head
        finally:
            _git(["worktree", "remove", "--force", str(candidate)], repository)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--apply", action="store_true", help="Fast-forward the checkout to the validated correction commit")
    args = parser.parse_args(argv)
    try:
        commit = correct(Path.cwd(), args.plan, apply=args.apply)
    except (OSError, ValueError, PublicationError) as error:
        parser.exit(1, f"correction failed: {error}\n")
    if args.apply:
        print(f"correction commit={commit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
