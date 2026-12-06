import io
import json
from pathlib import Path
import sys
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from github_api import GitHubAPIError, GitHubClient, _GitHubRedirectHandler, next_link


class Response:
    def __init__(self, value, headers=None, status=200):
        self.raw = io.BytesIO(json.dumps(value).encode())
        self.headers, self.status = headers or {}, status
        self.url = "https://api.github.com/repos/example/project"
    def read(self, count): return self.raw.read(count)
    def __enter__(self): return self
    def __exit__(self, *args): pass


def http_error(status, headers=None, body=b'private path must not be printed'):
    return urllib.error.HTTPError("https://api.github.com/private/name", status, "private secret", headers or {}, io.BytesIO(body))


class APIContracts(unittest.TestCase):
    def test_public_transport_is_explicit_and_never_sends_authorization(self):
        requests = []

        def opener(request, **kwargs):
            requests.append(request)
            return Response({"id": 123})

        with self.assertRaises(ValueError):
            GitHubClient("")
        client = GitHubClient("unused", public_only=True, opener=opener)
        self.assertEqual(client.get("/users/example").data, {"id": 123})
        self.assertIsNone(requests[0].get_header("Authorization"))
        with self.assertRaisesRegex(GitHubAPIError, "graphql_unavailable"):
            client.graphql("query{}", {})
        self.assertEqual(client.request_count, 1)

    def test_link_pagination_not_array_length(self):
        responses = iter([Response([1], {"link": '<https://api.github.com/items?page=2>; rel="next"'}), Response([2])])
        urls = []
        def opener(request, **kwargs):
            urls.append(request.full_url)
            return next(responses)
        client = GitHubClient("secret", opener=opener)
        self.assertEqual(client.get_paginated("/items", {"per_page": 100}), [1, 2])
        self.assertEqual(len(urls), 2)
        self.assertNotIn("per_page", urls[1])
        self.assertTrue(client.last_response.observed_from.endswith("Z"))
        self.assertTrue(client.last_response.observed_to.endswith("Z"))

    def test_permission_not_retried_and_safe_message(self):
        calls = []
        def opener(*args, **kwargs):
            calls.append(1)
            raise http_error(403)
        with self.assertRaises(GitHubAPIError) as caught:
            GitHubClient("secret", opener=opener).get("/private")
        self.assertEqual(caught.exception.code, "permission_denied")
        self.assertNotIn("private", str(caught.exception))
        self.assertEqual(len(calls), 1)

    def test_retry_after_honored(self):
        events = iter([http_error(429, {"Retry-After": "7"}), Response({"ok": True})])
        waits = []
        def opener(*args, **kwargs):
            value = next(events)
            if isinstance(value, Exception): raise value
            return value
        client = GitHubClient("secret", opener=opener, sleep=waits.append)
        self.assertEqual(client.get("/x").data, {"ok": True})
        self.assertEqual(waits, [7])
        self.assertEqual(client.request_count, 2)

    def test_graphql_rate_limit_over_http_success_is_retried(self):
        responses = iter([Response({"errors": [{"type": "RATE_LIMITED", "message": "rate limit"}]}, {"retry-after": "2"}), Response({"data": {"repository": None}})])
        waits = []
        client = GitHubClient("x", opener=lambda *a, **k: next(responses), sleep=waits.append)
        self.assertEqual(client.graphql("query{}", {}), {"repository": None})
        self.assertEqual(waits, [2])

    def test_graphql_and_http_share_per_operation_retry_count(self):
        events = iter([
            http_error(500),
            Response({"errors": [{"type": "RATE_LIMITED"}]}, {"retry-after": "0"}),
            http_error(500),
        ])

        def opener(*args, **kwargs):
            event = next(events)
            if isinstance(event, Exception):
                raise event
            return event

        client = GitHubClient("fixture", opener=opener, max_retries=2, sleep=lambda _: None)
        with self.assertRaises(GitHubAPIError) as caught:
            client.graphql("query{}", {})
        self.assertEqual(caught.exception.code, "server_error")
        self.assertEqual(client.request_count, 3)
        self.assertEqual(client.requests_by_resource, {"graphql": 3})

    def test_graphql_points_exhaustion_does_not_consume_rest_budget(self):
        events = iter([
            Response({"data": {"repository": None}}, {"x-ratelimit-remaining": "0", "x-ratelimit-reset": "115"}),
            Response({"available": True}),
        ])
        client = GitHubClient("fixture", opener=lambda *args, **kwargs: next(events),
                              monotonic=lambda: 100, clock=lambda: 100)
        self.assertEqual(client.graphql("query{}", {}), {"repository": None})
        with self.assertRaises(GitHubAPIError) as caught:
            client.graphql("query{}", {})
        self.assertEqual(caught.exception.code, "rate_limited")
        self.assertEqual(client.get("/user").data, {"available": True})
        self.assertEqual(client.requests_by_resource, {"graphql": 1, "discovery": 1})

    def test_primary_reset_and_secondary_delay(self):
        client = GitHubClient("x", clock=lambda: 100)
        self.assertEqual(client._retry_delay({"x-ratelimit-remaining": "0", "x-ratelimit-reset": "115"}, 0, True), 16)
        self.assertEqual(client._retry_delay({}, 1, True), 120)

    def test_budget_and_deadline(self):
        client = GitHubClient("x", max_requests=1, opener=lambda *a, **k: Response([]))
        client.get("/x")
        with self.assertRaises(GitHubAPIError) as caught: client.get("/x")
        self.assertEqual(caught.exception.code, "budget_exhausted")
        client = GitHubClient("x", monotonic=lambda: 100, deadline=99)
        with self.assertRaises(GitHubAPIError) as caught: client.get("/x")
        self.assertEqual(caught.exception.code, "deadline_exhausted")

    def test_malformed_graphql_and_untrusted_url(self):
        client = GitHubClient("x", opener=lambda *a, **k: Response({"errors": [{"message": "secret source path"}]}))
        with self.assertRaises(GitHubAPIError) as caught: client.graphql("query{}", {})
        self.assertEqual(caught.exception.code, "graphql_error")
        self.assertNotIn("secret source", str(caught.exception))
        for url in ("http://api.github.com/x", "https://evil.example/x", "https://x@api.github.com/x"):
            with self.assertRaises(GitHubAPIError): client.get(url)
        handler = _GitHubRedirectHandler()
        with self.assertRaises(GitHubAPIError): handler.redirect_request(urllib.request.Request("https://api.github.com/x"), None, 301, "", {}, "https://evil.example")

    def test_link_query_commas_and_stalled_cursor(self):
        self.assertEqual(next_link({"Link": '<https://api.github.com/x?a=1,2>; rel="next", <https://api.github.com/x?a=3>; rel="last"'}), "https://api.github.com/x?a=1,2")
        client = GitHubClient("x", opener=lambda *a, **k: Response([], {"link": '<https://api.github.com/x>; rel="next"'}))
        with self.assertRaises(GitHubAPIError): client.get_paginated("/x")

    def test_oversized_response(self):
        client = GitHubClient("x", max_response_bytes=3, opener=lambda *a, **k: Response({"large": "body"}))
        with self.assertRaises(GitHubAPIError) as caught: client.get("/x")
        self.assertEqual(caught.exception.code, "response_too_large")


if __name__ == "__main__": unittest.main()
