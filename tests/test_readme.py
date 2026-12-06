import importlib.util
import re
import struct
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analytics
import daily
from readme_data import Period, read_dashboard, reporting_periods


TABULARIUM = "1375017353"
OTHER_REPOSITORY = "1"
CLOCK = "2026-01-08T02:03:00Z"
PYTHON_FILE = dict(file_type="py", role="implementation", kind="text")


def observation(metric, repository="", *, value=None):
    return daily.row(
        metric, repository, status="complete", observed_at=CLOCK,
        time_basis="source_observation", value=value,
    )


def commit_counts(repository, ordinary, merge):
    return [
        observation("coverage.history", repository, value=ordinary + merge),
        dict(observation("commits", repository, value=ordinary), channel="non_merge"),
        dict(observation("commits", repository, value=merge), channel="merge_first_parent"),
    ]


class ReadmePeriodsTests(unittest.TestCase):
    def test_calendar_boundaries_and_partial_weeks(self):
        periods = reporting_periods(date(2027, 1, 5))
        month = periods["monthly"]
        self.assertEqual((month[0].start, month[0].end), (date(2026, 1, 1), date(2026, 2, 1)))
        self.assertEqual((month[-1].start, month[-1].end), (date(2027, 1, 1), date(2027, 1, 6)))
        week = periods["weekly"]
        self.assertEqual([(period.start, period.end) for period in week], [
            (date(2027, 1, 1), date(2027, 1, 4)), (date(2027, 1, 4), date(2027, 1, 6)),
        ])
        self.assertEqual(periods["daily"][0].start, date(2026, 7, 6))
        self.assertEqual(periods["daily"][-1].end, date(2027, 1, 6))

    def test_six_month_window_clips_to_the_end_of_february(self):
        periods = reporting_periods(date(2026, 8, 30))
        self.assertEqual(periods["daily"][0].start, date(2026, 2, 28))
        self.assertEqual(periods["daily"][-1].end, date(2026, 8, 31))

    @unittest.skipUnless(importlib.util.find_spec("matplotlib"), "optional chart renderer")
    def test_calendar_axis_ticks_are_first_of_month_inside_the_window(self):
        from matplotlib import dates, pyplot
        from readme_charts import _date_axis

        figure, axes = pyplot.subplots()
        self.addCleanup(pyplot.close, figure)
        _date_axis(axes, (Period(date(2026, 1, 3), date(2026, 4, 4)),), wide=False)
        self.assertEqual([dates.num2date(tick).date() for tick in axes.get_xticks()], [
            date(2026, 2, 1), date(2026, 3, 1), date(2026, 4, 1),
        ])


class ReadmeDashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence = root / "observations"
        cls.evidence = evidence
        daily.write_day(evidence, "2026-01-03", [
            observation("legacy_observed_commits", TABULARIUM, value=700),
        ])
        reconstructed = [
            observation("coverage.stock_files_detail", TABULARIUM, value=5),
            dict(observation("files_present", TABULARIUM, value=5), **PYTHON_FILE),
            observation("coverage.stock_bytes", TABULARIUM, value=5),
            dict(observation("file_bytes_present", TABULARIUM, value=100), **PYTHON_FILE),
        ]
        _, checks = daily.merge_state(evidence, "2026-01-04", reconstructed, source="reconstructed")
        daily.write_day(evidence, "2026-01-04", [
            *checks, *commit_counts(TABULARIUM, 5, 2),
            dict(observation("coverage.history_channel", TABULARIUM), channel="non_merge", basis="a" * 64),
            dict(observation("coverage.flow_operations", TABULARIUM, value=4),
                 channel="non_merge", basis="a" * 64),
            daily.row("files_added", TABULARIUM, value=4, channel="non_merge", **PYTHON_FILE),
            observation("coverage.traffic_views", TABULARIUM),
            observation("views", TABULARIUM, value=2),
            observation("unique_views", TABULARIUM, value=2),
            observation("coverage.traffic_views", OTHER_REPOSITORY),
            observation("views", OTHER_REPOSITORY, value=500),
            observation("unique_views", OTHER_REPOSITORY, value=500),
        ])
        daily.write_day(evidence, "2026-01-05", [
            *commit_counts(TABULARIUM, 0, 0), *commit_counts(OTHER_REPOSITORY, 0, 0),
            observation("coverage.traffic_views", TABULARIUM),
            observation("views", TABULARIUM, value=0),
            observation("unique_views", TABULARIUM, value=0),
        ])
        observed = [
            observation("coverage.stock_files_detail", TABULARIUM, value=3),
            dict(observation("files_present", TABULARIUM, value=3), **PYTHON_FILE),
        ]
        _, checks = daily.merge_state(evidence, "2026-01-06", observed)
        daily.write_day(evidence, "2026-01-06", [
            *checks, observation("coverage.discovery", value=2),
            *[
                observation("repository_present", repository, value=1)
                for repository in (TABULARIUM, OTHER_REPOSITORY)
            ],
            *commit_counts(TABULARIUM, 0, 0),
        ])
        cls.dashboard = read_dashboard(root, through=date(2026, 1, 6))

    def test_current_evidence_keeps_zero_subtotal_and_gap_distinct(self):
        row = self.dashboard.rows["daily"]
        prior, reconstructed_day, zero, partial_zero = row.commits[-4:]
        self.assertIsNone(prior.total)
        self.assertEqual((reconstructed_day.total, reconstructed_day.complete), (7, False))
        self.assertEqual((zero.total, zero.complete), (0, True))
        self.assertEqual((partial_zero.total, partial_zero.complete), (0, False))
        self.assertEqual(self.dashboard.rows["monthly"].commits[-1].total, 7)

    def test_stock_uses_reconstructed_period_end_without_carrying_or_using_observed(self):
        row = self.dashboard.rows["weekly"]
        self.assertEqual([point.total for point in row.files], [5, None])
        self.assertEqual([point.total for point in row.volume], [100, None])
        self.assertIsNone(self.dashboard.rows["monthly"].files[-1].total)
        self.assertIn(("Python", 3, False), self.dashboard.languages)

    def test_tabularium_uses_only_admitted_daily_unique_viewers(self):
        self.assertEqual([point.total for point in self.dashboard.viewers[-4:]], [None, 2, 0, None])

    def test_read_context_preserves_the_full_query_result(self):
        context = analytics.ReadContext(self.evidence, "2026-01-01", "2026-01-06")
        requests = [
            ("commits", "2026-01-03", "2026-01-06", {}),
            ("files_present", "2026-01-04", None, {"snapshot_source": "reconstructed"}),
            ("file_bytes_present", "2026-01-06", None, {"snapshot_source": "reconstructed"}),
            ("file_change_occurrences", "2026-01-04", None,
             {"channel": "non_merge", "dimensions": {"role": "implementation"}}),
            ("files_present", "2026-01-06", None,
             {"dimensions": {"role": "implementation", "language": "Python"}}),
        ]
        for metric, first, last, options in requests:
            with self.subTest(metric=metric, first=first, options=options):
                scope = {"repository_ids": (TABULARIUM, OTHER_REPOSITORY), **options}
                uncached = analytics.query(self.evidence, metric, first, last, **scope)
                self.assertEqual(analytics.query(self.evidence, metric, first, last, context=context, **scope),
                                 uncached)

    def test_readme_update_preserves_manual_text_and_uses_individual_images(self):
        from render_readme import END, START, update_readme

        before = "# GitHub Observatory\n\nManual introduction.\n\n"
        after = "\n\n## Observed metrics\n\nManual content with `identifiers`.\n"
        template = before + START + "\nObsolete layout.\n" + END + after
        readme = update_readme(template, self.dashboard)
        self.assertTrue(readme.startswith(before + START))
        self.assertTrue(readme.endswith(END + after))
        self.assertEqual(update_readme(readme, self.dashboard), readme)
        self.assertNotIn("Obsolete layout", readme)
        self.assertNotIn(".svg", readme)
        linked_image = (
            r'<a href="https://raw\.githubusercontent\.com/ForestTiger-GH/github-observatory/main/'
            r'assets/readme/([a-z-]+\.png)"><img src="assets/readme/\1" width="([^"]+)" alt="[^"]+"></a>'
        )
        images = re.findall(linked_image, readme)
        self.assertEqual([asset for asset, _ in images], [
            *(f"{period}-{metric}.png" for period in ("monthly", "weekly", "daily")
              for metric in ("commits", "files", "volume")),
            "tabularium-viewers.png", "material-roles.png", "implementation-languages.png",
        ])
        self.assertEqual([width for _, width in images], ["100%"] * 12)
        image_lines = [line for line in readme.splitlines() if "<img" in line]
        self.assertEqual(len(image_lines), 12)
        self.assertTrue(all(re.fullmatch(linked_image, line) for line in image_lines))
        self.assertEqual(readme.count("6 January 2026 UTC"), 1)
        self.assertEqual(readme.count("UTC"), 1)
        for title, next_title in (("Monthly", "Weekly"), ("Weekly", "Daily"), ("Daily", "Tabularium audience")):
            body = readme.split(f"### {title}\n", 1)[1]
            following = f"### {next_title}" if next_title != "Tabularium audience" else f"## {next_title}"
            section = body.split(following, 1)[0]
            content = [line for line in section.splitlines() if line.strip()]
            self.assertEqual(len(content), 4)
            self.assertTrue(all(re.fullmatch(linked_image, line) for line in content[1:]))

    def test_all_nine_top_cards_are_sector_bar_charts(self):
        from render_readme import build_charts

        renderer = Mock()
        with tempfile.TemporaryDirectory() as output, patch.dict(sys.modules, {"readme_charts": renderer}):
            build_charts(self.dashboard, Path(output))
        calls = renderer.render_time_series.call_args_list
        self.assertEqual(len(calls), 11)
        for index, call in enumerate(calls[:9]):
            self.assertEqual(call.kwargs["style"], "stacked-events" if index % 3 == 0 else "stacked-stock")
            self.assertEqual(call.kwargs["series"], self.dashboard.sector_labels)
        for call in calls:
            self.assertTrue(call.kwargs["wide"])
            self.assertEqual(call.args[0].suffix, ".png")
        renderer.render_language_bars.assert_called_once()
        self.assertEqual(renderer.render_language_bars.call_args.args[0].name, "implementation-languages.png")

    @unittest.skipUnless(importlib.util.find_spec("matplotlib"), "optional chart renderer")
    def test_build_charts_writes_only_png_files(self):
        from render_readme import ASSETS, build_charts

        with tempfile.TemporaryDirectory() as output:
            build_charts(self.dashboard, Path(output))
            files = sorted((Path(output) / ASSETS).iterdir())
            self.assertEqual(len(files), 12)
            for path in files:
                with self.subTest(asset=path.name), path.open("rb") as image:
                    self.assertEqual(path.suffix, ".png")
                    self.assertEqual(image.read(8), b"\x89PNG\r\n\x1a\n")
                    chunk_size, chunk_type, width, height = struct.unpack(">I4sII", image.read(16))
                    self.assertEqual((chunk_size, chunk_type), (13, b"IHDR"))
                    self.assertEqual(width, 1800)
                    if path.name == "implementation-languages.png":
                        self.assertGreaterEqual(height, 480)
                    else:
                        self.assertEqual(height, 600)


if __name__ == "__main__":
    unittest.main()
