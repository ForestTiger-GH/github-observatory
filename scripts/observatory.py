"""Collect, reconcile, and stage compact Observatory observations."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import hmac
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import uuid
from collections import Counter, defaultdict
from contextlib import contextmanager
from typing import Any

import daily
import history
import materials
import metadata
import state
from classification import load_rules
from github_api import GitHubAPIError, GitHubClient
from metrics import CHANNELS, MATERIAL_AXES, METRICS
from native_work import NativeWork
from publish import capture_base, resume_candidate, write_manifest
from sources import (
    canonical_clock, list_owned_repositories, received_at, repository_metadata, source_limit,
    top_items, traffic_buckets, unsigned_integer, verify_repository_identity,
)

UTC = dt.timezone.utc
RECOVERY_DAYS = 14
MAX_BACKFILL_DAYS = 366
REPOSITORY_METRICS = ("github_repository_size_kb", "stars", "forks", "subscribers")
AUDIENCE = {
    "views": ("views", "unique_views"),
    "clones": ("clones", "unique_clones"),
    "paths": ("path_views", "path_unique_views", "path_rank"),
    "referrers": ("referrer_views", "referrer_unique_views", "referrer_rank"),
}
COVERAGE = {
    "discovery": ("coverage.discovery",),
    "metadata": ("coverage.metadata",),
    "history": ("coverage.history",),
    "flow": ("coverage.flow_operations", "coverage.flow_paths", "coverage.flow_before",
             "coverage.flow_after", "coverage.flow_text_removed", "coverage.flow_text_inserted"),
    "stock": ("coverage.stock_tree", "coverage.stock_files_detail", "coverage.stock_bytes",
              "coverage.stock_text", "coverage.stock_lfs", "coverage.stock_reachable"),
    "languages": ("coverage.github_languages",),
    **{family: (f"coverage.traffic_{family}",) for family in AUDIENCE},
}
FLOW_SNAPSHOT_METRICS = ("unique_changed_paths",)
STOCK_SNAPSHOT_METRICS = ("directories_present", "symlinks_present", "gitlinks_present", "reachable_commits")
STOCK_BUCKET_METRICS = ("files_present", "file_bytes_present", "text_lines_present",
                        "text_characters_present", "lfs_declared_payload_bytes_present")
FLOW_BUCKET_METRICS = ("files_added", "files_deleted", "files_modified", "files_renamed",
                       "files_copied", "files_type_changed", "files_unknown", "lines_added",
                       "lines_deleted", "file_bytes_before", "file_bytes_after", "text_bytes_added",
                       "text_bytes_deleted", "characters_added", "characters_deleted")
FLOW_VALUE_COVERAGE = {metric: COVERAGE["flow"][0] for metric in FLOW_BUCKET_METRICS[:7]}
FLOW_VALUE_COVERAGE.update({
    "lines_added": "coverage.flow_text_inserted", "lines_deleted": "coverage.flow_text_removed",
    "file_bytes_before": "coverage.flow_before", "file_bytes_after": "coverage.flow_after",
    "text_bytes_added": "coverage.flow_text_inserted", "text_bytes_deleted": "coverage.flow_text_removed",
    "characters_added": "coverage.flow_text_inserted", "characters_deleted": "coverage.flow_text_removed",
})
STOCK_VALUE_COVERAGE = dict(zip(STOCK_BUCKET_METRICS, (
    "coverage.stock_files_detail", "coverage.stock_bytes", "coverage.stock_text",
    "coverage.stock_text", "coverage.stock_lfs",
)))
CHANGES_OUTSIDE_RECOVERY = {"not_observed", "unavailable", "partial"}


def utc_now() -> dt.datetime:
    return dt.datetime.now(UTC).replace(microsecond=0)


def iso_z(value: dt.datetime) -> str:
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def latest_closed_utc_date(now: dt.datetime | None = None) -> dt.date:
    return (now or utc_now()).astimezone(UTC).date() - dt.timedelta(days=1)


def _date(value: str | dt.date) -> dt.date:
    if type(value) is dt.date:
        return value
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Invalid UTC date")
    return dt.date.fromisoformat(value)


def _date_arg(value: str) -> dt.date:
    try:
        return _date(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a UTC date in YYYY-MM-DD format") from None


def arguments(mode: str, argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    if mode == "backfill":
        parser.add_argument("--start", type=_date_arg, required=True)
        parser.add_argument("--end", type=_date_arg, required=True)
    parser.add_argument("--max-days", type=int, default=30, help="Maximum material flow days processed per repo")
    parser.add_argument("--max-requests", type=int, default=4500)
    parser.add_argument("--timeout-seconds", type=int, default=1500)
    parser.add_argument("--git-profile", choices=("auto", "never", "always"), default="auto")
    parser.add_argument("--measure-text", action=argparse.BooleanOptionalAction, default=True,
                        help="Measure bounded UTF-8 stock and canonical file edits")
    parser.add_argument("--inspect-lfs", action="store_true", help="Inspect pointer contents for declared LFS sizes")
    parser.add_argument("--data-root", type=pathlib.Path,
                        default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")))
    parser.add_argument("--state-root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_STATE_ROOT"))
    parser.add_argument("--checkpoint-root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_CHECKPOINT_ROOT"))
    parser.add_argument("--owner", default=os.environ.get("OBSERVATORY_OWNER", "ForestTiger-GH"))
    return parser.parse_args(argv)


def _bounded_int(value: Any, maximum: int) -> bool:
    return type(value) is int and 1 <= value <= maximum


def _run_identity() -> str:
    identifier = os.environ.get("OBSERVATORY_RUN_ID")
    if identifier is None:
        run, attempt = os.environ.get("GITHUB_RUN_ID"), os.environ.get("GITHUB_RUN_ATTEMPT")
        identifier = f"actions-{run}-{attempt}" if run and attempt else f"local-{uuid.uuid4().hex}"
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", identifier):
        raise ValueError("Invalid collection attempt identity")
    return identifier


def _signature(key: str, *parts: Any) -> str:
    encoded = json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode()
    return hmac.new(key.encode(), encoded, hashlib.sha256).hexdigest()


@contextmanager
def _budget_slice(client: Any, calls: int, fraction: float):
    if not isinstance(client, GitHubClient):
        yield
        return
    deadline, limit = client.deadline, client.max_requests
    instant = time.monotonic()
    share = fraction / max(1, calls)
    client.deadline = instant + max(0, deadline - instant) * share
    available = max(0, limit - client.request_count)
    client.max_requests = min(limit, client.request_count + (max(1, int(available * share)) if available else 0))
    try:
        yield
    finally:
        client.deadline, client.max_requests = deadline, limit


class DailyCandidate:
    """Whole-scope replacements over immutable, validated source partitions."""

    def __init__(self, root: pathlib.Path):
        self.root = root
        self.loaded: dict[str, dict[tuple, dict]] = {}
        self.labels: dict[str, dict[str, str]] = {}
        self.scopes: dict[str, dict[tuple[str, str, str], set[tuple]]] = {}
        self.changed: set[str] = set()

    def rows(self, day: str) -> dict[tuple, dict]:
        if day not in self.loaded:
            rows = daily.read_day(self.root, day)
            self.loaded[day] = {daily.row_key(row): row for row in rows}
            self.labels[day] = {row["repository_id"]: row["repository"] for row in rows if row["repository"]}
            scopes = defaultdict(set)
            for key, row in self.loaded[day].items():
                family = METRICS[row["metric"]].family
                channel = row["channel"] if family == "flow" else ""
                scopes[row["repository_id"], family, channel].add(key)
            self.scopes[day] = scopes
        return self.loaded[day]

    def label(self, day: str, repo: dict) -> str:
        self.rows(day)
        return self.labels[day].setdefault(repo["id"], repo["full_name"])

    def find(self, day: str, metric: str, repoid: str = "", *, channel: str = "") -> dict | None:
        key = daily.row_key(daily.row(metric, repoid, channel=channel))
        return self.rows(day).get(key)

    def family(self, day: str, repoid: str, family: str, *, channel: str = "") -> list[dict]:
        rows = self.rows(day)
        return [rows[key] for key in self.scopes[day].get((repoid, family, channel), ())]

    def replace(self, day: str, repo: dict, family: str, rows: list[dict], *, channel: str = "") -> None:
        existing = self.rows(day)
        repoid = repo["id"]
        label = self.label(day, repo) if repoid else ""
        replacement = {}
        for row in daily.family_rows(rows, repoid, family, channel=channel):
            key = daily.row_key(row)
            descriptor = METRICS[row["metric"]]
            detail = descriptor.grain in {"item", "language"} or bool(row["extension"])
            replacement[key] = {**row, "repository": "" if detail else label}
        if len(replacement) != len(rows):
            raise ValueError("Invalid replacement in source scope")
        scope = repoid, family, channel
        prior_keys = self.scopes[day].get(scope, set())
        if replacement != {key: existing[key] for key in prior_keys}:
            for key in prior_keys:
                del existing[key]
            existing.update(replacement)
            self.scopes[day][scope] = set(replacement)
            self.changed.add(day)

    def failure(self, day: str, repo: dict, family: str, *, channel: str = "",
                status: str = "unavailable", observed_at: str = "") -> None:
        repoid = repo["id"]
        if any(self.find(day, metric, repoid, channel=channel) for metric in COVERAGE[family]):
            return
        self.replace(day, repo, family, _controls(repoid, family, status, channel=channel, observed_at=observed_at))


def _controls(repoid: str, family: str, status: str, *, channel: str = "", observed_at: str = "") -> list[dict]:
    return [daily.row(metric, repoid, status=status, channel=channel, observed_at=observed_at)
            for metric in COVERAGE[family]]


def _coverage_status(rows: list[dict], *, optional: tuple[str, ...] = ()) -> dict[str, str]:
    return {row["metric"]: row["status"] for row in rows
            if row["metric"].startswith("coverage.") and row["metric"] not in optional}


def _complete(coverage: dict[str, str], family: str, *, optional: tuple[str, ...] = ()) -> bool:
    required = set(COVERAGE[family]).difference(optional)
    return required.issubset(coverage) and all(coverage[scope] in {"complete", "not_applicable"} for scope in required)


def _measurement_rows(repoid: str, family: str, fields: dict, details: list[dict], *,
                      observed_at: str, channel: str = "") -> list[dict]:
    rows = []
    statuses = fields.get("statuses", {})
    coverage = fields["coverage"]
    for metric, control in coverage.items():
        rows.append(daily.row(metric, repoid, channel=channel, observed_at=observed_at, **control))
    if family == "stock":
        scalars, bucket_metrics, domains = STOCK_SNAPSHOT_METRICS, STOCK_BUCKET_METRICS, STOCK_VALUE_COVERAGE
    else:
        scalars, bucket_metrics, domains = FLOW_SNAPSHOT_METRICS, FLOW_BUCKET_METRICS, FLOW_VALUE_COVERAGE
    for metric in scalars:
        value = fields.get(metric)
        if unsigned_integer(value):
            rows.append(daily.row(metric, repoid, channel=channel, value=value,
                                  status=statuses.get(metric, "complete"), observed_at=observed_at))
    for entry in details:
        axes = {axis: entry[axis] for axis in MATERIAL_AXES}
        entry_statuses = entry.get("statuses", {})
        for metric in bucket_metrics:
            value = entry.get(metric)
            status = entry_statuses.get(metric)
            if not unsigned_integer(value) or status not in {"complete", "partial"}:
                continue
            if not value and coverage[domains[metric]]["status"] == "complete":
                continue
            rows.append(daily.row(metric, repoid, channel=channel, value=value, status=status, **axes))
    return rows


def _recover_dates(start: str, end: str) -> set[str]:
    first, last = _date(start), _date(end)
    return {(first + dt.timedelta(days=index)).isoformat() for index in range((last - first).days + 1)}


def _record_repository_snapshot(candidate: DailyCandidate, catalog: dict, day: str, repo: dict,
                                response: Any, clock: str) -> str:
    fields, status = repository_metadata(response.data, repo)
    repoid = repo["id"]
    stamp = received_at(response, clock)
    prior = candidate.find(day, "coverage.metadata", repoid)
    if not prior or prior["status"] != "complete":
        rows = [daily.row("coverage.metadata", repoid, status=status, observed_at=stamp)]
        rows.extend(
            daily.row(metric, repoid, value=fields[metric], status="complete", observed_at=stamp)
            for metric in REPOSITORY_METRICS if fields[metric] is not None
        )
        if prior is None or prior["status"] not in {"complete", "partial"} or status == "complete":
            candidate.replace(day, repo, "metadata", rows)
    if all(fields.get(field) is not None for field in ("created_at", "archived", "fork")):
        entry = metadata.row(
            repoid, repository=fields["repository"], description=fields.get("description"),
            created_at=fields["created_at"], visibility=fields["visibility"], archived=fields["archived"],
            fork=fields["fork"], observed_at=stamp, time_basis="source_observation",
        )
        previous = catalog.get(repoid)
        comparison = ("repository", "description", "created_at", "visibility", "archived", "fork")
        changed = previous is None or any(previous[key] != entry[key] for key in comparison)
        if changed and (previous is None or not previous["observed_at"] or stamp >= previous["observed_at"]):
            catalog[repoid] = entry
    return status


def _provider_snapshot(client: Any, candidate: DailyCandidate, catalog: dict, repo: dict, target: str,
                       traffic_first: str, *, normal: bool, clock, note) -> None:
    repoid = repo["id"]
    base = f"/repos/{repo['full_name']}"
    dated = ("views", "clones") if traffic_first <= target else ()
    top = ("paths", "referrers") if normal else ()
    if not normal and not dated:
        return
    try:
        initial = client.get(base)
        verify_repository_identity(initial.data, repo)
    except (GitHubAPIError, ValueError) as exc:
        for family in (*(("metadata", "languages") if normal else ()), *dated, *top):
            note(repo, family, source_limit(exc))
            candidate.failure(target, repo, family)
        return
    if normal:
        try:
            if _record_repository_snapshot(candidate, catalog, target, repo, initial, clock()) != "complete":
                note(repo, "metadata", "incomplete_measurement")
        except ValueError:
            note(repo, "metadata", "invalid_payload")
            candidate.failure(target, repo, "metadata")

    pending: dict[str, tuple[Any, str]] = {}
    endpoints = []
    for family in dated:
        endpoints.append((family, f"{base}/traffic/{family}", {"per": "day"}))
    if normal:
        prior = candidate.find(target, COVERAGE["languages"][0], repoid)
        if not prior or prior["status"] != "complete":
            endpoints.append(("languages", f"{base}/languages", None))
    for family in top:
        prior = candidate.find(target, COVERAGE[family][0], repoid)
        if prior and prior["status"] == "complete":
            continue
        if initial.data.get("visibility") in {"private", "internal"}:
            candidate.replace(target, repo, family, _controls(repoid, family, "not_applicable",
                                                              observed_at=received_at(initial, clock())))
        elif initial.data.get("visibility") == "public":
            endpoints.append((family, f"{base}/traffic/popular/{family}", None))
        else:
            note(repo, family, "public_visibility_unverified")
            candidate.failure(target, repo, family)

    for family, url, params in endpoints:
        try:
            response = client.get(url, params) if params else client.get(url)
            stamp = received_at(response, clock())
            if family in dated:
                value = traffic_buckets(response.data, family)
            elif family == "languages":
                value = response.data
                if not isinstance(value, dict) or any(
                    not daily.safe_provider_language(language) or not unsigned_integer(size) for language, size in value.items()
                ):
                    raise ValueError("Malformed languages response")
            else:
                value = top_items(response.data, family, repo["full_name"])
            pending[family] = value, stamp
        except (GitHubAPIError, ValueError) as exc:
            note(repo, family, source_limit(exc))
            if family in top:
                candidate.replace(target, repo, family, _controls(repoid, family, "unavailable"))
            else:
                candidate.failure(target, repo, family)
    if not pending:
        return
    try:
        verification = client.get(base)
        verify_repository_identity(verification.data, repo)
    except (GitHubAPIError, ValueError) as exc:
        for family in pending:
            note(repo, family, source_limit(exc))
            candidate.failure(target, repo, family)
        return
    for family, (value, stamp) in pending.items():
        control = COVERAGE[family][0]
        if family in dated:
            for day, numbers in sorted(value.items()):
                if not traffic_first <= day <= target:
                    continue
                prior = candidate.find(day, control, repoid)
                if prior and prior["status"] == "complete" and prior["observed_at"] >= stamp:
                    continue
                rows = [daily.row(control, repoid, status="complete", observed_at=stamp)]
                rows.extend(daily.row(metric, repoid, value=number, status="complete", observed_at=stamp)
                            for metric, number in zip(AUDIENCE[family], numbers))
                candidate.replace(day, repo, family, rows)
            if target not in value:
                candidate.failure(target, repo, family, status="not_observed", observed_at=stamp)
        elif family == "languages":
            rows = [daily.row(control, repoid, value=len(value), status="complete", observed_at=stamp)]
            rows.extend(daily.row("github_language_bytes", repoid, language=language, value=size)
                        for language, size in value.items())
            candidate.replace(target, repo, family, rows)
        elif verification.data.get("visibility") != "public":
            note(repo, family, "public_visibility_unverified")
            candidate.replace(target, repo, family, _controls(repoid, family, "not_applicable", observed_at=stamp))
        elif family == "paths" and candidate.label(target, repo).casefold() != repo["full_name"].casefold():
            note(repo, family, "source_label_changed")
            candidate.failure(target, repo, family, observed_at=stamp)
        else:
            rows = [daily.row(control, repoid, value=len(value), status="complete", observed_at=stamp)]
            for rank, (item, count, uniques) in enumerate(value, 1):
                rows.extend(daily.row(metric, repoid, item=item, value=number)
                            for metric, number in zip(AUDIENCE[family], (count, uniques, rank)))
            candidate.replace(target, repo, family, rows)


def _older_history(root: pathlib.Path, before: str, *, optional: tuple[str, ...]) -> dict[str, dict[str, dict]]:
    """Read only census and control rows when planning older corrections."""
    index: dict[str, dict[str, dict]] = defaultdict(dict)
    for day in daily.list_days(root):
        if day >= before:
            break
        for row in daily.read_planning_rows(root, day):
            repoid = row["repository_id"]
            if row["metric"] == "commits" and row["value"] and row["status"] == "complete":
                index[repoid].setdefault(day, {"counts": {}, "pending": False})["counts"][row["channel"]] = int(row["value"])
            if (row["metric"] in COVERAGE["flow"] and row["metric"] not in optional
                    and row["status"] in CHANGES_OUTSIDE_RECOVERY):
                index[repoid].setdefault(day, {"counts": {}, "pending": False})["pending"] = True
    return index


def _flow_key(day: str, channel: str) -> str:
    return f"{day}/{channel}"


def _node_channels(nodes: list[dict]) -> dict[str, list[dict]]:
    groups = {channel: [] for channel in CHANNELS}
    for node in nodes:
        groups[CHANNELS[int(node["parent_count"] > 1)]].append(node)
    return groups


def _authoritative_dates(grouped: dict, prior: dict, memo: dict, normal_dates: set[str], owner_key: str) -> set[str]:
    """Promote corrections outside automatic recovery only when proof or debt exists."""
    dates = set(normal_dates)
    for day, source in prior.items():
        nodes = _node_channels(grouped.get(day, []))
        if source["pending"] or any(
            len(nodes[channel]) != count for channel, count in source["counts"].items()
        ):
            dates.add(day)
            continue
        for channel, channel_nodes in nodes.items():
            previous = memo.get(_flow_key(day, channel))
            if previous is not None and _membership(owner_key, channel_nodes) != previous:
                dates.add(day)
                break
    return dates


def _membership(owner_key: str, nodes: list[dict]) -> str:
    return _signature(owner_key, sorted(node["oid"] for node in nodes))


def _history_rows(repoid: str, channels: dict[str, list[dict]], stamp: str) -> list[dict]:
    return [
        daily.row("coverage.history", repoid, value=sum(map(len, channels.values())),
                  status="complete", observed_at=stamp),
        *(daily.row("commits", repoid, channel=channel, value=len(nodes), status="complete", observed_at=stamp)
          for channel, nodes in channels.items()),
    ]


def _measurement_options(args: Any, classifier: Any) -> dict:
    measure_text = bool(getattr(args, "measure_text", True))
    inspect_lfs = bool(getattr(args, "inspect_lfs", False))
    git_profile = getattr(args, "git_profile", "auto")
    return {"classifier": classifier, "measure_text": measure_text, "inspect_lfs": inspect_lfs,
            "git_profile": git_profile}


def _stock_phase(client: Any, candidate: DailyCandidate, repo: dict, head: Any, target: str,
                 context: dict, *, clock, note) -> None:
    repoid = repo["id"]
    prior = candidate.family(target, repoid, "stock")
    optional = ("coverage.stock_lfs",) if context["measure_text"] else ("coverage.stock_lfs", "coverage.stock_text")
    if context["inspect_lfs"]:
        optional = tuple(metric for metric in optional if metric != "coverage.stock_lfs")
    old_status = _coverage_status(prior, optional=optional)
    if _complete(old_status, "stock", optional=optional):
        return
    if head is None:
        candidate.failure(target, repo, "stock")
        return
    pin_clock = canonical_clock(head.observed_to or head.observed_from or clock())
    context.update(head_oid=head.head_oid, head_tree_oid=head.tree_oid,
                   head_observed_at=pin_clock, head_observed_from=pin_clock)
    try:
        fields, details = materials.collect_stock(client, repo, head.head_oid, context)
    except (GitHubAPIError, RuntimeError, subprocess.TimeoutExpired) as exc:
        note(repo, "stock", source_limit(exc) if isinstance(exc, GitHubAPIError) else "native_unavailable")
        candidate.failure(target, repo, "stock")
        rows = candidate.family(target, repoid, "stock")
        tree = candidate.find(target, "coverage.stock_tree", repoid)
        if not candidate.find(target, "reachable_commits", repoid) and (
            tree is None or tree["status"] in {"unavailable", "not_observed"}
        ):
            rows = [row for row in rows if row["metric"] != "coverage.stock_reachable"]
            rows.append(daily.row("coverage.stock_reachable", repoid, status="complete", observed_at=pin_clock))
            rows.append(daily.row("reachable_commits", repoid, value=head.total_commits,
                                  status="complete", observed_at=pin_clock))
            candidate.replace(target, repo, "stock", rows)
        return
    fields["reachable_commits"] = head.total_commits
    fields["coverage"]["coverage.stock_reachable"] = {"status": "complete"}
    rows = _measurement_rows(repoid, "stock", fields, details, observed_at=pin_clock)
    statuses = _coverage_status(rows, optional=optional)
    if not _complete(statuses, "stock", optional=optional):
        note(repo, "stock", "incomplete_measurement")
        strength = {"complete": 3, "not_applicable": 3, "partial": 2, "unavailable": 1, "not_observed": 0}
        if any(strength[statuses.get(name, "not_observed")] < strength[status] for name, status in old_status.items()):
            return
        if old_status and not any(strength[status] > strength[old_status.get(name, "not_observed")]
                                  for name, status in statuses.items()):
            return
    candidate.replace(target, repo, "stock", rows)


def _protected_root(value: Any, root: pathlib.Path, catalog: pathlib.Path) -> pathlib.Path | None:
    if not value:
        return None
    directory = pathlib.Path(value).resolve()
    for path in (root.resolve(), catalog.parent.resolve()):
        if directory.is_relative_to(path) or path.is_relative_to(directory):
            raise ValueError("Protected state must be separate from public data")
    return directory


@contextmanager
def _phase_limit(client: Any, *, start: float, deadline: float, max_requests: int, cumulative: float):
    if not isinstance(client, GitHubClient):
        yield
        return
    original_deadline, original_limit = client.deadline, client.max_requests
    client.deadline = min(original_deadline, start + (deadline - start) * cumulative)
    client.max_requests = min(original_limit, max(1, int(max_requests * cumulative)))
    try:
        yield
    finally:
        client.deadline, client.max_requests = original_deadline, original_limit


def _graph_phase(client: Any, candidate: DailyCandidate, repos: list[dict], target: str, *, clock, note):
    heads, graphs = {}, {}
    for index, repo in enumerate(repos):
        try:
            with _budget_slice(client, len(repos) - index, 0.6):
                heads[repo["id"]] = history.resolve_head(client, repo)
        except (GitHubAPIError, ValueError) as exc:
            note(repo, "history", source_limit(exc))
            candidate.failure(target, repo, "history")
    deferred = []
    for index, repo in enumerate(repos):
        repoid = repo["id"]
        if repoid not in heads:
            continue
        head = heads[repoid]
        try:
            with _budget_slice(client, len(repos) - index, 1.0):
                nodes = history.list_commits(client, repo, head.head_oid, expected_total=head.total_commits)
        except (GitHubAPIError, ValueError) as exc:
            if source_limit(exc) in {"budget_exhausted", "deadline_exhausted"}:
                deferred.append(repo)
            else:
                note(repo, "history", source_limit(exc))
                candidate.failure(target, repo, "history")
        else:
            observed = received_at(getattr(client, "last_response", None), clock()) if nodes else (
                canonical_clock(head.observed_to or head.observed_from or clock())
            )
            graphs[repoid] = history.group_commits(nodes, target), observed
    for index, repo in enumerate(deferred):
        repoid, head = repo["id"], heads[repo["id"]]
        try:
            with _budget_slice(client, len(deferred) - index, 1.0):
                nodes = history.list_commits(client, repo, head.head_oid, expected_total=head.total_commits)
        except (GitHubAPIError, ValueError) as exc:
            note(repo, "history", source_limit(exc))
            candidate.failure(target, repo, "history")
        else:
            observed = received_at(getattr(client, "last_response", None), clock())
            graphs[repoid] = history.group_commits(nodes, target), observed
    return heads, graphs


def _plan_flow(candidate: DailyCandidate, repos: list[dict], graphs: dict, memos: dict, prior: dict,
               scope_dates: set[str], target: str, scope_key: str, *, normal: bool, optional: tuple[str, ...]):
    jobs = []
    for repo in repos:
        repoid = repo["id"]
        if repoid not in graphs:
            continue
        grouped, stamp = graphs[repoid]
        memo = memos[repoid]
        dates = _authoritative_dates(grouped, prior.get(repoid, {}), memo, scope_dates, scope_key)
        birth = canonical_clock(repo["created_at"])[:10] if repo.get("created_at") else ""
        for day in sorted(dates):
            nodes = grouped.get(day, [])
            if not nodes and birth and day < birth and day not in prior.get(repoid, {}):
                if day == target:
                    candidate.failure(day, repo, "history", status="not_applicable", observed_at=stamp)
                continue
            channels = _node_channels(nodes)
            candidate.replace(day, repo, "history", _history_rows(repoid, channels, stamp))
            for channel, members in channels.items():
                key = _flow_key(day, channel)
                digest = _membership(scope_key, members)
                rows = candidate.family(day, repoid, "flow", channel=channel)
                if memo.get(key) == digest and _complete(_coverage_status(rows, optional=optional), "flow", optional=optional):
                    refreshed = [
                        {**row, "observed_at": stamp, "time_basis": "source_observation"}
                        if row["observed_at"] or row["metric"].startswith("coverage.") else row
                        for row in rows
                    ]
                    candidate.replace(day, repo, "flow", refreshed, channel=channel)
                    continue
                memo.pop(key, None)
                previous = next((row["observed_at"] for row in rows if row["metric"] == "coverage.flow_operations"), "")
                candidate.replace(day, repo, "flow", _controls(repoid, "flow", "not_observed",
                                                               channel=channel, observed_at=stamp), channel=channel)
                priority = 0 if not members else 1 if day == target and normal else 2 if day in scope_dates else 3
                jobs.append((priority, previous, day, int(repoid), channel, repo, members, stamp, digest))
    return sorted(jobs, key=lambda job: job[:5])


def _measure_flows(client: Any, candidate: DailyCandidate, flow_jobs: list, contexts: dict, heads: dict,
                   memos: dict, max_days: int, deadline: float, native: NativeWork,
                   *, note, optional: tuple[str, ...]) -> None:
    used_days: dict[str, set[str]] = defaultdict(set)
    remaining = Counter(job[0] for job in flow_jobs if job[6])
    priorities = sorted(remaining)
    phase_start = time.monotonic()
    request_count = getattr(client, "request_count", 0)
    request_limit = getattr(client, "max_requests", 0)
    fractions = (1.0,) if len(priorities) == 1 else (0.65, 1.0) if len(priorities) == 2 else (0.60, 0.87, 1.0)
    fractions = dict(zip(priorities, fractions))

    for priority, _, day, _, channel, repo, nodes, stamp, digest in flow_jobs:
        repoid = repo["id"]
        if nodes:
            allotment = remaining[priority]
            remaining[priority] -= 1
            date_limit = day not in used_days[repoid] and len(used_days[repoid]) >= max_days
            if date_limit or time.monotonic() >= deadline:
                note(repo, "flow", "pending_replay")
                continue
            used_days[repoid].add(day)
        else:
            allotment = 1
        head = heads[repoid]
        context = {**contexts[repoid], "date_utc": day, "head_oid": head.head_oid,
                   "head_tree_oid": head.tree_oid, "history_kind": channel, "history_complete": True}
        fraction = fractions.get(priority, 1.0)
        group_deadline = phase_start + (deadline - phase_start) * fraction
        group_requests = request_count + int((request_limit - request_count) * fraction)
        try:
            with (_phase_limit(client, start=phase_start, deadline=group_deadline,
                               max_requests=group_requests, cumulative=1.0),
                  _budget_slice(client, max(1, allotment), 1.0)):
                bound = min(group_deadline, getattr(client, "deadline", group_deadline))
                context["deadline"] = bound
                context["max_native_seconds"] = max(0.1, min(120, bound - time.monotonic()))
                native.deadline = bound
                fields, details = materials.collect_flow(client, repo, nodes, context)
        except (GitHubAPIError, RuntimeError, subprocess.TimeoutExpired) as exc:
            note(repo, "flow", source_limit(exc) if isinstance(exc, GitHubAPIError) else "native_unavailable")
            continue
        rows = _measurement_rows(repoid, "flow", fields, details, observed_at=stamp, channel=channel)
        candidate.replace(day, repo, "flow", rows, channel=channel)
        if _complete(_coverage_status(rows, optional=optional), "flow", optional=optional):
            memos[repoid][_flow_key(day, channel)] = digest
        else:
            note(repo, "flow", "incomplete_measurement")


def run_collection(mode: str, args: Any, client: Any = None, instant: dt.datetime | None = None) -> int:
    if mode not in ("collect", "backfill"):
        raise ValueError("Invalid collection mode")
    instant = instant or utc_now()
    if instant.tzinfo is None:
        raise ValueError("Run time requires timezone")
    latest = latest_closed_utc_date(instant)
    normal = mode == "collect"
    first_arg, end_arg = getattr(args, "start", None), getattr(args, "end", None)
    if normal:
        if first_arg is not None or end_arg is not None:
            raise ValueError("Daily collection targets the latest closed date")
        first_date = target_date = latest
    else:
        first_date, target_date = _date(first_arg), _date(end_arg)
        if first_date > target_date or target_date > latest or (target_date - first_date).days >= MAX_BACKFILL_DAYS:
            raise ValueError("Invalid closed UTC backfill range")
    first, target = first_date.isoformat(), target_date.isoformat()
    recent = (latest - dt.timedelta(days=RECOVERY_DAYS - 1)).isoformat()
    traffic_first = recent if normal else max(first, recent)
    scope_dates = _recover_dates(recent if normal else first, target)

    max_days = getattr(args, "max_days", 30)
    max_requests = getattr(args, "max_requests", 4500)
    timeout = getattr(args, "timeout_seconds", 1500)
    if not (_bounded_int(max_days, MAX_BACKFILL_DAYS) and _bounded_int(max_requests, 5000)
            and _bounded_int(timeout, 6300) and getattr(args, "git_profile", "auto") in {"auto", "always", "never"}):
        raise ValueError("Invalid collection budget")
    owner = getattr(args, "owner", "ForestTiger-GH")
    if not isinstance(owner, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", owner):
        raise ValueError("Invalid source owner")
    root = pathlib.Path(args.data_root)
    catalog_path = metadata.path_for(root)
    state_root = _protected_root(getattr(args, "state_root", None), root, catalog_path)
    checkpoint_root = _protected_root(getattr(args, "checkpoint_root", None), root, catalog_path)
    if checkpoint_root and not state_root:
        raise ValueError("Checkpoint reuse requires publication state")
    runid = _run_identity()
    base_commit = capture_base() if state_root is not None else ""
    if state_root is not None:
        state_root.mkdir(parents=True, mode=0o700, exist_ok=True)
        resumed = resume_candidate(root, state_root, run_id=runid, mode=mode, base_commit=base_commit,
                                   start_date=first, end_date=target)
        if resumed is not None:
            return resumed

    start = time.monotonic()
    deadline = start + timeout
    auth = os.environ.get("OBSERVATORY_TOKEN", "")
    client = client or GitHubClient(auth, max_requests=max_requests, deadline=deadline)
    credential = str(getattr(client, "token", "") or auth)
    if not credential:
        raise ValueError("A source credential is required")
    overrides = state_root / "classification-overrides.json" if state_root else None
    if checkpoint_root and (checkpoint_root / "classification-overrides.json").is_file():
        overrides = checkpoint_root / "classification-overrides.json"
    classifier = load_rules(overrides_path=overrides if overrides and overrides.exists() else None)
    options = _measurement_options(args, classifier)
    scope_key = _signature(credential, owner.casefold(), "authenticated-owner-all-visible")
    measurement_policy = _signature(
        scope_key, classifier.fingerprint, options["measure_text"], options["git_profile"],
        *(hashlib.sha256(pathlib.Path(__file__).with_name(filename).read_bytes()).hexdigest()
          for filename in ("history.py", "materials.py", "classification.py", "metrics.py")),
    )
    candidate = DailyCandidate(root)
    global_scope = {"id": "", "full_name": ""}
    catalog = {row["repository_id"]: row for row in metadata.read(catalog_path)} if normal else {}
    previous_catalog = dict(catalog)
    issues = Counter()
    memos: dict[str, dict] = {}
    failed_repos = set()

    def clock() -> str:
        return iso_z(max(instant, utc_now()))

    def note(repo: dict, family: str, code: str) -> None:
        failed_repos.add(repo["id"])
        issues[family, code] += 1

    def finish(outcome: int) -> int:
        for day in candidate.changed | {target}:
            if candidate.find(day, "coverage.discovery") is None:
                marker = _controls("", "discovery", "not_observed")
                candidate.replace(day, global_scope, "discovery", marker)
        changed = sorted(candidate.changed)
        for day in changed:
            daily.validate_day(candidate.rows(day).values(), day)
        catalog_changed = catalog != previous_catalog
        if catalog_changed:
            metadata.validate(catalog.values())
        for day in changed:
            daily.write_day(root, day, candidate.rows(day).values())
        if catalog_changed:
            metadata.write(catalog_path, catalog.values())
        if state_root is not None:
            for repoid, memo in memos.items():
                checkpoint = {"measurement_policy": measurement_policy, "authorization_scope": scope_key,
                              "flow_membership": memo}
                state.stage_checkpoint(state_root, repoid, checkpoint, runid)
            write_manifest(root, state_root, publication_id=runid, run_id=runid, mode=mode, outcome=outcome,
                           changed_days=changed, base_commit=base_commit, start_date=first, end_date=target,
                           metadata_path=catalog_path if catalog_changed else None)
        outcome_name = {0: "complete", 1: "degraded", 3: "source_unavailable"}[outcome]
        print(f"collection outcome={outcome_name} target={target} changed_days={len(changed)} "
              f"requests={getattr(client, 'request_count', 0)}")
        for (family, code), count in sorted(issues.items()):
            print(f"collection_scope={family} code={code} count={count}")
        return outcome

    try:
        repos = list_owned_repositories(client, owner)
    except (GitHubAPIError, ValueError) as exc:
        note(global_scope, "discovery", source_limit(exc))
        candidate.failure(target, global_scope, "discovery", observed_at=clock())
        return finish(3)

    if normal:
        prior_scan = candidate.find(target, "coverage.discovery")
        if prior_scan and prior_scan["status"] == "complete":
            observed_ids = {row["repository_id"] for row in candidate.rows(target).values()
                            if row["metric"] == "repository_present" and row["value"] == "1"}
            visible_ids = {repo["id"] for repo in repos}
            if observed_ids != visible_ids:
                note(global_scope, "discovery", "source_scope_changed")
                repos = [repo for repo in repos if repo["id"] in observed_ids]
        else:
            stamp = received_at(getattr(client, "last_response", None), clock())
            candidate.replace(target, global_scope, "discovery",
                              [daily.row("coverage.discovery", status="complete", observed_at=stamp, value=len(repos))])
            for repo in repos:
                rows = [daily.row("repository_present", repo["id"], status="complete", value=1, observed_at=stamp)]
                candidate.replace(target, repo, "discovery", rows)

    optional_flow = () if options["measure_text"] else COVERAGE["flow"][-2:]
    prior = _older_history(root, recent, optional=optional_flow) if normal else {}
    for repo in repos:
        repoid = repo["id"]
        accepted = state.load_checkpoint(checkpoint_root or state_root, repoid) or {}
        memos[repoid] = dict(accepted.get("flow_membership", {})) if (
            accepted.get("published_commit") == base_commit
            and accepted.get("measurement_policy") == measurement_policy
            and accepted.get("authorization_scope") == scope_key
        ) else {}

    with _phase_limit(client, start=start, deadline=deadline, max_requests=max_requests, cumulative=0.30):
        for index, repo in enumerate(repos):
            with _budget_slice(client, len(repos) - index, 1.0):
                _provider_snapshot(client, candidate, catalog, repo, target, traffic_first,
                                   normal=normal, clock=clock, note=note)
    with _phase_limit(client, start=start, deadline=deadline, max_requests=max_requests,
                      cumulative=0.62 if normal else 0.45):
        heads, graphs = _graph_phase(client, candidate, repos, target, clock=clock, note=note)

    flow_jobs = _plan_flow(candidate, repos, graphs, memos, prior, scope_dates, target, scope_key,
                           normal=normal, optional=optional_flow)
    native = NativeWork(credential, deadline)
    try:
        native_factory = None if options["git_profile"] == "never" else native
        contexts = {
            repo["id"]: {**options, "tree_cache": {}, "blob_cache": {}, "blob_sizes": {},
                         "blob_budget": {"used": 0, "objects": 0}, "text_work": {"used": 0},
                         "native_factory": native_factory, "native_env": native.env, "native_promisor": True}
            for repo in repos
        }
        if normal:
            with _phase_limit(client, start=start, deadline=deadline, max_requests=max_requests, cumulative=0.78):
                for index, repo in enumerate(repos):
                    with _budget_slice(client, len(repos) - index, 1.0):
                        bound = min(deadline, getattr(client, "deadline", deadline))
                        native.deadline = bound
                        context = {**contexts[repo["id"]], "date_utc": target, "deadline": bound,
                                   "blob_budget": {"used": 0, "objects": 0}, "max_native_seconds": max(0.1, min(120, bound - time.monotonic()))}
                        _stock_phase(client, candidate, repo, heads.get(repo["id"]), target, context,
                                     clock=clock, note=note)
        _measure_flows(client, candidate, flow_jobs, contexts, heads, memos, max_days, deadline, native, note=note,
                       optional=optional_flow)
    finally:
        native.close()
    return finish(1 if failed_repos else 0)


def collect(mode: str) -> int:
    try:
        return run_collection(mode, arguments(mode))
    except (ValueError, OSError, GitHubAPIError, RuntimeError):
        print("collection_configuration_or_validation_failed", file=sys.stderr)
        return 2
