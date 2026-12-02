"""Collect compact, typed portfolio observations without durable source detail."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import hashlib
import hmac
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import uuid
from collections.abc import Mapping
from typing import Any

import daily
import history
import materials
import state
from classification import load_rules
from github_api import GitHubAPIError, GitHubClient

UTC = dt.timezone.utc
REGISTRY_FIELDS = ("repository_id", "name", "full_name", "description", "visibility", "archived", "first_seen_at", "last_seen_at", "present_on_last_scan")


def utc_now() -> dt.datetime:
    return dt.datetime.now(UTC).replace(microsecond=0)


def iso_z(value: dt.datetime) -> str:
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def latest_closed_utc_date(now: dt.datetime | None = None) -> dt.date:
    return (now or utc_now()).astimezone(UTC).date() - dt.timedelta(days=1)


def arguments(mode: str, argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=dt.date.fromisoformat)
    parser.add_argument("--end", type=dt.date.fromisoformat)
    parser.add_argument("--max-days", type=int, default=30, help="Maximum flow days rebuilt per repository per run")
    parser.add_argument("--max-requests", type=int, default=4500)
    parser.add_argument("--timeout-seconds", type=float, default=1500)
    parser.add_argument("--git-profile", choices=("auto", "never", "always"), default="auto")
    parser.add_argument("--measure-text", action="store_true", help="Measure bounded UTF-8 text stock/changes")
    parser.add_argument("--inspect-lfs", action="store_true", help="Inspect bounded pointer contents for declared LFS sizes")
    parser.add_argument("--inspect-content-kind", action="store_true", help="Request source binary/text metadata for stock blobs")
    parser.add_argument("--data-root", type=pathlib.Path, default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")))
    parser.add_argument("--state-root", type=pathlib.Path, default=pathlib.Path(os.environ["OBSERVATORY_STATE_ROOT"]) if os.environ.get("OBSERVATORY_STATE_ROOT") else None)
    parser.add_argument("--owner", default=os.environ.get("OBSERVATORY_OWNER", "ForestTiger-GH"))
    return parser.parse_args(argv)


def _get(args: Any, name: str, default: Any) -> Any:
    return getattr(args, name, default)


def _safe_code(exc: Exception) -> str:
    return getattr(exc, "code", "source_unavailable")


def _read_registry(root: pathlib.Path) -> dict[str, dict[str, str]]:
    path = root / "repositories.csv"
    if not path.exists(): return {}
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(REGISTRY_FIELDS): raise ValueError("Invalid registry schema")
        rows = list(reader)
    result = {}
    for row in rows:
        if not re.fullmatch(r"\d+", row.get("repository_id", "")) or row["repository_id"] in result: raise ValueError("Invalid registry identity")
        result[row["repository_id"]] = row
    return result


def list_owned_repositories(client: Any, owner: str) -> list[dict[str, Any]]:
    response = client.get_paginated("/user/repos", {"affiliation": "owner", "visibility": "all", "sort": "full_name", "direction": "asc", "per_page": 100})
    found = {}
    for item in response:
        if not isinstance(item, dict): raise ValueError("Invalid repository discovery")
        if str(item.get("owner", {}).get("login", "")).casefold() != owner.casefold(): continue
        repoid = str(item.get("id", ""))
        if not re.fullmatch(r"\d+", repoid) or not item.get("name") or not item.get("full_name"): raise ValueError("Invalid discovered repository")
        repo = {**item, "id": repoid, "visibility": item.get("visibility") or ("private" if item.get("private") else "public")}
        if repoid in found and found[repoid] != repo: raise ValueError("Inconsistent discovered identity")
        found[repoid] = repo
    return sorted(found.values(), key=lambda r: int(r["id"]))


def _registry_update(prior: dict, repos: list[dict], stamp: str) -> dict:
    result = {key: {**value, "present_on_last_scan": "false"} for key, value in prior.items()}
    for repo in repos:
        key = repo["id"]; old = result.get(key, {})
        result[key] = {"repository_id": key, "name": repo["name"], "full_name": repo["full_name"], "description": repo.get("description") or "", "visibility": repo["visibility"], "archived": str(repo["archived"]).lower() if isinstance(repo.get("archived"), bool) else "", "first_seen_at": old.get("first_seen_at") or stamp, "last_seen_at": stamp, "present_on_last_scan": "true"}
    return result


def _provenance(family: str, runid: str, first: str, last: str, *, status: str = "complete", revision: str = "", profile: str = "github-rest-v1", basis: str = "observed_after_close") -> dict:
    return {f"{family}_run_id": runid, f"{family}_source_revision": revision or str(uuid.uuid4()), f"{family}_metric_profile": profile, f"{family}_observed_from": first, f"{family}_observed_to": last, f"{family}_observed_at": last, f"{family}_status": status, f"{family}_basis": basis}


def _times(response: Any, fallback: str) -> tuple[str, str]:
    return getattr(response, "observed_from", "") or fallback, getattr(response, "observed_to", "") or fallback


def _ranges(days: set[str]) -> list[list[str]]:
    result = []
    for value in sorted(days):
        if result and dt.date.fromisoformat(value) == dt.date.fromisoformat(result[-1][1]) + dt.timedelta(days=1): result[-1][1] = value
        else: result.append([value, value])
    return result


def _expand(ranges: Any) -> set[str]:
    values = set()
    for first, last in ranges or []:
        day = dt.date.fromisoformat(first); end = dt.date.fromisoformat(last)
        if end < day: raise ValueError("Invalid pending range")
        while day <= end:
            values.add(day.isoformat()); day += dt.timedelta(days=1)
    return values


class NativeWork:
    """One protected ephemeral bare repository per source, with credential-free URLs."""
    def __init__(self, token: str, deadline: float):
        self.token, self.deadline = token, deadline
        self.temp = tempfile.TemporaryDirectory(prefix="observatory-git-")
        self.root = pathlib.Path(self.temp.name)
        self.paths: dict[tuple[str, str], pathlib.Path] = {}
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
        helper = self.root / "askpass.py"
        helper.write_text("#!/usr/bin/env python3\nimport os,sys\nprint('x-access-token' if 'username' in sys.argv[1].lower() else os.environ.get('OBSERVATORY_NATIVE_TOKEN',''))\n", encoding="utf-8")
        helper.chmod(0o700)
        self.env.update(GIT_ASKPASS=str(helper), OBSERVATORY_NATIVE_TOKEN=token)

    def __call__(self, repo: dict, head_oid: str | None) -> pathlib.Path:
        if not head_oid or not re.fullmatch(r"[a-fA-F0-9]{40,64}", head_oid): raise RuntimeError("native_input_unavailable")
        full = repo["full_name"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", full): raise RuntimeError("native_input_unavailable")
        key = repo["id"], head_oid
        if key in self.paths: return self.paths[key]
        target = self.root / ("r" + str(len(self.paths)))
        self._run(["git", "-c", "core.hooksPath=" + os.devnull, "init", "--bare", str(target)])
        # Register a promisor remote so bounded lazy blob reads use the same safe
        # credential helper and pinned remote after metadata-only acquisition.
        for name, value in (("remote.origin.url", "https://github.com/" + full + ".git"), ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"), ("credential.helper", "")):
            self._run(["git", "-c", "core.hooksPath=" + os.devnull, "-C", str(target), "config", name, value])
        self._run(["git", "-c", "core.hooksPath=" + os.devnull, "-c", "credential.helper=", "-C", str(target), "fetch", "--no-tags", "--filter=blob:none", "origin", head_oid])
        self.paths[key] = target
        return target

    def _run(self, command: list[str]) -> None:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0: raise RuntimeError("native_deadline_exhausted")
        result = subprocess.run(command, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=min(remaining, 120), check=False)
        if result.returncode: raise RuntimeError("native_acquisition_failed")

    def close(self) -> None:
        self.temp.cleanup()


def run_collection(mode: str, args: Any, client: Any = None, instant: dt.datetime | None = None) -> int:
    if mode not in ("collect", "backfill"): raise ValueError("Invalid collection mode")
    instant = instant or utc_now()
    if instant.tzinfo is None: raise ValueError("Run time must be timezone aware")
    started = iso_z(instant); target_date = latest_closed_utc_date(instant)
    first_date = _get(args, "start", None); end_date = _get(args, "end", None) or target_date
    if isinstance(first_date, str): first_date = dt.date.fromisoformat(first_date)
    if isinstance(end_date, str): end_date = dt.date.fromisoformat(end_date)
    if end_date > target_date or (first_date is not None and first_date > end_date): raise ValueError("Only ordered closed UTC dates may be collected")
    maxdays = _get(args, "max_days", 30)
    timeout = _get(args, "timeout_seconds", 1500)
    if maxdays < 1 or timeout <= 0: raise ValueError("Invalid collection budget")
    target = end_date.isoformat()
    root = pathlib.Path(_get(args, "data_root", os.environ.get("OBSERVATORY_DATA_ROOT", "observations")))
    state_value = _get(args, "state_root", None)
    state_root = pathlib.Path(state_value) if state_value else None
    if state_root is not None and state_root.resolve().is_relative_to(root.resolve()): raise ValueError("Protected state must be outside observations")
    owner = _get(args, "owner", os.environ.get("OBSERVATORY_OWNER", "ForestTiger-GH"))
    runid, publication = str(uuid.uuid4()), str(uuid.uuid4())
    deadline = time.monotonic() + timeout
    token = os.environ.get("OBSERVATORY_TOKEN", "")
    client = client or GitHubClient(token, max_requests=_get(args, "max_requests", 4500), deadline=deadline)
    classifier = load_rules(overrides_path=state_root / "classification-overrides.json" if state_root and (state_root / "classification-overrides.json").exists() else None)
    source_rows = []; staged: dict[str, list[dict]] = {}; changed: set[str] = set(); errors = set()
    state.journal_attempt(state_root, runid, {"mode": mode, "started_at": started, "status": "running", "publication_id": publication, "data_date_utc": target})

    def rows(day: str) -> list[dict]:
        if day not in staged: staged[day] = daily.read_day(root, day)
        return staged[day]

    def control(day: str, repoid: str) -> dict | None:
        return next((r for r in rows(day) if r["record_type"] == "repository" and r["repository_id"] == repoid), None)

    def assemble(repo: dict, day: str) -> dict:
        return {"date_utc": day, "run_id": runid, "observed_at": iso_z(utc_now()), "repository_name": repo.get("name", ""), "repository_full_name": repo.get("full_name", ""), "observation_basis": "mixed_families"}

    def merge(repo: dict, day: str, family: str, fields: dict, detail: list[dict] | None = None, *, preserve: bool = False) -> None:
        staged[day] = daily.merge_family(rows(day), repo["id"], family, {**assemble(repo, day), **fields}, detail or (), preserve_values=preserve)
        changed.add(day)

    def log(repo: dict, day: str, family: str, status: str, code: str = "", **extra: Any) -> None:
        source_rows.append({"run_id": runid, "mode": mode, "date_utc": day, "repository_id": repo["id"], "repository_name": repo.get("name", ""), "family": family, "status": status, "started_at": started, "finished_at": iso_z(utc_now()), "publication_id": publication, "limitation_code": code, **extra})

    def fail(repo: dict, day: str, family: str, exc: Exception, *, required: bool = True) -> None:
        code = _safe_code(exc)
        log(repo, day, family, "unavailable", code)
        prior = control(day, repo["id"])
        if prior is None or not prior.get(family + "_status"):
            merge(repo, day, family, _provenance(family, runid, started, iso_z(utc_now()), status="unavailable"))
        if required: errors.add(repo["id"])

    prior_registry = _read_registry(root)
    try:
        repos = list_owned_repositories(client, owner)
    except Exception as exc:
        ended = iso_z(utc_now())
        daily.write_service(root, "runs", [{"run_id": runid, "mode": mode, "date_utc": target, "started_at": started, "finished_at": ended, "outcome": "failed", "status": "failed", "publication_id": publication, "request_count": getattr(client, "request_count", 0), "limitation_code": _safe_code(exc), "stateless": state_root is None}])
        state.journal_attempt(state_root, runid, {"mode": mode, "started_at": started, "finished_at": ended, "status": "failed", "publication_id": publication, "data_date_utc": target, "limitation_code": _safe_code(exc)})
        return 2
    discovery_stamp = iso_z(utc_now())
    registry = _registry_update(prior_registry, repos, discovery_stamp)
    known_days: dict[str, set[str]] = {}
    for path in sorted((root / "daily").glob("*/*.csv")):
        for row in daily.read_day(root, path.stem):
            if row["record_type"] == "repository": known_days.setdefault(row["repository_id"], set()).add(path.stem)
    present = {repo["id"] for repo in repos}
    for repoid, old in registry.items():
        if repoid in present: continue
        repo = {"id": repoid, "name": old["name"], "full_name": old["full_name"]}
        merge(repo, target, "discovery", {**_provenance("discovery", runid, discovery_stamp, discovery_stamp), "present_on_scan": False})
        log(repo, target, "discovery", "complete", "absent_from_accessible_scan")

    native = NativeWork(str(getattr(client, "token", "") or token), deadline)
    try:
        for repo in repos:
            repoid = repo["id"]
            tree_cache: dict[Any, Any] = {}
            merge(repo, target, "discovery", {**_provenance("discovery", runid, discovery_stamp, discovery_stamp), "present_on_scan": True})
            log(repo, target, "discovery", "complete")
            try:
                checkpoint = state.load_checkpoint(state_root, repoid)
            except (OSError, ValueError):
                checkpoint = None
                log(repo, target, "history", "partial", "checkpoint_unavailable")
            pending = _expand(checkpoint.get("pending_ranges", [])) if checkpoint else set()
            head = None; new_nodes = []; grouped = {}; revision = str(uuid.uuid4()); dirty: set[str] = set()
            try:
                head = history.resolve_head(client, repo)
                if checkpoint and checkpoint.get("planning_head_oid") == head.head_oid:
                    revision = checkpoint.get("source_revision") or revision
                new_nodes = history.list_commits(client, repo, head.head_oid)
                old_nodes = None
                if checkpoint:
                    old_oid = checkpoint.get("planning_head_oid")
                    if old_oid == head.head_oid: old_nodes = new_nodes
                    elif old_oid:
                        try: old_nodes = history.list_commits(client, repo, old_oid)
                        except Exception: old_nodes = None
                    elif head.is_empty: old_nodes = []
                method_changed = bool(checkpoint and (checkpoint.get("classifier_fingerprint") != classifier.fingerprint or checkpoint.get("schema_version") != daily.SCHEMA_VERSION or checkpoint.get("metric_profile") not in (materials.API_PROFILE, materials.GIT_PROFILE)))
                dirty = history.plan_dirty_days(new_nodes, old_nodes, existing_days=known_days.get(repoid, ()), previous_cutoff=checkpoint.get("planned_cutoff_utc") if checkpoint else None, cutoff_date=end_date, pending_days=pending, method_changed=method_changed)
                grouped = history.group_commits(new_nodes, end_date)
                # A keyed aggregate-day token proves reusable membership without a durable
                # commit ledger. The existing credential is the key; rotation causes replay.
                credential = str(getattr(client, "token", "") or token)
                day_revisions = {}
                for day in sorted(dirty):
                    members = sorted((n["oid"], n.get("parent_count", 0), tuple(n.get("parents", ()))) for n in grouped.get(day, []))
                    definition = [repoid, day, members, daily.SCHEMA_VERSION, classifier.fingerprint, materials.API_PROFILE, materials.GIT_PROFILE, _get(args, "git_profile", "auto"), bool(_get(args, "measure_text", False)), bool(_get(args, "inspect_lfs", False)), bool(_get(args, "inspect_content_kind", False))]
                    digest = hmac.new(credential.encode(), json.dumps(definition, separators=(",", ":")).encode(), hashlib.sha256).hexdigest() if credential else str(uuid.uuid4())
                    day_revisions[day] = "day-v1-" + digest
                reusable = set()
                for day in sorted(dirty):
                    prior = control(day, repoid)
                    if prior and prior.get("flow_status") == "complete" and prior.get("flow_source_revision") == day_revisions[day] and prior.get("flow_classifier_fingerprint") == classifier.fingerprint:
                        reusable.add(day)
                        if prior.get("flow_currency") != "current":
                            merge(repo, day, "flow", {"flow_currency": "current", "flow_attempted_run_id": runid, "flow_attempted_source_revision": day_revisions[day], "flow_attempted_at": iso_z(utc_now()), "flow_attempted_status": "complete"}, preserve=True)
                dirty.difference_update(reusable)
                # Invalidations cover all changed old dates, even outside a repair request.
                for day in sorted(dirty):
                    prior = control(day, repoid)
                    if prior and (prior.get("flow_status") or prior.get("file_change_occurrences") != ""):
                        merge(repo, day, "flow", {"flow_currency": "stale", "flow_attempted_run_id": runid, "flow_attempted_source_revision": day_revisions[day], "flow_attempted_metric_profile": materials.API_PROFILE, "flow_attempted_classifier_fingerprint": classifier.fingerprint, "flow_attempted_at": iso_z(utc_now()), "flow_attempted_status": "not_observed"}, preserve=True)
                requested = {d for d in dirty if (first_date is None or d >= first_date.isoformat()) and d <= target}
                selected = ([target] if target in requested else []) + sorted(requested - {target})
                selected = selected[:maxdays]
                unprocessed = set(dirty)
                for day in selected:
                    prior = control(day, repoid)
                    history_prior = prior.copy() if prior else None
                    hf = history.history_fields(grouped.get(day, []))
                    hf.update(_provenance("history", runid, head.observed_from or started, iso_z(utc_now()), revision=revision, profile="canonical-all-reachable-v1", basis="commit_time"))
                    # Commits coverage belongs to file processing; history owns the three counts.
                    hf.pop("commits_expected"); hf.pop("commits_processed")
                    merge(repo, day, "history", hf)
                    ctx = {"date_utc": day, "run_id": runid, "source_revision": day_revisions[day], "classifier": classifier, "head_oid": head.head_oid, "history_complete": True, "tree_cache": tree_cache, "measure_text": bool(_get(args, "measure_text", False)), "inspect_lfs": bool(_get(args, "inspect_lfs", False)), "inspect_content_kind": bool(_get(args, "inspect_content_kind", False)), "git_profile": _get(args, "git_profile", "auto"), "native_factory": native, "native_env": native.env, "deadline": deadline, "max_native_seconds": min(120, max(0.1, deadline - time.monotonic()))}
                    try:
                        fields, detail = materials.collect_flow(client, repo, grouped.get(day, []), ctx)
                        for field in daily.HISTORY_FIELDS: fields.pop(field, None)
                        fields.update(activity_condition="activity" if grouped.get(day) else "no_activity")
                        complete = fields.get("flow_status") == "complete"
                        old_complete = history_prior and history_prior.get("flow_status") == "complete"
                        same_basis = old_complete and history_prior.get("flow_source_revision") == day_revisions[day] and history_prior.get("flow_metric_profile") == fields.get("flow_metric_profile") and history_prior.get("flow_classifier_fingerprint") == classifier.fingerprint
                        if old_complete and not complete:
                            attempted = {"flow_currency": "current" if same_basis else "stale", "flow_attempted_run_id": runid, "flow_attempted_source_revision": day_revisions[day], "flow_attempted_metric_profile": fields.get("flow_metric_profile", materials.API_PROFILE), "flow_attempted_classifier_fingerprint": classifier.fingerprint, "flow_attempted_at": iso_z(utc_now()), "flow_attempted_status": "partial"}
                            merge(repo, day, "flow", attempted, preserve=True)
                        else:
                            merge(repo, day, "flow", fields, detail)
                        if complete or same_basis:
                            unprocessed.discard(day)
                        else: errors.add(repoid)
                        log(repo, day, "flow", fields.get("flow_status", "partial"), fields.get("limitation_code", ""), source_revision=day_revisions[day], metric_profile=fields.get("flow_metric_profile", ""), classifier_fingerprint=classifier.fingerprint, expected=len(grouped.get(day, [])), processed=fields.get("commits_processed", ""))
                    except Exception as exc:
                        fail(repo, day, "flow", exc)
                        merge(repo, day, "flow", {"flow_currency": "stale" if history_prior else "unknown", "flow_attempted_run_id": runid, "flow_attempted_source_revision": day_revisions[day], "flow_attempted_at": iso_z(utc_now()), "flow_attempted_status": "unavailable"}, preserve=True)
                if requested - set(selected): errors.add(repoid)
                # Dates outside repository lifetime are not confirmed historical zero activity.
                created = str(repo.get("created_at", ""))[:10]
                if created:
                    for day in selected:
                        if day < created and not grouped.get(day):
                            merge(repo, day, "flow", {"activity_condition": "outside_lifetime", "flow_status": "not_applicable", "flow_currency": "current"})
                            unprocessed.discard(day)
                complete_through = end_date.isoformat()
                if unprocessed: complete_through = (dt.date.fromisoformat(min(unprocessed)) - dt.timedelta(days=1)).isoformat()
                state.stage_checkpoint(state_root, repoid, {"planning_head_oid": head.head_oid, "source_revision": revision, "planned_cutoff_utc": end_date.isoformat(), "flow_complete_through_utc": complete_through, "metric_profile": materials.API_PROFILE, "classifier_version": classifier.version, "classifier_fingerprint": classifier.fingerprint, "schema_version": daily.SCHEMA_VERSION, "pending_ranges": _ranges(unprocessed), "last_success_at": iso_z(utc_now())}, publication)
            except Exception as exc:
                fail(repo, target, "history", exc)
                for day in known_days.get(repoid, set()) | {target}:
                    merge(repo, day, "flow", {"flow_currency": "unknown", "flow_attempted_run_id": runid, "flow_attempted_at": iso_z(utc_now()), "flow_attempted_status": "unavailable"}, preserve=True)
            if mode == "collect":
                try:
                    response = client.get(f"/repos/{repo['full_name']}")
                    detail = response.data
                    if not isinstance(detail, dict) or str(detail.get("id")) != repoid: raise ValueError("Invalid metadata source identity")
                    first, last = _times(response, iso_z(utc_now()))
                    mf = {name: detail.get(name) for name in ("description", "visibility", "created_at", "updated_at", "pushed_at")}
                    for numeric in ("size", "stargazers_count", "forks_count", "subscribers_count"):
                        value = detail.get(numeric)
                        if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
                            raise ValueError("Invalid metadata count")
                    mf.update(description=detail.get("description") or "", visibility=detail.get("visibility") or repo["visibility"], archived=detail.get("archived") if isinstance(detail.get("archived"), bool) else None, fork=detail.get("fork") if isinstance(detail.get("fork"), bool) else None, github_repository_size_kb=detail.get("size"), stars=detail.get("stargazers_count"), forks=detail.get("forks_count"), subscribers=detail.get("subscribers_count"))
                    mf.update(_provenance("metadata", runid, first, last))
                    repo["visibility"] = mf["visibility"]
                    merge(repo, target, "metadata", mf); log(repo, target, "metadata", "complete")
                except Exception as exc: fail(repo, target, "metadata", exc)
                if head is not None:
                    try:
                        sf, sr = materials.collect_stock(client, repo, head.head_oid, {"date_utc": target, "run_id": runid, "source_revision": revision, "classifier": classifier, "head_oid": head.head_oid, "deadline": deadline, "tree_cache": tree_cache, "measure_text": bool(_get(args, "measure_text", False)), "inspect_lfs": bool(_get(args, "inspect_lfs", False)), "inspect_content_kind": bool(_get(args, "inspect_content_kind", False))})
                        sf["canonical_commits_observed"] = head.total_commits
                        prior = control(target, repoid)
                        if prior and prior.get("stock_status") == "complete" and sf.get("stock_status") != "complete":
                            errors.add(repoid)
                        else: merge(repo, target, "stock", sf, sr)
                        if sf.get("stock_status") != "complete": errors.add(repoid)
                        log(repo, target, "stock", sf.get("stock_status", "partial"), sf.get("limitation_code", ""))
                    except Exception as exc: fail(repo, target, "stock", exc)
                else: fail(repo, target, "stock", GitHubAPIError(None, "graphql_unavailable"))
                try:
                    response = client.get(f"/repos/{repo['full_name']}/languages")
                    if not isinstance(response.data, dict) or any(isinstance(value, bool) or not isinstance(value, int) or value < 0 for value in response.data.values()): raise ValueError("Invalid language source")
                    first, last = _times(response, iso_z(utc_now()))
                    prov = _provenance("github_languages", runid, first, last)
                    langrows = [daily.blank_row("github_language", repoid, target, repository_name=repo["name"], repository_full_name=repo["full_name"], run_id=runid, source_revision=prov["github_languages_source_revision"], metric_profile="github-linguist-source-v1", observed_from=first, observed_to=last, observed_at=last, observation_basis="observed_after_close", language=language, github_language_bytes=count, metric_status="complete") for language, count in sorted(response.data.items())]
                    merge(repo, target, "github_languages", prov, langrows); log(repo, target, "github_languages", "complete")
                except Exception as exc: fail(repo, target, "github_languages", exc, required=False)
            # Daily audience endpoints refresh independently, including older returned buckets.
            for family in ("views", "clones"):
                try:
                    response = client.get(f"/repos/{repo['full_name']}/traffic/{family}", {"per": "day"})
                    payload = response.data
                    if not isinstance(payload, dict) or not isinstance(payload.get(family), list): raise ValueError("Invalid daily traffic source")
                    first, last = _times(response, iso_z(utc_now())); got = set()
                    for bucket in payload[family]:
                        if not isinstance(bucket, dict): raise ValueError("Invalid traffic bucket")
                        source_instant = dt.datetime.fromisoformat(bucket["timestamp"].replace("Z", "+00:00"))
                        if source_instant.tzinfo is None:
                            raise ValueError("Traffic timestamp requires timezone")
                        day = source_instant.astimezone(UTC).date().isoformat()
                        if day > target_date.isoformat() or (mode == "backfill" and ((first_date and day < first_date.isoformat()) or day > target)): continue
                        if day in got or any(not isinstance(bucket.get(key), int) or isinstance(bucket.get(key), bool) or bucket[key] < 0 for key in ("count", "uniques")): raise ValueError("Invalid traffic counts")
                        got.add(day)
                        merge(repo, day, family, {**_provenance(family, runid, first, last, basis="source_daily_bucket"), family + "_count": bucket["count"], family + "_uniques": bucket["uniques"]})
                        log(repo, day, family, "complete")
                    if target not in got:
                        prior = control(target, repoid)
                        if not prior or not prior.get(family + "_status"):
                            merge(repo, target, family, _provenance(family, runid, first, last, status="not_observed", basis="source_daily_bucket"))
                        log(repo, target, family, "not_observed", "source_bucket_absent")
                except Exception as exc: fail(repo, target, family, exc, required=False)
            if mode == "collect":
                for family, endpoint, typ, key in (("referrers", "referrers", "traffic_referrer", "referrer"), ("paths", "paths", "traffic_path", "path")):
                    if repo["visibility"] != "public":
                        merge(repo, target, family, _provenance(family, runid, started, iso_z(utc_now()), status="not_applicable", basis="public_only_policy"))
                        log(repo, target, family, "not_applicable", "private_navigation_suppressed")
                        continue
                    try:
                        response = client.get(f"/repos/{repo['full_name']}/traffic/popular/{endpoint}")
                        if not isinstance(response.data, list): raise ValueError("Invalid rolling traffic source")
                        first, last = _times(response, iso_z(utc_now())); token_revision = str(uuid.uuid4())
                        rr = []; keys = set()
                        for item in response.data:
                            if not isinstance(item, dict) or not isinstance(item.get(key), str) or not item[key] or item[key] in keys: raise ValueError("Invalid rolling key")
                            keys.add(item[key])
                            if any(not isinstance(item.get(field), int) or isinstance(item.get(field), bool) or item[field] < 0 for field in ("count", "uniques")): raise ValueError("Invalid rolling counts")
                            values = {"traffic_" + key: item[key], "traffic_count": item["count"], "traffic_uniques": item["uniques"], "traffic_window_basis": "source_rolling_window", "traffic_top_n_limit": 10, "traffic_returned_count": len(response.data)}
                            if key == "path": values["traffic_title"] = item.get("title") or ""
                            rr.append(daily.blank_row(typ, repoid, target, repository_name=repo["name"], repository_full_name=repo["full_name"], run_id=runid, source_revision=token_revision, metric_profile="github-traffic-rolling-v1", observed_from=first, observed_to=last, observed_at=last, observation_basis="rolling_snapshot", metric_status="complete", **values))
                        pf = _provenance(family, runid, first, last, revision=token_revision, profile="github-traffic-rolling-v1", basis="rolling_snapshot")
                        pf.update({family + "_window_basis": "source_rolling_window", family + "_top_n_limit": 10, family + "_returned_count": len(rr)})
                        merge(repo, target, family, pf, rr); log(repo, target, family, "complete")
                    except Exception as exc: fail(repo, target, family, exc, required=False)
        for day in sorted(changed): daily.validate_day(staged[day], day)
        # All candidate partitions are validated before any canonical replacement.
        for day in sorted(changed): daily.write_day(root, day, staged[day])
        daily._atomic_csv(root / "repositories.csv", REGISTRY_FIELDS, [registry[key] for key in sorted(registry, key=int)])
        outcome = 1 if errors else 0
        ended = iso_z(utc_now())
        daily.write_service(root, "sources", source_rows)
        daily.write_service(root, "runs", [{"run_id": runid, "mode": mode, "date_utc": target, "started_at": started, "finished_at": ended, "status": "degraded" if outcome else "complete", "outcome": "degraded" if outcome else "complete", "publication_id": publication, "repositories_seen": len(repos), "repositories_succeeded": len(repos) - len(errors), "repositories_degraded": len(errors), "request_count": getattr(client, "request_count", 0), "stateless": state_root is None}])
        state.journal_attempt(state_root, runid, {"mode": mode, "started_at": started, "finished_at": ended, "status": "degraded" if outcome else "complete", "publication_id": publication, "data_date_utc": target})
        if state_root:
            state._atomic_json(state_root / "publication.json", {"publication_id": publication, "run_id": runid, "outcome": outcome})
        return outcome
    finally:
        native.close()


def collect(mode: str) -> int:
    try:
        return run_collection(mode, arguments(mode))
    except (ValueError, OSError, GitHubAPIError, RuntimeError) as exc:
        print(_safe_code(exc), file=sys.stderr)
        return 2
