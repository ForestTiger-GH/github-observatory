"""Reconstruct and publish bounded Git history from the current Observatory archive."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import traceback
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass

import daily
import history
import materials
import observatory
import publish
import reconstruct
import verify
from classification import load_rules
from github_api import GitHubAPIError, GitHubClient
from native_work import GIB, MIB, NativeWork
from sources import list_owned_repositories
from state import ReconstructionCache, reconstruction_lock

BATCH_DAYS = 30
BATCH_SECONDS = 12 * 60
REPOSITORY_SECONDS = 35 * 60
GIT_TIMEOUT = 300
MIN_BATCH_SECONDS = 30
ONE_DAY = dt.timedelta(days=1)


@dataclass(frozen=True)
class Interval:
    first: dt.date
    last: dt.date
    family: str

    def halves(self) -> tuple[Interval, Interval]:
        middle = self.first + (self.last - self.first) // 2
        return Interval(self.first, middle, self.family), Interval(middle + ONE_DAY, self.last, self.family)


def _flow_settled(repo_id, day, nodes, prior, ranges, key):
    members = history.channel_members(nodes)
    counts = {channel: len(group) for channel, group in members.items()}
    if not prior.get("counts") and not nodes:
        return bool(daily.reconstruction_range(ranges, repo_id, "flow", day))
    if prior.get("counts") != counts:
        return False
    for channel, group in members.items():
        basis = prior["basis"].get(channel)
        if group:
            fingerprint = history.member_fingerprint(key, repo_id, day, channel, group)
            if basis != observatory._membership_basis(key, fingerprint):
                return False
        if not observatory._linked_flow(prior["flow"].get(channel, {}), basis or "", ()):
            return False
    return True


def _stock_settled(root, repo_id, day, expected, ranges, key, checks, dates, state_cache):
    tree_proof = daily.reconstruction_range(ranges, repo_id, "stock_tree", day)
    count_proof = daily.reconstruction_range(ranges, repo_id, "stock_reachable", day)
    if expected is None and not (tree_proof or count_proof or checks or day in dates):
        return True
    if expected is not None and (not tree_proof or tree_proof["basis"] != reconstruct._stock_basis(
            key, repo_id, expected[1]["tree_oid"])):
        return False
    state = daily.read_state_at(root, day, repo_id, source="reconstructed", confirmed=True, range_index=ranges,
                                daily_rows=checks, dates=dates, state_cache=state_cache)
    if expected is None:
        return not state
    tree = state.get("stock_tree", ("", []))[1]
    count = state.get("stock_reachable", ("", []))[1]
    return reconstruct._settled_stock_tree(tree) and any(
        row["metric"] == "reachable_commits" and row["status"] == "complete" and row["value"] == str(expected[2])
        for row in count
    )


def _intervals(root, repo, pin, target, key, prior, ranges, confirmations, deadline) -> Iterator[Interval]:
    """Compare admitted scopes to the exact populations under the current pin."""
    _, nodes, _ = pin
    rid = repo["id"]
    groups = history.group_commits(nodes, target)
    states = reconstruct.first_parent_states(nodes, pin[0].head_oid) if nodes else []
    frontier = iter(states)
    next_state, current = next(frontier, None), None
    dates = daily.state_dates(root, rid)
    checks = defaultdict(list)
    previous_starts = set(prior)
    for family in ("history", "flow", "stock_tree", "stock_reachable"):
        previous_starts.update(row["scope_start_utc"] for row in ranges.get((rid, family), ()))
        for day, row in confirmations.get((rid, family), ()):
            checks[day].append(row)
    previous_starts.update(checks)
    previous_starts.update(dates)
    first = dt.date.fromisoformat(min({repo["first"], *previous_starts}))
    census_start = repo["history_start"]
    stock_start = repo["stock_start"]
    stock_cache = {}
    open_intervals = {}
    for offset in range((target - first).days + 1):
        if time.monotonic() >= deadline:
            raise TimeoutError("planning_deadline")
        date = first + dt.timedelta(days=offset)
        day = date.isoformat()
        while next_state and next_state[0] <= day:
            current, next_state = next_state, next(frontier, None)
        existing = prior.get(day, {})
        flow_needed = (day >= census_start or day in prior) and not _flow_settled(
            rid, day, groups.get(day, ()), existing, ranges, key,
        )
        expected = current if stock_start and day >= stock_start else None
        stock_needed = not _stock_settled(root, rid, day, expected, ranges, key, checks.get(day, ()), dates, stock_cache)
        for family, needed in (("flow", flow_needed), ("stock", stock_needed)):
            if family in open_intervals:
                start = open_intervals[family]
                if not needed or (date - start).days == BATCH_DAYS:
                    yield Interval(start, date - ONE_DAY, family)
                    del open_intervals[family]
            if needed:
                open_intervals.setdefault(family, date)
    for family, start in open_intervals.items():
        yield Interval(start, target, family)


def _measurement_options(native, cache, scratch):
    return {
        "measurement_cache": cache, "native_disk_limits": native.disk_limits,
        "native_disk_root": scratch, "native_stop": native.stop,
        "max_content_bytes": 1024 * MIB, "max_content_objects": 8 * 32768,
        "max_text_diff_seconds": GIT_TIMEOUT, "max_text_diff_memory_bytes": GIB,
    }


def _package(checkout, workspace, repo, pin, interval, key, classifier, client, native, cache, deadline):
    base = publish.capture_base(checkout)
    with tempfile.TemporaryDirectory(prefix="package-", dir=workspace) as directory:
        stage = pathlib.Path(directory)
        candidate = stage / "candidate"
        native.deadline = deadline
        stats = Counter()
        changed_root = checkout / "observations"
        with reconstruct.staged_archive(changed_root, candidate) as root:
            confirmations = daily.state_confirmations(root, source="reconstructed") if interval.family == "stock" else {}
            finished = reconstruct._reconstruct_repository(
                root, repo, interval.first, interval.last, {interval.family}, key, classifier, 8 * GIB, client,
                native, stats, confirmations, pinned=pin, options=_measurement_options(native, cache, stage),
            )
            if not finished or any(stats[item] for item in (
                "pending_measurements", "census_requires_flow", "unsettled_flow_basis",
            )):
                return "measurement_pending"
            scope = {
                "repository_id": repo["id"], "head_oid": pin[0].head_oid or "", "family": interval.family,
                "start": interval.first.isoformat(), "end": interval.last.isoformat(),
            }
            publish.write_reconstruction_manifest(root.parent, checkout, base, [scope],
                                                  measurement_rules=classifier.rules_digest)
        manifest = publish.read_reconstruction_manifest(candidate)
        if not manifest["files"]:
            return "unchanged"
        blob_fetchers = {}
        if pin[2] is not None:
            objects = materials.GitObjects(pin[2], {
                "deadline": deadline, "native_env": native.env, "native_promisor": True,
                "native_disk_root": stage, "native_disk_limits": native.disk_limits, "native_stop": native.stop,
            })
            blob_fetchers[repo["id"]] = objects.fetch_blobs
        report = verify.verify_candidate(
            candidate, checkout, {repo["id"]: repo}, git_paths={repo["id"]: pin[2]},
            blob_fetchers=blob_fetchers, deadline=deadline, git_timeout=GIT_TIMEOUT,
            disk_limits=native.disk_limits, diff_memory=GIB,
        )
        if report["issues"]:
            print(json.dumps(report), file=sys.stderr)
            return "verification_pending"
        result = publish.publish_reconstruction(candidate, repository=checkout)
        publish._git(["merge", "--ff-only", result.commit], checkout)
        parent = result.commit if result.outcome == "unchanged" else publish._checked_ref(
            publish._git(["rev-parse", "--verify", result.commit + "^"], checkout),
        )
        if parent != base:
            raise publish.PublicationError("main_changed_during_backfill")
        return "published" if result.outcome in {"committed", "already_published"} else "unchanged"


def _process_interval(checkout, workspace, repo, pin, interval, key, classifier, client, native, cache,
                      deadline, totals):
    if time.monotonic() + MIN_BATCH_SECONDS >= deadline:
        totals["deferred_intervals"] += 1
        return
    try:
        result = _package(checkout, workspace, repo, pin, interval, key, classifier, client, native, cache,
                          min(deadline, time.monotonic() + BATCH_SECONDS))
    except publish.PublicationError:
        raise
    except (GitHubAPIError, OSError, RuntimeError, sqlite3.Error, subprocess.TimeoutExpired) as error:
        print(type(error).__name__, file=sys.stderr)
        result = "measurement_pending"
    if result in {"published", "unchanged"}:
        totals[result + "_intervals"] += 1
        totals["verified_scope_days"] += (interval.last - interval.first).days + 1 if result == "published" else 0
        if result == "published":
            print(f"published_intervals={totals['published_intervals']} "
                  f"verified_scope_days={totals['verified_scope_days']}", flush=True)
        return
    if interval.first < interval.last and time.monotonic() + MIN_BATCH_SECONDS < deadline:
        for part in interval.halves():
            _process_interval(checkout, workspace, repo, pin, part, key, classifier, client, native, cache,
                              deadline, totals)
        return
    totals[result] += 1
    if interval.family == "flow" and interval.first == interval.last:
        _process_interval(checkout, workspace, repo, pin, Interval(interval.first, interval.last, "history"),
                          key, classifier, client, native, cache, deadline, totals)


def run(checkout, workspace, owner, token, key, *, deadline, max_requests=5000) -> tuple[str, Counter]:
    """Read confirmed main, reuse one source pin at a time and publish verified intervals."""
    archive = checkout / "observations"
    if publish._git(["status", "--porcelain"], checkout).strip():
        raise ValueError("the checkout must be clean")
    publish.validate_observations(archive)
    client = GitHubClient(token, max_requests=max_requests, deadline=deadline)
    _, discovered = list_owned_repositories(client, owner)
    run_number = os.environ.get("GITHUB_RUN_NUMBER", "0")
    if discovered and run_number.isascii() and run_number.isdecimal() and len(run_number) <= 16:
        offset = int(run_number) % len(discovered)
        discovered = discovered[offset:] + discovered[:offset]
    target = observatory.latest_closed_utc_date()
    end = target.isoformat()
    ranges = {}
    prior = observatory._older_history(archive, (target + ONE_DAY).isoformat(), optional=(), ranges=ranges)
    confirmations = daily.state_confirmations(archive, source="reconstructed")
    classifier = load_rules(checkout / "classification")
    available = shutil.disk_usage(workspace).free
    reserve = 2 * GIB
    if available < reserve + GIB:
        raise RuntimeError("disk_budget")
    native = NativeWork(token, deadline, workspace=workspace,
                        max_disk_bytes=min(10 * GIB, available - reserve), reserve_bytes=reserve)
    totals = Counter(discovered_repositories=len(discovered))
    try:
        for repository_index, repository in enumerate(discovered):
            if time.monotonic() + MIN_BATCH_SECONDS >= deadline:
                totals["remaining_repositories"] = len(discovered) - repository_index
                return "run_budget", totals
            item = dict(repository)
            repo_deadline = min(deadline, time.monotonic() + REPOSITORY_SECONDS)
            native.deadline = repo_deadline
            try:
                try:
                    pin = reconstruct._acquire_pin(item, client, native)
                    reconstruct._record_pin(item, pin, {"target_date": end, "request": {"start": None},
                                                        "families": reconstruct.FAMILIES})
                    intervals = sorted(
                        _intervals(archive, item, pin, target, key, prior.get(item["id"], {}), ranges,
                                   confirmations, repo_deadline),
                        key=lambda interval: (interval.first, interval.family),
                    )
                    totals["inspected_repositories"] += 1
                except (GitHubAPIError, OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
                    print(type(error).__name__, file=sys.stderr)
                    totals["unavailable_repositories"] += 1
                    continue
                if not intervals:
                    totals["covered_repositories"] += 1
                    continue
                with tempfile.TemporaryDirectory(prefix="measurements-", dir=workspace) as temporary:
                    database = pathlib.Path(temporary) / "cache.sqlite3"
                    with ReconstructionCache(database) as cache:
                        for index, interval in enumerate(intervals):
                            if time.monotonic() + MIN_BATCH_SECONDS >= repo_deadline:
                                totals["deferred_intervals"] += len(intervals) - index
                                break
                            _process_interval(checkout, workspace, item, pin, interval, key, classifier,
                                              client, native, cache, repo_deadline, totals)
            finally:
                native.release(item)
                objects = native.root / item["id"]
                if objects.exists():
                    shutil.rmtree(objects)
    finally:
        native.close()
    pending = any(totals[name] for name in (
        "unavailable_repositories", "deferred_intervals", "measurement_pending", "verification_pending",
        "unchanged_intervals",
    ))
    return ("pending" if pending else "complete"), totals


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=pathlib.Path, required=True, help="Protected directory outside the checkout")
    args = parser.parse_args(argv)
    checkout = pathlib.Path(__file__).resolve().parents[1]
    token = os.environ.get("OBSERVATORY_TOKEN", "")
    if not token:
        print("backfill=source_token_missing", flush=True)
        return 2
    try:
        workspace = observatory._protected_root(args.workspace, checkout / "observations", checkout / "metadata")
        if workspace.is_relative_to(checkout):
            raise ValueError("the workspace must be outside the checkout")
        workspace.mkdir(mode=0o700, parents=True, exist_ok=True)
        if os.name == "posix" and workspace.stat().st_mode & 0o077:
            raise ValueError("the workspace must be owner-only")
        with reconstruction_lock(workspace):
            status, totals = run(
                checkout, workspace, os.environ.get("OBSERVATORY_OWNER") or "ForestTiger-GH",
                token, observatory.membership_secret(token),
                deadline=observatory._source_deadline(time.monotonic(), 3 * 3600),
            )
    except KeyboardInterrupt:
        print("backfill=interrupted", flush=True)
        return 1
    except publish.PublicationError:
        traceback.print_exc(file=sys.stderr)
        print("backfill=publication_failed", flush=True)
        return 2
    except Exception:
        traceback.print_exc(file=sys.stderr)
        print("backfill=aborted", flush=True)
        return 2
    print(json.dumps({"backfill": status, **totals}, sort_keys=True), flush=True)
    return 0 if status in {"complete", "run_budget"} else 1


if __name__ == "__main__":
    sys.exit(main())
