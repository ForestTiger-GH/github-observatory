"""Bounded public diagnostics for historical reconstruction.

Source exception text, URLs, paths, payloads, and tracebacks stay private.
Only controlled codes and already published archive coordinates are emitted.
"""
from __future__ import annotations

import csv
import datetime as dt
import errno
import json
import os
import pathlib
import re
import sqlite3
import subprocess
import time
from collections import Counter
from contextlib import contextmanager

import daily
import metadata
import publish
import verify
from github_api import GitHubAPIError
from metrics import METRICS

_STAGES = frozenset({
    "initialization", "workspace", "archive_validation", "discovery", "history_index",
    "classification", "resource_check", "source_acquisition", "planning", "measurement",
    "candidate_validation", "verification", "publication", "synchronization", "cleanup", "completion",
})
_PUBLICATION_CODES = frozenset({
    "archive_latest_metadata_changed",
    "archive_unexpected_observation_change",
    "candidate_complete_traffic_changed",
    "candidate_digest_mismatch",
    "candidate_independent_metadata_history_changed",
    "candidate_independent_state_changed",
    "candidate_metadata_history_outside_scope",
    "candidate_partition_outside_scope",
    "candidate_state_family_removed",
    "candidate_state_outside_scope",
    "checkout_changed_retry_collection",
    "checkpoint_root_not_protected",
    "collection_attempt_mismatch",
    "collection_exit_mismatch",
    "collection_mode_mismatch",
    "collection_not_publishable",
    "daily_partitions_missing",
    "daily_root_missing",
    "empty_candidate_file",
    "empty_observation_partition",
    "historical_dated_evidence_changed",
    "incomplete_candidate_requires_clean_checkout",
    "invalid_archive_candidate_change",
    "invalid_collection_diagnostics",
    "invalid_git_commit",
    "invalid_metadata_history_path",
    "invalid_metadata_path",
    "invalid_observation_path",
    "invalid_observation_tree",
    "invalid_observations_root",
    "invalid_partition_date",
    "invalid_partition_layout",
    "invalid_reconstruction_base",
    "invalid_reconstruction_base_tree",
    "invalid_reconstruction_digest",
    "invalid_reconstruction_manifest",
    "invalid_reconstruction_path",
    "invalid_reconstruction_scope",
    "invalid_state_path",
    "main_changed_during_backfill",
    "missing_candidate_metadata_history",
    "missing_candidate_partition",
    "missing_candidate_state",
    "observatory_main_advanced_retry_publication",
    "protected_state_inside_observations",
    "publication_base_invalid",
    "publication_candidate_commit_invalid",
    "publication_date_range_invalid",
    "publication_digest_invalid",
    "publication_file_entry_invalid",
    "publication_id_invalid",
    "publication_manifest_missing_or_invalid",
    "publication_mode_invalid",
    "publication_paths_invalid",
    "publication_size_invalid",
    "publication_state_required",
    "publisher_token_missing",
    "reconstructed_range_has_no_prior_state",
    "reconstruction_base_not_on_main",
    "reconstruction_concurrent_stock_conflict",
    "reconstruction_full_verification_required",
    "reconstruction_independent_evidence_changed",
    "reconstruction_manifest_delta_mismatch",
    "reconstruction_measurement_rules_changed",
    "reconstruction_publication_conflict",
    "reconstruction_stock_boundary_changed",
    "remote_changed_retry_collection",
    "repeated_reconstruction_scope",
    "staged_digest_mismatch",
    "state_check_has_no_prior_state",
    "state_root_not_protected",
    "unexpected_git_object_format",
    "unexpected_observation_change",
    "unexpected_observation_path",
    "unexpected_publication_branch",
    "unexpected_publication_remote",
    "unexpected_staged_file_mode",
    "unexpected_staged_path",
    "unfinished_publication_candidate",
}) | frozenset(
    f"git_{command}_{reason}"
    for command in ("add", "cat-file", "commit", "diff", "fetch", "ls-files", "ls-tree", "merge",
                    "merge-base", "push", "read-tree", "remote", "reset", "rev-parse", "show",
                    "status", "symbolic-ref", "update-ref", "worktree", "write-tree")
    for reason in ("failed", "timed_out")
)
_VERIFICATION_CODES = frozenset({
    "candidate_pin_not_in_workspace",
    "duplicate_source_commit",
    "empty_source_unproven",
    "incomplete_source_graph",
    "invalid_source_blob",
    "invalid_source_diff",
    "invalid_source_pin",
    "invalid_source_tree",
    "missing_source_blob",
    "no_verifiable_candidate_scopes",
    "repository_not_in_reconstruction_plan",
    "shallow_source_graph",
    "source_tree_pin_mismatch",
    "stock_mainline_transition",
    "stock_without_applicable_source_commit",
    "verification_blob_acquisition_failed",
    "verification_candidate_changed",
    "verification_disk_budget",
    "verification_git_failed",
    "verification_git_timeout",
    "verification_git_unavailable",
    "verification_input_unavailable",
    "verification_measurement_rules_changed",
    "verification_run_budget",
    "zero_census_unproven",
}) | frozenset(METRICS)
_LIMIT_CODES = daily._LIMIT_REASONS | frozenset({
    "unresolved_coverage", "pending_measurements", "census_requires_flow", "unsettled_flow_basis",
    "measurement_incomplete", "verification_failed", "planning_deadline", "native_unavailable",
    "native_input_unavailable", "native_acquisition_failed", "disk_budget",
})
_API_CODES = frozenset({
    "permission_denied", "not_found", "rate_limited", "server_error", "transport_error",
    "invalid_payload", "graphql_error", "budget_exhausted", "deadline_exhausted",
    "pagination_stalled", "unsafe_url", "response_too_large", "unexpected_status",
    "graphql_unavailable", "history_incomplete",
})
_FIXED_VALUES = {
    "the checkout must be clean": "checkout_not_clean",
    "the workspace must be outside the checkout": "workspace_inside_checkout",
    "the workspace must be owner-only": "workspace_permissions",
    "Protected state must be separate from public data": "workspace_overlaps_archive",
    "Protected state must be outside the checkout": "workspace_inside_checkout",
    "Another process is using the reconstruction workspace": "workspace_locked",
    "Symbolic link in reconstruction workspace": "workspace_symlink",
    "Invalid protected job timing": "invalid_job_timing",
    "Invalid repository owner": "invalid_source_owner",
    "Invalid repository discovery": "invalid_discovery",
    "Invalid discovered repository": "invalid_discovered_repository",
    "Conflicting repository owner identity": "conflicting_owner_identity",
    "Repeated discovered repository identity": "duplicate_discovered_repository",
    "Unverified repository visibility": "unverified_visibility",
    "Flow basis does not match the census channel": "flow_basis_mismatch",
    "Operation counts do not reconcile the complete population": "operation_population_mismatch",
    "Operation quantities disagree within a material tuple": "operation_tuple_mismatch",
    "Complete history requires both channel counts": "history_channel_missing",
    "A census basis disagrees with its count observation time": "history_clock_mismatch",
    "File counts do not reconcile the complete material population": "stock_population_mismatch",
    "Complete discovery must reconcile its membership count": "discovery_population_mismatch",
    "Observation is missing its required coverage control": "coverage_control_missing",
    "A numeric detail requires measured coverage": "detail_coverage_missing",
    "Incomplete detail contradicts the completed scope": "detail_coverage_mismatch",
    "A known coverage denominator must bound its measured count": "coverage_denominator_mismatch",
    "An observation disagrees with its source control clock": "observation_clock_mismatch",
    "Invalid dated state path": "invalid_state_path",
    "Unexpected repository metadata header": "invalid_metadata_header",
    "Invalid repository metadata row": "invalid_metadata_row",
    "Duplicate repository metadata identity": "duplicate_metadata_identity",
    "Invalid metadata repository identity": "invalid_metadata_identity",
    "Invalid metadata history root": "invalid_metadata_history_root",
    "Unexpected metadata history path": "invalid_metadata_history_path",
    "Malformed classification configuration": "invalid_classification_configuration",
    "Duplicate key in classification configuration": "duplicate_classification_key",
}
_ACTIONS = frozenset({"abort", "stop", "skip_repository", "split_interval", "defer", "admit_with_limit"})
_FAMILIES = frozenset({"history", "flow", "stock", "stock_tree", "stock_reachable",
                       "languages", "metadata", "github_push", "legacy_reachable"})
_PARTITION = re.compile(r"observations/(?:repositories/([1-9][0-9]*)/)?([0-9]{4})/([0-9]{4}-[0-9]{2}-[0-9]{2})\.csv")
_METADATA = re.compile(r"metadata/history/([1-9][0-9]*)/[0-9]{4}\.csv")
_SCRIPT_ROOT = pathlib.Path(__file__).resolve().parent
_COUNTERS = (
    "discovered_repositories", "inspected_repositories", "covered_repositories", "remaining_repositories",
    "unavailable_repositories", "published_intervals", "verified_scope_days", "unchanged_intervals",
    "deferred_intervals", "measurement_pending", "verification_pending",
)


def _literal(error: BaseException) -> str:
    # Never call str(error) on an arbitrary exception.
    return error.args[0] if len(error.args) == 1 and type(error.args[0]) is str else ""


def verification_code(reason) -> str:
    return reason if type(reason) is str and reason in _VERIFICATION_CODES else "verification_failed"


def exception_code(error: BaseException) -> tuple[str, dict]:
    value = _literal(error)
    if isinstance(error, publish.PublicationError):
        return (value if value in _PUBLICATION_CODES else "publication_error"), {}
    if isinstance(error, GitHubAPIError):
        fields = {"http_status": error.status} if type(error.status) is int and 100 <= error.status <= 599 else {}
        return ("github_" + error.code if error.code in _API_CODES else "github_invalid_payload"), fields
    if isinstance(error, verify.SourceMismatch):
        return verification_code(value), {}
    if isinstance(error, daily.CanonicalStateEncodingError):
        return "noncanonical_dated_state_encoding", {}
    if isinstance(error, (subprocess.TimeoutExpired, TimeoutError)):
        return (value if value in _LIMIT_CODES else "operation_timeout"), {}
    if isinstance(error, sqlite3.Error):
        number = getattr(error, "sqlite_errorcode", None)
        return "sqlite_error", {"sqlite_code": number} if type(number) is int and 0 <= number <= 65535 else {}
    if isinstance(error, OSError):
        name = errno.errorcode.get(error.errno)
        return "os_error" + ("_" + name.lower() if name else ""), {}
    if isinstance(error, UnicodeError):
        return "invalid_text_encoding", {}
    if isinstance(error, csv.Error):
        return "invalid_csv", {}
    if isinstance(error, KeyboardInterrupt):
        return "interrupted", {}
    if isinstance(error, ValueError):
        return _FIXED_VALUES.get(value, value if value in _LIMIT_CODES else "invalid_value"), {}
    if isinstance(error, RuntimeError):
        return (value if value in _LIMIT_CODES else "runtime_error"), {}
    return "unexpected_exception", {}


def _exception_type(error: BaseException) -> str:
    """Return a known exception type, not a source-controlled class name."""
    known = (publish.PublicationError, GitHubAPIError, verify.VerificationLimit, verify.SourceMismatch,
             daily.CanonicalStateEncodingError, subprocess.TimeoutExpired, TimeoutError,
             PermissionError, FileNotFoundError, FileExistsError, OSError, sqlite3.Error,
             UnicodeDecodeError, UnicodeEncodeError, csv.Error, ValueError, KeyError, IndexError,
             AttributeError, TypeError, AssertionError, RuntimeError, KeyboardInterrupt)
    return next((kind.__name__ for kind in known if isinstance(error, kind)), "Exception")


def _origin(error: BaseException) -> dict:
    """Expose only the innermost Observatory Python frame, never frame locals."""
    result = {}
    trace = error.__traceback__
    while trace is not None:
        code = trace.tb_frame.f_code
        path = pathlib.Path(code.co_filename)
        if path.is_absolute() and path.parent == _SCRIPT_ROOT and re.fullmatch(r"[a-z_]+\.py", path.name):
            result = {"module": "scripts/" + path.name, "line": trace.tb_lineno}
        trace = trace.tb_next
    return result


def measurement_reasons(stats: Counter, finished: bool) -> Counter:
    reasons = Counter()
    for key, count in stats.items():
        for prefix in ("stock_limit_", "flow_limit_"):
            if key.startswith(prefix) and key[len(prefix):] in _LIMIT_CODES and count > 0:
                reasons[key[len(prefix):]] += count
        if key in {"pending_measurements", "census_requires_flow", "unsettled_flow_basis"} and count > 0:
            reasons[key] += count
    if not finished:
        reasons["measurement_incomplete"] += 1
    return reasons


class Diagnostics:
    def __init__(self, checkout: pathlib.Path):
        self.started = time.monotonic()
        self.totals = Counter()
        self.reasons = Counter()
        self.public_ids = set()
        # The catalog is already published; malformed catalogs must not prevent diagnostics.
        try:
            self.public_ids = {row["repository_id"] for row in metadata.read(checkout / "metadata" / "repositories.csv")}
        except (OSError, ValueError, csv.Error):
            pass

    def context(self, fields: dict) -> dict:
        safe = {}
        rid = fields.get("repository_id")
        if type(rid) is str and rid in self.public_ids and re.fullmatch(r"[1-9][0-9]*", rid):
            safe["repository_id"] = rid
        index = fields.get("repository_index")
        if type(index) is int and index > 0:
            safe["repository_index"] = index
        family = fields.get("family")
        if type(family) is str and family in _FAMILIES:
            safe["family"] = family
        for key in ("start", "end", "date"):
            value = fields.get(key)
            if type(value) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                try:
                    if dt.date.fromisoformat(value).isoformat() == value:
                        safe[key] = value
                except ValueError:
                    pass
        path = fields.get("partition")
        if type(path) is str:
            match = _PARTITION.fullmatch(path)
            history = _METADATA.fullmatch(path)
            if (match and match[2] == match[3][:4] and (not match[1] or match[1] in self.public_ids)
                    or history and history[1] in self.public_ids
                    or path in {"metadata/repositories.csv", "metadata/history"}):
                safe["partition"] = path
        return safe

    def emit(self, event: str, stage: str, *, scope=None, **fields):
        if stage not in _STAGES or event not in {"start", "end", "progress", "warning", "error"}:
            raise ValueError("Invalid diagnostics event")
        print(json.dumps({"event": event, "stage": stage, **self.context(scope or {}), **fields},
                         sort_keys=True), flush=True)

    @contextmanager
    def stage(self, stage: str, **scope):
        started = time.monotonic()
        self.emit("start", stage, scope=scope)
        try:
            yield
        except (Exception, KeyboardInterrupt) as error:
            if not hasattr(error, "_backfill_stage"):
                error._backfill_stage = (stage, self.context(scope), round(time.monotonic() - started, 1))
            raise
        else:
            self.emit("end", stage, scope=scope, elapsed_seconds=round(time.monotonic() - started, 1))

    def progress(self, stage: str, scope: dict):
        last = float("-inf")
        started = time.monotonic()

        def report(day, _counts):
            nonlocal last
            now = time.monotonic()
            if now - last >= 60:
                last = now
                self.emit("progress", stage, scope={**scope, "date": day},
                          elapsed_seconds=round(now - started, 1))
        return report

    def warning(self, stage: str, code: str, action: str, scope: dict, *, count=1, **fields):
        if action not in _ACTIONS:
            raise ValueError("Invalid diagnostics action")
        self.reasons[stage, code, action] += count
        self.emit("warning", stage, scope=scope, code=code, action=action, count=count, **fields)

    def failure(self, error: BaseException, *, action: str, fallback: str = "initialization", scope=None):
        stage, context, elapsed = getattr(error, "_backfill_stage", (fallback, {}, 0))
        context = {**(scope or {}), **context, **getattr(error, "_observatory_archive_context", {})}
        code, fields = exception_code(error)
        fields.update(_origin(error), elapsed_seconds=elapsed, exception_type=_exception_type(error))
        if action in {"abort", "stop"}:
            self.reasons[stage, code, action] += 1
            self.emit("error", stage, scope=context, code=code, action=action, **fields)
            if os.environ.get("GITHUB_ACTIONS") == "true" and action == "abort":
                print(f"::error title=Backfill {stage}::{code}", flush=True)
        else:
            self.warning(stage, code, action, context, **fields)

    def finish(self, status: str, exit_code: int):
        elapsed = round(time.monotonic() - self.started, 1)
        print(json.dumps({"backfill": status, **self.totals, "elapsed_seconds": elapsed,
                          "exit_code": exit_code}, sort_keys=True), flush=True)
        if not (summary := os.environ.get("GITHUB_STEP_SUMMARY")):
            return
        lines = ["### Historical reconstruction", "", f"- Outcome: `{status}` (exit {exit_code})",
                 f"- Elapsed: {elapsed} seconds", "", "| Counter | Value |", "| --- | ---: |"]
        lines.extend(f"| {key.replace('_', ' ')} | {self.totals.get(key, 0) if key != 'discovered_repositories' or key in self.totals else 'not reached'} |"
                     for key in _COUNTERS)
        if self.reasons:
            lines.extend(("", "| Stage | Code | Action | Occurrences |", "| --- | --- | --- | ---: |"))
            lines.extend(f"| {stage} | `{code}` | {action} | {count} |"
                         for (stage, code, action), count in sorted(self.reasons.items()))
        try:
            with pathlib.Path(summary).open("a", encoding="utf-8") as handle:
                handle.write("\n".join(lines) + "\n")
        except OSError:
            self.emit("warning", "completion", code="step_summary_unavailable", action="defer")
