"""Pinned canonical history and transient graph-difference planning."""
from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from github_api import GitHubAPIError
from metrics import CHANNELS

UTC = dt.timezone.utc
_OID = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})")

HEAD_FIELDS = """
isEmpty
defaultBranchRef {
  target { ... on Commit { oid tree { oid } history(first: 1) { totalCount } } }
}
"""

HISTORY_FIELDS = """
object(expression: $oid) {
  ... on Commit {
    oid
    history(first: 100, after: $after) {
      totalCount
      nodes {
        oid committedDate changedFilesIfAvailable tree { oid }
        parents(first: 1) { totalCount nodes { oid tree { oid } } }
      }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""


@dataclass(frozen=True)
class HeadResolution:
    head_oid: str | None
    total_commits: int
    is_empty: bool
    observed_from: str = ""
    observed_to: str = ""
    tree_oid: str | None = None


@dataclass(frozen=True)
class GraphObservation:
    groups: dict[str, list[dict[str, Any]]]
    retained: dict[str, dict[str, Any]]
    observed_at: str
    next_eligible_date: str
    first_parent_start: str = ""


def membership_key(day: str, channel: str) -> str:
    return f"{day}/{channel}"


def member_fingerprint(key: str, repository_id: str, day: str, channel: str,
                       members: Iterable[Mapping[str, Any]]) -> str:
    identity = "\0".join(("reachable-committer-utc", repository_id, day, channel,
                           *sorted(node["oid"] for node in members)))
    return hmac.new(key.encode(), identity.encode(), hashlib.sha256).hexdigest()


def channel_members(nodes: Iterable[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    channels: dict[str, list[dict[str, Any]]] = {channel: [] for channel in CHANNELS}
    for node in nodes:
        channels[CHANNELS[int(node["parent_count"] > 1)]].append(node)
    return channels


def native_groups(objects: Any, head: HeadResolution, previous: Mapping[str, Any],
                  through: str, retry_days: set[str]) -> GraphObservation:
    """Verify native pins and retain proven unmodified checkpoint populations."""
    new = head.head_oid
    old = previous.get("accepted_head")
    if not new or not _OID.fullmatch(new) or old and not _OID.fullmatch(old):
        raise ValueError("Invalid native history pin")
    if objects.run(["rev-parse", "--is-shallow-repository"]).strip() != b"false":
        raise ValueError("Shallow native graph")
    pins = [(new, head.tree_oid, head.total_commits)]
    if old:
        pins.append((old, previous["accepted_tree"], previous["reachable_commits"]))
    for oid, tree, count in pins:
        if (objects.run(["rev-parse", "--verify", f"{oid}^{{tree}}"]).strip().decode("ascii") != tree
                or int(objects.run(["rev-list", "--count", oid])) != count):
            raise ValueError("Native history pin does not match the observed graph")
    if not old:
        return graph_observation(_native_nodes(objects, new), through, "", head_oid=new)

    added = _native_nodes(objects, f"{old}..{new}")
    removed = _native_nodes(objects, f"{new}..{old}")
    dirty = {commit_day(node) for node in (*added, *removed)}
    relevant = dirty | retry_days
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    next_eligible = ""
    head_nodes = _native_nodes(objects, new)
    for node in head_nodes:
        day = commit_day(node)
        if day > through:
            next_eligible = min(next_eligible or day, day)
        elif day in relevant:
            groups[day].append(node)
    # Keep explicit empty days for deletions from the old head.
    for day in relevant:
        if day <= through:
            groups.setdefault(day, [])
    retained = {key: member for key, member in previous.get("census_membership", {}).items()
                if key.split("/", 1)[0] not in relevant}
    return GraphObservation(dict(groups), retained, "", next_eligible, _first_parent_start(head_nodes, new))


def _native_nodes(objects: Any, revision: str, *, all_parents: bool = False) -> list[dict[str, Any]]:
    output = objects.run(["log", "--no-notes", "--no-show-signature",
                          "--format=%H%x00%cI%x00%T%x00%P", revision, "--"])
    result = []
    for line in output.decode("ascii").splitlines():
        oid, stamp, tree, parent_list = line.split("\0")
        parents = parent_list.split()
        if any(not _OID.fullmatch(value) for value in (oid, tree, *parents)):
            raise ValueError("Invalid native graph entry")
        result.append({"oid": oid, "committedDate": stamp, "tree_oid": tree,
                       "parents": parents if all_parents else parents[:1], "parent_count": len(parents),
                       "parent_tree_oid": None, "changedFilesIfAvailable": None})
    return result


def _first_parent_start(nodes: list[dict[str, Any]], head: str | None) -> str:
    by_oid = {node["oid"]: node for node in nodes}
    first = ""
    while head:
        node = by_oid.pop(head, None)
        if node is None:
            raise ValueError("Incomplete first-parent history")
        day = commit_day(node)
        first = min(first or day, day)
        head = next(iter(node["parents"]), None)
    return first


def graph_observation(nodes: list[dict[str, Any]], through: str, stamp: str, *,
                      head_oid: str | None = None) -> GraphObservation:
    groups = group_commits(nodes, through)
    next_eligible = min((day for node in nodes if (day := commit_day(node)) > through), default="")
    return GraphObservation(groups, {}, stamp, next_eligible, _first_parent_start(nodes, head_oid))


def repo_parts(repo: Any) -> tuple[str, str, str | None]:
    def get(name: str, default: Any = None) -> Any:
        return repo.get(name, default) if isinstance(repo, Mapping) else getattr(repo, name, default)
    full_name = get("full_name") or get("repository_full_name")
    if not isinstance(full_name, str) or full_name.count("/") != 1:
        raise ValueError("Repository full_name is required")
    owner, name = full_name.split("/")
    if not owner or not name:
        raise ValueError("Repository full_name is required")
    identity = get("id") or get("repository_id")
    return owner, name, str(identity) if identity is not None else None


def _response_times(client: Any) -> tuple[str, str]:
    response = getattr(client, "last_response", None)
    return getattr(response, "observed_from", ""), getattr(response, "observed_to", "")


def _read_repository(client: Any, repo: Any, fields: str, *, parameters: tuple[str, ...] = (), **variables: Any) -> dict:
    owner, name, identity = repo_parts(repo)
    node_id = repo.get("node_id") if isinstance(repo, Mapping) else getattr(repo, "node_id", None)
    if isinstance(node_id, str) and node_id:
        declarations = ("$repositoryId: ID!", *parameters)
        selection = f"repository: node(id: $repositoryId) {{ ... on Repository {{ id {fields} }} }}"
        variables["repositoryId"] = node_id
        field, expected = "id", node_id
    else:
        declarations = ("$owner: String!", "$name: String!", *parameters)
        selection = f"repository(owner: $owner, name: $name) {{ databaseId {fields} }}"
        variables.update(owner=owner, name=name)
        field, expected = "databaseId", identity
    query = f"query({', '.join(declarations)}) {{ {selection} }}"
    repository = client.graphql(query, variables).get("repository")
    if not isinstance(repository, dict):
        raise GitHubAPIError(None, "graphql_unavailable")
    if expected is None or str(repository.get(field)) != expected:
        raise GitHubAPIError(None, "invalid_payload")
    return repository


def _object_oid(value: Any) -> str:
    oid = value.get("oid") if isinstance(value, dict) else None
    if not isinstance(oid, str) or not oid:
        raise GitHubAPIError(None, "invalid_payload")
    return oid


def resolve_head(client: Any, repo: Any) -> HeadResolution:
    repository = _read_repository(client, repo, HEAD_FIELDS)
    first, last = _response_times(client)
    if repository.get("isEmpty") is True:
        if repository.get("defaultBranchRef"):
            raise GitHubAPIError(None, "invalid_payload")
        return HeadResolution(None, 0, True, first, last)
    reference = repository.get("defaultBranchRef")
    if repository.get("isEmpty") is not False or not isinstance(reference, dict):
        raise GitHubAPIError(None, "graphql_unavailable")
    target = reference.get("target")
    oid = _object_oid(target)
    census = target.get("history")
    total = _nonnegative(census.get("totalCount") if isinstance(census, dict) else None)
    if total < 1:
        raise GitHubAPIError(None, "invalid_payload")
    return HeadResolution(oid, total, False, first, last, _object_oid(target.get("tree")))


def _nonnegative(value: Any, *, nullable: bool = False) -> int | None:
    if nullable and value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise GitHubAPIError(None, "invalid_payload")
    return value


def commit_day(node: Mapping[str, Any]) -> str:
    value = node.get("committedDate")
    if not isinstance(value, str):
        raise GitHubAPIError(None, "invalid_payload")
    try:
        instant = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        if instant.tzinfo is None:
            raise ValueError("Missing timezone")
        return instant.astimezone(UTC).date().isoformat()
    except ValueError:
        raise GitHubAPIError(None, "invalid_payload") from None


def _normalize(node: Any) -> dict[str, Any]:
    if not isinstance(node, dict) or not isinstance(node.get("oid"), str) or not node["oid"]:
        raise GitHubAPIError(None, "invalid_payload")
    commit_day(node)
    parents = node.get("parents")
    if not isinstance(parents, dict):
        raise GitHubAPIError(None, "invalid_payload")
    count = _nonnegative(parents.get("totalCount"))
    parent_nodes = parents.get("nodes")
    if not isinstance(parent_nodes, list) or len(parent_nodes) != min(count, 1):
        raise GitHubAPIError(None, "invalid_payload")
    return {
        "oid": node["oid"], "committedDate": node["committedDate"],
        "parent_count": count, "parents": [_object_oid(parent) for parent in parent_nodes],
        "tree_oid": _object_oid(node.get("tree")),
        "parent_tree_oid": _object_oid(parent_nodes[0].get("tree")) if parent_nodes else None,
        "changedFilesIfAvailable": _nonnegative(node.get("changedFilesIfAvailable"), nullable=True),
    }


def list_commits(client: Any, repo: Any, oid: str | None, *, expected_total: int | None = None) -> list[dict[str, Any]]:
    """Enumerate all reachable commits at an immutable head; never date-stop."""
    if oid is None:
        if expected_total not in (None, 0):
            raise GitHubAPIError(None, "history_incomplete")
        return []
    after = None
    seen_cursors: set[str] = set()
    commits: dict[str, dict[str, Any]] = {}
    expected = expected_total
    while True:
        repository = _read_repository(client, repo, HISTORY_FIELDS, parameters=("$oid: String!", "$after: String"), oid=oid, after=after)
        obj = repository.get("object")
        if not isinstance(obj, dict) or obj.get("oid") != oid:
            raise GitHubAPIError(None, "graphql_unavailable")
        history = obj.get("history")
        if not isinstance(history, dict):
            raise GitHubAPIError(None, "invalid_payload")
        total = _nonnegative(history.get("totalCount"))
        if expected is not None and total != expected:
            raise GitHubAPIError(None, "history_incomplete")
        expected = total
        nodes = history.get("nodes")
        if not isinstance(nodes, list):
            raise GitHubAPIError(None, "invalid_payload")
        for raw in nodes:
            node = _normalize(raw)
            if node["oid"] in commits:
                raise GitHubAPIError(None, "history_incomplete")
            commits[node["oid"]] = node
        page = history.get("pageInfo")
        if not isinstance(page, dict) or not isinstance(page.get("hasNextPage"), bool):
            raise GitHubAPIError(None, "invalid_payload")
        if not page["hasNextPage"]:
            break
        next_cursor = page.get("endCursor")
        if not nodes or not isinstance(next_cursor, str) or not next_cursor or next_cursor == after or next_cursor in seen_cursors:
            raise GitHubAPIError(None, "pagination_stalled")
        seen_cursors.add(next_cursor)
        after = next_cursor
    if len(commits) != expected or oid not in commits or any(parent not in commits for node in commits.values() for parent in node["parents"]):
        raise GitHubAPIError(None, "history_incomplete")
    return list(commits.values())


def _date(value: str | dt.date) -> dt.date:
    return value if isinstance(value, dt.date) else dt.date.fromisoformat(value)


def group_commits(commits: Iterable[Mapping[str, Any]], cutoff_date: str | dt.date) -> dict[str, list[dict[str, Any]]]:
    """Cutoff date is inclusive; event upper bound is the following UTC midnight."""
    cutoff = _date(cutoff_date).isoformat()
    result: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen: set[str] = set()
    for node in commits:
        oid = node["oid"]
        if oid in seen:
            continue
        seen.add(oid)
        day = commit_day(node)
        if day <= cutoff:
            result[day].append(dict(node))
    return dict(result)


def plan_dirty_days(
    new_commits: Iterable[Mapping[str, Any]],
    old_commits: Iterable[Mapping[str, Any]] | None = None, *,
    existing_days: Iterable[str] = (), previous_cutoff: str | dt.date | None = None,
    cutoff_date: str | dt.date, pending_days: Iterable[str] = (),
) -> set[str]:
    """Plan whole-day replacement using complete transient old/new graph sets.

    ``old_commits=None`` denotes unknown/lost basis, not an empty old graph.
    Caller must invalidate the returned days when a rebuild cannot complete.
    """
    cutoff = _date(cutoff_date)
    new = {n["oid"]: n for n in new_commits}
    old = None if old_commits is None else {n["oid"]: n for n in old_commits}
    existing = {_date(d).isoformat() for d in existing_days}
    dirty = {_date(d).isoformat() for d in pending_days}
    if old is None:
        dirty.update(existing)
        dirty.update(commit_day(n) for n in new.values())
    else:
        for oid in new.keys() ^ old.keys():
            dirty.add(commit_day(new.get(oid, old.get(oid))))
    if previous_cutoff is not None:
        day = _date(previous_cutoff) + dt.timedelta(days=1)
        while day <= cutoff:
            dirty.add(day.isoformat())
            day += dt.timedelta(days=1)
    # New target day always has a confirmed zero/activity control observation.
    dirty.add(cutoff.isoformat())
    return {day for day in dirty if day <= cutoff.isoformat()}


def history_fields(nodes: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Exact counts and provider-known sums; file-detail methods own new flow metrics."""
    unique = {node["oid"]: node for node in nodes}
    merge = sum(int(node["parent_count"] >= 2) for node in unique.values())
    return {"commits": len(unique), "non_merge_commits": len(unique) - merge, "merge_commits": merge,
            "commits_expected": len(unique), "commits_processed": len(unique)}
