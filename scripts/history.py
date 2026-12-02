"""Pinned canonical history and transient graph-difference planning."""
from __future__ import annotations

import datetime as dt
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from github_api import GitHubAPIError

UTC = dt.timezone.utc

HEAD_QUERY = """
query($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    databaseId isEmpty
    defaultBranchRef {
      target { ... on Commit { oid history(first: 1) { totalCount } } }
    }
  }
}
"""

HISTORY_QUERY = """
query($owner: String!, $name: String!, $oid: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    object(expression: $oid) {
      ... on Commit {
        oid
        history(first: 100, after: $after) {
          totalCount
          nodes {
            oid committedDate additions deletions changedFilesIfAvailable
            parents(first: 1) { totalCount nodes { oid } }
          }
          pageInfo { hasNextPage endCursor }
        }
      }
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


def resolve_head(client: Any, repo: Any) -> HeadResolution:
    owner, name, identity = repo_parts(repo)
    data = client.graphql(HEAD_QUERY, {"owner": owner, "name": name})
    repository = data.get("repository")
    if not isinstance(repository, dict):
        raise GitHubAPIError(None, "graphql_unavailable")
    if identity is not None and repository.get("databaseId") is not None and str(repository["databaseId"]) != identity:
        raise GitHubAPIError(None, "invalid_payload")
    first, last = _response_times(client)
    if repository.get("isEmpty") is True:
        if repository.get("defaultBranchRef"):
            raise GitHubAPIError(None, "invalid_payload")
        return HeadResolution(None, 0, True, first, last)
    reference = repository.get("defaultBranchRef")
    if repository.get("isEmpty") is not False or not isinstance(reference, dict):
        raise GitHubAPIError(None, "graphql_unavailable")
    target = reference.get("target")
    if not isinstance(target, dict) or not isinstance(target.get("oid"), str) or not target["oid"]:
        raise GitHubAPIError(None, "invalid_payload")
    total = (target.get("history") or {}).get("totalCount")
    if isinstance(total, bool) or not isinstance(total, int) or total < 1:
        raise GitHubAPIError(None, "invalid_payload")
    return HeadResolution(target["oid"], total, False, first, last)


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
    parent_oids = []
    for parent in parent_nodes:
        if not isinstance(parent, dict) or not isinstance(parent.get("oid"), str) or not parent["oid"]:
            raise GitHubAPIError(None, "invalid_payload")
        parent_oids.append(parent["oid"])
    return {
        "oid": node["oid"], "committedDate": node["committedDate"],
        "parent_count": count, "parents": parent_oids,
        "additions": _nonnegative(node.get("additions"), nullable=True),
        "deletions": _nonnegative(node.get("deletions"), nullable=True),
        "changedFilesIfAvailable": _nonnegative(node.get("changedFilesIfAvailable"), nullable=True),
    }


def list_commits(client: Any, repo: Any, oid: str | None) -> list[dict[str, Any]]:
    """Enumerate all reachable commits at an immutable head; never date-stop."""
    if oid is None:
        return []
    owner, name, _ = repo_parts(repo)
    after = None
    seen_cursors: set[str] = set()
    commits: dict[str, dict[str, Any]] = {}
    expected: int | None = None
    while True:
        data = client.graphql(HISTORY_QUERY, {"owner": owner, "name": name, "oid": oid, "after": after})
        repository = data.get("repository")
        obj = repository.get("object") if isinstance(repository, dict) else None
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
            if node["oid"] in commits and commits[node["oid"]] != node:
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
    if len(commits) != expected or oid not in commits:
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
    method_changed: bool = False,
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
    if old is None or method_changed:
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
