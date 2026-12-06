"""Reconstruct closed-day Git observations into a standalone local candidate."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager, nullcontext

import daily
import history
import materials
import metadata
import observatory
import publish
import state as protected_state
from classification import load_rules
from github_api import GitHubAPIError, GitHubClient
from metrics import CHANNELS, MATERIAL_AXES
from native_work import GIB, MIB, NativeWork, check_disk
from publish import PublicationError, validate_observations
from sources import list_owned_repositories, source_limit

FAMILIES = ("history", "flow", "stock")
STRENGTH = {"complete": 3, "not_applicable": 3, "partial": 2, "unavailable": 1, "not_observed": 0}
PLAN_VERSION = 1
REPO_FIELDS = ("id", "name", "full_name", "created_at", "default_branch", "visibility", "node_id")
INTRINSIC_LIMITS = {"unsupported_encoding"}


@contextmanager
def staged_archive(data_root: pathlib.Path, output: pathlib.Path):
    """Seed a private candidate and install it at a fresh path after full validation."""
    if data_root.is_symlink() or output.is_symlink():
        raise ValueError("Archive paths must not be symbolic links")
    data_root, output = data_root.resolve(), output.resolve()
    catalog = data_root.parent / "metadata"
    if catalog.is_symlink() or output.is_relative_to(data_root) or output.is_relative_to(catalog):
        raise ValueError("The output must be outside the source observations and metadata")
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(prefix=".observatory-candidate-", dir=output.parent) as directory:
        candidate = pathlib.Path(directory) / "archive"
        candidate.mkdir(mode=0o700)
        root = candidate / "observations"
        shutil.copytree(data_root, root, symlinks=True)
        if catalog.exists():
            shutil.copytree(catalog, candidate / "metadata", symlinks=True)
        yield root
        validate_observations(root)
        if output.exists() or output.is_symlink():
            raise FileExistsError(output)
        candidate.rename(output)


def _positive(value: str) -> int:
    amount = int(value)
    if amount <= 0:
        raise argparse.ArgumentTypeError("Provide a positive integer")
    return amount


def default_workspace() -> pathlib.Path:
    if os.name == "nt":
        local = pathlib.Path(os.environ.get("LOCALAPPDATA") or pathlib.Path.home() / "AppData" / "Local")
        return local / "GitHubObservatory" / "reconstruction"
    local = pathlib.Path(os.environ.get("XDG_STATE_HOME") or pathlib.Path.home() / ".local" / "state")
    return local / "github-observatory" / "reconstruction"


def _arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--all", action="store_true", help="Include every accessible repository owned by the account")
    selection.add_argument("--repository", action="append", help="Exact repository name, owner/name, or ID. Repeat to select multiple repositories.")
    parser.add_argument("--full-history", action="store_true", help="Start at the earliest available applicable day per repository")
    parser.add_argument("--start", type=observatory._date_arg, help="First closed UTC day (YYYY-MM-DD)")
    parser.add_argument("--end", type=observatory._date_arg, help="Last closed UTC day, inclusive")
    parser.add_argument("--family", choices=FAMILIES, action="append", help="Repeat to limit reconstruction. Flow also reconstructs its commit census. Default: all families.")
    parser.add_argument("--owner", default=os.environ.get("OBSERVATORY_OWNER") or "ForestTiger-GH")
    parser.add_argument("--data-root", type=pathlib.Path,
                        default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")),
                        help="Existing canonical observations or a prior candidate's observations")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="Pin sources and estimate work without measuring material")
    mode.add_argument("--status", action="store_true", help="Read saved progress without GitHub access")
    parser.add_argument("--workspace", type=pathlib.Path, default=default_workspace(),
                        help="Protected workspace outside the Observatory checkout")
    parser.add_argument("--output", type=pathlib.Path, help="Finished candidate directory outside the checkout")
    parser.add_argument("--public-only", action="store_true", help="Use explicit public-only, unauthenticated discovery")
    parser.add_argument("--remeasure", action="store_true", help="Repeat measurements for the selected scope")
    parser.add_argument("--max-requests", type=_positive, default=5000)
    parser.add_argument("--timeout-seconds", type=_positive, default=12600)
    parser.add_argument("--max-content-gib", type=_positive, default=32,
                        help="Logical bytes to inspect per repository for each of stock and flow")
    parser.add_argument("--max-blob-mib", type=_positive, default=1024)
    parser.add_argument("--max-diff-seconds", type=_positive, default=300)
    parser.add_argument("--max-diff-mib", type=_positive, default=1024)
    parser.add_argument("--max-workers", type=_positive, default=2)
    parser.add_argument("--max-disk-gib", type=_positive, default=50)
    parser.add_argument("--disk-reserve-gib", type=_positive, default=10)
    args = parser.parse_args(argv)
    if args.status:
        return args
    if not (args.all or args.repository):
        parser.error("Choose --all or one or more --repository options")
    if args.full_history == (args.start is not None):
        parser.error("Choose --full-history or --start with --end")
    if not args.full_history and args.end is None:
        parser.error("Provide --end with --start")
    last_closed = observatory.latest_closed_utc_date()
    if args.end and (args.end > last_closed or args.start and args.start > args.end):
        parser.error("Provide an ordered range of fully closed UTC days")
    return args


def _select(repositories: list[dict], wanted: list[str] | None) -> list[dict]:
    if wanted is None:
        return repositories
    by_label = {label.casefold(): repo for repo in repositories
                for label in (repo["id"], repo["name"], repo["full_name"])}
    requested = [name.casefold() for name in wanted]
    if any(name not in by_label for name in requested):
        raise ValueError("Repository selection includes an unavailable or unknown identity")
    selected = {by_label[name]["id"] for name in requested}
    return [repo for repo in repositories if repo["id"] in selected]


def _pinned_nodes(objects: materials.GitObjects, head: history.HeadResolution) -> list[dict]:
    if (objects.run(["rev-parse", "--is-shallow-repository"]).strip() != b"false"
            or objects.run(["rev-parse", "--verify", f"{head.head_oid}^{{tree}}"]).strip().decode("ascii") != head.tree_oid):
        raise ValueError("Native Git history does not match the verified pin")
    nodes = history._native_nodes(objects, head.head_oid, all_parents=True)
    identities = {node["oid"] for node in nodes}
    if (len(identities) != len(nodes) or len(identities) != head.total_commits or head.head_oid not in identities
            or any(parent not in identities for node in nodes for parent in node["parents"])):
        raise ValueError("Native Git graph is incomplete")
    return nodes


def first_parent_states(nodes: list[dict], tip: str) -> list[tuple[str, dict, int]]:
    """Return state changes indexed by UTC date, even with nonmonotone commit dates."""
    by_oid = {node["oid"]: node for node in nodes}
    spine = []
    position = tip
    while position:
        node = by_oid[position]
        spine.append(node)
        position = next(iter(node["parents"]), None)
    seen = set()
    eligible = {}
    for rank, node in enumerate(reversed(spine)):
        stack = [node["oid"]]
        while stack:
            oid = stack.pop()
            if oid not in seen:
                seen.add(oid)
                stack.extend(by_oid[oid]["parents"])
        # The descendant wins when several first-parent commits share a date.
        eligible[history.commit_day(node)] = rank, node, len(seen)

    states = []
    previous_rank = -1
    for day, (rank, node, reachable) in sorted(eligible.items()):
        if rank > previous_rank:
            states.append((day, node, reachable))
            previous_rank = rank
    return states


def _prior(candidate: observatory.DailyCandidate, day: str, repoid: str) -> dict:
    counts, basis, flow = {}, {}, {}
    for channel in CHANNELS:
        count = candidate.find(day, "commits", repoid, channel=channel)
        proof = candidate.find(day, "coverage.history_channel", repoid, channel=channel)
        if count and count["status"] == "complete":
            counts[channel] = int(count["value"])
        if proof:
            basis[channel] = proof["basis"]
        flow[channel] = observatory._flow_controls(candidate.family(day, repoid, "flow", channel=channel))
    return {"counts": counts, "basis": basis, "flow": flow}


def _daily_git(candidate: observatory.DailyCandidate, day: str, repo: dict, groups: list[dict],
               head: history.HeadResolution, stamp: str, key: str, *, with_flow: bool,
               client: GitHubClient, context: dict, stats: Counter) -> None:
    repoid = repo["id"]
    prior = _prior(candidate, day, repoid)
    members = history.channel_members(groups)
    counts = {channel: len(nodes) for channel, nodes in members.items()}
    if not with_flow:
        if prior["counts"] == counts:
            return
        if any(prior["flow"].values()):
            # A different census cannot replace the population underpinning retained file flow.
            stats["census_requires_flow"] += 1
            return
        rows = observatory._history_rows(repoid, counts, stamp)
        candidate.replace(day, repo, "history", rows)
        return

    membership = {}
    for channel, nodes in members.items():
        fingerprint = history.member_fingerprint(key, repoid, day, channel, nodes)
        basis = observatory._membership_basis(key, fingerprint)
        if not nodes and prior["counts"].get(channel) == 0 and prior["basis"].get(channel):
            basis = prior["basis"][channel]
        membership[history.membership_key(day, channel)] = {
            "fingerprint": fingerprint, "basis": basis, "count": len(nodes),
        }
    graph = history.GraphObservation({day: groups}, {}, stamp, "")
    jobs = observatory._plan_flow(
        candidate, [repo], {repoid: (head, graph)}, {repoid: {"census_membership": membership}},
        {repoid: {day: prior}}, {day}, day, key, normal=False, optional=(),
    )
    if context.get("remeasure"):
        queued = {job[4] for job in jobs}
        for channel, nodes in members.items():
            spec = membership[history.membership_key(day, channel)]
            if nodes and channel not in queued:
                jobs.append((0, "", day, int(repoid), channel, repo, nodes, stamp,
                             spec["fingerprint"], spec["basis"], False))
    cache = context.get("measurement_cache")
    for job in jobs:
        channel, basis = job[4], job[9]
        scope = history.membership_key(day, channel)
        flow_context = context
        if cache is not None:
            parts = (repoid, day, channel, basis)
            progress = cache.get("flow_progress", *parts) or {}
            flow_context = {
                **context, "flow_progress_by_scope": {scope: progress},
                "prepared_flow_by_scope": {},
                "save_flow_progress": lambda value: cache.put("flow_progress", parts, value),
            }
        measured = observatory._measure_flow(client, candidate, job, flow_context, {repoid: head}, clock=materials.now)
        if cache is not None and progress:
            cache.put("flow_progress", parts, progress)
        admitted = candidate.family(day, repoid, "flow", channel=channel)
        evidence = measured if context.get("remeasure") else admitted
        _count_limits(stats, "flow", evidence, "limited_flow_channels")
        if not observatory._linked_flow(observatory._flow_controls(admitted), basis, ()):
            stats["unsettled_flow_basis"] += 1


def _count_limits(stats: Counter, family: str, rows: list[dict], scope: str, *,
                  optional: tuple[str, ...] = ()) -> None:
    controls = {row["metric"]: row for row in rows
                if row["metric"] in observatory.COVERAGE[family] and not any(row[axis] for axis in MATERIAL_AXES)}
    incomplete = {metric: controls.get(metric, {}) for metric in observatory.COVERAGE[family] if metric not in optional
                  and controls.get(metric, {}).get("status") not in {"complete", "not_applicable"}}
    if not incomplete:
        return
    stats[scope] += 1
    if any(not observatory._settled_control(control, metric) for metric, control in incomplete.items()):
        stats["pending_measurements"] += 1
    for reason in {control.get("reason") or "unresolved_coverage" for control in incomplete.values()}:
        stats[f"{family}_limit_{reason}"] += 1


def _settled_stock_tree(rows: list[dict]) -> bool:
    controls = {row["metric"]: row for row in rows if not any(row[axis] for axis in MATERIAL_AXES)}
    return all(observatory._settled_control(controls.get(metric, {}), metric)
               for metric in observatory.COVERAGE["stock"] if metric != "coverage.stock_reachable")


def _stock_intrinsic_limit(rows: list[dict]) -> str:
    if not _settled_stock_tree(rows):
        return ""
    return next((row["reason"] for row in rows if row["metric"] == "coverage.stock_text"
                 and not any(row[axis] for axis in MATERIAL_AXES) and row["reason"] in INTRINSIC_LIMITS), "")


def _stock_basis(key: str, repoid: str, tree_oid: str) -> str:
    namespace = observatory._signature(key, "reconstructed-stock-namespace", repoid)[:16]
    identity = observatory._signature(key, "reconstructed-stock-tree", repoid, tree_oid)[:48]
    return namespace + identity


def _weaker_stock(new: list[dict], old: list[dict], *, same_tree: bool, remeasure: bool = False) -> bool:
    controls = {row["metric"]: row for row in old if row["metric"] in observatory.COVERAGE["stock"]}
    submitted = {row["metric"]: row for row in new}
    for metric, before in controls.items():
        after = submitted.get(metric, {})
        if remeasure and after.get("reason") in INTRINSIC_LIMITS:
            continue
        before_status = before["status"]
        after_status = after.get("status", "not_observed")
        if STRENGTH[before_status] > STRENGTH[after_status]:
            return True
        if before_status == after_status == "partial":
            before_count, after_count = int(before["value"] or 0), int(after["value"] or 0)
            before_expected, after_expected = int(before["expected"] or 0), int(after["expected"] or 0)
            compatible_counts = same_tree and (
                not before_expected or not after_expected or before_expected == after_expected)
            if compatible_counts and before_count > after_count:
                return True
            if before_expected and after_expected and before_count * after_expected > after_count * before_expected:
                return True
    return False


def _merge_stock(root: pathlib.Path, candidate: observatory.DailyCandidate, day: str,
                 repo: dict, tree_rows: list[dict], reachable: list[dict], basis: str,
                 confirmation_index: dict, range_index: dict, original_state: dict,
                 original_dates: list[str], *, remeasure: bool = False) -> bool:
    """Reconcile vectors and return whether the tree interval needs new proof."""
    repoid = repo["id"]
    original_state.setdefault((repoid, day), {})
    original = daily.read_state_at(root, day, repoid, source="reconstructed", confirmed=True,
                                   family="stock_tree", range_index=range_index,
                                   state_cache=original_state, dates=original_dates)
    original_rows = original.get("stock_tree", ("", []))[1]
    proof = daily.reconstruction_range(range_index, repoid, "stock_tree", day)
    prior_basis = proof["basis"] if proof else ""
    prior_limit = proof["reason"] if proof else ""
    known_tree = prior_basis[:16] == basis[:16]
    fresh_tree = (known_tree and prior_basis != basis
                  or not _weaker_stock(tree_rows, original_rows, same_tree=prior_basis == basis, remeasure=remeasure))
    new_proof = fresh_tree and (prior_basis != basis or prior_limit != _stock_intrinsic_limit(tree_rows)
                                or not daily._matching_state(original_rows, sorted(tree_rows, key=daily.row_key)))
    stock_rows = [*(tree_rows if fresh_tree else original_rows), *reachable]
    current = daily.read_state_at(root, day, repoid, source="reconstructed", confirmed=True, range_index=range_index)
    submitted = defaultdict(list)
    for row in stock_rows:
        submitted[daily.state_family(row)].append(row)
    differing = {family for family, rows in submitted.items()
                 if family not in current or not daily._matching_state(current[family][1], sorted(rows, key=daily.row_key))}
    if not differing:
        return new_proof
    daily.merge_state(root, day, [row for row in stock_rows if daily.state_family(row) in differing],
                      source="reconstructed", confirmation_index=confirmation_index)
    events = candidate.rows(day)
    previous = [key for key, row in events.items() if row["repository_id"] == repoid
                and row["metric"] == "coverage.state_reconstructed" and row["item"] in differing]
    for key in previous:
        del events[key]
    if previous:
        candidate.changed.add(day)
    return new_proof


def _range_marker(repoid: str, item: str, first: dt.date, last: dt.date, stamp: str, *, basis: str = "",
                  reason: str = "") -> dict:
    return daily.row("coverage.reconstructed_range", repoid, item=item, status="complete",
                     scope_start_utc=first.isoformat(), scope_end_utc=last.isoformat(),
                     observed_at=stamp, time_basis="git_reconstruction", basis=basis, reason=reason)


def _clip_stock_ranges(markers, previous_ranges: list[dict], family: str,
                       absent: tuple[dt.date, dt.date] | None) -> dict:
    """Keep prior proof only on the portions of each interval that have not been replaced."""
    new_ranges = [(dt.date.fromisoformat(row["scope_start_utc"]), end)
                  for end, rows in sorted(markers.items()) for row in rows
                  if row["item"] == family]
    if absent is not None:
        new_ranges.append(absent)
        new_ranges.sort()
    removed = defaultdict(list)
    one_day = dt.timedelta(days=1)
    for old in previous_ranges:
        start, end = (dt.date.fromisoformat(old[field]) for field in ("scope_start_utc", "scope_end_utc"))
        start_remaining = start
        for first, last in new_ranges:
            if last < start_remaining:
                continue
            if first > end:
                break
            if start_remaining < first:
                prefix_end = first - one_day
                markers[prefix_end].append({**old, "scope_start_utc": start_remaining.isoformat(),
                                            "scope_end_utc": prefix_end.isoformat()})
            start_remaining = last + one_day
        if start_remaining != start:
            removed[end].append(old)
            if start_remaining <= end:
                markers[end].append({**old, "scope_start_utc": start_remaining.isoformat()})
    return removed


def _write_ranges(root, repoid: str, covered: dict, stock_breaks: dict, stamp: str, range_index: dict,
                  absent: tuple[dt.date, dt.date] | None = None) -> None:
    markers = defaultdict(list)
    for (item, basis, reason), dates in covered.items():
        first = previous = dates[0]
        for date in dates[1:]:
            if (date - previous).days > 1 or date in stock_breaks.get(item, ()):
                markers[previous].append(_range_marker(repoid, item, first, previous, stamp, basis=basis, reason=reason))
                first = date
            previous = date
        markers[previous].append(_range_marker(repoid, item, first, previous, stamp, basis=basis, reason=reason))
    removed = defaultdict(list)
    for family in ("stock_tree", "stock_reachable"):
        for date, rows in _clip_stock_ranges(markers, range_index.get((repoid, family), ()), family, absent).items():
            removed[date].extend(rows)
    for date in sorted(markers.keys() | removed.keys()):
        events = {daily.row_key(row): row for row in daily.read_day(root, date)}
        for row in removed[date]:
            del events[daily.row_key(row)]
            range_index[repoid, row["item"]].remove(row)
        rows = markers[date]
        for row in rows:
            key = daily.row_key(row)
            if key in events:
                raise ValueError("Reconstruction would overwrite independent interval evidence")
            events[key] = row
        if events:
            daily.write_day(root, date, events.values())
        else:
            daily.day_path(root, date).unlink(missing_ok=True)
        for row in rows:
            range_index.setdefault((repoid, row["item"]), []).append(row)


def _preserve_stock_after(root, repoid: str, after: str, state_cache: dict, dates: list[str], range_index: dict,
                          absent: tuple[dt.date, dt.date] | None = None) -> None:
    """Keep the old vector at the first unedited date of each previously covered family."""
    for family in ("stock_tree", "stock_reachable"):
        starts = [max(after, row["scope_start_utc"]) for row in range_index.get((repoid, family), ())
                  if row["scope_end_utc"] >= after]
        if not starts:
            continue
        date = min(starts)
        key = "reconstructed", family
        blocks = daily.read_state(root, repoid, date)
        if key in blocks:
            continue
        state_cache.setdefault((repoid, date), {})
        _, old = daily.read_state_at(root, date, repoid, source="reconstructed", confirmed=True, family=family,
                                    state_cache=state_cache, dates=dates, range_index=range_index)[family]
        anchor, new = daily.read_state_at(root, date, repoid, source="reconstructed", family=family)[family]
        if (not daily._matching_state(old, new)
                or absent is not None and absent[0] <= dt.date.fromisoformat(anchor) <= absent[1]):
            blocks[key] = old
            compact = {key: daily._compact_scalar_zeros(block) for key, block in blocks.items()}
            daily._write_bytes(daily.body_path(root, repoid, date), daily._state_bytes(compact))


def _remove_stock_anchor(root: pathlib.Path, candidate: observatory.DailyCandidate,
                         repoid: str, day: str, *, body: bool, events: bool) -> None:
    if body:
        path = daily.body_path(root, repoid, day)
        other_sources = {key: block for key, block in daily.read_state(root, repoid, day).items()
                         if key[0] != "reconstructed"}
        if other_sources:
            compact = {key: daily._compact_scalar_zeros(block) for key, block in other_sources.items()}
            daily._write_bytes(path, daily._state_bytes(compact))
        else:
            path.unlink(missing_ok=True)
    if events:
        rows = candidate.rows(day)
        keys = [key for key, row in rows.items()
                if row["repository_id"] == repoid and row["metric"] == "coverage.state_reconstructed"]
        for key in keys:
            del rows[key]
        if keys:
            candidate.changed.add(day)


def _clear_absent_stock(root: pathlib.Path, repoid: str, absent: tuple[dt.date, dt.date],
                       processed: dt.date, original_state: dict, archive_days: set[str]) -> None:
    first, last = absent
    next_day = last + dt.timedelta(days=1)
    if next_day <= processed:
        day = next_day.isoformat()
        blocks = daily.read_state(root, repoid, day)
        carried = daily.read_state_at(root, day, repoid, source="reconstructed")
        replacement = {("reconstructed", family): block for family, (anchor, block) in carried.items()
                       if first <= dt.date.fromisoformat(anchor) <= last}
        if replacement:
            compact = {key: daily._compact_scalar_zeros(block) for key, block in (blocks | replacement).items()}
            daily._write_bytes(daily.body_path(root, repoid, day), daily._state_bytes(compact))
    for offset in range((last - first).days + 1):
        day = (first + dt.timedelta(days=offset)).isoformat()
        candidate = observatory.DailyCandidate(root)
        _remove_stock_anchor(root, candidate, repoid, day, body=(repoid, day) in original_state,
                             events=day in archive_days)
        if day in candidate.changed:
            rows = candidate.rows(day)
            daily.write_day(root, day, rows.values() if rows else [daily.row("coverage.discovery", status="not_observed")])


def _reconstruct_repository(root: pathlib.Path, repo: dict, first: dt.date, last: dt.date,
                            families: set[str], key: str, classifier, max_content: int,
                            client: GitHubClient, native: NativeWork, stats: Counter,
                            confirmation_index: dict, range_index: dict | None = None, *,
                            pinned: tuple[history.HeadResolution, list[dict], pathlib.Path | None] | None = None,
                            options: dict | None = None, writer=None) -> bool:
    head = pinned[0] if pinned is not None else history.resolve_head(client, repo)
    if writer is None:
        writer = nullcontext()
    base_context = {
        "classifier": classifier, "native_env": native.env,
        "native_promisor": True, "deadline": native.deadline, "max_total_content_bytes": max_content,
        "measure_text": True, "wants_text": True, "blob_sizes": {}, **(options or {}),
    }
    if head.head_oid:
        if pinned is None:
            pinned_path = native(repo, head.head_oid)
            nodes = _pinned_nodes(materials.GitObjects(pinned_path, base_context), head)
        else:
            _, nodes, pinned_path = pinned
        # All first-parent trees and all flow endpoints belong to this verified clone.
        base_context["native_factory"] = lambda _repo, _commit: pinned_path
    else:
        nodes = []

    stamp = materials.now()
    groups = history.group_commits(nodes, last) if families & {"history", "flow"} else {}
    frontier = iter(first_parent_states(nodes, head.head_oid) if "stock" in families and nodes else ())
    upcoming, state = next(frontier, None), None
    birth = dt.datetime.fromisoformat(repo["created_at"].replace("Z", "+00:00")).astimezone(dt.timezone.utc).date() if repo.get("created_at") else None
    activity_start = min((dt.date.fromisoformat(date) for date in groups), default=None)
    first_census = min((date for date in (birth, activity_start) if date is not None), default=None)
    stock_context = {**base_context, "native_stock": True, "inspect_lfs": True, "tree_cache": {}}
    flow_context = {**base_context, "prepared_flow_by_scope": {}, "flow_progress_by_scope": {},
                    "blob_budget": {"used": 0, "objects": 0}}
    repoid = repo["id"]
    cache = base_context.get("measurement_cache")
    range_index = daily.reconstruction_ranges(root) if range_index is None else range_index
    archive_days = set(daily.list_days(root))
    original_state = {}
    stock_boundaries = defaultdict(set)
    stock_families = ("stock_tree", "stock_reachable")
    if "stock" in families:
        for date in daily.state_dates(root, repoid):
            blocks = {scope: block for scope, block in daily.read_state(root, repoid, date).items()
                      if scope[0] == "reconstructed"}
            if blocks:
                original_state[repoid, date] = blocks
                for _, family in blocks:
                    stock_boundaries[family].add(date)
    original_dates = [date for _, date in original_state]
    repair = any(range_index.get((repoid, family)) for family in stock_families)
    for family in stock_families:
        for interval in range_index.get((repoid, family), ()):
            stock_boundaries[family].add(interval["scope_start_utc"])
            next_date = dt.date.fromisoformat(interval["scope_end_utc"]) + dt.timedelta(days=1)
            stock_boundaries[family].add(next_date.isoformat())
        for date, _ in confirmation_index.get((repoid, family), ()):
            stock_boundaries[family].add(date)
            stock_boundaries[family].add((dt.date.fromisoformat(date) + dt.timedelta(days=1)).isoformat())

    tree_oid, tree_rows, tree_basis, tree_limit, previous_state = None, [], "", "", (None, None)
    covered = defaultdict(list)
    stock_breaks = defaultdict(set)
    new_proof = False
    processed = None
    absent_through = None
    progress = base_context.get("report_progress")
    try:
        for offset in range((last - first).days + 1):
            if time.monotonic() >= native.deadline or base_context.get("native_stop") and base_context["native_stop"].is_set():
                return False
            day_date = first + dt.timedelta(days=offset)
            day = day_date.isoformat()
            candidate = observatory.DailyCandidate(root)
            if families & {"history", "flow"}:
                members = groups.get(day, [])
                measure_flow = "flow" in families
                previous_evidence = day in archive_days and (
                    candidate.family(day, repoid, "history") or
                    any(candidate.family(day, repoid, "flow", channel=channel) for channel in CHANNELS)
                )
                if members or previous_evidence:
                    _daily_git(candidate, day, repo, members, head, stamp, key,
                               with_flow=measure_flow, client=client, context=flow_context, stats=stats)
                elif first_census is not None and day_date >= first_census and not (
                        daily.reconstruction_range(range_index, repoid, "flow", day) or
                        (not measure_flow and daily.reconstruction_range(range_index, repoid, "history", day))):
                    covered["flow" if measure_flow else "history", "", ""].append(day_date)
            while upcoming and upcoming[0] <= day:
                state, upcoming = upcoming, next(frontier, None)
            if state and (birth is None or day_date >= birth):
                _, node, count = state
                if node["tree_oid"] != tree_oid:
                    tree_oid = node["tree_oid"]
                    tree_basis = _stock_basis(key, repoid, tree_oid)
                    proof = daily.reconstruction_range(range_index, repoid, "stock_tree", day)
                    existing = []
                    if proof and proof["basis"] == tree_basis and not base_context.get("remeasure"):
                        original_state.setdefault((repoid, day), {})
                        block = daily.read_state_at(root, day, repoid, source="reconstructed", confirmed=True,
                                                    family="stock_tree", range_index=range_index,
                                                    state_cache=original_state, dates=original_dates)
                        existing = block.get("stock_tree", ("", []))[1]
                    if _settled_stock_tree(existing):
                        tree_rows = existing
                    else:
                        stock_context.update(head_tree_oid=tree_oid, head_observed_at=stamp)
                        if cache is not None:
                            parts = (repoid, tree_oid)
                            prefix = cache.get("stock_progress", *parts) or {}
                            stock_context["tree_cache"].clear()
                            stock_context.update(
                                stock_progress=prefix,
                                save_stock_progress=lambda value: cache.put("stock_progress", parts, value),
                            )
                        fields, details = materials.collect_stock(client, repo, node["oid"], stock_context)
                        if cache is not None:
                            cache.put("stock_progress", parts, prefix)
                        tree_rows = observatory._measurement_rows(repoid, "stock", fields, details, observed_at=stamp)
                    _count_limits(stats, "stock", tree_rows, "limited_stock_trees", optional=("coverage.stock_reachable",))
                    tree_limit = _stock_intrinsic_limit(tree_rows)
                first_tree = tree_oid != previous_state[0] or day in stock_boundaries["stock_tree"]
                first_count = count != previous_state[1] or day in stock_boundaries["stock_reachable"]
                if first_tree or first_count:
                    if first_tree:
                        stock_breaks["stock_tree"].add(day_date)
                    if first_count:
                        stock_breaks["stock_reachable"].add(day_date)
                    reachable = [
                        daily.row("coverage.stock_reachable", repoid, status="complete", observed_at=stamp),
                        daily.row("reachable_commits", repoid, value=count, status="complete", observed_at=stamp),
                    ]
                    new_proof = _merge_stock(root, candidate, day, repo, tree_rows, reachable, tree_basis,
                                              confirmation_index, range_index, original_state, original_dates,
                                              remeasure=bool(base_context.get("remeasure")))
                    previous_state = tree_oid, count
                if new_proof:
                    covered["stock_tree", tree_basis, tree_limit].append(day_date)
                if not daily.reconstruction_range(range_index, repoid, "stock_reachable", day):
                    covered["stock_reachable", "", ""].append(day_date)
            elif "stock" in families:
                absent_through = day_date
            if day in candidate.changed:
                with writer:
                    rows = [row for row in daily.read_day(root, day) if row["repository_id"] != repoid]
                    rows.extend(row for row in candidate.rows(day).values() if row["repository_id"] == repoid)
                    daily.write_day(root, day, rows or [daily.row("coverage.discovery", status="not_observed")])
            processed = day_date
            if progress is not None and (offset % 32 == 0 or day_date == last):
                progress(day, stats)
    finally:
        absent = (first, absent_through) if absent_through is not None else None
        with writer:
            if "stock" in families and repair and processed is not None:
                after = (processed + dt.timedelta(days=1)).isoformat()
                _preserve_stock_after(root, repoid, after, original_state, original_dates, range_index, absent)
            if absent is not None and processed is not None:
                _clear_absent_stock(root, repoid, absent, processed, original_state, archive_days)
            _write_ranges(root, repoid, covered, stock_breaks, stamp, range_index, absent)
    return True


def _failure(error: Exception) -> str:
    if isinstance(error, GitHubAPIError):
        return source_limit(error)
    if isinstance(error, subprocess.TimeoutExpired):
        return "run_budget"
    if isinstance(error, OSError):
        return "disk_budget"
    return observatory._boundary_reason(str(error))


def _acquire_pin(repo: dict, client: GitHubClient, native: NativeWork, *,
                 saved: dict | None = None, public_only: bool = False
                 ) -> tuple[history.HeadResolution, list[dict], pathlib.Path | None]:
    context = {"deadline": native.deadline, "native_env": native.env,
               "native_disk_limits": native.disk_limits, "native_stop": native.stop}
    if saved is not None and "total_commits" in saved:
        head = history.HeadResolution(
            saved["head_oid"], saved["total_commits"], saved["head_oid"] is None,
            tree_oid=saved["tree_oid"],
        )
    elif public_only:
        oid = saved["head_oid"] if saved is not None and "head_oid" in saved else native.remote_head(repo)
        if oid is None:
            return history.HeadResolution(None, 0, True), [], None
        path = native(repo, oid)
        objects = materials.GitObjects(path, context)
        tree = objects.run(["rev-parse", "--verify", oid + "^{tree}"]).strip().decode("ascii")
        count = int(objects.run(["rev-list", "--count", oid]).strip())
        head = history.HeadResolution(oid, count, False, tree_oid=tree)
        return head, _pinned_nodes(objects, head), path
    else:
        head = history.resolve_head(client, repo)
    if head.head_oid is None:
        return head, [], None
    path = native(repo, head.head_oid)
    objects = materials.GitObjects(path, context)
    return head, _pinned_nodes(objects, head), path


def _plan_request(args: argparse.Namespace, key: str) -> dict:
    return {
        "owner": args.owner.casefold(), "public_only": args.public_only,
        "selection": sorted({item.casefold() for item in args.repository or []}),
        "start": args.start.isoformat() if args.start else None,
        "end": args.end.isoformat() if args.end else None,
        "data_root": str(args.data_root.resolve()), "output": str(args.output.resolve()) if args.output else None,
        "membership_key_id": observatory._signature(key, "reconstruction-membership-key"),
    }


def _birth(repo: dict) -> str | None:
    value = repo.get("created_at")
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(dt.timezone.utc).date().isoformat() if value else None


def _record_pin(item: dict, pin: tuple, plan: dict) -> None:
    head, nodes, _ = pin
    earliest = min((history.commit_day(node) for node in nodes), default=None)
    birth = _birth(item)
    activity = min((date for date in (birth, earliest) if date is not None), default=plan["target_date"])
    frontier = first_parent_states(nodes, head.head_oid) if nodes else []
    stock_start = max(frontier[0][0], birth or frontier[0][0]) if frontier else None
    starts = []
    if set(plan["families"]) & {"history", "flow"}:
        starts.append(activity)
    if "stock" in plan["families"] and stock_start:
        starts.append(stock_start)
    if item.get("prior_start"):
        starts.append(item["prior_start"])
    first = plan["request"]["start"] or min(starts, default=activity)
    item.update(head_oid=head.head_oid, tree_oid=head.tree_oid, total_commits=head.total_commits,
                first=first, last=plan["target_date"], earliest_commit_date=earliest,
                history_start=activity, stock_start=stock_start,
                trees=len({node["tree_oid"] for node in nodes}), status="pinned", reason="")


def _summary(plan: dict, workspace: pathlib.Path) -> None:
    repos = plan["repositories"]
    counts = Counter(item["status"] for item in repos)
    print(f"target_date={plan['target_date']} repositories={len(repos)} "
          f"unavailable_catalog={len(plan.get('unavailable_catalog', []))} "
          f"commits={sum(item.get('total_commits', 0) for item in repos)} "
          f"trees={sum(item.get('trees', 0) for item in repos)} "
          + " ".join(f"{name}={amount}" for name, amount in sorted(counts.items())))
    for item in repos:
        fields = [f"repository_id={item['id']}", f"state={item['status']}"]
        fields.extend(f"{name}={item[name]}" for name in ("first", "last", "reason") if item.get(name))
        fields.extend(f"{name}={amount}" for name, amount in sorted(item.get("limits", {}).items()))
        inventory = item.get("material_inventory")
        if inventory:
            fields.append(f"inventory={inventory['status']}")
            fields.append(f"inspected_paths={sum(group['paths'] for group in inventory['extensions'].values())}")
        if item["status"] in {"pinned", "limited"}:
            progress = protected_state._load(workspace / "state" / plan["id"] / "progress" / (item["id"] + ".json"))
            if progress:
                fields.extend((f"phase={progress['phase']}", f"through={progress['through']}"))
        print(" ".join(fields))
    if plan.get("published_candidate"):
        print(f"candidate={plan['output']}")


def _plan_path(workspace: pathlib.Path) -> pathlib.Path:
    directory = workspace / "state"
    if directory.is_symlink():
        raise ValueError("Symbolic link in reconstruction workspace")
    return directory / "plan.json"


def _prior_starts(root: pathlib.Path, repositories: set[str], families: set[str]) -> dict[str, str]:
    starts = {}
    for day in daily.list_days(root):
        for row in daily.read_day(root, day):
            repoid = row["repository_id"]
            if repoid not in repositories:
                continue
            metric, first = row["metric"], day
            family = "history" if metric == "commits" else ""
            if metric == "coverage.state_reconstructed":
                family = "stock"
            elif metric == "coverage.reconstructed_range":
                item = row["item"]
                family = "stock" if item.startswith("stock_") else item
                first = row["scope_start_utc"]
            if family in families:
                starts[repoid] = min(starts.get(repoid, first), first)
    return starts


def _new_plan(args: argparse.Namespace, workspace: pathlib.Path, previous: dict | None, request: dict,
              families: list[str], method: str, rules_digest: str, discovered: list[dict]) -> dict:
    identity = uuid.uuid4().hex
    output = args.output.resolve() if args.output else workspace / "candidates" / identity
    repository = args.data_root.resolve().parent
    if observatory._protected_root(output, args.data_root, metadata.path_for(args.data_root)) is None:
        raise ValueError("A protected candidate directory is required")
    if output.exists() or output.is_symlink():
        raise ValueError("The candidate directory already exists")
    if output.is_relative_to(workspace) and not output.is_relative_to(workspace / "candidates"):
        raise ValueError("Candidate output inside the workspace must be under candidates")
    repos = _select(discovered, args.repository)
    if not repos:
        raise ValueError("No accessible repositories match the reconstruction scope")
    ids = {repo["id"] for repo in discovered}
    effective_families = set(families) | ({"history"} if "flow" in families else set())
    starts = _prior_starts(args.data_root, {repo["id"] for repo in repos}, effective_families) if args.full_history else {}
    unavailable = [
        row["repository_id"] for row in metadata.read(metadata.path_for(args.data_root))
        if row["repository_id"] not in ids and row["repository"].split("/")[0].casefold() == args.owner.casefold()
    ] if args.all else []
    target = args.end or observatory.latest_closed_utc_date()
    return {
        "version": PLAN_VERSION, "id": identity, "owner": args.owner, "request": request,
        "methodology": method, "measurement_rules": rules_digest, "families": families,
        "target_date": target.isoformat(), "output": str(output),
        "base_commit": publish.capture_base(repository), "remeasure": (
            args.remeasure or bool(previous and previous.get("methodology") != method)
        ),
        "requested_remeasure": args.remeasure,
        "repositories": [
            {key: repo.get(key) for key in REPO_FIELDS} | {"status": "pending", "prior_start": starts.get(repo["id"])}
            for repo in repos
        ],
        "unavailable_catalog": unavailable, "published_candidate": False,
    }


def _same_job(plan: dict | None, request: dict, families: list[str], method: str, rules_digest: str,
              args: argparse.Namespace) -> bool:
    if not plan or (
        plan.get("version"), plan.get("request"), plan.get("families"), plan.get("methodology"), plan.get("measurement_rules")
    ) != (PLAN_VERSION, request, families, method, rules_digest):
        return False
    if args.remeasure and (not plan["requested_remeasure"] or plan["published_candidate"]):
        return False
    return not plan["published_candidate"] or request["end"] is not None or (
        plan["target_date"] == observatory.latest_closed_utc_date().isoformat()
    )


def _write_plan(path: pathlib.Path, plan: dict) -> None:
    protected_state._atomic_json(path, plan)


def _material_inventory(repo: dict, pin: tuple, classifier, native: NativeWork) -> dict:
    head, _, path = pin
    result = {"scope": "pinned_default_tree", "status": "complete", "extensions": {}}
    if head.tree_oid is None:
        return result
    try:
        objects = materials.GitObjects(path, {"deadline": native.deadline, "native_env": native.env,
                                              "native_disk_limits": native.disk_limits, "native_stop": native.stop})
        tree = materials._native_tree(objects, head.tree_oid, 1_000_000)
    except (RuntimeError, ValueError):
        return {**result, "status": "unavailable"}
    for entry in tree.entries:
        if entry["type"] == "tree":
            continue
        suffix = pathlib.PurePosixPath(entry["path"]).suffix.lower().removeprefix(".")
        if suffix and not re.fullmatch(r"[a-z0-9][a-z0-9_+-]{0,15}", suffix):
            suffix = "<other extension>"
        dimensions = classifier.classify(entry["path"], repo["id"], git_entry_kind=materials._git_kind(entry))
        group = result["extensions"].setdefault(suffix or "<no extension>",
                                               {"paths": 0, "recognized_type": 0, "assigned_role": 0})
        group["paths"] += 1
        group["recognized_type"] += dimensions["file_type"] not in {"other", "unknown"}
        group["assigned_role"] += dimensions["role"] != "unknown"
    if not tree.complete:
        result["status"] = "partial"
    return result


def _inventory(path: pathlib.Path, plan: dict, client: GitHubClient, native: NativeWork,
               discovered: list[dict], *, classifier=None) -> None:
    available = {repo["id"]: repo for repo in discovered}
    for item in plan["repositories"]:
        repo = available.get(item["id"])
        if item["status"] == "complete":
            continue
        if repo is None:
            item.update(status="unavailable", reason="source_not_visible")
        elif "total_commits" in item:
            item.update({name: repo.get(name) for name in ("name", "full_name", "default_branch", "visibility", "node_id")})
            item.update(status="pinned", reason="")
            if classifier is not None and item.get("material_inventory", {}).get("status") != "complete":
                try:
                    pin = _acquire_pin(repo, client, native, saved=item)
                    item["material_inventory"] = _material_inventory(repo, pin, classifier, native)
                except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired):
                    item["material_inventory"] = {
                        "scope": "pinned_default_tree", "status": "unavailable", "extensions": {},
                    }
                finally:
                    native.release(repo)
        elif time.monotonic() < native.deadline:
            try:
                public_only = plan["request"]["public_only"]
                if "head_oid" not in item:
                    if public_only:
                        item["head_oid"] = native.remote_head(repo)
                    else:
                        head = history.resolve_head(client, repo)
                        item.update(head_oid=head.head_oid, source_commit_count=head.total_commits,
                                    source_tree_oid=head.tree_oid)
                    _write_plan(path, plan)
                saved = item
                if not public_only:
                    saved = {**item, "total_commits": item["source_commit_count"], "tree_oid": item["source_tree_oid"]}
                pin = _acquire_pin(repo, client, native, saved=saved, public_only=public_only)
                _record_pin(item, pin, plan)
                if classifier is not None:
                    item["material_inventory"] = _material_inventory(repo, pin, classifier, native)
            except (GitHubAPIError, OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
                item.update(status="unavailable", reason=_failure(error))
            finally:
                native.release(repo)
        _write_plan(path, plan)


def _measure_repository(root: pathlib.Path, item: dict, args: argparse.Namespace, plan: dict, key: str,
                        classifier, client: GitHubClient, native: NativeWork, cache, writer,
                        scratch: pathlib.Path) -> tuple[bool, dict]:
    stats = Counter()
    first, last = map(dt.date.fromisoformat, (item["first"], item["last"]))
    if first > last:
        return True, {}
    if time.monotonic() >= native.deadline or native.stop.is_set():
        return False, {"run_budget": 1}
    try:
        pin = _acquire_pin(item, client, native, saved=item)
        families = set(plan["families"])
        with writer:
            confirmations = daily.state_confirmations(root, source="reconstructed", after=item["first"]) if "stock" in families else {}
            ranges = daily.reconstruction_ranges(root)
        with tempfile.TemporaryDirectory(prefix="measure-", dir=scratch) as temporary:
            progress = root.parent.parent / "progress" / (item["id"] + ".json")

            def report(phase: str, day: str, counts: Counter) -> None:
                protected_state._atomic_json(progress, {"phase": phase, "through": day, "limits": dict(counts)})

            phase = "history" if families == {"history"} else "materials"
            options = {
                "measurement_cache": cache, "native_disk_limits": native.disk_limits,
                "native_disk_root": pathlib.Path(temporary), "native_stop": native.stop,
                "remeasure": plan["remeasure"], "max_content_bytes": args.max_blob_mib * MIB,
                "max_text_diff_seconds": args.max_diff_seconds, "max_text_diff_memory_bytes": args.max_diff_mib * MIB,
                "max_content_objects": args.max_content_gib * 32768,
                "report_progress": lambda day, counts: report(phase, day, counts),
            }
            if "history" in families and families != {"history"}:
                # Settle the inexpensive independent census before opening historical blobs.
                census_options = {**options, "report_progress": lambda day, counts: report("history", day, counts)}
                census_stats = Counter()
                if not _reconstruct_repository(
                    root, item, first, last, {"history"}, key, classifier, args.max_content_gib * GIB, client,
                    native, census_stats, {}, ranges, pinned=pin, options=census_options, writer=writer,
                ):
                    return False, {"run_budget": 1}
                if "flow" not in families:
                    stats.update(census_stats)
                    families.remove("history")
            finished = _reconstruct_repository(
                root, item, first, last, families, key, classifier, args.max_content_gib * GIB, client,
                native, stats, confirmations, ranges, pinned=pin, options=options, writer=writer,
            )
    except (GitHubAPIError, OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        stats[_failure(error)] += 1
        finished = False
    finally:
        native.release(item)
    return finished and not any(stats[item] for item in (
        "census_requires_flow", "pending_measurements", "unsettled_flow_basis",
    )), dict(stats)


def _prepare_archive(args: argparse.Namespace, workspace: pathlib.Path, plan: dict) -> pathlib.Path:
    directory = workspace / "state" / plan["id"]
    original, working = directory / "source", directory / "archive"
    if any(path.is_symlink() for path in (directory, original, working)):
        raise ValueError("Symbolic link in reconstruction workspace")
    if not original.exists():
        if publish.capture_base(args.data_root.resolve().parent) != plan["base_commit"]:
            raise ValueError("The checkout changed after planning. Start a new workspace from the current base.")
        with staged_archive(args.data_root, original):
            pass
    if working.exists() and original.exists():
        try:
            validate_observations(working / "observations")
        except (PublicationError, ValueError):
            # A hard interruption between two CSV replacements can leave an inconsistent local copy.
            # Restore its immutable seed and keep the already measured Git quantities in SQLite.
            shutil.rmtree(working)
            for item in plan["repositories"]:
                if item["status"] in {"complete", "limited"}:
                    item.pop("limits", None)
                    item["status"] = "pinned"
    if not working.exists():
        with staged_archive(original / "observations", working):
            pass
    return working


def _finish_archive(working: pathlib.Path, plan: dict) -> None:
    output = pathlib.Path(plan["output"])
    scopes = [
        {"repository_id": item["id"], "head_oid": item["head_oid"] or "", "family": family,
         "start": item["first"], "end": item["last"]}
        for item in plan["repositories"] for family in plan["families"]
        if item["first"] <= item["last"]
    ]
    repository = pathlib.Path(plan["request"]["data_root"]).parent
    base = plan["base_commit"]
    if not scopes:
        return
    if output.exists():
        expected = {"base_commit": base, "scopes": scopes, "measurement_rules": plan["measurement_rules"],
                    "files": publish._reconstruction_changes(working, repository, base)}
        if publish.read_reconstruction_manifest(output, repository=repository) != expected:
            raise ValueError("Existing output does not match the saved reconstruction")
        return
    with staged_archive(working / "observations", output) as root:
        publish.write_reconstruction_manifest(root.parent, repository, base, scopes,
                                              measurement_rules=plan["measurement_rules"])


def _run(args: argparse.Namespace, workspace: pathlib.Path, plan_path: pathlib.Path, token: str, key: str) -> int:
    deadline = time.monotonic() + args.timeout_seconds
    client = GitHubClient(token, max_requests=args.max_requests, deadline=deadline, public_only=args.public_only)
    classifier = load_rules()
    method = materials.stock_fingerprint({"classifier": classifier, "measure_text": True, "inspect_lfs": True})
    request = _plan_request(args, key)
    families = sorted(set(args.family or FAMILIES))
    plan = protected_state._load(plan_path)
    same = _same_job(plan, request, families, method, classifier.rules_digest, args)
    if same and plan["published_candidate"] and pathlib.Path(plan["output"]).is_dir():
        _summary(plan, workspace)
        return 0
    _, discovered = list_owned_repositories(client, args.owner, public_only=args.public_only)
    if not same:
        plan = _new_plan(args, workspace, plan, request, families, method, classifier.rules_digest, discovered)
        _write_plan(plan_path, plan)

    working = _prepare_archive(args, workspace, plan)
    _write_plan(plan_path, plan)
    native = NativeWork(token, deadline, workspace=workspace, max_disk_bytes=args.max_disk_gib * GIB,
                        reserve_bytes=args.disk_reserve_gib * GIB)
    try:
        check_disk(workspace, limits=native.disk_limits)
        _inventory(plan_path, plan, client, native, discovered, classifier=classifier if args.plan else None)
        if args.plan:
            _summary(plan, workspace)
            return int(any(item["status"] == "unavailable" for item in plan["repositories"]))
        scratch = workspace / "scratch"
        if scratch.is_symlink():
            raise ValueError("Symbolic link in reconstruction workspace")
        if scratch.exists():
            shutil.rmtree(scratch)
        scratch.mkdir(mode=0o700)
        writer = threading.Lock()
        with (protected_state.ReconstructionCache(workspace / "measurements" / "cache.sqlite3",
                                                  namespace=plan["id"] if plan["remeasure"] else "") as cache,
              ThreadPoolExecutor(max_workers=args.max_workers) as pool):
            jobs = {
                pool.submit(_measure_repository, working / "observations", item, args, plan, key,
                            classifier, client, native, cache, writer, scratch): item
                for item in plan["repositories"] if item["status"] == "pinned"
            }
            try:
                for job in as_completed(jobs):
                    item = jobs[job]
                    complete, counts = job.result()
                    item.update(status="complete" if complete else "limited", limits=counts)
                    _write_plan(plan_path, plan)
                    print(f"repository_id={item['id']} state={item['status']}", flush=True)
            except KeyboardInterrupt:
                native.stop.set()
                for job in jobs:
                    job.cancel()
                raise
    finally:
        native.close()
    complete = all(item["status"] == "complete" for item in plan["repositories"])
    if complete and time.monotonic() < deadline:
        _finish_archive(working, plan)
        plan["published_candidate"] = pathlib.Path(plan["output"]).is_dir()
        _write_plan(plan_path, plan)
    _summary(plan, workspace)
    return 0 if complete and (plan["published_candidate"] or all(
        item["first"] > item["last"] for item in plan["repositories"]
    )) else 1


def main(argv: list[str] | None = None) -> int:
    args = _arguments(argv)
    try:
        if args.workspace.is_symlink() or args.output and args.output.is_symlink():
            raise ValueError("Protected paths cannot be symbolic links")
        workspace = observatory._protected_root(args.workspace, args.data_root, metadata.path_for(args.data_root))
        plan_path = _plan_path(workspace)
        if args.status:
            plan = protected_state._load(plan_path)
            if plan is None:
                print("No reconstruction plan exists.")
                return 1
            _summary(plan, workspace)
            return 0
        token = "" if args.public_only else os.environ.get("OBSERVATORY_TOKEN", "")
        key = observatory.membership_secret(token)
        if args.public_only and not key:
            key = "observatory-public-reconstruction-v1"
        if (not token and not args.public_only) or not key:
            print("Set OBSERVATORY_TOKEN, or choose --public-only.", file=sys.stderr)
            return 2
        workspace.mkdir(parents=True, mode=0o700, exist_ok=True)
        if os.name == "posix" and workspace.stat().st_mode & 0o077:
            raise ValueError("Restrict workspace permissions to its owner before use")
        with protected_state.reconstruction_lock(workspace):
            return _run(args, workspace, plan_path, token, key)
    except KeyboardInterrupt:
        print("Reconstruction interrupted. Saved work can be resumed.", file=sys.stderr)
        return 1
    except (GitHubAPIError, OSError, RuntimeError, PublicationError, ValueError, sqlite3.Error) as error:
        print(f"Reconstruction aborted: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
