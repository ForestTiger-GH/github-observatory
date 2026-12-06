"""Validate and normalize independent GitHub source responses."""
from __future__ import annotations

import datetime as dt
import re
from typing import Any

import daily
from github_api import GitHubAPIError

UTC = dt.timezone.utc


def unsigned_integer(value: Any) -> bool:
    return type(value) is int and value >= 0


def _string(value: Any, maximum: int, *, empty: bool = False) -> bool:
    return (isinstance(value, str) and len(value) <= maximum and (empty or bool(value))
            and not any(ord(ch) < 32 or ord(ch) == 127 or 0xD800 <= ord(ch) <= 0xDFFF for ch in value))


def canonical_clock(value: Any) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("Source timestamp absent")
    instant = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError("Source timestamp requires timezone")
    return instant.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def source_limit(exc: Exception) -> str:
    return exc.code if isinstance(exc, GitHubAPIError) else "invalid_payload"


def received_at(response: Any, fallback: str) -> str:
    end = canonical_clock(getattr(response, "observed_to", "") or fallback)
    start = canonical_clock(getattr(response, "observed_from", "") or end)
    if start > end:
        raise ValueError("Reversed source acquisition")
    return end


def list_owned_repositories(client: Any, owner: str, *, public_only: bool = False) -> tuple[str, list[dict]]:
    if not re.fullmatch(r"[A-Za-z0-9-]+", owner):
        raise ValueError("Invalid repository owner")
    account = client.get(f"/users/{owner}" if public_only else "/user").data
    if (not isinstance(account, dict) or str(account.get("login", "")).casefold() != owner.casefold()
            or not re.fullmatch(r"[1-9][0-9]*", str(account.get("id", "")))):
        raise GitHubAPIError(None, "permission_denied")
    actor = str(account["id"])
    parameters = {"sort": "full_name", "direction": "asc", "per_page": 100}
    if public_only:
        response = client.get_paginated(f"/users/{owner}/repos", {**parameters, "type": "owner"})
    else:
        response = client.get_paginated("/user/repos", {**parameters, "affiliation": "owner", "visibility": "all"})
    found = {}
    for item in response:
        if not isinstance(item, dict) or not isinstance(item.get("owner"), dict):
            raise ValueError("Invalid repository discovery")
        if str(item["owner"].get("login", "")).casefold() != owner.casefold():
            continue
        if str(item["owner"].get("id")) != actor:
            raise ValueError("Conflicting repository owner identity")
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
        if public_only and (visibility != "public" or item.get("private") is not False):
            raise ValueError("Public discovery returned an unverified public repository")
        if item.get("created_at"):
            canonical_clock(item["created_at"])
        repo = {**item, "id": repoid, "visibility": visibility}
        if repoid in found:
            raise ValueError("Repeated discovered repository identity")
        found[repoid] = repo
    return actor, sorted(found.values(), key=lambda repo: int(repo["id"]))


def verify_repository_identity(data: Any, repo: dict) -> None:
    if (not isinstance(data, dict) or str(data.get("id")) != repo["id"]
            or not isinstance(data.get("full_name"), str) or data["full_name"].casefold() != repo["full_name"].casefold()):
        raise ValueError("Invalid metadata source identity")


def repository_metadata(data: Any, repo: dict) -> tuple[dict, str]:
    verify_repository_identity(data, repo)
    fields = {}
    source_fields = {"size": "github_repository_size_kb", "stargazers_count": "stars",
                     "forks_count": "forks", "subscribers_count": "subscribers"}
    for source, target in source_fields.items():
        value = data.get(source)
        if value is not None and not unsigned_integer(value):
            raise ValueError("Invalid source count")
        fields[target] = value
    for name in ("archived", "fork"):
        value = data.get(name)
        if value is not None and type(value) is not bool:
            raise ValueError("Invalid source flag")
        fields[name] = value
    created = data.get("created_at")
    fields["created_at"] = canonical_clock(created) if created is not None else None
    pushed = data.get("pushed_at")
    try:
        fields["github_pushed_at"] = canonical_clock(pushed) if pushed is not None else None
    except ValueError:
        fields["github_pushed_at"] = None
    if data.get("description") is not None:
        description = data["description"]
        if (not isinstance(description, str) or len(description) > 2048 or "\x00" in description
                or any(0xD800 <= ord(ch) <= 0xDFFF for ch in description)):
            raise ValueError("Invalid source description")
        fields["description"] = description
    visibility = data.get("visibility")
    if visibility not in ("public", "private", "internal"):
        raise ValueError("Unverified metadata visibility")
    fields.update(visibility=visibility, repository=repo["full_name"])
    required = (*source_fields.values(), "archived", "fork", "created_at")
    return fields, "complete" if all(fields[name] is not None for name in required) else "partial"


def _traffic_counts(bucket: Any) -> tuple[int, int]:
    if not isinstance(bucket, dict):
        raise ValueError("Malformed traffic observation")
    count, uniques = bucket.get("count"), bucket.get("uniques")
    if not unsigned_integer(count) or not unsigned_integer(uniques) or uniques > count:
        raise ValueError("Invalid traffic counts")
    return count, uniques


def traffic_bucket(payload: Any, family: str, target: str) -> tuple[int, int] | None:
    """Read the target day from the provider window."""
    if not isinstance(payload, dict) or not isinstance(payload.get(family), list):
        raise ValueError("Malformed dated traffic response")
    numbers = None
    for bucket in payload[family]:
        if not isinstance(bucket, dict):
            raise ValueError("Malformed traffic observation")
        raw_timestamp = bucket.get("timestamp")
        if not isinstance(raw_timestamp, str):
            raise ValueError("Invalid traffic timestamp")
        instant = dt.datetime.fromisoformat(raw_timestamp.replace("Z", "+00:00"))
        if instant.tzinfo is None:
            raise ValueError("Traffic timestamp requires timezone")
        instant = instant.astimezone(UTC)
        if instant.date().isoformat() != target:
            continue
        if instant.time() != dt.time(0):
            raise ValueError("Misaligned traffic date")
        if numbers is not None:
            raise ValueError("Duplicate traffic bucket")
        numbers = _traffic_counts(bucket)
    return numbers


def top_items(payload: Any, family: str, full_name: str) -> list[tuple[str, int, int]]:
    if not isinstance(payload, list) or len(payload) > 10:
        raise ValueError("Malformed top traffic response")
    name = "referrer" if family == "referrers" else "path"
    rows, seen = [], set()
    for item in payload:
        count, uniques = _traffic_counts(item)
        value = item.get(name)
        if not _string(value, 2048) or value in seen:
            raise ValueError("Unadmitted navigation label")
        if family == "paths" and not daily.safe_traffic_path(value, full_name):
            raise ValueError("Unadmitted navigation path")
        if family == "referrers" and not daily.safe_referrer_label(value):
            raise ValueError("Unadmitted referral label")
        seen.add(value)
        rows.append((value, count, uniques))
    return rows
