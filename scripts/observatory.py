"""Collect, validate and stage independent daily Observatory observations."""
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
import tempfile
import time
import urllib.parse
import uuid
from collections import defaultdict
from contextlib import contextmanager
from typing import Any

import daily
import history
import materials
from classification import load_rules
from github_api import GitHubAPIError, GitHubClient
from publish import capture_base, write_manifest

UTC = dt.timezone.utc
RECOVERY_DAYS = 14
MAX_BACKFILL_DAYS = 366
HISTORY_PROFILE = "github-default-head-reachable-v2"
CHANNELS = ("non_merge", "merge_first_parent")
FAMILY_CONTROL = {
    "metadata": "metadata", "stock": "stock_total", "history": "history",
    "flow": "flow_total", "languages": "github_languages",
    "views": "traffic_daily", "clones": "traffic_daily",
    "referrers": "traffic_top", "paths": "traffic_top",
}
TRAFFIC_FAMILIES = ("views", "clones", "referrers", "paths")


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
    parser.add_argument("--max-days", type=int, default=30, help="Maximum flow days rebuilt per repository per run")
    parser.add_argument("--max-requests", type=int, default=4500)
    parser.add_argument("--timeout-seconds", type=int, default=1500)
    parser.add_argument("--git-profile", choices=("auto", "never", "always"), default="auto")
    parser.add_argument("--measure-text", action="store_true", help="Measure bounded UTF-8 text stock and changes")
    parser.add_argument("--inspect-lfs", action="store_true", help="Inspect bounded pointer contents for declared LFS sizes")
    parser.add_argument("--inspect-content-kind", action="store_true", help="Request source binary/text metadata for stock blobs")
    parser.add_argument("--data-root", type=pathlib.Path, default=pathlib.Path(os.environ.get("OBSERVATORY_DATA_ROOT", "observations")))
    parser.add_argument("--state-root", type=pathlib.Path, default=os.environ.get("OBSERVATORY_STATE_ROOT"))
    parser.add_argument("--owner", default=os.environ.get("OBSERVATORY_OWNER", "ForestTiger-GH"))
    return parser.parse_args(argv)


def _bounded_int(value: Any, maximum: int) -> bool:
    return type(value) is int and 1 <= value <= maximum


def _uint(value: Any) -> bool:
    return type(value) is int and value >= 0


def _string(value: Any, maximum: int, *, empty: bool = False) -> bool:
    return (isinstance(value, str) and len(value) <= maximum and (empty or bool(value))
            and not any(ord(ch) < 32 or ord(ch) == 127 or 0xD800 <= ord(ch) <= 0xDFFF for ch in value))


def _stamp(value: Any) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("Source timestamp absent")
    instant = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError("Source timestamp requires timezone")
    return iso_z(instant)


def _source_limit(exc: Exception) -> str:
    if isinstance(exc, GitHubAPIError):
        return exc.code
    return "invalid_payload"


def _times(response: Any, fallback: str) -> tuple[str, str]:
    first = getattr(response, "observed_from", "") or fallback
    last = getattr(response, "observed_to", "") or fallback
    first, last = _stamp(first), _stamp(last)
    if first > last:
        raise ValueError("Reversed source acquisition")
    return first, last


def _provenance(first: str, last: str, basis: str, profile: str, status: str = "complete") -> dict:
    return {"observed_from": first, "observed_to": last, "observed_at": last,
            "observation_basis": basis, "metric_profile": profile, "status": status}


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


def _revision(key: str, repo_id: str, day: str, channel: str, nodes: list[dict]) -> str:
    members = sorted(node["oid"] for node in nodes)
    epoch = _signature(key, "observatory-membership-epoch-v2")[:16]
    return f"members-v2-{epoch}-{_signature(key, HISTORY_PROFILE, repo_id, day, channel, members)}"


def _revision_comparable(left: str, right: str) -> bool:
    pattern = r"members-v2-([0-9a-f]{16})-[0-9a-f]{64}"
    a, b = re.fullmatch(pattern, left), re.fullmatch(pattern, right)
    return bool(a and b and a[1] == b[1])


def list_owned_repositories(client: Any, owner: str) -> list[dict]:
    account = client.get("/user").data
    if not isinstance(account, dict) or str(account.get("login", "")).casefold() != owner.casefold():
        raise GitHubAPIError(None, "permission_denied")
    response = client.get_paginated("/user/repos", {"affiliation": "owner", "visibility": "all", "sort": "full_name", "direction": "asc", "per_page": 100})
    found = {}
    for item in response:
        if not isinstance(item, dict) or not isinstance(item.get("owner"), dict):
            raise ValueError("Invalid repository discovery")
        if str(item["owner"].get("login", "")).casefold() != owner.casefold():
            continue
        repoid = str(item.get("id", ""))
        name, slug = item.get("name"), item.get("full_name")
        if (not re.fullmatch(r"[1-9][0-9]*", repoid) or not isinstance(name, str)
                or not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in (".", "..")
                or not isinstance(slug, str) or slug.casefold() != f"{owner}/{name}".casefold()):
            raise ValueError("Invalid discovered repository")
        visibility = item.get("visibility")
        if visibility not in ("public", "private", "internal"):
            if type(item.get("private")) is not bool:
                raise ValueError("Unverified repository visibility")
            visibility = "private" if item["private"] else "public"
        if item.get("created_at"):
            _stamp(item["created_at"])
        repo = {**item, "id": repoid, "visibility": visibility}
        if repoid in found and found[repoid] != repo:
            raise ValueError("Conflicting discovered repository identity")
        found[repoid] = repo
    return sorted(found.values(), key=lambda repo: int(repo["id"]))


def _verify_repository_identity(data: Any, repo: dict) -> None:
    if (not isinstance(data, dict) or str(data.get("id")) != repo["id"]
            or not isinstance(data.get("full_name"), str) or data["full_name"].casefold() != repo["full_name"].casefold()):
        raise ValueError("Invalid metadata source identity")


def _metadata(data: Any, repo: dict) -> tuple[dict, str]:
    _verify_repository_identity(data, repo)
    fields = {}
    source_fields = {"size": "github_repository_size_kb", "stargazers_count": "stars",
                     "forks_count": "forks", "subscribers_count": "subscribers"}
    for source, target in source_fields.items():
        value = data.get(source)
        if value is not None and not _uint(value):
            raise ValueError("Invalid source count")
        fields[target] = value
    for name in ("archived", "fork"):
        value = data.get(name)
        if value is not None and type(value) is not bool:
            raise ValueError("Invalid source flag")
        fields[name] = value
    for name in ("created_at", "updated_at", "pushed_at"):
        value = data.get(name)
        fields[name] = _stamp(value) if value is not None else None
    if data.get("description") is not None:
        description = data["description"]
        if (not isinstance(description, str) or len(description) > 2048 or "\x00" in description
                or any(0xD800 <= ord(ch) <= 0xDFFF for ch in description)):
            raise ValueError("Invalid source description")
        fields["description"] = description
    visibility = data.get("visibility")
    if visibility not in ("public", "private", "internal"):
        raise ValueError("Unverified metadata visibility")
    fields.update(visibility=visibility, repository_name=repo["name"], repository_full_name=repo["full_name"])
    required = (*source_fields.values(), "archived", "fork", "created_at")
    return fields, "complete" if all(fields[name] is not None for name in required) else "partial"


def _traffic_counts(bucket: Any) -> tuple[int, int]:
    if not isinstance(bucket, dict):
        raise ValueError("Malformed traffic observation")
    count, uniques = bucket.get("count"), bucket.get("uniques")
    if not _uint(count) or not _uint(uniques) or uniques > count:
        raise ValueError("Invalid traffic counts")
    return count, uniques


def _traffic_buckets(payload: Any, family: str) -> dict[str, tuple[int, int]]:
    if not isinstance(payload, dict) or not isinstance(payload.get(family), list):
        raise ValueError("Malformed dated traffic response")
    buckets = {}
    for bucket in payload[family]:
        count, uniques = _traffic_counts(bucket)
        raw_timestamp = bucket.get("timestamp")
        if not isinstance(raw_timestamp, str):
            raise ValueError("Invalid traffic timestamp")
        instant = dt.datetime.fromisoformat(raw_timestamp.replace("Z", "+00:00"))
        midnight = dt.time(0, tzinfo=UTC)
        if instant.tzinfo is None or instant.astimezone(UTC).timetz() != midnight:
            raise ValueError("Misaligned traffic date")
        day = instant.astimezone(UTC).date().isoformat()
        if day in buckets:
            raise ValueError("Duplicate traffic bucket")
        buckets[day] = (count, uniques)
    return buckets


def _public_path(value: str, full_name: str) -> bool:
    if not value.startswith("/") or value.startswith("//"):
        return False
    try:
        parts = urllib.parse.urlsplit(value)
        decoded = urllib.parse.unquote(parts.path, errors="strict")
    except (ValueError, UnicodeError):
        return False
    prefix = "/" + full_name.casefold()
    return (not any((parts.scheme, parts.netloc, parts.query, parts.fragment))
            and _string(decoded, 2048) and "\\" not in decoded
            and all(part not in (".", "..") for part in decoded.split("/"))
            and (decoded.casefold() == prefix or decoded.casefold().startswith(prefix + "/")))


def _top_items(payload: Any, family: str, full_name: str) -> list[dict]:
    if not isinstance(payload, list) or len(payload) > 10:
        raise ValueError("Malformed top traffic response")
    name = "referrer" if family == "referrers" else "path"
    key = "referrer" if family == "referrers" else "traffic_path"
    rows, seen = [], set()
    for position, item in enumerate(payload, 1):
        count, uniques = _traffic_counts(item)
        value = item.get(name)
        if (not _string(value, 2048) or value in seen
                or (family == "paths" and not _public_path(value, full_name))):
            raise ValueError("Unadmitted navigation label")
        seen.add(value)
        fields = {key: value, "count": count, "uniques": uniques, "rank": position}
        if family == "paths" and item.get("title") is not None:
            if not _string(item["title"], 2048, empty=True):
                raise ValueError("Unadmitted navigation title")
            fields["traffic_title"] = item["title"]
        rows.append(fields)
    return rows


@contextmanager
def _fair_share(client: Any, remaining: int):
    if not isinstance(client, GitHubClient) or remaining <= 1:
        yield
        return
    deadline, limit = client.deadline, client.max_requests
    instant = time.monotonic()
    client.deadline = instant + max(0, deadline - instant) / remaining
    client.max_requests = min(limit, client.request_count + max(1, (limit - client.request_count) // remaining))
    try:
        yield
    finally:
        client.deadline, client.max_requests = deadline, limit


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


class DailyCandidate:
    """Mutable views of changed days, backed by the already accepted partitions."""

    def __init__(self, root: pathlib.Path):
        self.root = root
        self.loaded: dict[str, dict[tuple, dict]] = {}
        self.planning: dict[str, dict[tuple, dict]] = {}
        self.changed: set[str] = set()

    def rows(self, day: str) -> dict[tuple, dict]:
        if day not in self.loaded:
            self.loaded[day] = {daily.row_key(row): row for row in daily.read_day(self.root, day)}
        return self.loaded[day]

    def put(self, row: dict) -> None:
        day = row["date_utc"]
        rows = self.rows(day)
        key = daily.row_key(row)
        if rows.get(key) != row:
            rows[key] = row
            self.changed.add(day)

    def control(self, day: str, repo_id: str, family: str, channel: str = "") -> dict | None:
        key = daily.row_key(_control_row(day, repo_id, family, channel))
        if family in ("history", "flow") and day in self.planning and day not in self.loaded:
            return self.planning[day].get(key)
        return self.rows(day).get(key)

    def identity(self, day: str, repo_id: str) -> None:
        row = daily.blank_row("repository", repo_id, day)
        if daily.row_key(row) not in self.rows(day):
            self.put(row)

    def replace(self, day: str, repo_id: str, family: str, replacement: list[dict], channel: str = "") -> None:
        self.identity(day, repo_id)
        stored = self.rows(day)
        updated = daily.replace_family(stored.values(), repo_id, family, replacement, history_kind=channel)
        by_key = {daily.row_key(row): row for row in updated}
        if by_key != stored:
            self.loaded[day] = by_key
            self.changed.add(day)

    def target(self, day: str) -> dict | None:
        return self.rows(day).get(daily.row_key(daily.blank_row("day", "", day)))


def _control_row(day: str, repo_id: str, family: str, channel: str = "", **fields: Any) -> dict:
    if family in TRAFFIC_FAMILIES:
        fields["family"] = family
    if channel:
        fields["history_kind"] = channel
    return daily.blank_row(FAMILY_CONTROL[family], repo_id, day, **fields)


def _read_planning(candidate: DailyCandidate, published: list[str], first: str, last: str, *, normal: bool, scope_revision: str):
    previous: dict[str, dict] = {}
    found_cohort = False
    known_days: dict[str, set[str]] = defaultdict(set)
    for day in reversed(published):
        if day > last or (not normal and day < first):
            continue
        if day in candidate.loaded:
            rows = list(candidate.loaded[day].values())
        else:
            rows = daily.read_planning_rows(candidate.root, day)
            candidate.planning[day] = {daily.row_key(row): row for row in rows if row["record_type"] in ("history", "flow_total")}
        for row in rows:
            if (row["record_type"] == "legacy_activity"
                    or row["record_type"] == "history" and row["status"] == "complete" and row["commits"] != ""
                    or row["record_type"] == "flow_total" and row["status"] in ("complete", "partial")):
                known_days[row["repository_id"]].add(day)
        if normal and not found_cohort and day < last and any(
            row["record_type"] == "day" and row["status"] == "complete" and row["source_revision"] == scope_revision
            for row in rows
        ):
            previous = {row["repository_id"]: row for row in rows
                        if row["record_type"] == "repository" and row["present_on_scan"] == "true"}
            found_cohort = True
    return previous, known_days


def _cohort_days(first: dt.date, last: dt.date) -> list[str]:
    return [(first + dt.timedelta(days=step)).isoformat() for step in range((last - first).days + 1)]


def _complete_profile(row: dict | None, revision: str) -> bool:
    return bool(row and row["status"] == "complete" and row["currency"] == "current" and row["source_revision"] == revision)


def _flow_progress(rows: list[dict]) -> dict[tuple, int]:
    return {daily.row_key(row): int(row["measured"]) for row in rows
            if row["record_type"] == "coverage" and row["measured"] != ""}



def _explicit_profile_change(row: dict, git_profile: str, measure_text: bool, normal: bool) -> bool:
    if normal:
        return False
    existing = row["metric_profile"]
    if git_profile == "always" and not existing.startswith(materials.GIT_PROFILE):
        return True
    if git_profile == "never" and not existing.startswith(materials.API_PROFILE):
        return True
    return measure_text and "+utf8-difflib-v1" not in existing


def _last_flow_attempt(rows: dict[tuple, dict], repoid: str, channel: str, prior: dict | None) -> str:
    runids = {row["run_id"] for row in rows.values() if row["record_type"] == "collection_issue"
              and row["repository_id"] == repoid and row["family"] == "flow" and row["history_kind"] == channel}
    recorded = [rows.get(("collection_run", runid), {}).get("finished_at", "") for runid in runids]
    return max([prior["observed_at"] if prior else "", *recorded])


def run_collection(mode: str, args: Any, client: Any = None, instant: dt.datetime | None = None) -> int:
    if mode not in ("collect", "backfill"):
        raise ValueError("Invalid collection mode")
    instant = instant or utc_now()
    if instant.tzinfo is None:
        raise ValueError("Run time requires timezone")
    started = iso_z(instant)
    latest = latest_closed_utc_date(instant)
    normal = mode == "collect"
    first_input, last_input = getattr(args, "start", None), getattr(args, "end", None)
    if normal:
        if first_input is not None or last_input is not None:
            raise ValueError("Daily collection targets the latest closed date")
        first_date = last_date = latest
    else:
        first_date, last_date = _date(first_input), _date(last_input)
        if first_date > last_date or last_date > latest or (last_date - first_date).days >= MAX_BACKFILL_DAYS:
            raise ValueError("Invalid closed UTC backfill range")
    first, target = first_date.isoformat(), last_date.isoformat()
    recovery_first = (latest - dt.timedelta(days=RECOVERY_DAYS - 1)).isoformat()
    if normal:
        traffic_first = recovery_first
    else:
        traffic_first = max(first, recovery_first)
    maxdays = getattr(args, "max_days", 30)
    requests = getattr(args, "max_requests", 4500)
    timeout = getattr(args, "timeout_seconds", 1500)
    git_profile = getattr(args, "git_profile", "auto")
    if not (_bounded_int(maxdays, MAX_BACKFILL_DAYS) and _bounded_int(requests, 5000) and _bounded_int(timeout, 6300)
            and git_profile in ("auto", "never", "always")):
        raise ValueError("Invalid collection budget or Git profile")
    root = pathlib.Path(args.data_root)
    state_value = getattr(args, "state_root", None)
    state_root = pathlib.Path(state_value).resolve() if state_value else None
    if state_root is not None:
        if state_root.is_relative_to(root.resolve()) or root.resolve().is_relative_to(state_root):
            raise ValueError("Protected state must be separate from observations")
        state_root.mkdir(parents=True, mode=0o700, exist_ok=True)
        (state_root / "publication.json").unlink(missing_ok=True)
    owner = getattr(args, "owner", "ForestTiger-GH")
    if not isinstance(owner, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", owner):
        raise ValueError("Invalid source owner")
    runid = _run_identity()
    base_commit = capture_base() if state_root is not None else ""
    clock_deadline = time.monotonic() + timeout
    auth = os.environ.get("OBSERVATORY_TOKEN", "")
    client = client or GitHubClient(auth, max_requests=requests, deadline=clock_deadline)
    credential = str(getattr(client, "token", "") or auth)
    if not credential:
        raise ValueError("A source credential is required")
    revision_key = os.environ.get("OBSERVATORY_REVISION_KEY") or credential
    scope_revision = "scope-v1-" + _signature(credential, owner.casefold(), "authenticated-owner-all-visible")
    overrides = state_root / "classification-overrides.json" if state_root else None
    classifier = load_rules(overrides_path=overrides if overrides and overrides.exists() else None)
    published = daily.list_days(root)
    published_set = set(published)
    observations = DailyCandidate(root)
    observations.target(target)
    errors: set[str] = set()
    outside_automatic_recovery: set[str] = set()

    def observed_now() -> str:
        return iso_z(max(instant, utc_now()))

    def note(day: str, repoid: str, family: str, code: str, channel: str = "") -> None:
        if repoid:
            observations.identity(day, repoid)
        fields = {"run_id": runid, "family": family, "limitation_code": code}
        if channel:
            fields["history_kind"] = channel
        observations.put(daily.blank_row("collection_issue", repoid, day, **fields))

    def fail(day: str, repoid: str, family: str, code: str, *, channel: str = "") -> None:
        errors.add(repoid)
        prior = observations.control(day, repoid, family, channel)
        if prior is None:
            observations.replace(day, repoid, family, [_control_row(day, repoid, family, channel,
                                 status="unavailable", limitation_code=code)], channel)
        elif prior["status"] == "unavailable" and prior["limitation_code"] == code:
            return
        else:
            note(day, repoid, family, code, channel)

    def finish(outcome: int, repositories: list[dict] | None = None) -> int:
        outcome_name = {0: "complete", 1: "degraded", 3: "source_unavailable"}[outcome]
        finished = observed_now()
        for day in sorted(observations.changed | {target}):
            if observations.target(day) is None:
                observations.put(daily.blank_row("day", "", day, status="not_observed", observation_basis="historical_recovery"))
            fields = {"run_id": runid, "mode": mode, "attempt_role": "target" if day == target else "repair",
                      "outcome": outcome_name, "started_at": started, "finished_at": finished}
            if not normal:
                fields.update(scope_start_utc=first, scope_end_utc=target)
            if repositories is not None and day == target:
                fields.update(repositories_seen=len(repositories), repositories_succeeded=len(repositories) - len(errors),
                              repositories_with_errors=len(errors))
            attempt = daily.blank_row("collection_run", "", day, **fields)
            if daily.row_key(attempt) not in observations.rows(day):
                observations.put(attempt)
        changed = sorted(observations.changed)
        for day in changed:
            daily.validate_day(observations.rows(day).values(), day)
        for day in changed:
            daily.write_day(root, day, observations.rows(day).values())
        if state_root is not None:
            write_manifest(root, state_root, publication_id=runid, run_id=runid, mode=mode,
                           outcome=outcome, changed_days=changed, base_commit=base_commit,
                           start_date=first, end_date=target)
        print(f"collection outcome={outcome_name} target={target} changed_days={len(changed)} "
              f"requests={getattr(client, 'request_count', 0)} older_event_dates_outside_recovery={len(outside_automatic_recovery)}")
        return outcome

    existing_attempt = next((row for row in observations.rows(target).values()
                             if row["record_type"] == "collection_run" and row["run_id"] == runid), None)
    if existing_attempt is not None:
        if existing_attempt["mode"] != mode or not normal and (
            existing_attempt["scope_start_utc"] != first or existing_attempt["scope_end_utc"] != target
        ):
            raise ValueError("Attempt identity already binds a different scope")
        outcome = {"complete": 0, "degraded": 1, "source_unavailable": 3}.get(existing_attempt["outcome"])
        if outcome is None:
            raise ValueError("Attempt identity already binds a legacy outcome")
        return finish(outcome)

    try:
        repos = list_owned_repositories(client, owner)
    except (GitHubAPIError, ValueError) as exc:
        reason = _source_limit(exc)
        prior = observations.target(target)
        if prior is None or prior["status"] != "complete":
            stamp = observed_now()
            observations.put(daily.blank_row("day", "", target, limitation_code=reason,
                             **_provenance(started, stamp, "credential_visible_scan", "github-rest-discovery-v2", "unavailable")))
        note(target, "", "discovery", reason)
        return finish(3)

    previous, known_days = _read_planning(observations, published, first, target, normal=normal, scope_revision=scope_revision)
    discovery_stamp = observed_now()
    prior = observations.target(target)
    if normal and (prior is None or prior["status"] != "complete"):
        provenance = _provenance(started, discovery_stamp, "credential_visible_scan", "github-rest-discovery-v2")
        observations.put(daily.blank_row("day", "", target, repositories_seen=len(repos), source_revision=scope_revision, **provenance))
        present = {repo["id"] for repo in repos}
        for repo in repos:
            fields = {"repository_name": repo["name"], "repository_full_name": repo["full_name"],
                      "visibility": repo["visibility"], "present_on_scan": True}
            for field in ("archived", "fork"):
                if type(repo.get(field)) is bool:
                    fields[field] = repo[field]
            observations.put(daily.blank_row("repository", repo["id"], target, **fields, **provenance))
        for repoid in previous:
            if repoid not in present:
                observations.put(daily.blank_row("repository", repoid, target, present_on_scan=False,
                                 limitation_code="absent_from_accessible_scan", **provenance))

    if normal:
        for index, repo in enumerate(repos):
            repoid = repo["id"]
            prior = observations.control(target, repoid, "metadata")
            if prior and prior["status"] == "complete":
                continue
            try:
                with _fair_share(client, len(repos) - index):
                    response = client.get(f"/repos/{repo['full_name']}")
                fields, status = _metadata(response.data, repo)
                repo["visibility"] = fields["visibility"]
                start, end = _times(response, observed_now())
                fields.update(_provenance(start, end, "observed_after_close", "github-rest-repository-v2", status))
                if status != "complete":
                    fields["limitation_code"] = "metadata_fields_missing"
                    errors.add(repoid)
                observations.replace(target, repoid, "metadata", [_control_row(target, repoid, "metadata", **fields)])
            except (GitHubAPIError, ValueError) as exc:
                fail(target, repoid, "metadata", _source_limit(exc))

    if traffic_first <= target:
        for index, repo in enumerate(repos):
            repoid = repo["id"]
            for family in ("views", "clones"):
                try:
                    with _fair_share(client, len(repos) - index):
                        response = client.get(f"/repos/{repo['full_name']}/traffic/{family}", {"per": "day"})
                    buckets = _traffic_buckets(response.data, family)
                    start, end = _times(response, observed_now())
                    provenance = _provenance(start, end, "github_traffic_utc_bucket", "github-traffic-daily-v2")
                    for day, (count, uniques) in sorted(buckets.items()):
                        if not traffic_first <= day <= target:
                            continue
                        prior = observations.control(day, repoid, family)
                        if (prior and prior["status"] == "complete" and prior["observed_at"]
                                and dt.datetime.fromisoformat(prior["observed_at"]) >= dt.datetime.fromisoformat(end)):
                            continue
                        row = _control_row(day, repoid, family, count=count, uniques=uniques, **provenance)
                        observations.replace(day, repoid, family, [row])
                    if target not in buckets and observations.control(target, repoid, family) is None:
                        missed = {**provenance, "status": "not_observed", "limitation_code": "source_bucket_absent"}
                        observations.replace(target, repoid, family, [_control_row(target, repoid, family, **missed)])
                except (GitHubAPIError, ValueError) as exc:
                    fail(target, repoid, family, _source_limit(exc))

    heads = {}
    for index, repo in enumerate(repos):
        repoid = repo["id"]
        try:
            with _fair_share(client, len(repos) - index):
                heads[repoid] = history.resolve_head(client, repo)
        except (GitHubAPIError, ValueError) as exc:
            reason = _source_limit(exc)
            fail(target, repoid, "history", reason)
            if normal:
                prior = observations.control(target, repoid, "stock")
                if prior is None or prior["status"] != "complete":
                    fail(target, repoid, "stock", reason)

    measure_text = bool(getattr(args, "measure_text", False))
    inspect_lfs = bool(getattr(args, "inspect_lfs", False))
    inspect_content_kind = bool(getattr(args, "inspect_content_kind", False))
    contexts = {repo["id"]: {"tree_cache": {}, "classifier": classifier, "run_id": runid, "deadline": clock_deadline,
                             "measure_text": measure_text, "inspect_lfs": inspect_lfs, "inspect_content_kind": inspect_content_kind,
                             "git_profile": git_profile} for repo in repos}

    if normal:
        for index, repo in enumerate(repos):
            repoid = repo["id"]
            prior = observations.control(target, repoid, "languages")
            if not prior or prior["status"] != "complete":
                try:
                    with _fair_share(client, len(repos) - index):
                        response = client.get(f"/repos/{repo['full_name']}/languages")
                    if not isinstance(response.data, dict) or any(
                        not _string(language, 100) or not _uint(size) for language, size in response.data.items()
                    ):
                        raise ValueError("Malformed languages response")
                    start, end = _times(response, observed_now())
                    provenance = _provenance(start, end, "observed_after_close", "github-linguist-source-v2")
                    rows = [_control_row(target, repoid, "languages", returned_count=len(response.data), **provenance)]
                    rows.extend(daily.blank_row("github_language", repoid, target, language=language, github_language_bytes=size)
                                for language, size in response.data.items())
                    observations.replace(target, repoid, "languages", rows)
                except (GitHubAPIError, ValueError) as exc:
                    fail(target, repoid, "languages", _source_limit(exc))
            rolling_candidates = {}
            for family in ("referrers", "paths"):
                prior = observations.control(target, repoid, family)
                if prior and prior["status"] == "complete":
                    continue
                if repo["visibility"] != "public":
                    row = _control_row(target, repoid, family, status="not_applicable", limitation_code="private_navigation_suppressed",
                                       visibility=repo["visibility"], observation_basis="public_only_policy")
                    observations.replace(target, repoid, family, [row])
                    continue
                try:
                    with _fair_share(client, len(repos) - index):
                        response = client.get(f"/repos/{repo['full_name']}/traffic/popular/{family}")
                    items = _top_items(response.data, family, repo["full_name"])
                    start, end = _times(response, observed_now())
                except (GitHubAPIError, ValueError) as exc:
                    fail(target, repoid, family, _source_limit(exc))
                    continue
                provenance = _provenance(start, end, "github_rolling_top", "github-traffic-rolling-v2")
                rows = [_control_row(target, repoid, family, visibility="public", returned_count=len(items), top_n_limit=10,
                                     repository_name=repo["name"], repository_full_name=repo["full_name"],
                                     window_basis="source_rolling_window", **provenance)]
                detail_type = "traffic_referrer" if family == "referrers" else "traffic_path"
                rows.extend(daily.blank_row(detail_type, repoid, target, **item) for item in items)
                rolling_candidates[family] = rows
            if rolling_candidates:
                try:
                    with _fair_share(client, len(repos) - index):
                        verification = client.get(f"/repos/{repo['full_name']}")
                    _verify_repository_identity(verification.data, repo)
                except (GitHubAPIError, ValueError):
                    for family in rolling_candidates:
                        fail(target, repoid, family, "public_visibility_unverified")
                else:
                    for family, rows in rolling_candidates.items():
                        if verification.data.get("visibility") == "public":
                            observations.replace(target, repoid, family, rows)
                        else:
                            fail(target, repoid, family, "public_visibility_unverified")

        for index, repo in enumerate(repos):
            repoid = repo["id"]
            head = heads.get(repoid)
            prior = observations.control(target, repoid, "stock")
            if head is None or (prior and prior["status"] == "complete"):
                continue
            context = {**contexts[repoid], "date_utc": target, "head_oid": head.head_oid,
                       "head_tree_oid": head.tree_oid, "head_observed_from": head.observed_from}
            try:
                with _fair_share(client, len(repos) - index):
                    fields, details = materials.collect_stock(client, repo, head.head_oid, context)
            except GitHubAPIError as exc:
                fail(target, repoid, "stock", _source_limit(exc))
                continue
            fields["canonical_commits_observed"] = head.total_commits
            if fields.get("stock_status") != "complete" or (measure_text and fields.get("stock_text_status") == "partial") or (inspect_lfs and fields.get("lfs_status") == "partial"):
                fields["stock_status"] = "partial"
                errors.add(repoid)
            rows = daily.material_rows(target, repoid, "stock", fields, details)
            rows.append(daily.blank_row("coverage", repoid, target, family="stock", coverage_kind="stock_head_commits",
                                        status="complete", expected=head.total_commits, measured=head.total_commits, unknown=0))
            observations.replace(target, repoid, "stock", rows)

    grouped_by_repo = {}
    deferred = []
    for index, repo in enumerate(repos):
        repoid = repo["id"]
        head = heads.get(repoid)
        if head is None:
            continue
        try:
            with _fair_share(client, len(repos) - index + 1):
                nodes = history.list_commits(client, repo, head.head_oid, expected_total=head.total_commits)
        except GitHubAPIError as exc:
            if exc.code in ("deadline_exhausted", "budget_exhausted"):
                deferred.append(repo)
            else:
                fail(target, repoid, "history", exc.code)
        else:
            grouped_by_repo[repoid] = (history.group_commits(nodes, last_date), observed_now())
    for index, repo in enumerate(deferred):
        repoid, head = repo["id"], heads[repo["id"]]
        try:
            with _fair_share(client, len(deferred) - index + 1):
                nodes = history.list_commits(client, repo, head.head_oid, expected_total=head.total_commits)
        except GitHubAPIError as exc:
            fail(target, repoid, "history", exc.code)
        else:
            grouped_by_repo[repoid] = (history.group_commits(nodes, last_date), observed_now())

    flow_jobs = []
    for repo in repos:
        repoid = repo["id"]
        if repoid not in grouped_by_repo:
            continue
        head = heads[repoid]
        grouped, census_end = grouped_by_repo[repoid]
        created = _stamp(repo["created_at"])[:10] if repo.get("created_at") else ""
        if normal:
            recent = set(_cohort_days(_date(recovery_first), last_date))
            dates = known_days[repoid] | recent | (grouped.keys() & published_set)
            outside_automatic_recovery.update(grouped.keys() - dates)
        else:
            dates = set(_cohort_days(first_date, last_date))
        provenance = _provenance(head.observed_from or started, census_end, "canonical_committer_day", HISTORY_PROFILE)
        for day in sorted(day for day in dates if day <= target):
            nodes = grouped.get(day, [])
            if not nodes and day not in known_days[repoid] and (not created or day < created):
                if normal and day == target:
                    status = "not_applicable" if created else "not_observed"
                    reason = "outside_repository_lifetime" if created else "repository_lifetime_unknown"
                    if observations.control(day, repoid, "history") is None:
                        observations.replace(day, repoid, "history", [_control_row(day, repoid, "history", status=status, limitation_code=reason)])
                continue
            revision = _revision(revision_key, repoid, day, "all", nodes)
            previous_history = observations.control(day, repoid, "history")
            if not _complete_profile(previous_history, revision):
                counts = history.history_fields(nodes)
                fields = {name: counts[name] for name in ("commits", "non_merge_commits", "merge_commits")}
                observations.replace(day, repoid, "history", [_control_row(day, repoid, "history", currency="current",
                                     source_revision=revision, **fields, **provenance)])
            for channel in CHANNELS:
                channel_nodes = [node for node in nodes if (node["parent_count"] > 1) == (channel == "merge_first_parent")]
                channel_revision = _revision(revision_key, repoid, day, channel, channel_nodes)
                prior = observations.control(day, repoid, "flow", channel)
                if _complete_profile(prior, channel_revision):
                    if prior["basis_revision"] != revision:
                        observations.put({**prior, "basis_revision": revision})
                    if not _explicit_profile_change(prior, git_profile, measure_text, normal):
                        continue
                pending_state = prior is None or (prior["source_revision"] != channel_revision and (
                    _revision_comparable(prior["source_revision"], channel_revision) or prior["status"] in ("not_observed", "unavailable")
                ))
                if not channel_nodes:
                    priority = 0
                else:
                    priority = 1 if day == target else 2 if day >= recovery_first else 3
                if pending_state and channel_nodes:
                    pending = _control_row(day, repoid, "flow", channel, status="not_observed", currency="current",
                                           source_revision=channel_revision, basis_revision=revision, limitation_code="pending_replay",
                                           observation_basis="canonical_committer_day")
                    observations.replace(day, repoid, "flow", [pending], channel)
                elif prior and prior["source_revision"] == channel_revision and prior["currency"] == "current" and prior["basis_revision"] != revision:
                    observations.put({**prior, "basis_revision": revision})
                elif prior and prior["source_revision"] != channel_revision and not pending_state and prior["currency"] == "current":
                    # Key rollover does not establish a graph change. Keep the old facts with their original method.
                    stored = daily.family_rows(observations.rows(day).values(), repoid, "flow", history_kind=channel)
                    observations.replace(day, repoid, "flow", [{**row, "currency": "unknown"} if row["record_type"] == "flow_total" else row
                                         for row in stored], channel)
                last_attempt = _last_flow_attempt(observations.rows(day), repoid, channel, prior)
                flow_jobs.append((priority, last_attempt, day, int(repoid), channel, repo, channel_nodes, channel_revision))

    budgets: dict[str, set[str]] = defaultdict(set)
    native = NativeWork(credential, clock_deadline)
    try:
        ordered_jobs = sorted(flow_jobs, key=lambda job: job[:5])
        runnable_remaining: dict[int, int] = defaultdict(int)
        for job in ordered_jobs:
            runnable_remaining[job[0]] += bool(job[6])
        for priority, _, day, _, channel, repo, nodes, revision in ordered_jobs:
            repoid = repo["id"]
            remaining = runnable_remaining[priority]
            if nodes:
                runnable_remaining[priority] -= 1
            if nodes and ((day not in budgets[repoid] and len(budgets[repoid]) >= maxdays) or time.monotonic() >= clock_deadline):
                errors.add(repoid)
                continue
            if nodes:
                budgets[repoid].add(day)
            head = heads[repoid]
            context = {**contexts[repoid], "date_utc": day, "head_oid": head.head_oid, "head_tree_oid": head.tree_oid,
                       "history_kind": channel, "source_revision": revision, "history_complete": True,
                       "native_factory": native, "native_env": native.env}
            try:
                with _fair_share(client, max(1, remaining) if priority == 1 else 1):
                    if nodes:
                        context["deadline"] = min(clock_deadline, getattr(client, "deadline", clock_deadline))
                    context["max_native_seconds"] = min(120, max(0.1, context["deadline"] - time.monotonic()))
                    fields, details = materials.collect_flow(client, repo, nodes, context)
            except (GitHubAPIError, RuntimeError, subprocess.TimeoutExpired) as exc:
                code = exc.code if isinstance(exc, GitHubAPIError) else "native_unavailable"
                fail(day, repoid, "flow", code, channel=channel)
                continue
            rows = daily.material_rows(day, repoid, "flow", fields, details)
            basis_revision = observations.control(day, repoid, "history")["source_revision"]
            projected = [{**row, "source_revision": revision, "basis_revision": basis_revision, "currency": "current"}
                         if row["record_type"] == "flow_total" else row for row in rows if row["history_kind"] == channel]
            replacement = next(row for row in projected if row["record_type"] == "flow_total")
            if replacement["status"] != "complete":
                errors.add(repoid)
                prior = observations.control(day, repoid, "flow", channel)
                if prior and prior["status"] in ("complete", "partial"):
                    old_rows = daily.family_rows(observations.rows(day).values(), repoid, "flow", history_kind=channel)
                    old_progress, new_progress = _flow_progress(old_rows), _flow_progress(projected)
                    if (prior["status"] == "complete" or prior["source_revision"] != revision
                            or prior["metric_profile"] != replacement["metric_profile"]
                            or any(new_progress.get(key, -1) < value for key, value in old_progress.items())):
                        note(day, repoid, "flow", replacement["limitation_code"] or "incomplete_measurement", channel)
                        continue
            observations.replace(day, repoid, "flow", projected, channel)
    finally:
        native.close()
    return finish(1 if errors else 0, repos)


def collect(mode: str) -> int:
    try:
        return run_collection(mode, arguments(mode))
    except (ValueError, OSError, GitHubAPIError, RuntimeError):
        print("collection_configuration_or_validation_failed", file=sys.stderr)
        return 2
