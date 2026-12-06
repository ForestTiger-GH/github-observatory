"""Reconstruct closed-day Git observations into a standalone local candidate."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import pathlib
import shutil
import sys
import tempfile
import time
from collections import Counter, defaultdict
from contextlib import contextmanager

import daily
import history
import materials
import observatory
from classification import load_rules
from github_api import GitHubAPIError, GitHubClient
from metrics import CHANNELS
from native_work import GIB, NativeWork
from publish import PublicationError, validate_observations
from sources import list_owned_repositories, source_limit

FAMILIES = ("history", "flow", "stock")
STRENGTH = {"complete": 3, "not_applicable": 3, "partial": 2, "unavailable": 1, "not_observed": 0}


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


def _arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--all", action="store_true", help="Include every accessible repository owned by the account")
    selection.add_argument("--repository", action="append", help="Exact repository name, owner/name, or ID. Repeat to select multiple repositories.")
    parser.add_argument("--start", required=True, type=observatory._date_arg, help="First closed UTC day (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, type=observatory._date_arg, help="Last closed UTC day, inclusive")
    parser.add_argument("--family", choices=FAMILIES, action="append", help="Repeat to limit reconstruction. Flow also reconstructs its commit census. Default: all families.")
    parser.add_argument("--owner", default=os.environ.get("OBSERVATORY_OWNER") or "ForestTiger-GH")
    parser.add_argument("--data-root", type=pathlib.Path,
                        default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")),
                        help="Existing canonical observations or a prior candidate's observations")
    parser.add_argument("--output", required=True, type=pathlib.Path, help="Fresh candidate directory outside the source archive")
    parser.add_argument("--max-requests", type=_positive, default=5000)
    parser.add_argument("--timeout-seconds", type=_positive, default=12600)
    parser.add_argument("--max-content-gib", type=_positive, default=4,
                        help="Logical bytes to inspect per repository for each of stock and flow")
    args = parser.parse_args(argv)
    if args.start > args.end or args.end > observatory.latest_closed_utc_date():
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
        basis = observatory._signature(key, "reconstructed-git-membership", fingerprint)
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
    for job in jobs:
        observatory._measure_flow(client, candidate, job, context, {repoid: head}, clock=materials.now)
        channel = job[4]
        controls = observatory._flow_controls(candidate.family(day, repoid, "flow", channel=channel))
        if not observatory._complete({name: row["status"] for name, row in controls.items()}, "flow"):
            stats["limited_flow_channels"] += 1


def _stock_basis(key: str, repoid: str, tree_oid: str) -> str:
    namespace = observatory._signature(key, "reconstructed-stock-namespace", repoid)[:16]
    identity = observatory._signature(key, "reconstructed-stock-tree", repoid, tree_oid)[:48]
    return namespace + identity


def _weaker_stock(new: list[dict], old: list[dict], *, same_tree: bool) -> bool:
    controls = {row["metric"]: row for row in old if row["metric"] in observatory.COVERAGE["stock"]}
    submitted = {row["metric"]: row for row in new}
    for metric, before in controls.items():
        after = submitted.get(metric, {})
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
                 original_dates: list[str]) -> bool:
    """Reconcile vectors and return whether the tree interval needs new proof."""
    repoid = repo["id"]
    original_state.setdefault((repoid, day), {})
    original = daily.read_state_at(root, day, repoid, source="reconstructed", confirmed=True,
                                   family="stock_tree", range_index=range_index,
                                   state_cache=original_state, dates=original_dates)
    original_rows = original.get("stock_tree", ("", []))[1]
    proof = daily.reconstruction_range(range_index, repoid, "stock_tree", day)
    prior_basis = proof["basis"] if proof else ""
    known_tree = prior_basis[:16] == basis[:16]
    fresh_tree = (known_tree and prior_basis != basis
                  or not _weaker_stock(tree_rows, original_rows, same_tree=prior_basis == basis))
    new_proof = fresh_tree and (prior_basis != basis or not daily._matching_state(
        original_rows, sorted(tree_rows, key=daily.row_key)))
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


def _range_marker(repoid: str, item: str, first: dt.date, last: dt.date, stamp: str, *, basis: str = "") -> dict:
    return daily.row("coverage.reconstructed_range", repoid, item=item, status="complete",
                     scope_start_utc=first.isoformat(), scope_end_utc=last.isoformat(),
                     observed_at=stamp, time_basis="git_reconstruction", basis=basis)


def _clip_tree_ranges(markers, previous_ranges: list[dict]) -> dict:
    """Keep prior proof only on the portions of each interval that have not been replaced."""
    new_ranges = [(dt.date.fromisoformat(row["scope_start_utc"]), end)
                  for end, rows in sorted(markers.items()) for row in rows
                  if row["item"] == "stock_tree"]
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


def _write_ranges(root, repoid: str, covered: dict, stock_breaks: dict, stamp: str, range_index: dict) -> None:
    markers = defaultdict(list)
    for (item, basis), dates in covered.items():
        first = previous = dates[0]
        for date in dates[1:]:
            if (date - previous).days > 1 or date in stock_breaks.get(item, ()):
                markers[previous].append(_range_marker(repoid, item, first, previous, stamp, basis=basis))
                first = date
            previous = date
        markers[previous].append(_range_marker(repoid, item, first, previous, stamp, basis=basis))
    removed = _clip_tree_ranges(markers, range_index.get((repoid, "stock_tree"), ()))
    for date in sorted(markers.keys() | removed.keys()):
        events = {daily.row_key(row): row for row in daily.read_day(root, date)}
        for row in removed[date]:
            del events[daily.row_key(row)]
            range_index[repoid, "stock_tree"].remove(row)
        rows = markers[date]
        for row in rows:
            key = daily.row_key(row)
            if key in events:
                raise ValueError("Reconstruction would overwrite independent interval evidence")
            events[key] = row
        if events:
            daily.write_day(root, date, events.values())
        else:
            daily.day_path(root, date).unlink()
        for row in rows:
            range_index.setdefault((repoid, row["item"]), []).append(row)


def _preserve_stock_after(root, repoid: str, after: str, state_cache: dict, dates: list[str], range_index: dict) -> None:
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
        _, new = daily.read_state_at(root, date, repoid, source="reconstructed", family=family)[family]
        if not daily._matching_state(old, new):
            blocks[key] = old
            compact = {key: daily._compact_scalar_zeros(block) for key, block in blocks.items()}
            daily._write_bytes(daily.body_path(root, repoid, date), daily._state_bytes(compact))


def _reconstruct_repository(root: pathlib.Path, repo: dict, first: dt.date, last: dt.date,
                            families: set[str], key: str, classifier, max_content: int,
                            client: GitHubClient, native: NativeWork, stats: Counter,
                            confirmation_index: dict, range_index: dict | None = None) -> bool:
    head = history.resolve_head(client, repo)
    base_context = {
        "classifier": classifier, "native_env": native.env,
        "native_promisor": True, "deadline": native.deadline, "max_total_content_bytes": max_content,
        "measure_text": True, "wants_text": True, "blob_sizes": {},
    }
    if head.head_oid:
        pinned_path = native(repo, head.head_oid)
        objects = materials.GitObjects(pinned_path, base_context)
        nodes = _pinned_nodes(objects, head)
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
    stock_context = {**base_context, "native_stock": True, "inspect_lfs": True, "stock_blob_cache": {}, "tree_cache": {}}
    flow_context = {**base_context, "prepared_flow_by_scope": {}, "flow_progress_by_scope": {},
                    "blob_budget": {"used": 0, "objects": 0}}
    repoid = repo["id"]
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

    tree_oid, tree_rows, tree_basis, previous_state = None, [], "", (None, None)
    covered = defaultdict(list)
    stock_breaks = defaultdict(set)
    new_proof = False
    processed = None
    try:
        for offset in range((last - first).days + 1):
            if time.monotonic() >= native.deadline:
                return False
            day_date = first + dt.timedelta(days=offset)
            day = day_date.isoformat()
            candidate = observatory.DailyCandidate(root)
            if families & {"history", "flow"} and first_census is not None and day_date >= first_census:
                members = groups.get(day, [])
                measure_flow = "flow" in families
                previous_evidence = day in archive_days and (
                    candidate.family(day, repoid, "history") or
                    any(candidate.family(day, repoid, "flow", channel=channel) for channel in CHANNELS)
                )
                if members or previous_evidence:
                    _daily_git(candidate, day, repo, members, head, stamp, key,
                               with_flow=measure_flow, client=client, context=flow_context, stats=stats)
                elif not (daily.reconstruction_range(range_index, repoid, "flow", day) or
                          (not measure_flow and daily.reconstruction_range(range_index, repoid, "history", day))):
                    covered["flow" if measure_flow else "history", ""].append(day_date)
            while upcoming and upcoming[0] <= day:
                state, upcoming = upcoming, next(frontier, None)
            if state and (birth is None or day_date >= birth):
                _, node, count = state
                if node["tree_oid"] != tree_oid:
                    tree_oid = node["tree_oid"]
                    tree_basis = _stock_basis(key, repoid, tree_oid)
                    stock_context.update(head_tree_oid=tree_oid, head_observed_at=stamp)
                    fields, details = materials.collect_stock(client, repo, node["oid"], stock_context)
                    tree_rows = observatory._measurement_rows(repoid, "stock", fields, details, observed_at=stamp)
                    if not observatory._complete(observatory._coverage_status(tree_rows), "stock",
                                                 optional=("coverage.stock_reachable",)):
                        stats["limited_stock_trees"] += 1
                        for reason in {row["reason"] for row in tree_rows if row["reason"]}:
                            stats[f"stock_limit_{reason}"] += 1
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
                                             confirmation_index, range_index, original_state, original_dates)
                    previous_state = tree_oid, count
                if new_proof:
                    covered["stock_tree", tree_basis].append(day_date)
                if not daily.reconstruction_range(range_index, repoid, "stock_reachable", day):
                    covered["stock_reachable", ""].append(day_date)
            if day in candidate.changed:
                rows = candidate.rows(day)
                daily.write_day(root, day, rows.values() if rows else [daily.row("coverage.discovery", status="not_observed")])
            processed = day_date
    finally:
        if "stock" in families and repair and processed is not None:
            after = (processed + dt.timedelta(days=1)).isoformat()
            _preserve_stock_after(root, repoid, after, original_state, original_dates, range_index)
        _write_ranges(root, repoid, covered, stock_breaks, stamp, range_index)
    return True


def main(argv: list[str] | None = None) -> int:
    args = _arguments(argv)
    token = os.environ.get("OBSERVATORY_TOKEN", "")
    if not token:
        print("Set OBSERVATORY_TOKEN before reconstructing GitHub repositories.", file=sys.stderr)
        return 2
    deadline = time.monotonic() + args.timeout_seconds
    client = GitHubClient(token, max_requests=args.max_requests, deadline=deadline)
    key = os.environ.get("OBSERVATORY_MEMBERSHIP_KEY") or observatory._signature(token, "reconstruction-key")
    families = set(args.family or FAMILIES)
    stats = Counter()
    try:
        _, discovered = list_owned_repositories(client, args.owner)
        repos = _select(discovered, args.repository)
        if not repos:
            raise ValueError("No accessible repositories match the reconstruction scope")
        classifier = load_rules()
        with staged_archive(args.data_root, args.output) as root:
            confirmations = daily.state_confirmations(root, source="reconstructed", after=args.start.isoformat()) if "stock" in families else {}
            range_index = daily.reconstruction_ranges(root)
            native = NativeWork(token, deadline)
            try:
                for repo in repos:
                    if time.monotonic() >= deadline:
                        break
                    try:
                        completed = _reconstruct_repository(root, repo, args.start, args.end, families, key, classifier,
                                                            args.max_content_gib * GIB, client, native, stats,
                                                            confirmations, range_index)
                    except (GitHubAPIError, RuntimeError, ValueError) as error:
                        completed = False
                        code = source_limit(error) if isinstance(error, GitHubAPIError) else observatory._boundary_reason(str(error))
                        print(f"repository_id={repo['id']} state=limited reason={code}", file=sys.stderr)
                    finally:
                        native.release(repo)
                    stats["completed_repositories"] += int(completed)
            finally:
                native.close()
    except (GitHubAPIError, OSError, PublicationError, ValueError) as error:
        print(f"Reconstruction aborted: {error}", file=sys.stderr)
        return 2

    stats["unresolved_repositories"] = len(repos) - stats["completed_repositories"]
    print(f"candidate={args.output.resolve()} "
          + " ".join(f"{name}={amount}" for name, amount in sorted(stats.items())))
    return 1 if any(stats[name] for name in ("unresolved_repositories", "census_requires_flow",
                                             "limited_flow_channels", "limited_stock_trees")) else 0


if __name__ == "__main__":
    sys.exit(main())
