import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_observatory import FakeClient, INSTANT, REPO, TARGET, find
from observatory import _protected_root, arguments, run_collection
import daily


class FixtureTraffic(FakeClient):
    def __init__(self, stamp, pair):
        super().__init__()
        self.stamp = stamp
        self.pair = pair

    def _response(self, value):
        if isinstance(value, dict) and isinstance(value.get("views"), list):
            days = [] if self.pair is None else [
                {"timestamp": TARGET + "T00:00:00Z", "count": self.pair[0], "uniques": self.pair[1]}
            ]
            value = {"views": days}
        response = super()._response(value)
        response.observed_from = response.observed_to = self.stamp
        return response


class SourceObservations(unittest.TestCase):
    def run_fixed(self, directory, client):
        root = Path(directory) / "observations"
        args = arguments("collect", ["--owner", "example", "--git-profile", "never", "--data-root", str(root)])
        with mock.patch("observatory.utc_now", return_value=INSTANT):
            self.assertEqual(run_collection("collect", args, client, INSTANT), 0)
        return root

    def test_equal_traffic_omission_and_stale_reply_leave_daily_bytes_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            first = "2026-12-02T03:00:00Z"
            root = self.run_fixed(directory, FixtureTraffic(first, (9, 3)))
            path = daily.day_path(root, TARGET)
            original = path.read_bytes()
            self.run_fixed(directory, FixtureTraffic("2026-12-02T03:01:00Z", (9, 3)))
            self.assertEqual(path.read_bytes(), original)
            self.run_fixed(directory, FixtureTraffic("2026-12-02T03:02:00Z", None))
            self.assertEqual(path.read_bytes(), original)
            self.run_fixed(directory, FixtureTraffic("2026-12-02T02:59:00Z", (3, 1)))
            self.assertEqual(path.read_bytes(), original)

            correction = "2026-12-02T03:03:00Z"
            self.run_fixed(directory, FixtureTraffic(correction, (0, 0)))
            rows = daily.read_day(root, TARGET)
            for metric in ("views", "unique_views"):
                fact = find(rows, metric)
                self.assertEqual((fact["value"], fact["observed_at"]), ("0", correction))
            self.assertEqual(find(rows, "coverage.traffic_views")["observed_at"], correction)
            self.assertEqual(find(rows, "coverage.traffic_clones")["observed_at"], first)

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
