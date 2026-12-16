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
from bisect import bisect_right
from collections import Counter, defaultdict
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
from publish import capture_base, observation_tree, resume_candidate, write_manifest
from sources import (
    canonical_clock, list_owned_repositories, received_at, repository_metadata, source_limit,
    top_items, traffic_bucket, unsigned_integer, verify_repository_identity,
)

UTC = dt.timezone.utc
MAX_FLOW_DAYS_PER_RUN = 366
MAX_COLLECTION_SECONDS = 12_600
PUBLICATION_RESERVE_SECONDS = 1_200
FINALIZATION_RESERVE_SECONDS = 900
PREPARED_ENTRY_LIMIT = 8192
PREPARED_PATH_BYTES_LIMIT = 4 * 1024 * 1024
OUTCOMES = {0: "complete", 1: "degraded_required", 3: "source_unavailable", 4: "complete_with_limits"}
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
    if mode != "collect":
        raise ValueError("Invalid collection mode")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-days", type=int, default=30, help="Maximum nonempty material-flow days measured per repository")
    parser.add_argument("--max-requests", type=int, default=5000)
    parser.add_argument("--timeout-seconds", type=int, default=MAX_COLLECTION_SECONDS)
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


def membership_secret(token: str) -> str:
    configured = os.environ.get("OBSERVATORY_MEMBERSHIP_KEY", "")
    return configured or (_signature(token, "observatory-membership-fallback-v1") if token else "")


class DailyCandidate:
    """Whole-scope replacements over immutable, validated source partitions."""

    def __init__(self, root: pathlib.Path):
        self.root = root
        self.loaded: dict[str, dict[tuple, dict]] = {}
        self.labels: dict[str, dict[str, str]] = {}
        self.scopes: dict[str, dict[tuple[str, str, str], set[tuple]]] = {}
        self.changed: set[str] = set()
        self.observed_state: dict[tuple[str, str], dict[str, list[dict]]] = {}
        self.pending_state: dict[tuple[str, str], dict[str, list[dict]]] = defaultdict(dict)
        self.descriptive_evidence: dict[str, dict] = {}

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
        state_family = daily.state_family(metric)
        if state_family:
            state_rows = self._state(day, repoid).get(state_family, ())
            return next((row for row in state_rows if daily.row_key(row) == key), None)
        return self.rows(day).get(key)

    def _state(self, day: str, repoid: str) -> dict[str, list[dict]]:
        scope = day, repoid
        if scope not in self.observed_state:
            observed = daily.read_state_at(self.root, day, repoid, confirmed=True,
                                           daily_rows=self.rows(day).values())
            self.observed_state[scope] = {family: rows for family, (_, rows) in observed.items()}
        return {**self.observed_state[scope], **self.pending_state.get(scope, {})}

    def family(self, day: str, repoid: str, family: str, *, channel: str = "") -> list[dict]:
        if family in {"stock", "metadata", "languages", "github_push"}:
            return [row for rows in self._state(day, repoid).values() for row in rows
                    if METRICS[row["metric"]].family == family]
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
            detail = descriptor.grain in {"item", "language"} or bool(row["file_type"])
            replacement[key] = {**row, "repository": "" if detail else label}
        if len(replacement) != len(rows):
            raise ValueError("Invalid replacement in source scope")
        if family in {"stock", "metadata", "languages", "github_push"}:
            submitted = defaultdict(list)
            for row in replacement.values():
                submitted[daily.state_family(row)].append(row)
            admitted = self._state(day, repoid)
            for state_family, block in submitted.items():
                old = {daily.row_key(row): daily.state_payload(row) for row in admitted.get(state_family, ())}
                if old != {daily.row_key(row): daily.state_payload(row) for row in block}:
                    self.pending_state[day, repoid][state_family] = block
            return
        scope = repoid, family, channel
        prior_keys = self.scopes[day].get(scope, set())
        if replacement != {key: existing[key] for key in prior_keys}:
            for key in prior_keys:
                del existing[key]
            existing.update(replacement)
            self.scopes[day][scope] = set(replacement)
            self.changed.add(day)

    def write_state(self) -> set[pathlib.Path]:
        changed_states = set()
        for (day, repoid), families in sorted(self.pending_state.items()):
            rows = [row for block in families.values() for row in block]
            paths, checks = daily.merge_state(self.root, day, rows)
            changed_states.update(path.relative_to(self.root) for path in paths)
            current = self.rows(day)
            confirmations = {daily.row_key(check): check for check in checks}
            scope = self.scopes[day][repoid, "state_check", ""]
            for family in families:
                key = daily.row_key(daily.row("coverage.state", repoid, item=family))
                check = confirmations.get(key)
                if current.get(key) == check:
                    continue
                if check is None:
                    current.pop(key)
                    scope.discard(key)
                else:
                    current[key] = check
                    scope.add(key)
                self.changed.add(day)
        return changed_states

    def failure(self, day: str, repo: dict, family: str, *, channel: str = "",
                status: str = "unavailable", observed_at: str = "", reason: str = "") -> None:
        repoid = repo["id"]
        if any(self.find(day, metric, repoid, channel=channel) for metric in COVERAGE[family]):
            return
        self.replace(day, repo, family, _controls(repoid, family, status, channel=channel,
                                                  observed_at=observed_at, reason=reason))


def _controls(repoid: str, family: str, status: str, *, channel: str = "", observed_at: str = "",
              reason: str = "") -> list[dict]:
    qualifiers = {"reason": reason} if reason else {}
    return [daily.row(metric, repoid, status=status, channel=channel, observed_at=observed_at, **qualifiers)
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
        reason = fields.get("limitations", {}).get(metric)
        qualifiers = {"reason": _boundary_reason(reason)} if reason and control["status"] != "complete" else {}
        expected = fields.get("expected", {}).get(metric)
        if unsigned_integer(expected) and control["status"] in {"complete", "partial", "unavailable"}:
            if control["status"] != "complete" or control.get("value") != expected:
                qualifiers["expected"] = expected
        rows.append(daily.row(metric, repoid, channel=channel, observed_at=observed_at, **control, **qualifiers))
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
    previous_facts = {row["metric"]: row for row in candidate.family(day, repoid, "metadata")
                      if row["metric"] in REPOSITORY_METRICS}
    observations = {metric: daily.row(metric, repoid, value=fields[metric], status="complete", observed_at=stamp)
                    for metric in REPOSITORY_METRICS if fields[metric] is not None}
    compatible = all(metric in observations and previous["value"] == observations[metric]["value"]
                     for metric, previous in previous_facts.items())
    if compatible and (not prior or prior["status"] != "complete"):
        if not prior or len(observations) > len(previous_facts):
            admitted = "complete" if len(observations) == len(REPOSITORY_METRICS) else "partial"
            rows = [daily.row("coverage.metadata", repoid, status=admitted, observed_at=stamp), *observations.values()]
            candidate.replace(day, repo, "metadata", rows)
    pushed = fields.get("github_pushed_at")
    if pushed and pushed <= stamp and candidate.find(day, "github_pushed_at", repoid) is None:
        candidate.replace(day, repo, "github_push", [
            daily.row("github_pushed_at", repoid, value=pushed, status="complete", observed_at=stamp),
        ])
    if all(fields.get(field) is not None for field in ("created_at", "archived", "fork")):
        entry = metadata.row(
            repoid, repository=fields["repository"], description=fields.get("description"),
            created_at=fields["created_at"], visibility=fields["visibility"], archived=fields["archived"],
            fork=fields["fork"], observed_at=stamp, time_basis="source_observation",
        )
        previous = catalog.get(repoid)
        if previous is None or not previous["observed_at"] or stamp >= previous["observed_at"]:
            candidate.descriptive_evidence[repoid] = entry
            if previous is None or any(previous[key] != entry[key] for key in metadata.DESCRIPTIVE_FIELDS):
                catalog[repoid] = entry
    admitted = candidate.find(day, "coverage.metadata", repoid)
    return admitted["status"] if admitted else status


def _boundary_reason(code: str) -> str:
    return {
        "permission_denied": "source_permission", "rate_limited": "source_rate_limited",
        "invalid_payload": "source_invalid", "deadline_exhausted": "run_budget",
        "native_deadline_exhausted": "run_budget", "budget_exhausted": "run_budget",
        "history_incomplete": "graph_incomplete", "tree_incomplete": "tree_truncated",
        "native_acquisition_failed": "blob_fetch_failed",
        "native_unavailable": "blob_fetch_failed",
    }.get(code, code if code in {
        "source_permission", "graph_incomplete", "tree_truncated", "blob_fetch_failed", "blob_size_limit",
        "unsupported_encoding", "text_diff_timeout", "text_diff_failed", "text_memory_limit",
        "run_budget", "disk_budget", "pending_replay",
        "source_rate_limited", "source_invalid", "source_unavailable", "bucket_omitted", "bucket_expired", "text_disabled",
    } else "source_unavailable")


def _verified_response(client: Any, base: str, repo: dict) -> Any:
    response = client.get(base)
    verify_repository_identity(response.data, repo)
    return response


def _record_traffic(candidate: DailyCandidate, repo: dict, day: str, family: str,
                    numbers: tuple[int, int], stamp: str) -> None:
    rows = [daily.row(COVERAGE[family][0], repo["id"], status="complete", observed_at=stamp)]
    rows.extend(daily.row(metric, repo["id"], value=number, status="complete", observed_at=stamp)
                for metric, number in zip(AUDIENCE[family], numbers, strict=True))
    candidate.replace(day, repo, family, rows)


def _dated_traffic(client: Any, candidate: DailyCandidate, repo: dict, target: str,
                   *, scope_dates: set[str], inventory: Counter, clock, note) -> tuple[Any, Any]:
    created = canonical_clock(repo["created_at"])[:10] if repo.get("created_at") else ""
    if created > target:
        return None, None
    repoid = repo["id"]
    families = [family for family in ("views", "clones") if
                (candidate.find(target, COVERAGE[family][0], repoid) or {}).get("status") != "complete"]
    if not families:
        return None, None
    base = f"/repos/{repo['full_name']}"

    def reject(family: str, exc: Exception) -> None:
        reason = _boundary_reason(source_limit(exc))
        note(repo, family, reason)
        candidate.failure(target, repo, family, reason=reason)

    try:
        initial = _verified_response(client, base, repo)
    except (GitHubAPIError, ValueError) as exc:
        for family in families:
            reject(family, exc)
        return None, None
    observations = {}
    for family in families:
        try:
            response = client.get(f"{base}/traffic/{family}", {"per": "day"})
            numbers = traffic_bucket(response.data, family, target)
            observations[family] = numbers, received_at(response, clock()), response.data
        except (GitHubAPIError, ValueError) as exc:
            reject(family, exc)
    if not observations:
        return initial, initial
    try:
        verification = _verified_response(client, base, repo)
    except (GitHubAPIError, ValueError) as exc:
        for family in observations:
            reject(family, exc)
        return initial, None
    for family, (numbers, stamp, payload) in observations.items():
        if numbers is not None:
            _record_traffic(candidate, repo, target, family, numbers, stamp)
        elif family == "views":
            # Keep the acquisition clock shared with any older pairs from this response.
            candidate.replace(target, repo, family, _controls(
                repoid, family, "not_observed", observed_at=stamp, reason="bucket_omitted"))
            inventory["view_buckets_missing"] += 1
        else:
            candidate.failure(target, repo, family, status="not_observed", observed_at=stamp, reason="bucket_omitted")
        if family != "views":
            continue
        for day in sorted(scope_dates):
            if not created <= day < target:
                continue
            old = candidate.find(day, "coverage.traffic_views", repoid)
            if not daily.recoverable_views(old, day, target, stamp):
                continue
            try:
                pair = traffic_bucket(payload, "views", day)
            except ValueError:
                # Reject an invalid historical bucket independently of yesterday's data.
                inventory["view_buckets_invalid"] += 1
                continue
            if pair is not None:
                _record_traffic(candidate, repo, day, "views", pair, stamp)
                inventory["view_buckets_recovered"] += 1
    return initial, verification


def _provider_snapshot(client: Any, candidate: DailyCandidate, catalog: dict, repo: dict, target: str,
                       admission: tuple[Any, Any], *, clock, note) -> None:
    repoid = repo["id"]
    base = f"/repos/{repo['full_name']}"
    initial, verification = admission

    def reject(family: str, reason: str) -> None:
        note(repo, family, reason)
        candidate.failure(target, repo, family, reason=reason)

    if initial is None:
        try:
            initial = verification = _verified_response(client, base, repo)
        except (GitHubAPIError, ValueError) as exc:
            for family in ("metadata", "languages", "paths", "referrers"):
                reject(family, _boundary_reason(source_limit(exc)))
            return
    try:
        if _record_repository_snapshot(candidate, catalog, target, repo, initial, clock()) != "complete":
            note(repo, "metadata", "source_invalid")
    except ValueError:
        reject("metadata", "source_invalid")
    if verification is None:
        for family in ("languages", "paths", "referrers"):
            reject(family, "source_invalid")
        return

    for family in ("languages", "paths", "referrers"):
        control = COVERAGE[family][0]
        prior = candidate.find(target, control, repoid)
        if prior and prior["status"] == "complete":
            continue
        if verification is None:
            reject(family, "source_invalid")
            continue
        if family != "languages":
            visibility = verification.data.get("visibility")
            if visibility in {"private", "internal"}:
                if not prior or prior["status"] != "not_applicable":
                    candidate.replace(target, repo, family, _controls(
                        repoid, family, "not_applicable", observed_at=received_at(verification, clock())))
                continue
            if visibility != "public":
                reject(family, "source_invalid")
                continue
        try:
            url = f"{base}/languages" if family == "languages" else f"{base}/traffic/popular/{family}"
            response = client.get(url)
            if family == "languages":
                value = response.data
                if not isinstance(value, dict) or any(
                    not daily.safe_provider_language(language) or not unsigned_integer(size) for language, size in value.items()
                ):
                    raise ValueError("Malformed languages response")
            else:
                value = top_items(response.data, family, repo["full_name"])
            stamp = received_at(response, clock())
        except (GitHubAPIError, ValueError) as exc:
            reject(family, _boundary_reason(source_limit(exc)))
            continue
        try:
            verification = _verified_response(client, base, repo)
        except (GitHubAPIError, ValueError) as exc:
            reject(family, _boundary_reason(source_limit(exc)))
            verification = None
            continue
        if family == "languages":
            rows = [daily.row(control, repoid, value=len(value), status="complete", observed_at=stamp)]
            rows.extend(daily.row("github_language_bytes", repoid, item=language, value=size)
                        for language, size in value.items())
        else:
            if verification.data.get("visibility") != "public":
                if verification.data.get("visibility") in {"private", "internal"}:
                    candidate.replace(target, repo, family, _controls(repoid, family, "not_applicable", observed_at=stamp))
                else:
                    reject(family, "source_invalid")
                continue
            if family == "paths" and candidate.label(target, repo).casefold() != repo["full_name"].casefold():
                reject(family, "source_invalid")
                continue
            rows = [daily.row(control, repoid, value=len(value), status="complete", observed_at=stamp)]
            for rank, (item, count, uniques) in enumerate(value, 1):
                rows.extend(daily.row(metric, repoid, item=item, value=number)
                            for metric, number in zip(AUDIENCE[family], (count, uniques, rank)))
        candidate.replace(target, repo, family, rows)


def _older_history(
    root: pathlib.Path, before: str, *, optional: tuple[str, ...],
    start: str = "", ranges: dict | None = None, stock_checks: dict | None = None,
) -> dict[str, dict[str, dict]]:
    """Read dated census and flow controls for reconciliation."""
    index: dict[str, dict[str, dict]] = defaultdict(dict)
    for day in daily.list_days(root):
        if day >= before:
            break
        if day < start:
            continue
        for row in daily.read_planning_rows(root, day, stock_checks=stock_checks is not None):
            repoid = row["repository_id"]
            metric, channel = row["metric"], row["channel"]
            if metric == "coverage.reconstructed_range" and ranges is not None:
                ranges.setdefault((repoid, row["item"]), []).append(row)
            if stock_checks is not None and metric in {"coverage.state", "coverage.state_reconstructed"} and row["item"] in (
                "stock_tree", "stock_reachable",
            ):
                stock_checks.setdefault((repoid, row["item"]), set()).add(day)
            if metric not in {"coverage.history", "coverage.history_channel", "commits", *COVERAGE["flow"]}:
                continue
            source = index[repoid].setdefault(day, {"counts": {}, "basis": {}, "flow": {}, "pending": False})
            if row["metric"] == "commits" and row["value"] and row["status"] == "complete":
                source["counts"][channel] = int(row["value"])
            if metric == "coverage.history_channel":
                source["basis"][channel] = row.get("basis", "")
            if metric in COVERAGE["flow"]:
                source["flow"].setdefault(channel, {})[metric] = row
                if metric not in optional and row["status"] in CHANGES_OUTSIDE_RECOVERY:
                    source["pending"] = True
    return index


def _history_rows(repoid: str, counts: dict[str, int], stamp: str) -> list[dict]:
    return [
        daily.row("coverage.history", repoid, value=sum(counts.values()),
                  status="complete", observed_at=stamp),
        *(daily.row("commits", repoid, channel=channel, value=count, status="complete", observed_at=stamp)
          for channel, count in counts.items()),
    ]


def _settled_control(control: dict, metric: str) -> bool:
    return control.get("status") in {"complete", "not_applicable"} or (
        metric in {"coverage.stock_text", "coverage.flow_text_removed", "coverage.flow_text_inserted"}
        and control.get("status") in {"partial", "unavailable"}
        and control.get("reason") == "unsupported_encoding"
    )


def _linked_flow(controls: dict, basis: str, optional: tuple[str, ...]) -> bool:
    return bool(basis) and all(
        _settled_control(old := controls.get(metric, {}), metric)
        and old.get("basis") == basis
        for metric in COVERAGE["flow"] if metric not in optional
    )


def _retry_days(prior: dict, membership: dict, optional: tuple[str, ...]) -> set[str]:
    retry = set()
    for key, member in membership.items():
        day, channel = key.split("/", 1)
        controls = prior.get(day, {}).get("flow", {}).get(channel, {})
        if member["count"] and not _linked_flow(controls, member["basis"], optional):
            retry.add(day)
    return retry


def _membership_basis(key: str, fingerprint: str) -> str:
    return _signature(key, "reconstructed-git-membership", fingerprint)


def _measurement_options(args: Any, classifier: Any) -> dict:
    measure_text = bool(getattr(args, "measure_text", True))
    inspect_lfs = bool(getattr(args, "inspect_lfs", False))
    git_profile = getattr(args, "git_profile", "auto")
    return {"classifier": classifier, "measure_text": measure_text, "inspect_lfs": inspect_lfs,
            "git_profile": git_profile}


def _stock_phase(client: Any, candidate: DailyCandidate, repo: dict, head: Any, target: str,
                 context: dict, checkpoint: dict, *, clock) -> None:
    repoid = repo["id"]
    prior = candidate.family(target, repoid, "stock")
    fingerprint = context["stock_fingerprint"]
    optional = tuple(metric for metric, requested in (
        ("coverage.stock_text", context["wants_text"]), ("coverage.stock_lfs", context["wants_lfs"]),
    ) if not requested)
    old_status = _coverage_status(prior)
    if head is None:
        candidate.failure(target, repo, "stock", reason="source_unavailable")
        return
    pin_clock = canonical_clock(head.observed_to or head.observed_from or clock())
    tree = head.tree_oid or ""
    previous_snapshot = checkpoint.get("stock_snapshot", {})
    same_snapshot = previous_snapshot.get("tree_oid") == tree and previous_snapshot.get("fingerprint") == fingerprint
    if _complete(old_status, "stock", optional=optional):
        return
    if not same_snapshot and old_status.get("coverage.stock_tree") in {"complete", "partial"}:
        return
    context.update(head_oid=head.head_oid, head_tree_oid=head.tree_oid,
                   head_observed_at=pin_clock, head_observed_from=pin_clock)
    reused = False
    if not prior and same_snapshot and previous_snapshot.get("day") and previous_snapshot["day"] < target:
        previous = candidate.family(previous_snapshot["day"], repoid, "stock")
        if _complete(_coverage_status(previous), "stock", optional=optional):
            rows = [{**row, "observed_at": pin_clock, "time_basis": "source_observation"}
                    if row["observed_at"] else row for row in previous]
            for row in rows:
                if row["metric"] == "reachable_commits":
                    row["value"] = str(head.total_commits)
            reused = True
    if not reused:
        try:
            fields, details = materials.collect_stock(client, repo, head.head_oid, context)
        except (GitHubAPIError, RuntimeError, subprocess.TimeoutExpired) as exc:
            reason = _boundary_reason(str(exc) if isinstance(exc, RuntimeError) else source_limit(exc))
            fields = {"coverage": {metric: {"status": "unavailable"} for metric in COVERAGE["stock"]},
                      "limitations": {metric: reason for metric in COVERAGE["stock"]}}
            details = []
        fields["reachable_commits"] = head.total_commits
        fields["coverage"]["coverage.stock_reachable"] = {"status": "complete"}
        limits = fields.setdefault("limitations", {})
        for metric, enables in (("coverage.stock_text", context["wants_text"]), ("coverage.stock_lfs", context["wants_lfs"])):
            active = context["measure_text" if metric.endswith("text") else "inspect_lfs"]
            if not active and (not enables or fields["coverage"][metric]["status"] != "complete"):
                if metric in optional and metric.endswith("lfs"):
                    continue
                fields["coverage"][metric] = {"status": "not_observed"}
                limits[metric] = "pending_replay" if enables else "text_disabled"
        rows = _measurement_rows(repoid, "stock", fields, details, observed_at=pin_clock)
    statuses = _coverage_status(rows)
    strength = {"complete": 4, "not_applicable": 3, "partial": 2, "unavailable": 1, "not_observed": 0}
    regress = any(strength[statuses.get(name, "not_observed")] < strength[status]
                  for name, status in old_status.items() if name not in optional)
    improve = any(strength[status] > strength[old_status.get(name, "not_observed")]
                  for name, status in statuses.items() if name not in optional)
    # Within one report day admit the first complete source snapshot or a proven refinement.
    if not regress and (not prior or improve):
        candidate.replace(target, repo, "stock", rows)
        checkpoint["stock_snapshot"] = {"day": target, "tree_oid": tree, "fingerprint": fingerprint}


def _protected_root(value: Any, root: pathlib.Path, catalog: pathlib.Path) -> pathlib.Path | None:
    if not value:
        return None
    directory = pathlib.Path(value).resolve()
    for path in (root.resolve(), catalog.parent.resolve()):
        if directory.is_relative_to(path) or path.is_relative_to(directory):
            raise ValueError("Protected state must be separate from public data")
    for ancestor in root.resolve().parents:
        if (ancestor / ".git").exists() and directory.is_relative_to(ancestor):
            raise ValueError("Protected state must be outside the checkout")
    return directory


def _native_history(native: NativeWork, repo: dict, head: Any, memo: dict, target: str,
                    retry: set[str]) -> history.GraphObservation:
    context = {"deadline": native.deadline, "native_env": native.env}
    try:
        if memo.get("accepted_head"):
            try:
                path = native.acquire_pair(repo, head.head_oid, memo["accepted_head"])
                return history.native_groups(materials.GitObjects(path, context), head, memo, target, retry)
            except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired):
                pass  # Keep the new pin if the earlier pin cannot be verified.
        path = native(repo, head.head_oid)
        return history.native_groups(materials.GitObjects(path, context), head, {}, target, set())
    finally:
        native.release(repo)


def _graph_phase(client: Any, candidate: DailyCandidate, repos: list[dict], target: str, *, clock, note,
                 memos: dict, prior: dict, scope_dates: set[str], native: NativeWork | None, optional: tuple[str, ...]):
    heads, graphs = {}, {}
    for repo in repos:
        try:
            heads[repo["id"]] = history.resolve_head(client, repo)
        except (GitHubAPIError, ValueError) as exc:
            reason = _boundary_reason(source_limit(exc))
            note(repo, "history", reason)
            candidate.failure(target, repo, "history", observed_at=clock(), reason=reason)
    scope_start = min(scope_dates)
    for repo in repos:
        repoid = repo["id"]
        if repoid not in heads:
            continue
        head = heads[repoid]
        memo = memos[repoid]
        first_day = min(scope_start, min(prior.get(repoid, {}), default=scope_start))
        checkpoint = memo.get("census_membership", {})
        eligible = memo.get("next_eligible_date", "")
        scoped_checkpoint = (memo.get("census_start", target) <= first_day
                             and memo.get("census_end", target) <= target
                             and (not eligible or eligible > target))
        retry = _retry_days(prior.get(repoid, {}), checkpoint, optional) if scoped_checkpoint else set()
        stamp = canonical_clock(head.observed_to or head.observed_from or clock())
        same_pin = (head.head_oid == memo.get("accepted_head") and head.tree_oid == memo.get("accepted_tree")
                    and head.total_commits == memo.get("reachable_commits"))
        if same_pin and scoped_checkpoint and "stock_history_start" in memo and not retry:
            graphs[repoid] = head, history.GraphObservation({}, checkpoint, stamp, eligible, memo["stock_history_start"])
            continue
        compatible_pin = memo if scoped_checkpoint else {}
        # A long GraphQL pagination can consume the whole shared request budget.
        prefer_native = bool(compatible_pin.get("accepted_head")) or head.total_commits > 1000
        if native is not None and head.head_oid and prefer_native:
            try:
                graph = _native_history(native, repo, head, compatible_pin, target, retry)
                graphs[repoid] = head, history.GraphObservation(
                    graph.groups, graph.retained, clock(), graph.next_eligible_date, graph.first_parent_start,
                )
                continue
            except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired):
                pass  # The pinned API can still prove a complete replacement graph.
        try:
            nodes = history.list_commits(client, repo, head.head_oid, expected_total=head.total_commits)
            observed = received_at(getattr(client, "last_response", None), clock()) if nodes else stamp
            graphs[repoid] = head, history.graph_observation(nodes, target, observed, head_oid=head.head_oid)
        except (GitHubAPIError, ValueError) as exc:
            if native is not None and head.head_oid and not prefer_native and time.monotonic() < native.deadline:
                try:
                    graph = _native_history(native, repo, head, {}, target, set())
                    graphs[repoid] = head, history.GraphObservation(
                        graph.groups, graph.retained, clock(), graph.next_eligible_date, graph.first_parent_start,
                    )
                    continue
                except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired):
                    pass
            reason = _boundary_reason(source_limit(exc))
            note(repo, "history", reason)
            candidate.failure(target, repo, "history", observed_at=clock(), reason=reason)
    return heads, graphs


def _observed_flow(controls: dict) -> bool:
    return any(control["status"] in {"complete", "partial"} for control in controls.values())


def _flow_controls(rows: list[dict]) -> dict:
    return {row["metric"]: row for row in rows
            if row["metric"] in COVERAGE["flow"] and not any(row[axis] for axis in MATERIAL_AXES)}


def _flow_scope(rows: list[dict], control: str) -> list[dict]:
    return [row for row in rows if row["metric"] == control or METRICS[row["metric"]].coverage == control]


def _pending_control(repoid: str, channel: str, metric: str, basis: str, stamp: str,
                     optional: tuple[str, ...]) -> dict:
    reason = "text_disabled" if metric in optional else "pending_replay"
    return daily.row(metric, repoid, channel=channel, status="not_observed", observed_at=stamp, basis=basis,
                     reason=reason)


def _plan_flow(candidate: DailyCandidate, repos: list[dict], graphs: dict, memos: dict, prior: dict,
               scope_dates: set[str], target: str, membership_key: str, *, normal: bool, optional: tuple[str, ...]):
    jobs = []
    scope_start = min(scope_dates)
    for repo in repos:
        repoid = repo["id"]
        if repoid not in graphs:
            continue
        head, graph = graphs[repoid]
        stamp = graph.observed_at
        memo = memos[repoid]
        existing = prior.get(repoid, {})
        old_membership = memo.get("census_membership", {})
        dated = set(scope_dates) | set(existing) | set(graph.groups) | {
            key.split("/", 1)[0] for key in old_membership
        }
        first = min(dated) if normal else scope_start
        accepted = {}
        birth = canonical_clock(repo["created_at"])[:10] if repo.get("created_at") else ""
        for day in sorted(dated):
            if not first <= day <= target:
                continue
            members = history.channel_members(graph.groups.get(day, []))
            old = existing.get(day, {})
            old_counts, old_basis = old.get("counts", {}), old.get("basis", {})
            old_controls = old.get("flow", {})
            measured, counts, preserve = {}, {}, {}
            for channel, nodes in members.items():
                key = history.membership_key(day, channel)
                former = old_membership.get(key, {})
                retained = graph.retained.get(key)
                digest = (retained["fingerprint"] if retained else
                          history.member_fingerprint(membership_key, repoid, day, channel, nodes))
                amount = retained["count"] if retained else len(nodes)
                counts[channel] = amount
                same_membership = bool(former) and former["fingerprint"] == digest
                basis = (former["basis"] if same_membership else None) or (
                    old_basis.get(channel) if amount == old_counts.get(channel) == 0 else None
                ) or _membership_basis(membership_key, digest)
                measured[channel] = {"fingerprint": digest, "basis": basis, "count": amount}
                settled = old_controls.get(channel, {})
                preserve[channel] = (
                    amount > 0 and not former and amount == old_counts.get(channel)
                    and _observed_flow(settled)
                ) or (same_membership and amount > 0 and amount == old_counts.get(channel)
                      and old_basis.get(channel) != basis and _observed_flow(settled))
            if not any(counts.values()) and birth and day < birth and day not in existing:
                if day == target:
                    candidate.failure(day, repo, "history", status="not_applicable", observed_at=stamp)
                continue
            for channel, entry in measured.items():
                accepted[history.membership_key(day, channel)] = entry

            if (old_counts == counts and all(
                    old_basis.get(channel) == entry["basis"]
                    and _linked_flow(old_controls.get(channel, {}), entry["basis"], optional)
                    for channel, entry in measured.items())):
                continue

            previous_history = candidate.family(day, repoid, "history")
            previous_history_by_key = {daily.row_key(row): row for row in previous_history}
            census = _history_rows(repoid, counts, stamp)
            if counts == old_counts:
                census[0] = previous_history_by_key.get(daily.row_key(census[0]), census[0])
            for index, (channel, count) in enumerate(counts.items(), 1):
                basis = measured[channel]["basis"]
                proof = candidate.find(day, "coverage.history_channel", repoid, channel=channel)
                if old_counts.get(channel) == count and (old_basis.get(channel) == basis or preserve[channel]):
                    census[index] = previous_history_by_key.get(daily.row_key(census[index]), census[index])
                    if proof:
                        census.append(proof)
                    elif census[index]["observed_at"] and census[index]["observed_at"] != census[0]["observed_at"]:
                        census.append(daily.row("coverage.history_channel", repoid, channel=channel, status="complete",
                                                observed_at=census[index]["observed_at"],
                                                time_basis=census[index]["time_basis"]))
                else:
                    census.append(daily.row("coverage.history_channel", repoid, channel=channel, basis=basis,
                                            status="complete", observed_at=stamp))
            candidate.replace(day, repo, "history", census)

            for channel, nodes in members.items():
                entry = measured[channel]
                basis = entry["basis"]
                controls = old_controls.get(channel, {})
                if _linked_flow(controls, basis, optional):
                    continue
                rows = candidate.family(day, repoid, "flow", channel=channel)
                if not preserve[channel]:
                    pending = []
                    for metric in COVERAGE["flow"]:
                        control = controls.get(metric, {})
                        if control.get("basis") == basis:
                            pending.extend(_flow_scope(rows, metric))
                        else:
                            pending.append(_pending_control(repoid, channel, metric, basis, stamp, optional))
                    candidate.replace(day, repo, "flow", pending, channel=channel)
                # Retained nonempty populations needing replay are enumerated by the graph phase.
                if entry["count"] and not nodes:
                    continue
                previous = controls.get("coverage.flow_operations", {}).get("observed_at", "")
                priority = 0 if not nodes else 1 if day == target and normal else 2 if day in scope_dates else 3
                jobs.append((priority, previous, day, int(repoid), channel, repo, nodes, stamp,
                             entry["fingerprint"], basis, preserve[channel]))
        memo.update(accepted_head=head.head_oid, accepted_tree=head.tree_oid,
                    reachable_commits=head.total_commits, census_start=first, census_end=target,
                    next_eligible_date=graph.next_eligible_date, census_membership=accepted,
                    stock_history_start=graph.first_parent_start)
    return sorted(jobs, key=lambda job: job[:5])


def _uncovered_ranges(first: str, last: str, covered) -> list[tuple[str, str]]:
    one_day = dt.timedelta(days=1)
    remaining = _date(first)
    end = _date(last)
    gaps = []
    for left, right in sorted(covered):
        if right < remaining.isoformat():
            continue
        if left > last:
            break
        start = _date(left)
        if remaining < start:
            gaps.append((remaining.isoformat(), (start - one_day).isoformat()))
        if right >= last:
            return gaps
        remaining = _date(right) + one_day
    if remaining <= end:
        gaps.append((remaining.isoformat(), last))
    return gaps


def _record_empty_history(candidate: DailyCandidate, repos: list[dict], graphs: dict, memos: dict, prior: dict,
                          ranges: dict, target: str, *, with_text: bool) -> int:
    """Cover idle history compactly using each successfully reconciled Git graph."""
    family = "flow" if with_text else "history"
    written = 0
    for repo in repos:
        repoid = repo["id"]
        if repoid not in graphs:
            continue
        _, graph = graphs[repoid]
        existing = prior.get(repoid, {})
        members = memos[repoid]["census_membership"]
        birth = canonical_clock(repo["created_at"])[:10] if repo.get("created_at") else ""
        activity = [scope.split("/", 1)[0] for scope, entry in members.items() if entry["count"]]
        first = min(activity + ([birth] if birth else []), default="")
        if not first or first > target:
            continue
        direct = existing.keys() | {scope.split("/", 1)[0] for scope in members}
        covered = [(day, day) for day in direct]
        for item in (("flow",) if with_text else ("flow", "history")):
            covered.extend((row["scope_start_utc"], row["scope_end_utc"])
                           for row in ranges.get((repoid, item), ()))
        for first_day, last_day in _uncovered_ranges(first, target, covered):
            proof = daily.row("coverage.reconstructed_range", repoid, item=family, status="complete",
                              observed_at=graph.observed_at, time_basis="git_reconstruction",
                              scope_start_utc=first_day, scope_end_utc=last_day)
            key = daily.row_key(proof)
            candidate.rows(last_day)[key] = proof
            candidate.scopes[last_day][repoid, "reconstructed_range", ""].add(key)
            candidate.changed.add(last_day)
            ranges.setdefault((repoid, family), []).append(proof)
            written += 1
    return written


def _stock_recovery_plan(root: pathlib.Path, repos: list[dict], graphs: dict, ranges: dict,
                         checks: dict, target: str, max_days: int) -> list[tuple[str, str, str]]:
    """Find historical dates missing either Git stock vector and bound each repair interval."""
    jobs = []
    yesterday = (_date(target) - dt.timedelta(days=1)).isoformat()
    families = ("stock_tree", "stock_reachable")
    for repo in repos:
        repoid = repo["id"]
        if repoid not in graphs:
            continue
        _, graph = graphs[repoid]
        activity = graph.first_parent_start
        birth = canonical_clock(repo["created_at"])[:10] if repo.get("created_at") else ""
        if not activity or max(birth, activity) > yesterday:
            continue
        start = max(birth, activity)
        anchored = {family: set(checks.get((repoid, family), ())) for family in families}
        intervals = {family: [(row["scope_start_utc"], row["scope_end_utc"])
                              for row in ranges.get((repoid, family), ())] for family in families}
        def gaps(family: str) -> list[tuple[str, str]]:
            return _uncovered_ranges(
                start, yesterday, intervals[family] + [(day, day) for day in anchored[family]],
            )

        missing_ranges = {family: gaps(family) for family in families}
        if not any(missing_ranges.values()):
            continue
        starts = {family: [first for first, _ in missing_ranges[family]] for family in families}

        def uncovered(family: str, day: str) -> bool:
            position = bisect_right(starts[family], day) - 1
            return position >= 0 and day <= missing_ranges[family][position][1]

        for day in daily.state_dates(root, repoid):
            if not any(uncovered(family, day) for family in families):
                continue
            for _, family in daily.read_state(root, repoid, day):
                if family in anchored:
                    anchored[family].add(day)
        missing = min((gap for family in families for gap in gaps(family)), default=None)
        if missing:
            first, last = missing
            bounded_end = (_date(first) + dt.timedelta(days=max_days - 1)).isoformat()
            jobs.append((first, min(last, bounded_end), repoid))
    return sorted(jobs)


def _measurement_signature(rows: list[dict]) -> dict:
    fields = ("value", "status", "reason", "expected")
    return {daily.row_key(row): tuple(row[field] for field in fields) for row in rows}


def _admit_flow(candidate: DailyCandidate, repo: dict, day: str, channel: str, rows: list[dict], basis: str,
                *, replacing_unproven: bool, stamp: str, remeasure: bool = False) -> bool:
    repoid = repo["id"]
    proposed = [{**row, "basis": basis}
                if row["metric"] in COVERAGE["flow"] and not any(row[axis] for axis in MATERIAL_AXES) else row
                for row in rows]
    old = candidate.family(day, repoid, "flow", channel=channel)
    previous = _flow_controls(old)
    current = _flow_controls(proposed)
    strength = {"complete": 3, "not_applicable": 3, "partial": 2, "unavailable": 1, "not_observed": 0}

    def weaker(before: dict, after: dict) -> bool:
        return (strength[before["status"]] > strength[after.get("status", "not_observed")]
                and not (remeasure and after.get("reason") == "unsupported_encoding"))

    if replacing_unproven and previous.get("coverage.flow_operations", {}).get("basis") != basis:
        if not all(current.get(metric, {}).get("status") == "complete" for metric in COVERAGE["flow"][:4]):
            return False
        if any(weaker(control, current.get(metric, {})) for metric, control in previous.items()):
            return False
        census_rows = candidate.family(day, repoid, "history")
        replace_metrics = {"coverage.history_channel", "commits"}
        census_rows = [row for row in census_rows if row["channel"] != channel or row["metric"] not in replace_metrics]
        count_row = candidate.find(day, "commits", repoid, channel=channel)
        census_rows.extend([
            {**count_row, "observed_at": stamp, "time_basis": "source_observation"},
            daily.row("coverage.history_channel", repoid, channel=channel, status="complete",
                      observed_at=stamp, basis=basis),
        ])
        candidate.replace(day, repo, "history", census_rows)

    replacement = []
    for metric in COVERAGE["flow"]:
        before, after = previous.get(metric, {}), current.get(metric, {})
        old_scope, new_scope = _flow_scope(old, metric), _flow_scope(proposed, metric)
        if not after and before and before["basis"] == basis:
            replacement.extend(old_scope)
        elif before and after and before["basis"] == basis and (
                weaker(before, after)
                or _measurement_signature(old_scope) == _measurement_signature(new_scope)):
            replacement.extend(old_scope)
        else:
            replacement.extend(new_scope or [_pending_control(repoid, channel, metric, basis, stamp, ())])
    candidate.replace(day, repo, "flow", replacement, channel=channel)
    return _measurement_signature(old) != _measurement_signature(replacement) or any(
        previous.get(metric, {}).get("basis") != control.get("basis")
        for metric, control in _flow_controls(replacement).items()
    )


def _record_history_refresh(candidate: DailyCandidate, repos: list[dict], graphs: dict, memos: dict,
                            prior: dict, target: str, ranges: dict) -> None:
    for repo in repos:
        repoid = repo["id"]
        if repoid not in graphs:
            continue
        _, graph = graphs[repoid]
        memo = memos[repoid]
        compact_start = min((row["scope_start_utc"] for family in ("history", "flow")
                             for row in ranges.get((repoid, family), ())), default=memo["census_start"])
        first = min(memo["census_start"], compact_start)
        unresolved = []
        for key, entry in memo["census_membership"].items():
            day, channel = key.split("/", 1)
            if day in candidate.loaded:
                proof = candidate.find(day, "coverage.history_channel", repoid, channel=channel)
                admitted_basis = proof["basis"] if proof else ""
            else:
                admitted_basis = prior.get(repoid, {}).get(day, {}).get("basis", {}).get(channel)
            if admitted_basis != entry["basis"]:
                unresolved.append(day)
        if unresolved:
            first = (dt.date.fromisoformat(max(unresolved)) + dt.timedelta(days=1)).isoformat()
        if first > target:
            continue
        old = candidate.find(target, "coverage.history_refresh", repoid)
        if old and old["scope_start_utc"] <= first and old["scope_end_utc"] == target:
            continue
        result = daily.row("coverage.history_refresh", repoid, observed_at=graph.observed_at,
                           status="complete", scope_start_utc=first, scope_end_utc=target)
        candidate.replace(target, repo, "history_refresh", [result])


def _measure_flow(client: Any, candidate: DailyCandidate, job: tuple, context: dict, heads: dict, *, clock) -> list[dict]:
    _, _, day, _, channel, repo, nodes, source_stamp, _, basis, replacing_unproven = job
    repoid = repo["id"]
    head = heads[repoid]
    context = {**context, "date_utc": day, "head_oid": head.head_oid, "head_tree_oid": head.tree_oid,
               "history_kind": channel, "history_complete": True,
               "measure_text": context["measure_text"] if nodes else context["wants_text"]}
    if nodes:
        scope = history.membership_key(day, channel)
        context.update(flow_basis=basis, prepared_flow=context["prepared_flow_by_scope"].setdefault(scope, {}))
        if context["measure_text"]:
            context["flow_progress"] = context["flow_progress_by_scope"].setdefault(scope, {})
    try:
        fields, details = materials.collect_flow(client, repo, nodes, context)
    except (GitHubAPIError, RuntimeError, subprocess.TimeoutExpired) as exc:
        reason = _boundary_reason(str(exc) if isinstance(exc, RuntimeError) else source_limit(exc))
        rows = _controls(repoid, "flow", "unavailable", channel=channel, observed_at=clock(), reason=reason)
    else:
        limits = fields.setdefault("limitations", {})
        if not context["measure_text"]:
            for metric in COVERAGE["flow"][-2:]:
                if not context["wants_text"] or fields["coverage"][metric]["status"] != "complete":
                    fields["coverage"][metric] = {"status": "not_observed"}
                    limits[metric] = "pending_replay" if context["wants_text"] else "text_disabled"
        rows = _measurement_rows(repoid, "flow", fields, details, observed_at=clock(), channel=channel)
    _admit_flow(candidate, repo, day, channel, rows, basis,
                replacing_unproven=replacing_unproven, stamp=source_stamp, remeasure=bool(context.get("remeasure")))
    return rows


def _attempt_clock(name: str) -> float | None:
    value = os.environ.get(name)
    if value is None:
        return None
    if not value.isascii() or not value.isdecimal() or len(value) > 12:
        raise ValueError("Invalid protected job timing")
    seconds = int(value)
    if seconds > 253402300799:
        raise ValueError("Invalid protected job timing")
    return float(seconds)


def _source_deadline(start: float, timeout: int) -> float:
    job_deadline = _attempt_clock("OBSERVATORY_JOB_DEADLINE_UNIX")
    if job_deadline is None:
        return start + timeout
    return start + min(timeout, max(0, job_deadline - time.time() - PUBLICATION_RESERVE_SECONDS))


def _work_context(options: dict, checkpoint: dict, budget: dict, native: NativeWork, stats: Counter,
                  stock_fingerprint: str, deadline: float, *, text: bool, lfs: bool) -> dict:
    native.deadline = deadline
    return {**options, "stock_fingerprint": stock_fingerprint, "measure_text": text, "inspect_lfs": lfs,
            "wants_text": options["measure_text"], "wants_lfs": options["inspect_lfs"],
            "tree_cache": {}, "blob_cache": {}, "blob_sizes": {}, "blob_budget": budget, "text_work": {"used": 0},
            "native_factory": None if options["git_profile"] == "never" else native,
            "native_env": native.env, "native_promisor": True, "native_stats": stats,
            "stock_progress": checkpoint.setdefault("stock_progress", {}), "deadline": deadline,
            "flow_progress_by_scope": checkpoint.setdefault("flow_progress", {}), "prepared_flow_by_scope": {},
            "max_native_seconds": 600}


def _prepared_scope(context: dict, entry_limit: int, path_limit: int) -> tuple[dict, int, int]:
    trees = context["tree_cache"]
    operations = context["prepared_flow_by_scope"]
    sizes = context["blob_sizes"]
    entries = len(sizes) + sum(len(tree.entries) for tree in trees.values()) + sum(
        len(result.get("changes", ())) for result in operations.values())
    if entries > entry_limit:
        return {}, 0, 0
    path_bytes = sum(len(item["path"].encode("utf-8", "surrogatepass"))
                     for tree in trees.values() for item in tree.entries) + sum(
        result.get("byte_size", 0) for result in operations.values())
    if path_bytes > path_limit:
        return {}, 0, 0
    return {"tree_cache": trees, "blob_sizes": sizes, "prepared_flow_by_scope": operations}, entries, path_bytes


def _pending_order(job: tuple, memos: dict, target: str) -> tuple:
    _, previous, day, repoid, channel, *_ = job
    pending = memos[str(repoid)].get("pending_flow", {}).get(history.membership_key(day, channel), {})
    return (pending.get("last_attempted", ""), pending.get("since", previous[:10] or target),
            (_date(target) - _date(day)).days, repoid, channel)


def _material_work(client: Any, candidate: DailyCandidate, repos: list[dict], heads: dict,
                   jobs: list, memos: dict, options: dict, stock_fingerprint: str,
                   target: str, run_day: str, max_days: int, deadline: float, native: NativeWork, stats: Counter,
                   *, clock, note) -> tuple[int, int, int]:
    current, recovered = defaultdict(list), []
    for job in jobs:
        if not job[6] or job[2] == target:
            current[job[5]["id"]].append(job)
        else:
            recovered.append(job)
    used_days = defaultdict(set)
    budgets = defaultdict(lambda: {"used": 0, "objects": 0})
    attempted = set()
    wants_text, wants_lfs = options["measure_text"], options["inspect_lfs"]
    prepared = {}
    entry_capacity, path_capacity = PREPARED_ENTRY_LIMIT, PREPARED_PATH_BYTES_LIMIT

    def context_for(repo: dict, bound: float, *, text: bool, lfs: bool) -> dict:
        repoid = repo["id"]
        return _work_context(options, memos[repoid], budgets[repoid], native, stats, stock_fingerprint,
                             bound, text=text, lfs=lfs)

    def available(job: tuple, bound: float) -> bool:
        if not job[6]:
            return True
        repoid, day = job[5]["id"], job[2]
        if time.monotonic() >= bound or (day not in used_days[repoid] and len(used_days[repoid]) >= max_days):
            return False
        used_days[repoid].add(day)
        attempted.add((repoid, day, job[4]))
        return True

    for repo in repos:
        repoid = repo["id"]
        context = context_for(repo, deadline, text=False, lfs=False)
        try:
            _stock_phase(client, candidate, repo, heads.get(repoid), target, context, memos[repoid], clock=clock)
            for job in current[repoid]:
                if job[-1] and _complete(_coverage_status(candidate.family(job[2], repoid, "flow", channel=job[4])),
                                         "flow", optional=COVERAGE["flow"][-2:]):
                    continue
                if available(job, deadline):
                    _measure_flow(client, candidate, job, context, heads, clock=clock)
            if wants_text or wants_lfs:
                prepared[repoid], entries, path_bytes = _prepared_scope(context, entry_capacity, path_capacity)
                entry_capacity -= entries
                path_capacity -= path_bytes
        finally:
            native.release(repo)

    if wants_text or wants_lfs:
        remaining = max(0, deadline - time.monotonic())
        text_deadline = deadline - remaining * 0.15 if recovered else deadline
        original_deadline = getattr(client, "deadline", None)
        if original_deadline is not None:
            client.deadline = min(original_deadline, text_deadline)
        try:
            for repo in repos:
                if time.monotonic() >= text_deadline:
                    break
                repoid = repo["id"]
                context = context_for(repo, text_deadline, text=wants_text, lfs=wants_lfs)
                context.update(prepared.pop(repoid, {}))
                try:
                    _stock_phase(client, candidate, repo, heads.get(repoid), target, context, memos[repoid],
                                 clock=clock)
                    for job in current[repoid]:
                        if job[6] and wants_text and available(job, text_deadline):
                            _measure_flow(client, candidate, job, context, heads, clock=clock)
                finally:
                    native.release(repo)
        finally:
            prepared.clear()
            if original_deadline is not None:
                client.deadline = original_deadline

    active_repo, context = None, None
    try:
        for job in sorted(recovered, key=lambda item: _pending_order(item, memos, target)):
            if not available(job, deadline):
                continue
            repo = job[5]
            if active_repo != repo:
                if active_repo is not None:
                    native.release(active_repo)
                active_repo = repo
                context = context_for(repo, deadline, text=wants_text, lfs=wants_lfs)
            _measure_flow(client, candidate, job, context, heads, clock=clock)
    finally:
        if active_repo is not None:
            native.release(active_repo)

    for repo in repos:
        for row in candidate.family(target, repo["id"], "stock"):
            metric, status = row["metric"], row["status"]
            if not metric.startswith("coverage.") or status in {"complete", "not_applicable"}:
                continue
            if metric in {"coverage.stock_text", "coverage.stock_lfs"}:
                if (metric.endswith("text") and wants_text) or (metric.endswith("lfs") and wants_lfs):
                    note(repo, "stock_text", row.get("reason") or "pending_replay")
            else:
                note(repo, "stock", row.get("reason") or "source_unavailable")

    optional = () if wants_text else COVERAGE["flow"][-2:]
    processed, largest_age, largest_runs = 0, 0, 0
    for job in jobs:
        day, channel, repo = job[2], job[4], job[5]
        repoid = repo["id"]
        pending = memos[repoid].setdefault("pending_flow", {})
        unit = history.membership_key(day, channel)
        rows = candidate.family(day, repoid, "flow", channel=channel)
        controls = _flow_controls(rows)
        if _linked_flow(controls, job[9], optional):
            pending.pop(unit, None)
            continue
        core_complete = _linked_flow(controls, job[9], COVERAGE["flow"][-2:])
        family = "flow" if day == target and not core_complete else "replay"
        if family == "flow":
            note(repo, "flow", next((row["reason"] for row in rows if row.get("reason") and row["metric"] in COVERAGE["flow"][:-2]), "pending_replay"))
        else:
            note(repo, family, "pending_replay")
        item = pending.setdefault(unit, {"since": run_day, "runs": 0, "last_attempted": "", "counted_on": ""})
        if (repoid, day, channel) in attempted:
            item["last_attempted"] = run_day
    for repo in repos:
        repoid = repo["id"]
        pending = memos[repoid].get("pending_flow", {})
        membership = memos[repoid].get("census_membership", {})
        for unit, item in list(pending.items()):
            pending_day, channel = unit.split("/")
            rows = candidate.family(pending_day, repoid, "flow", channel=channel)
            controls = _flow_controls(rows)
            basis = membership.get(unit, {}).get("basis", "")
            if _linked_flow(controls, basis, optional):
                pending.pop(unit)
                continue
            required = not _linked_flow(controls, basis, COVERAGE["flow"][-2:])
            if item.get("counted_on", "") < run_day and item["since"] < run_day and heads.get(repoid) is not None:
                item["runs"] += 1
                item["counted_on"] = run_day
            processed += 1
            age = max(0, (_date(run_day) - _date(item["since"])).days)
            largest_age, largest_runs = max(largest_age, age), max(largest_runs, item["runs"])
            if required and item["runs"] >= 7:
                note(repo, "flow", "pending_replay")
        if not memos[repoid].get("stock_progress"):
            memos[repoid].pop("stock_progress", None)
        progress = memos[repoid].get("flow_progress", {})
        for unit in list(progress):
            if not progress[unit] or unit not in pending:
                progress.pop(unit)
        if not progress:
            memos[repoid].pop("flow_progress", None)
    return processed, largest_age, largest_runs


def run_collection(mode: str, args: Any, client: Any = None, instant: dt.datetime | None = None) -> int:
    if mode != "collect":
        raise ValueError("Invalid collection mode")
    if instant is None:
        job_start = _attempt_clock("OBSERVATORY_JOB_START_UNIX")
        instant = dt.datetime.fromtimestamp(job_start, UTC) if job_start is not None else utc_now()
    if instant.tzinfo is None:
        raise ValueError("Run time requires timezone")
    if getattr(args, "start", None) is not None or getattr(args, "end", None) is not None:
        raise ValueError("Daily collection targets the latest closed date")
    target_date = latest_closed_utc_date(instant)
    target = target_date.isoformat()
    recent = (target_date - dt.timedelta(days=daily.TRAFFIC_RECOVERY_DAYS - 1)).isoformat()
    scope_dates = _recover_dates(recent, target)

    max_days = getattr(args, "max_days", 30)
    max_requests = getattr(args, "max_requests", 5000)
    timeout = getattr(args, "timeout_seconds", MAX_COLLECTION_SECONDS)
    if not (_bounded_int(max_days, MAX_FLOW_DAYS_PER_RUN) and _bounded_int(max_requests, 5000)
            and _bounded_int(timeout, MAX_COLLECTION_SECONDS) and getattr(args, "git_profile", "auto") in {"auto", "always", "never"}):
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
    if checkpoint_root and (checkpoint_root.is_relative_to(state_root) or state_root.is_relative_to(checkpoint_root)):
        raise ValueError("Pending and accepted state require separate directories")
    runid = _run_identity()
    base_commit = capture_base() if state_root is not None else ""
    base_observations = ""
    if state_root is not None:
        state_root.mkdir(parents=True, mode=0o700, exist_ok=True)
        resumed = resume_candidate(root, state_root, run_id=runid, mode=mode, base_commit=base_commit,
                                   start_date=target, end_date=target)
        if resumed is not None:
            return resumed
        base_observations = observation_tree(base_commit, root.resolve().parent)
        state.journal_attempt(state_root, runid, {"mode": mode, "status": "running", "started_at": iso_z(instant),
                                                  "data_date_utc": target})

    start = time.monotonic()
    deadline = _source_deadline(start, timeout)
    duration = max(0, deadline - start)
    heavy_deadline = deadline - min(FINALIZATION_RESERVE_SECONDS, duration / 10)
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
    membership_key = membership_secret(credential)
    membership_key_id = _signature(membership_key, "observatory-membership-key")
    stock_fingerprint = materials.stock_fingerprint(options)
    candidate = DailyCandidate(root)
    global_scope = {"id": "", "full_name": ""}
    catalog = {row["repository_id"]: row for row in metadata.read(catalog_path)}
    previous_catalog = dict(catalog)
    issues = Counter()
    memos: dict[str, dict] = {}
    native_stats = Counter()
    inventory = Counter()
    stock_jobs = []
    pending_count = oldest_pending_days = oldest_pending_runs = 0

    def clock() -> str:
        return iso_z(max(instant, utc_now()))

    def note(repo: dict, family: str, code: str) -> None:
        issues[family, code] += 1

    def finish(outcome: int) -> int:
        for day in candidate.changed | {target, *(day for day, _ in candidate.pending_state)}:
            if candidate.find(day, "coverage.discovery") is None:
                marker = _controls("", "discovery", "not_observed")
                candidate.replace(day, global_scope, "discovery", marker)
        for day in candidate.changed:
            daily.validate_day(candidate.rows(day).values(), day)
        catalog_changes = [row for rid, row in catalog.items() if previous_catalog.get(rid) != row]
        if catalog_changes:
            metadata.validate(catalog.values())
        changed_states = candidate.write_state()
        changed = sorted(candidate.changed)
        for day in changed:
            daily.write_day(root, day, candidate.rows(day).values())
        metadata_history = (metadata.record_history(root, target, candidate.descriptive_evidence.values())
                            if candidate.descriptive_evidence else [])
        if catalog_changes:
            metadata.write(catalog_path, catalog.values())
        if state_root is not None:
            for repoid, memo in memos.items():
                checkpoint = {**memo, "authorization_scope": scope_key}
                if membership_key_id:
                    checkpoint["membership_key_id"] = membership_key_id
                for field in ("repository_id", "published_commit", "observation_tree", "publication_id"):
                    checkpoint.pop(field, None)
                state.stage_checkpoint(state_root, repoid, checkpoint, runid)
            write_manifest(root, state_root, publication_id=runid, run_id=runid, mode=mode, outcome=outcome,
                           changed_days=changed, changed_states=changed_states, base_commit=base_commit,
                           start_date=target, end_date=target,
                           metadata_path=catalog_path if catalog_changes else None,
                           changed_metadata_history=[path.relative_to(root.parent) for path in metadata_history],
                           diagnostics={
                               "http_requests": dict(getattr(client, "requests_by_resource", {})),
                               "native_bytes": native_stats["native_blob_bytes"],
                               "native_objects": native_stats["native_blob_objects"],
                               "elapsed_seconds": int(time.monotonic() - start),
                               "pending_count": pending_count, "oldest_pending_days": oldest_pending_days,
                               "oldest_pending_runs": oldest_pending_runs,
                               "limitations": {f"{family}.{code}": count for (family, code), count in issues.items()},
                               **inventory,
                           })
            state.journal_attempt(state_root, runid, {"started_at": iso_z(instant), "status": OUTCOMES[outcome],
                                                      "finished_at": clock(), "publication_id": runid})
        print(f"collection outcome={OUTCOMES[outcome]} target={target} changed_days={len(changed)} "
              f"requests={getattr(client, 'request_count', 0)} pending={pending_count} age_days={oldest_pending_days} "
              f"age_runs={oldest_pending_runs}")
        if inventory:
            print("collection_inventory " + " ".join(f"{key}={value}" for key, value in sorted(inventory.items())))
        for first, last, repoid in stock_jobs:
            print(f"stock_recovery_plan repository_id={repoid} start={first} end={last}")
        for (family, code), count in sorted(issues.items()):
            print(f"collection_scope={family} code={code} count={count}")
        return outcome

    try:
        actor_id, repos = list_owned_repositories(client, owner)
    except (GitHubAPIError, ValueError) as exc:
        reason = _boundary_reason(source_limit(exc))
        note(global_scope, "discovery", reason)
        candidate.failure(target, global_scope, "discovery", observed_at=clock(), reason=reason)
        return finish(3)
    scope_key = hashlib.sha256(f"github-owner-all-visible:{actor_id}:{owner.casefold()}".encode()).hexdigest()
    inventory["accessible_repositories"] = len(repos)
    inventory["known_repositories"] = len(previous_catalog.keys() | {repo["id"] for repo in repos})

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

    for day in sorted(scope_dates - {target}):
        previous = candidate.find(day, "coverage.discovery")
        if previous is None or previous["status"] != "complete":
            note(global_scope, "calendar", "discovery_gap")
    admissions = {repo["id"]: _dated_traffic(client, candidate, repo, target, scope_dates=scope_dates,
                                             inventory=inventory, clock=clock, note=note)
                  for repo in repos}
    for repo in repos:
        _provider_snapshot(client, candidate, catalog, repo, target, admissions[repo["id"]], clock=clock, note=note)

    optional_flow = () if options["measure_text"] else COVERAGE["flow"][-2:]
    ranges, checks = {}, {}
    prior = _older_history(
        root, (target_date + dt.timedelta(days=1)).isoformat(), optional=optional_flow, ranges=ranges,
        stock_checks=checks,
    )
    for repo in repos:
        repoid = repo["id"]
        accepted = state.load_checkpoint(checkpoint_root or state_root, repoid) or {}
        usable = accepted.get("observation_tree") == base_observations and accepted.get("authorization_scope") == scope_key
        if usable and membership_key_id and accepted.get("membership_key_id") == membership_key_id:
            memos[repoid] = accepted
        elif usable:
            memos[repoid] = {field: accepted[field] for field in ("stock_snapshot", "stock_progress", "pending_flow")
                             if field in accepted}
        else:
            memos[repoid] = {}

    native = NativeWork(credential, heavy_deadline)
    transport_deadline = getattr(client, "deadline", None)
    if transport_deadline is not None:
        client.deadline = min(transport_deadline, heavy_deadline)
    try:
        heads, graphs = _graph_phase(client, candidate, repos, target, clock=clock, note=note, memos=memos,
                                     prior=prior, scope_dates=scope_dates, optional=optional_flow,
                                     native=None if options["git_profile"] == "never" else native)
        flow_jobs = _plan_flow(candidate, repos, graphs, memos, prior, scope_dates, target, membership_key,
                               normal=True, optional=optional_flow)
        pending_count, oldest_pending_days, oldest_pending_runs = _material_work(
            client, candidate, repos, heads, flow_jobs, memos, options, stock_fingerprint, target,
            target, max_days, heavy_deadline, native, native_stats, clock=clock, note=note)
        inventory["complete_history_repositories"] = len(graphs)
        inventory["new_empty_history_ranges"] = _record_empty_history(
            candidate, repos, graphs, memos, prior, ranges, target, with_text=not optional_flow)
        _record_history_refresh(candidate, repos, graphs, memos, prior, target, ranges)
    finally:
        if transport_deadline is not None:
            client.deadline = transport_deadline
        native.close()

    stock_jobs = _stock_recovery_plan(root, repos, graphs, ranges, checks, target, max_days)
    inventory["stock_recovery_repositories"] = len(stock_jobs)
    required = {"discovery", "history", "stock", "flow", "views", "clones"}
    if any(family in required for family, _ in issues):
        return finish(1)
    return finish(4 if any(family != "calendar" for family, _ in issues) else 0)


def collect(mode: str) -> int:
    try:
        return run_collection(mode, arguments(mode))
    except (ValueError, OSError, GitHubAPIError, RuntimeError):
        print("collection outcome=fatal code=configuration_or_validation_failed", file=sys.stderr)
        return 2
