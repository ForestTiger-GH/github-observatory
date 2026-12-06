import csv
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import daily
import metrics

DAY = "2026-11-30"
CLOCK = "2026-12-01T04:30:20Z"
REPOSITORY = "owner/Project"
MATERIAL = {
    "file_type": "py", "role": "implementation", "kind": "text",
}


class DailyTests(unittest.TestCase):
    def test_round_trip_orders_the_canonical_header_and_rows(self):
        items = [
            daily.row("repository_present", "1", repository=REPOSITORY, value=1),
            daily.row("coverage.discovery", status="complete", observed_at=CLOCK, value=1),
        ]
        with tempfile.TemporaryDirectory() as working:
            self.assertEqual(daily.read_day(working, DAY), [])
            target = daily.write_day(working, DAY, items)
            original = target.read_bytes()
            daily.write_day(working, DAY, list(reversed(items)))
            self.assertEqual(original, target.read_bytes())
            with target.open(newline="") as file:
                self.assertEqual(next(csv.reader(file)), list(daily.DAILY_FIELDS))
            self.assertEqual(daily.DAILY_FIELDS[-5:], (
                "basis", "scope_start_utc", "scope_end_utc", "reason", "expected",
            ))
            self.assertEqual(target, pathlib.Path(working) / "2026" / f"{DAY}.csv")
            self.assertEqual(daily.list_days(working), [DAY])
            self.assertEqual(daily.read_day(working, DAY), [items[1], items[0]])

    def test_discovery_separates_measured_empty_and_unobserved(self):
        empty = daily.row("coverage.discovery", value=0, status="complete", observed_at=CLOCK)
        unknown = daily.row("coverage.discovery", status="not_observed")
        self.assertEqual(daily.validate_day([empty], DAY)[0]["value"], "0")
        self.assertEqual(daily.validate_day([unknown], DAY)[0]["value"], "")
        absent = daily.row("repository_present", "1", value=0, status="complete")
        with self.assertRaises(ValueError):
            daily.validate_day([unknown, absent], DAY)
        with self.assertRaisesRegex(ValueError, "membership count"):
            daily.validate_day([dict(empty, value="2")], DAY)

    def test_history_census_requires_both_channels_and_one_clock(self):
        control = daily.row("coverage.history", "1", value=2, status="complete", observed_at=CLOCK)
        ordinary = daily.row("commits", "1", value=2, channel="non_merge")
        merge = daily.row("commits", "1", value=0, channel="merge_first_parent")
        self.assertEqual(metrics.coverage_key(ordinary), daily.row_key(control))
        daily.validate_day([control, ordinary, merge], DAY)
        with self.assertRaisesRegex(ValueError, "both channel"):
            daily.validate_day([control, ordinary], DAY)
        with self.assertRaisesRegex(ValueError, "control clock"):
            daily.validate_day([control, ordinary, dict(merge, observed_at=CLOCK, time_basis="run_start_proxy")], DAY)

    def test_joint_rows_need_vocabulary_and_population_scope(self):
        shared = daily.row("coverage.stock_files_detail", "1", status="complete", value=1, observed_at=CLOCK)
        item = daily.row("files_present", "1", value=1, **MATERIAL)
        test = dict(item, role="tests", value="0")
        self.assertNotEqual(daily.row_key(item), daily.row_key(test))
        daily.validate_day([shared, item, test], DAY)
        with self.assertRaisesRegex(ValueError, "coverage"):
            daily.validate_day([item], DAY)
        with self.assertRaisesRegex(ValueError, "complete public tuple"):
            daily.validate_day([shared, dict(item, kind="")], DAY)
        with self.assertRaisesRegex(ValueError, "complete public tuple"):
            daily.validate_day([shared, dict(item, file_type="internal-suffix")], DAY)
        with self.assertRaisesRegex(ValueError, "separate from blob stock"):
            daily.validate_day([shared, dict(item, kind="gitlink")], DAY)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            daily.validate_day([shared, item, item], DAY)

    def test_independent_scalar_can_rescue_partial_vector_total(self):
        scalar = daily.row("files_present", "1", status="complete", value=3, observed_at=CLOCK)
        detail = daily.row("files_present", "1", value=1, **MATERIAL)
        control = daily.row("coverage.stock_files_detail", "1", status="partial", value=1, observed_at=CLOCK)
        daily.validate_day([scalar, control, detail], DAY)
        daily.validate_day([scalar, dict(control, status="not_observed", value="")], DAY)
        with self.assertRaisesRegex(ValueError, "duplicate a scalar"):
            daily.validate_day([scalar, dict(control, status="complete"), detail], DAY)

    def test_measured_traffic_bucket_requires_a_valid_count_pair(self):
        control = daily.row("coverage.traffic_views", "1", status="complete", observed_at=CLOCK)
        count = daily.row("views", "1", value=2, status="complete", observed_at=CLOCK)
        unique = daily.row("unique_views", "1", value=1)
        daily.validate_day([control, count, unique], DAY)
        with self.assertRaisesRegex(ValueError, "complete dated source control"):
            daily.validate_day([count, dict(unique, status="complete", observed_at=CLOCK,
                                            time_basis="source_observation")], DAY)
        with self.assertRaisesRegex(ValueError, "paired count"):
            daily.validate_day([control, count], DAY)
        with self.assertRaisesRegex(ValueError, "paired count"):
            daily.validate_day([control, count, dict(unique, value="3")], DAY)
        with self.assertRaisesRegex(ValueError, "cannot carry"):
            daily.validate_day([control, dict(count, status="unavailable"), unique], DAY)

    def test_rolling_path_binding_and_opaque_status_survive(self):
        control = daily.row("coverage.traffic_paths", "1", repository=REPOSITORY, status="complete", value=1,
                            observed_at=CLOCK, window_start_utc="2026-11-17T00:00:00Z",
                            window_end_utc="2026-12-01T00:00:00Z")
        path = "/owner/Project/tree/main"
        count = daily.row("path_views", "1", item=path, value=5)
        uniques = daily.row("path_unique_views", "1", item=path, value=4)
        rank = daily.row("path_rank", "1", item=path, value=1)
        daily.validate_day([control, count, uniques, rank], DAY)
        for unsafe in ("/owner/Project-other", "/owner/Project/%2e%2e/other", "/someone/else"):
            with self.subTest(path=unsafe), self.assertRaises(ValueError):
                daily.validate_day([control, *(dict(item, item=unsafe) for item in (count, uniques, rank))], DAY)
        with self.assertRaises(ValueError):
            daily.validate_day([dict(control, status="not_applicable", value=""), count, uniques], DAY)

    def test_scope_replacement_preserves_other_sources_and_channels(self):
        metadata = daily.row("stars", "1", status="complete", value=11, observed_at=CLOCK)
        ordinary = daily.row("coverage.flow_operations", "1", status="complete", value=0, channel="non_merge")
        merge = daily.row("coverage.flow_operations", "1", status="complete", value=0, channel="merge_first_parent")
        pending = dict(merge, status="not_observed", value="")
        result = daily.replace_family([metadata, ordinary, merge], "1", "flow", [pending], channel="merge_first_parent")
        self.assertEqual(result, [metadata, ordinary, pending])
        with self.assertRaisesRegex(ValueError, "scope"):
            daily.replace_family(result, "1", "flow", [metadata], channel="non_merge")
        with tempfile.TemporaryDirectory() as root:
            daily.merge_state(root, DAY, [metadata])
            daily.write_day(root, DAY, [ordinary, pending])
            self.assertEqual(daily.read_planning_rows(root, DAY), [pending, ordinary])
            self.assertEqual(daily.read_state_at(root, DAY, "1", confirmed=True)["metadata"][1], [metadata])

    def test_bad_input_preserves_previously_written_observations(self):
        control = daily.row("coverage.discovery", status="complete", value=0)
        with tempfile.TemporaryDirectory() as root:
            day_file = daily.write_day(root, DAY, [control])
            original = day_file.read_bytes()
            with self.assertRaisesRegex(ValueError, "after|follow"):
                daily.write_day(root, DAY, [dict(control, observed_at=DAY + "T10:00:00Z", time_basis="source_observation")])
            self.assertEqual(day_file.read_bytes(), original)
            day_file.write_text("metric,value\nviews,3\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "header"):
                daily.read_day(root, DAY)


if __name__ == "__main__":
    unittest.main()
