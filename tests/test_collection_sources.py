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

    def test_later_response_recovers_only_omissions_and_preserves_every_confirmed_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            first = "2026-12-02T03:00:00Z"
            root = self.run_fixed(directory, FixtureTraffic(first, {}))
            second = "2026-12-03T03:00:00Z"
            self.run_fixed(directory, FixtureTraffic(second, {}), instant=dt.datetime.fromisoformat(second))
            stamp = "2026-12-04T03:00:00Z"
            client = FixtureTraffic(stamp, {
                TARGET: (9, 3), "2026-12-02": (0, 0), "2026-12-03": (4, 1), "2026-12-04": (99, 50),
            })
            self.run_fixed(directory, client, instant=dt.datetime.fromisoformat(stamp))
            self.assertEqual(client.calls.count("views"), 1)
            self.assertEqual(client.calls.count("clones"), 1)
            self.assertFalse(daily.day_path(root, "2026-12-04").exists())
            for day, expected in ((TARGET, (9, 3)), ("2026-12-02", (0, 0)), ("2026-12-03", (4, 1))):
                rows = daily.read_day(root, day)
                self.assertEqual(tuple(int(find(rows, m)["value"]) for m in ("views", "unique_views")), expected)
                self.assertEqual(find(rows, "coverage.traffic_views")["observed_at"], stamp)
            self.assertEqual(find(daily.read_day(root, TARGET), "coverage.traffic_clones")["observed_at"], first)
            later = "2026-12-05T03:00:00Z"
            revised = FixtureTraffic(later, {TARGET: (10, 4), "2026-12-02": (5, 2), "2026-12-04": (6, 3)})
            self.run_fixed(directory, revised, instant=dt.datetime.fromisoformat(later))
            for day, expected in ((TARGET, "3"), ("2026-12-02", "0")):
                rows = daily.read_day(root, day)
                self.assertEqual(find(rows, "unique_views")["value"], expected)
                self.assertEqual(find(rows, "coverage.traffic_views")["observed_at"], stamp)

    def test_recovery_keeps_startup_cutoff_across_midnight_even_when_yesterday_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.run_fixed(directory, FixtureTraffic("2026-12-02T03:00:00Z", {}))
            start = dt.datetime.fromisoformat("2026-12-03T23:59:59Z")
            client = FixtureTraffic("2026-12-04T00:01:00Z", {
                TARGET: (7, 2), "2026-12-03": (12, 4), "2026-12-04": (30, 8),
            })
            self.run_fixed(directory, client, instant=start)
            self.assertEqual(find(daily.read_day(root, TARGET), "unique_views")["value"], "2")
            yesterday = daily.read_day(root, "2026-12-02")
            self.assertEqual(find(yesterday, "coverage.traffic_views")["reason"], "bucket_omitted")
            self.assertFalse(any(row["metric"] in ("views", "unique_views") for row in yesterday))
            for day in ("2026-12-03", "2026-12-04"):
                self.assertFalse(daily.day_path(root, day).exists())

    def test_recovery_window_and_invalid_pairs_do_not_affect_target(self):
        for age, pair, expected in ((14, (5, 2), "complete"), (15, (5, 2), "not_observed"),
                                    (2, (1, 2), "not_observed")):
            with self.subTest(age=age, pair=pair), tempfile.TemporaryDirectory() as directory:
                root = self.run_fixed(directory, FixtureTraffic("2026-12-02T03:00:00Z", {}))
                instant = INSTANT + dt.timedelta(days=age - 1)
                target = (instant.date() - dt.timedelta(days=1)).isoformat()
                client = FixtureTraffic(instant.isoformat(), {TARGET: pair, target: (4, 1)})
                self.run_fixed(directory, client, instant=instant)
                self.assertEqual(find(daily.read_day(root, TARGET), "coverage.traffic_views")["status"], expected)
                self.assertEqual(find(daily.read_day(root, target), "unique_views")["value"], "1")

    def test_duplicate_or_misaligned_late_bucket_stays_missing(self):
        class InvalidHistory(FixtureTraffic):
            def get(self, request_path, params=None):
                response = super().get(request_path, params)
                if request_path.endswith("/traffic/views"):
                    buckets = response.data["views"]
                    if duplicate:
                        buckets.append(buckets[0].copy())
                    else:
                        buckets[0]["timestamp"] = TARGET + "T01:00:00Z"
                return response

        for duplicate in (True, False):
            with self.subTest(duplicate=duplicate), tempfile.TemporaryDirectory() as directory:
                root = self.run_fixed(directory, FixtureTraffic("2026-12-02T03:00:00Z", {}))
                client = InvalidHistory("2026-12-03T03:00:00Z", {TARGET: (7, 2), "2026-12-02": (5, 1)})
                self.run_fixed(directory, client, instant=INSTANT + dt.timedelta(days=1))
                rows = daily.read_day(root, TARGET)
                self.assertEqual(find(rows, "coverage.traffic_views")["reason"], "bucket_omitted")
                self.assertFalse(any(row["metric"] in ("views", "unique_views") for row in rows))
                self.assertEqual(find(daily.read_day(root, "2026-12-02"), "unique_views")["value"], "1")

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

    def test_new_collection_ignores_confirmed_unrecorded_and_open_days(self):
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
