import csv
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
CLASSIFIER = "a" * 16
BASIS = "b" * 64


def stock(clock):
    fields = {"repository": LABEL, "observed_at": clock}
    return [
        daily.row("coverage.stock_tree", "1", value=0, status="complete",
                  measurement_profile=f"stock-v2-{CLASSIFIER}", **fields),
        daily.row("coverage.stock_files_detail", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_bytes", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_text", "1", status="not_observed", reason="text_disabled", **fields),
        daily.row("coverage.stock_reachable", "1", status="complete", **fields),
        daily.row("reachable_commits", "1", value=1, status="complete", **fields),
    ]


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
    methods = {
        "operations": ("operations", "paths"),
        "bytes": ("before", "after"),
        "text": ("text_inserted", "text_removed"),
    }
    result = []
    for method, scopes in methods.items():
        disabled = method == "text" and not measure_text
        profile = f"{method}{'-disabled' if disabled else ''}-v2-{CLASSIFIER}"
        for scope in scopes:
            result.append(daily.row(f"coverage.flow_{scope}", "1", **fields, basis=BASIS,
                                    measurement_profile=profile, value=None if disabled else 0,
                                    status="not_observed" if disabled else "complete",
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
    def test_equal_bodies_share_storage_across_years_and_keep_clocks(self):
        first = stock(CLOCK)
        second = stock(LATER)
        for rows, clock in ((first, CLOCK), (second, LATER)):
            rows.append(daily.row("coverage.github_languages", "1", value=0, status="complete",
                                  observed_at=clock, repository=LABEL))
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            first_file = daily.write_day(root, DAY, first)
            daily.write_day(root, NEXT, second)
            references = daily.body_references(root, DAY)
            self.assertEqual(len(references), 2)
            self.assertEqual(references, daily.body_references(root, NEXT))
            self.assertTrue(all(daily.is_body_path(path) for path in references))
            self.assertEqual({row["metric"] for row in physical(first_file)}, {
                "snapshot.stock_tree", "snapshot.languages", "reachable_commits", "coverage.stock_reachable",
            })
            self.assertEqual(daily.read_day(root, DAY), sorted(first, key=daily.row_key))
            self.assertEqual(daily.read_day(root, NEXT), sorted(second, key=daily.row_key))

    def test_digest_binds_scope_and_rejects_mutation_and_inline_conflict(self):
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            rows = stock(CLOCK)
            day_file = daily.write_day(root, DAY, rows)
            body, = (root / path for path in daily.body_references(root, DAY))
            payload = body.read_bytes()
            on_disk = physical(day_file)
            expanded = daily.read_day(root, DAY)
            reference = next(item for item in on_disk if item["metric"] == "snapshot.stock_tree")
            # Put a standalone complete reference in another repository's scope.
            source = next(item for item in expanded if item["metric"] == "coverage.stock_tree")
            save_physical(day_file, [dict(reference, repository_id="2", repository=LABEL,
                                         observed_at=source["observed_at"], time_basis=source["time_basis"])])
            with self.assertRaisesRegex(ValueError, "digest"):
                daily.read_day(root, DAY)
            save_physical(day_file, [*on_disk, source])
            with self.assertRaisesRegex(ValueError, "Inline scope"):
                daily.read_day(root, DAY)
            save_physical(day_file, on_disk)
            body.write_bytes(payload + b"\n")
            with self.assertRaisesRegex(ValueError, "digest"):
                daily.read_day(root, DAY)
            with self.assertRaisesRegex(ValueError, "immutable"):
                daily.write_day(root, DAY, rows)
            body.unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                daily.read_day(root, DAY)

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
        rows = [
            daily.row("coverage.discovery", status="complete", value=2, observed_at=CLOCK),
            daily.row("repository_present", "1", repository=LABEL, value=1),
            daily.row("repository_present", "2", repository=LABEL, value=1),
            daily.row("stars", "1", repository=LABEL, status="complete", value=1, observed_at=CLOCK),
            daily.row("subscribers", "1", status="complete", value=0, observed_at=CLOCK),
        ]
        with tempfile.TemporaryDirectory() as root:
            path = daily.write_day(root, DAY, rows)
            before = path.read_bytes()
            daily.write_day(root, DAY, reversed(rows))
            self.assertEqual(path.read_bytes(), before)
            on_disk = physical(path)
            self.assertEqual(on_disk[2]["repository"], "=")
            self.assertEqual(on_disk[3]["repository"], "")
            self.assertEqual(on_disk[3]["observed_at"], "=")
            self.assertEqual(on_disk[3]["time_basis"], "=")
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
            daily.write_day(root, DAY, rows)
            self.assertEqual(daily.read_day(root, DAY), sorted(rows, key=daily.row_key))
        rows[3]["expected"] = "0"
        with self.assertRaisesRegex(ValueError, "coverage denominator"):
            daily.validate_day(rows, DAY)


if __name__ == "__main__":
    unittest.main()
