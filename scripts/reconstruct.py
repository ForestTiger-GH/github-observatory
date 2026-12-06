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
from collections import Counter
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


def _merge_stock(root: pathlib.Path, candidate: observatory.DailyCandidate, day: str,
                 repo: dict, stock_rows: list[dict], confirmation_index: dict) -> None:
    repoid = repo["id"]
    current = daily.read_state_at(root, day, repoid, source="reconstructed", confirmed=True)
    controls = {row["metric"]: row for row in current.get("stock_tree", ("", []))[1]
                if row["metric"] in observatory.COVERAGE["stock"]}
    # An interrupted or smaller-budget rerun keeps stronger state evidence already admitted for this date.
    if any(STRENGTH[controls[row["metric"]]["status"]] > STRENGTH[row["status"]]
           for row in stock_rows if row["metric"] in controls):
        stock_rows = [row for row in stock_rows if daily.state_family(row) != "stock_tree"]
    if not stock_rows:
        return
    _, checks = daily.merge_state(root, day, stock_rows, source="reconstructed",
                                  confirmation_index=confirmation_index)
    submitted = {daily.state_family(row) for row in stock_rows}
    events = candidate.rows(day)
    check_rows = {daily.row_key(row): row for row in checks}
    previous = {key: row for key, row in events.items() if row["repository_id"] == repoid
                and row["metric"] == "coverage.state_reconstructed" and row["item"] in submitted}
    if previous != check_rows:
        for key in previous:
            del events[key]
        events.update(check_rows)
        candidate.changed.add(day)


def _reconstruct_repository(root: pathlib.Path, repo: dict, first: dt.date, last: dt.date,
                            families: set[str], key: str, classifier, max_content: int,
                            client: GitHubClient, native: NativeWork, stats: Counter,
                            confirmation_index: dict) -> bool:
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
    tree_oid, tree_rows = None, []
    for offset in range((last - first).days + 1):
        if time.monotonic() >= native.deadline:
            return False
        day_date = first + dt.timedelta(days=offset)
        day = day_date.isoformat()
        candidate = observatory.DailyCandidate(root)
        if families & {"history", "flow"} and first_census is not None and day_date >= first_census:
            _daily_git(candidate, day, repo, groups.get(day, []), head, stamp, key,
                       with_flow="flow" in families, client=client, context=flow_context, stats=stats)
        while upcoming and upcoming[0] <= day:
            state, upcoming = upcoming, next(frontier, None)
        if state and (birth is None or day_date >= birth):
            _, node, count = state
            if node["tree_oid"] != tree_oid:
                tree_oid = node["tree_oid"]
                stock_context.update(head_tree_oid=tree_oid, head_observed_at=stamp)
                fields, details = materials.collect_stock(client, repo, node["oid"], stock_context)
                tree_rows = observatory._measurement_rows(repo["id"], "stock", fields, details, observed_at=stamp)
                if not observatory._complete(observatory._coverage_status(tree_rows), "stock",
                                             optional=("coverage.stock_reachable",)):
                    stats["limited_stock_trees"] += 1
            reachable = [
                daily.row("coverage.stock_reachable", repo["id"], status="complete", observed_at=stamp),
                daily.row("reachable_commits", repo["id"], value=count, status="complete", observed_at=stamp),
            ]
            _merge_stock(root, candidate, day, repo, [*tree_rows, *reachable], confirmation_index)
        if day in candidate.changed:
            daily.write_day(root, day, candidate.rows(day).values())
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
            native = NativeWork(token, deadline)
            try:
                for repo in repos:
                    if time.monotonic() >= deadline:
                        break
                    try:
                        completed = _reconstruct_repository(root, repo, args.start, args.end, families, key, classifier,
                                                            args.max_content_gib * GIB, client, native, stats,
                                                            confirmations)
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
