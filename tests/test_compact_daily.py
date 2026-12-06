import csv
import datetime as dt
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import daily


DAY = "2026-12-31"
NEXT = "2027-01-01"
CLOCK = "2027-01-01T04:30:20Z"
LATER = "2027-01-02T04:30:20Z"
LABEL = "owner/Project"
BASIS = "b" * 64


def stock(clock):
    fields = {"repository": LABEL, "observed_at": clock}
    return [
        daily.row("coverage.stock_tree", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_files_detail", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_bytes", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_text", "1", status="not_observed", reason="text_disabled", **fields),
        daily.row("coverage.stock_reachable", "1", status="complete", **fields),
        daily.row("reachable_commits", "1", value=1, status="complete", **fields),
    ]


def linguist(clock, byte_count=None, *, status="complete", expected=None):
    rows = [daily.row("coverage.github_languages", "1", repository=LABEL, observed_at=clock,
                      status=status, value=None if status == "unavailable" else int(byte_count is not None),
                      expected=expected)]
    if byte_count is not None:
        rows.append(daily.row("github_language_bytes", "1", item="Python", value=byte_count))
    return rows


def source_clock(day):
    return f"{dt.date.fromisoformat(day) + dt.timedelta(days=1)}T04:30:20Z"


def write_state(root, day, observations, *, source="observed"):
    changed, checks = daily.merge_state(root, day, observations, source=source)
    if checks:
        daily.write_day(root, day, checks)
    return changed


def census(rows_count=0):
    return [
        daily.row("coverage.history", "1", value=rows_count, status="complete", observed_at=CLOCK),
        daily.row("coverage.history_channel", "1", channel="non_merge", status="complete",
                  observed_at=CLOCK, basis=BASIS),
        daily.row("commits", "1", channel="non_merge", value=rows_count),
        daily.row("commits", "1", channel="merge_first_parent", value=0),
    ]


def empty_flow(*, measure_text=True):
    fields = {"repository": LABEL, "observed_at": CLOCK, "channel": "non_merge"}
    result = []
    for scope in ("operations", "paths", "before", "after", "text_inserted", "text_removed"):
        disabled = scope.startswith("text") and not measure_text
        result.append(daily.row(f"coverage.flow_{scope}", "1", **fields, basis=BASIS,
                                value=None if disabled else 0, status="not_observed" if disabled else "complete",
                                reason="text_disabled" if disabled else ""))
    result.append(daily.row("unique_changed_paths", "1", value=0, status="complete", **fields))
    return result


def physical(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_physical(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, daily.DAILY_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class CompactDailyTests(unittest.TestCase):
    def test_independent_states_and_confirmations_across_years(self):
        first = stock(CLOCK) + linguist(CLOCK)
        second = stock(LATER) + linguist(LATER, 256)
        days = (DAY, NEXT, "2027-01-02")
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            write_state(root, DAY, first)
            paths = write_state(root, NEXT, second)
            path, = paths
            self.assertEqual(path.relative_to(root).as_posix(), f"repositories/1/2027/{NEXT}.csv")
            self.assertEqual(daily.read_state(root, "1", NEXT).keys(), {("observed", "languages")})
            self.assertEqual({row["item"] for row in daily.read_day(root, NEXT)}, {"stock_tree", "stock_reachable"})
            states = daily.read_state_at(root, NEXT, "1", confirmed=True)
            self.assertEqual(states["stock_tree"][0], DAY)
            self.assertEqual(states["languages"][0], NEXT)
            self.assertEqual(sorted((row for _, block in states.values() for row in block), key=daily.row_key),
                             sorted(second, key=daily.row_key))
            self.assertFalse(daily.read_state_at(root, days[2], "1", confirmed=True))
            self.assertEqual(daily.read_state_at(root, days[2], "1")["languages"][0], NEXT)

    def test_historical_correction_preserves_later_confirmations(self):
        third = "2027-01-02"
        with tempfile.TemporaryDirectory() as root:
            first = linguist(CLOCK, 256)
            third_state = linguist(source_clock(third), 256)
            write_state(root, DAY, first)
            write_state(root, third, third_state)
            before = daily.day_path(root, third).read_bytes()
            self.assertEqual(daily.read_state_at(root, third, "1", confirmed=True)["languages"][0], DAY)
            write_state(root, NEXT, linguist(LATER, 512))
            self.assertEqual(daily.day_path(root, third).read_bytes(), before)
            self.assertEqual(daily.read_state_at(root, third, "1", confirmed=True)["languages"],
                             (third, sorted(third_state, key=daily.row_key)))
            self.assertEqual(daily.read_state_at(root, NEXT, "1", confirmed=True)["languages"][0], NEXT)

    def test_failures_and_reconstruction_are_independent(self):
        with tempfile.TemporaryDirectory() as root:
            observed = stock(CLOCK)
            reconstructed = [dict(row, value="2") if row["metric"] == "reachable_commits" else row
                             for row in observed]
            write_state(root, DAY, observed)
            write_state(root, DAY, reconstructed, source="reconstructed")
            failed = linguist(LATER, status="unavailable")
            write_state(root, NEXT, failed)
            self.assertEqual(daily.read_state_at(root, NEXT, "1", confirmed=True)["languages"], (NEXT, failed))
            actual = daily.read_state_at(root, DAY, "1", confirmed=True)["stock_reachable"][1]
            inferred = daily.read_state_at(root, DAY, "1", source="reconstructed", confirmed=True)["stock_reachable"][1]
            self.assertEqual(actual[-1]["value"], "1")
            self.assertEqual(inferred[-1]["value"], "2")
            self.assertEqual(inferred[-1]["time_basis"], "git_reconstruction")
            with self.assertRaisesRegex(ValueError, "Only Git state"):
                write_state(root, DAY, linguist(CLOCK), source="reconstructed")

    def test_daily_storage_rejects_inline_state_and_reports_dangling_confirmation(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaisesRegex(ValueError, "dated repository"):
                daily.write_day(root, DAY, linguist(CLOCK))
            daily.write_day(root, DAY, [daily.row("coverage.state", "1", item="languages",
                                                 observed_at=CLOCK, status="complete")])
            with self.assertRaisesRegex(ValueError, "earlier block"):
                daily.read_state_at(root, DAY, "1", confirmed=True)

    def test_state_csv_admission_rejects_duplicates_and_noncanonical_paths(self):
        with tempfile.TemporaryDirectory() as root:
            path, = write_state(root, DAY, linguist(CLOCK, 2048))
            payload = path.read_bytes()
            relative = path.relative_to(root).as_posix()
            first, _, body = payload.partition(b"\n")
            for broken in (first + b"\n", payload + body, payload.replace(b"\n", b"\r\n"),
                           payload.replace(b"observed,", b"unknown,")):
                with self.subTest(broken=broken), self.assertRaises(ValueError):
                    daily.decode_state(relative, broken)
            self.assertFalse(daily.is_body_path(f"repositories/1/2027/{DAY}.csv"))

    def test_empty_marker_preserves_disabled_text_and_requires_zero_census(self):
        with tempfile.TemporaryDirectory() as root:
            for enabled in (True, False):
                base = census() + empty_flow(measure_text=enabled)
                day_file = daily.write_day(root, DAY, base)
                physical_rows = physical(day_file)
                self.assertEqual(sum(row["metric"] == "flow.empty" for row in physical_rows), 1)
                self.assertEqual(daily.read_day(root, DAY), sorted(base, key=daily.row_key))
                self.assertEqual(sum(row["metric"].startswith("coverage.flow_")
                                     for row in daily.read_planning_rows(root, DAY)), 6)
                changed_count = census(rows_count=1)
                physical_rows = [dict(row, value="1") if row["metric"] == "coverage.history"
                                 or row["metric"] == "commits" and row["channel"] == "non_merge"
                                 else row for row in physical_rows]
                save_physical(day_file, physical_rows)
                with self.assertRaisesRegex(ValueError, "matching zero census"):
                    daily.read_day(root, DAY)
                daily.write_day(root, DAY, changed_count + empty_flow(measure_text=enabled))
                self.assertFalse(any(row["metric"] == "flow.empty" for row in physical(day_file)))

    def test_repeated_values_are_scoped_and_blank_cells_remain_blank(self):
        rows = census() + [
            daily.row("coverage.discovery", status="complete", value=2, observed_at=CLOCK),
            daily.row("repository_present", "1", repository=LABEL, value=1),
            daily.row("repository_present", "2", repository=LABEL, value=1),
        ]
        with tempfile.TemporaryDirectory() as root:
            path = daily.write_day(root, DAY, rows)
            before = path.read_bytes()
            daily.write_day(root, DAY, reversed(rows))
            self.assertEqual(path.read_bytes(), before)
            on_disk = physical(path)
            proof = next(row for row in on_disk if row["metric"] == "coverage.history_channel")
            self.assertEqual(proof["observed_at"], "=")
            self.assertEqual(proof["time_basis"], "=")
            self.assertEqual(daily.read_day(root, DAY), sorted(rows, key=daily.row_key))
            on_disk[-1]["repository"] = "="
            save_physical(path, on_disk)
            with self.assertRaisesRegex(ValueError, "repository scope"):
                daily.read_day(root, DAY)

    def test_refresh_only_admits_an_ordered_closed_date_range(self):
        good = daily.row("coverage.history_refresh", "1", status="complete", observed_at=CLOCK,
                         scope_start_utc="2026-01-01", scope_end_utc=DAY)
        self.assertEqual(daily.validate_day([good], DAY), [good])
        with self.assertRaisesRegex(ValueError, "verified closed UTC date range"):
            daily.validate_day([dict(good, scope_end_utc=NEXT)], DAY)

    def test_partial_coverage_keeps_a_known_denominator(self):
        rows = stock(CLOCK)
        rows[3] = dict(rows[3], status="partial", reason="blob_size_limit", value="1", expected="3")
        with tempfile.TemporaryDirectory() as root:
            write_state(root, DAY, rows)
            rows[3]["expected"] = "4"
            write_state(root, DAY, rows)
            states = daily.read_state_at(root, DAY, "1", confirmed=True)
            self.assertEqual(sorted((row for _, block in states.values() for row in block), key=daily.row_key),
                             sorted(rows, key=daily.row_key))
        rows[3]["expected"] = "0"
        with self.assertRaisesRegex(ValueError, "coverage denominator"):
            daily.validate_day(rows, DAY)


if __name__ == "__main__":
    unittest.main()
