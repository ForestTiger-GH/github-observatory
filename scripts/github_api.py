"""Bounded, dependency-free GitHub transport with safe public error codes."""
from __future__ import annotations

import datetime as dt
import email.utils
import json
import math
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from dataclasses import dataclass, replace
from typing import Any, Callable

DEFAULT_API_VERSION = "2026-03-10"
REST_ROOT = "https://api.github.com"
GRAPHQL_URL = f"{REST_ROOT}/graphql"
UTC = dt.timezone.utc


def _timestamp() -> str:
    return dt.datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


class GitHubAPIError(RuntimeError):
    """Only a bounded error code is printable; source URLs and bodies are discarded."""

    def __init__(self, status: int | None, code: str, url: str = "", headers: dict[str, str] | None = None):
        safe = code if code in {
            "permission_denied", "not_found", "rate_limited", "server_error",
            "transport_error", "invalid_payload", "graphql_error", "budget_exhausted",
            "deadline_exhausted", "pagination_stalled", "unsafe_url", "response_too_large",
            "unexpected_status", "graphql_unavailable", "history_incomplete",
        } else "invalid_payload"
        self.status = status
        self.code = safe
        self.message = safe
        self.headers = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
        super().__init__(f"github_{safe}" + (f"_http_{status}" if status else ""))


@dataclass
class GitHubResponse:
    data: Any
    headers: dict[str, str]
    status: int
    observed_from: str = ""
    observed_to: str = ""


def next_link(headers: dict[str, str]) -> str | None:
    """Read an RFC-style Link header without splitting URL query-string commas."""
    value = headers.get("link", headers.get("Link", ""))
    for match in re.finditer(r"<([^>]+)>\s*([^<]*)", value):
        attributes = match.group(2).rstrip(", ")
        rel = re.search(r'(?:^|;)\s*rel\s*=\s*(?:"([^"]*)"|([^;\s,]+))', attributes)
        if rel and "next" in (rel.group(1) or rel.group(2)).split():
            return match.group(1)
    return None


class _GitHubRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        try:
            parsed = urllib.parse.urlsplit(new_url)
            valid = parsed.scheme == "https" and parsed.hostname == "api.github.com" and not parsed.username and not parsed.password and parsed.port in (None, 443)
        except ValueError:
            valid = False
        if not valid:
            raise GitHubAPIError(None, "unsafe_url")
        return super().redirect_request(request, fp, code, message, headers, new_url)


class GitHubClient:
    """Small stdlib-only client. Budgets cover retries as well as successful calls."""

    def __init__(
        self, token: str, api_version: str = DEFAULT_API_VERSION,
        user_agent: str = "github-observatory", *, max_requests: int = 5000,
        deadline_seconds: float = 12600, deadline: float | None = None, max_retries: int = 3,
        timeout: float = 60, max_response_bytes: int = 16 * 1024 * 1024, public_only: bool = False,
        opener: Callable[..., Any] | None = None,
        sleep: Callable[[float], None] = time.sleep,
        monotonic: Callable[[], float] = time.monotonic,
        clock: Callable[[], float] = time.time,
    ):
        if not token and not public_only:
            raise ValueError("A GitHub token is required")
        if max_requests < 1 or deadline_seconds <= 0 or max_retries < 0 or timeout <= 0 or max_response_bytes < 1:
            raise ValueError("Invalid request budget")
        self.token, self.api_version, self.user_agent = "" if public_only else token, api_version, user_agent
        self.max_requests, self.max_retries = max_requests, max_retries
        self.timeout, self.max_response_bytes = timeout, max_response_bytes
        self._opener, self._sleep = opener or urllib.request.build_opener(_GitHubRedirectHandler()).open, sleep
        self._monotonic, self._clock = monotonic, clock
        self.deadline = deadline if deadline is not None else monotonic() + deadline_seconds
        self.request_count = 0
        self.requests_by_resource: Counter[str] = Counter()
        self._blocked_until: dict[str, float] = {}
        self.last_response: GitHubResponse | None = None

    def _headers(self, graphql: bool = False) -> dict[str, str]:
        headers = {
            "Accept": "application/json" if graphql else "application/vnd.github+json",
            "X-GitHub-Api-Version": self.api_version,
            "User-Agent": self.user_agent,
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _url(self, path: str) -> str:
        url = path if path.startswith(("http://", "https://")) else f"{REST_ROOT}{path}"
        try:
            parts = urllib.parse.urlsplit(url)
            valid = parts.scheme == "https" and parts.hostname == "api.github.com" and not parts.username and not parts.password and parts.port in (None, 443)
        except ValueError:
            valid = False
        if not valid:
            raise GitHubAPIError(None, "unsafe_url")
        return url

    def _budget(self) -> None:
        if self.request_count >= self.max_requests:
            raise GitHubAPIError(None, "budget_exhausted")
        if self._monotonic() >= self.deadline:
            raise GitHubAPIError(None, "deadline_exhausted")

    def _retry(self, headers: dict[str, str], resource: str, attempt: int, code: str) -> bool:
        rate_limited = code == "rate_limited"
        delay = self._retry_delay(headers, attempt, rate_limited)
        if rate_limited:
            self._blocked_until[resource] = self._monotonic() + delay
        if (attempt >= self.max_retries or self.request_count >= self.max_requests
                or delay > self.timeout or self._monotonic() + delay >= self.deadline):
            return False
        self._sleep(delay)
        if rate_limited:
            self._blocked_until.pop(resource, None)
        return True

    def _retry_delay(self, headers: dict[str, str], attempt: int, rate_limited: bool) -> float:
        retry_after = headers.get("retry-after")
        if retry_after:
            try:
                seconds = float(retry_after)
                if math.isfinite(seconds):
                    return max(0, seconds)
            except ValueError:
                try:
                    parsed = email.utils.parsedate_to_datetime(retry_after)
                    return max(0, parsed.timestamp() - self._clock())
                except (TypeError, ValueError, OverflowError):
                    pass
        if headers.get("x-ratelimit-remaining") == "0":
            try:
                reset = float(headers["x-ratelimit-reset"])
                if math.isfinite(reset):
                    return max(0, reset - self._clock()) + 1
            except (KeyError, ValueError):
                pass
        return float((60 if rate_limited else 1) * (2 ** attempt))

    def _read(self, response: Any, maximum: int, deadline: float) -> bytes:
        raw = bytearray()
        read = getattr(response, "read1", response.read)
        while len(raw) < maximum:
            if self._monotonic() >= deadline:
                raise TimeoutError
            block = read(min(1024 * 1024, maximum - len(raw)))
            if not block:
                break
            raw.extend(block)
        return bytes(raw)

    def _request(self, request: urllib.request.Request, *, graphql: bool = False) -> GitHubResponse:
        resource = "graphql" if graphql else "core"
        path = urllib.parse.urlsplit(request.full_url).path
        category = resource
        if not graphql:
            if path in {"/user", "/user/repos"} or path.startswith("/users/"):
                category = "discovery"
            elif "/traffic/" in path:
                category = "traffic"
            elif path.endswith("/languages"):
                category = "linguist"
            elif "/git/" in path or "/commits/" in path:
                category = "git"
        for attempt in range(self.max_retries + 1):
            self._budget()
            if self._monotonic() < self._blocked_until.get(resource, 0):
                raise GitHubAPIError(None, "rate_limited")
            self.request_count += 1
            self.requests_by_resource[category] += 1
            observed_from = _timestamp()
            response_deadline = min(self.deadline, self._monotonic() + self.timeout)
            try:
                # Reject cross-host redirects before credentials can leave GitHub.
                with self._opener(request, timeout=max(0.001, response_deadline - self._monotonic())) as response:
                    final_url = getattr(response, "url", request.full_url)
                    if isinstance(final_url, str):
                        self._url(final_url)
                    raw = self._read(response, self.max_response_bytes + 1, response_deadline)
                    if len(raw) > self.max_response_bytes:
                        raise GitHubAPIError(response.status, "response_too_large")
                    try:
                        data = json.loads(raw) if raw else None
                    except (ValueError, UnicodeDecodeError) as exc:
                        raise GitHubAPIError(response.status, "invalid_payload") from exc
                    result = GitHubResponse(data, {k.lower(): v for k, v in response.headers.items()}, response.status, observed_from, _timestamp())
                    if graphql and not isinstance(data, dict):
                        raise GitHubAPIError(response.status, "graphql_error")
                    if graphql and data.get("errors"):
                        errors = data["errors"]
                        limited = isinstance(errors, list) and any(isinstance(error, dict) and (
                            error.get("type") == "RATE_LIMITED" or "rate limit" in str(error.get("message", "")).lower()
                        ) for error in errors)
                        if limited and self._retry(result.headers, resource, attempt, "rate_limited"):
                            continue
                        raise GitHubAPIError(response.status, "rate_limited" if limited else "graphql_error")
                    if result.headers.get("x-ratelimit-remaining") == "0":
                        self._blocked_until[resource] = self._monotonic() + self._retry_delay(result.headers, 0, True)
                    self.last_response = result
                    return result
            except urllib.error.HTTPError as exc:
                # Inspect bounded message only to classify throttling, never persist it.
                with exc:
                    headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
                    try:
                        body = self._read(exc, min(self.max_response_bytes, 8192), response_deadline).decode("utf-8", errors="replace")
                    except (TimeoutError, OSError):
                        body = ""
                rate_limited = exc.code == 429 or (exc.code == 403 and (
                    "retry-after" in headers or headers.get("x-ratelimit-remaining") == "0"
                    or "rate limit" in body.lower() or "secondary rate" in body.lower()))
                retriable = rate_limited or exc.code in {500, 502, 503, 504}
                code = "rate_limited" if rate_limited else {401: "permission_denied", 403: "permission_denied", 404: "not_found"}.get(exc.code, "server_error" if exc.code >= 500 else "unexpected_status")
                if retriable and self._retry(headers, resource, attempt, code):
                    continue
                raise GitHubAPIError(exc.code, code, headers=headers) from None
            except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError):
                code = "deadline_exhausted" if self._monotonic() >= self.deadline else "transport_error"
                if self._retry({}, resource, attempt, code):
                    continue
                raise GitHubAPIError(None, code) from None
        raise AssertionError("Unreachable request state")

    def get(self, path: str, params: dict[str, Any] | None = None) -> GitHubResponse:
        url = self._url(path)
        if params:
            query = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            url += ("&" if "?" in url else "?") + query
        return self._request(urllib.request.Request(url, headers=self._headers(), method="GET"))

    def get_paginated(self, path: str, params: dict[str, Any] | None = None) -> list[Any]:
        parameters = {"per_page": 100, **(params or {})}
        url: str | None = path
        visited: set[str] = set()
        items: list[Any] = []
        first_observed_at = ""
        while url is not None:
            marker = self._url(url)
            if marker in visited:
                raise GitHubAPIError(None, "pagination_stalled")
            visited.add(marker)
            response = self.get(url, parameters)
            if not isinstance(response.data, list):
                raise GitHubAPIError(response.status, "invalid_payload")
            if not first_observed_at:
                first_observed_at = response.observed_from
            items.extend(response.data)
            url = next_link(response.headers)
            if url is not None and not response.data:
                raise GitHubAPIError(response.status, "pagination_stalled")
            parameters = None
        self.last_response = replace(response, observed_from=first_observed_at)
        return items

    def graphql(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        if not self.token:
            raise GitHubAPIError(None, "graphql_unavailable")
        payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
        request = urllib.request.Request(GRAPHQL_URL, data=payload, headers=self._headers(graphql=True), method="POST")
        response = self._request(request, graphql=True)
        if not isinstance(response.data.get("data"), dict):
            raise GitHubAPIError(response.status, "graphql_error")
        return response.data["data"]
