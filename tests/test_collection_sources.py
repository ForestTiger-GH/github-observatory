import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_observatory import FakeClient, INSTANT, REPO, TARGET, find
from observatory import _protected_root, arguments, run_collection
import daily
from sources import list_owned_repositories


class FixtureTraffic(FakeClient):
    def __init__(self, stamp, views):
        super().__init__()
        self.stamp = stamp
        self.views = views

    def _response(self, value):
        if isinstance(value, dict) and isinstance(value.get("views"), list):
            value = {"views": [{"timestamp": day + "T00:00:00Z", "count": count, "uniques": uniques}
                               for day, (count, uniques) in self.views.items()]}
        response = super()._response(value)
        response.observed_from = response.observed_to = self.stamp
        return response


class SourceObservations(unittest.TestCase):
    def test_public_discovery_checks_owner_and_never_accepts_private_entries(self):
        client = mock.Mock()
        owner = {"id": 123, "login": "Example"}
        client.get.return_value.data = owner
        public = {"id": 1, "owner": owner, "name": "one", "full_name": "Example/one",
                  "visibility": "public", "private": False}
        client.get_paginated.return_value = [public]
        self.assertEqual(list_owned_repositories(client, "example", public_only=True),
                         ("123", [{**public, "id": "1"}]))
        client.get.assert_called_once_with("/users/example")
        endpoint, options = client.get_paginated.call_args.args
        self.assertEqual((endpoint, options["type"]), ("/users/example/repos", "owner"))

        client.get_paginated.return_value = [{**public, "visibility": "private", "private": True}]
        with self.assertRaisesRegex(ValueError, "unverified public repository"):
            list_owned_repositories(client, "example", public_only=True)

    def run_fixed(self, directory, client, *, instant=INSTANT, outcome=0):
        root = Path(directory) / "observations"
        args = arguments("collect", ["--owner", "example", "--git-profile", "never", "--data-root", str(root)])
        with mock.patch("observatory.utc_now", return_value=instant):
            self.assertEqual(run_collection("collect", args, client, instant), outcome)
        return root

    def test_same_day_collection_preserves_completed_traffic(self):
        with tempfile.TemporaryDirectory() as directory:
            first = "2026-12-02T03:00:00Z"
            root = self.run_fixed(directory, FixtureTraffic(first, {TARGET: (9, 3)}))
            path = daily.day_path(root, TARGET)
            original = path.read_bytes()
            repeat = FixtureTraffic("2026-12-02T03:01:00Z", {TARGET: (0, 0)})
            self.run_fixed(directory, repeat)
            self.assertEqual(path.read_bytes(), original)
            self.assertNotIn("views", repeat.calls)
            self.assertNotIn("clones", repeat.calls)

    def test_same_day_retry_admits_missing_or_failed_family(self):
        for first_buckets, status, outcome in (({}, "not_observed", 0), ({TARGET: (-1, 0)}, "unavailable", 1)):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                first = "2026-12-02T03:00:00Z"
                root = self.run_fixed(directory, FixtureTraffic(first, first_buckets), outcome=outcome)
                rows = daily.read_day(root, TARGET)
                self.assertEqual(find(rows, "coverage.traffic_views")["status"], status)
                if status == "not_observed":
                    self.assertEqual(find(rows, "coverage.traffic_views")["reason"], "bucket_omitted")
                self.assertFalse(any(row["metric"] in ("views", "unique_views") for row in rows))

                retry_time = "2026-12-02T03:01:00Z"
                retry = FixtureTraffic(retry_time, {TARGET: (4, 2)})
                self.run_fixed(directory, retry)
                rows = daily.read_day(root, TARGET)
                self.assertEqual(find(rows, "views")["value"], "4")
                self.assertEqual(find(rows, "unique_views")["value"], "2")
                self.assertEqual(find(rows, "coverage.traffic_views")["observed_at"], retry_time)
                self.assertEqual(find(rows, "coverage.traffic_clones")["observed_at"], first)
                self.assertNotIn("clones", retry.calls)

    def test_new_collection_ignores_earlier_and_open_day_buckets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.run_fixed(directory, FixtureTraffic("2026-12-02T03:00:00Z", {TARGET: (9, 3)}))
            new_stamp = "2026-12-04T03:00:00Z"
            missed, closed, opened = "2026-12-02", "2026-12-03", "2026-12-04"
            latest = FixtureTraffic(new_stamp, {TARGET: (12, 4), missed: (6, 3), closed: (5, 2), opened: (7, 3)})
            self.run_fixed(directory, latest, instant=dt.datetime.fromisoformat(new_stamp))

            self.assertEqual(find(daily.read_day(root, TARGET), "views")["value"], "9")
            self.assertEqual(find(daily.read_day(root, closed), "views")["value"], "5")
            self.assertFalse(any("views" in row["metric"] for row in daily.read_day(root, missed)))
            self.assertFalse(daily.day_path(root, opened).exists())

    def test_independent_linguist_read_runs_after_dated_traffic(self):
        with tempfile.TemporaryDirectory() as directory:
            client = FakeClient(repos=[REPO, {**REPO, "id": 2, "name": "second", "full_name": "example/second"}])
            self.run_fixed(directory, client)
            scans = client.calls
            self.assertGreater(scans.index("languages"), max(i for i, name in enumerate(scans) if name in {"clones", "views"}))

    def test_protected_state_rejects_checkout_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "checkout"
            root.mkdir()
            (root / ".git").mkdir()
            with self.assertRaises(ValueError):
                _protected_root(root / "hidden" / "state", root / "observations", root / "metadata" / "repositories.csv")
            sibling = Path(directory) / "protected"
            self.assertEqual(_protected_root(sibling, root / "observations", root / "metadata" / "repositories.csv"), sibling)


if __name__ == "__main__":
    unittest.main()
