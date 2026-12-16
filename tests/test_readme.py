import importlib.util
import json
import re
import struct
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analytics
import daily
import metadata
from portfolio import RULES_ROOT, load_repository_groups
from readme_data import Period, Point, RepositoryVolume, portfolio_segments, read_dashboard, reporting_periods


TABULARIUM = "1375017353"
OTHER_REPOSITORY = "1"
CLOCK = "2026-03-08T02:03:00Z"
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


def file_flow(repository, paths, before=None, after=None, *, channel="non_merge"):
    basis = "a" * 64
    rows = [
        dict(observation("coverage.history_channel", repository), channel=channel, basis=basis),
        dict(observation("coverage.flow_paths", repository, value=paths), channel=channel, basis=basis),
        dict(observation("unique_changed_paths", repository, value=paths), channel=channel),
    ]
    for side, amount in (("before", before), ("after", after)):
        if amount is not None:
            rows.append(dict(observation(f"coverage.flow_{side}", repository), channel=channel, basis=basis))
            rows.append(daily.row(f"file_bytes_{side}", repository, value=amount, channel=channel, **PYTHON_FILE))
    return rows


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
        _date_axis(axes, ((date(2026, 1, 3), date(2026, 4, 4)),), wide=False)
        self.assertEqual([dates.num2date(tick).date() for tick in axes.get_xticks()], [
            date(2026, 2, 1), date(2026, 3, 1), date(2026, 4, 1),
        ])


class PortfolioSegmentsTests(unittest.TestCase):
    def test_latest_complete_leaders_keep_their_own_history_and_reconcile(self):
        repositories = [RepositoryVolume(str(i), f"Repo {i}", "data", (), Mock()) for i in range(1, 11)]
        points = (
            Point({"1": 60, "2": 1, "9": 6}, 3, 3),
            Point({}, 0, 3),
            Point({"10": 3, "9": 9, "8": 8, "7": 7, "6": 6, "5": 5, "4": 4, "3": 4, "2": 3, "1": 2}, 10, 10),
            Point({"1": 99}, 1, 10),
        )
        latest, layers = portfolio_segments(points, repositories)
        self.assertEqual(latest, 2)
        self.assertEqual([layer.name for layer in layers],
                         [f"Repo {i}" for i in (9, 8, 7, 6, 5, 3, 4, 2)] + ["Other repositories"])
        self.assertEqual([layer.repository_id for layer in layers], ["9", "8", "7", "6", "5", "3", "4", "2", None])
        self.assertEqual(layers[1].values, (0, None, 8, None))
        self.assertEqual(layers[-1].values, (60, None, 5, None))
        for i in (0, 2):
            self.assertEqual(sum(layer.values[i] for layer in layers), points[i].total)
        _, updated = portfolio_segments(points + (Point({"1": 99, "2": 0}, 2, 2),), repositories)
        self.assertEqual([layer.name for layer in updated], ["Repo 1", "Other repositories"])
        self.assertEqual(updated[0].values, (60, None, 2, None, 99))
        self.assertEqual(updated[1].values[-1], 0)

    def test_remainder_prefixes_preserve_history_and_fill_all_eight_positions(self):
        # Cover a display alias, a newly discovered repository and a name containing a non-prefix.
        names = {"1": "MANDAT-new", "1365000063": "renamed", "2": "MaDaRaIi-Pilot", "3": "non-mandat",
                 **{str(i): f"Repo-{i}" for i in range(4, 12)}}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "observations"
            metadata.write(metadata.path_for(evidence), [
                metadata.row(rid, repository=f"owner/{name}", visibility="public", created_at="2026-01-01T00:00:00Z")
                for rid, name in names.items()
            ])
            daily.write_day(evidence, "2026-01-01", [
                observation("coverage.discovery", value=len(names)),
                *(observation("repository_present", rid, value=1) for rid in names),
            ])
            rows = read_dashboard(root, through=date(2026, 1, 1)).repository_volume
        self.assertEqual({row.repository_id for row in rows}, set(names))
        self.assertEqual({row.repository_id for row in rows if row.remainder_only}, {"1", "2", "1365000063"})
        points = (Point({"1": 10, "4": 20}, 2, 2), Point({}, 0, 12),
                  Point({rid: 12 - i for i, rid in enumerate(names)}, 12, 12))
        latest, layers = portfolio_segments(points, rows)
        self.assertEqual(latest, 2)
        self.assertEqual([layer.repository_id for layer in layers], ["3", "4", "5", "6", "7", "8", "9", "10", None])
        self.assertEqual(layers[-1].values, (10, None, 12 + 11 + 10 + 1))
        for i in (0, 2):
            self.assertEqual(sum(layer.values[i] for layer in layers), points[i].total)
        _, only_remainder = portfolio_segments([Point({"1": 7}, 1, 1)], rows)
        self.assertEqual([(layer.repository_id, layer.values) for layer in only_remainder], [(None, (7,))])

    def test_empty_incomplete_and_confirmed_zero_are_distinct(self):
        self.assertEqual(portfolio_segments([], []), (None, ()))
        self.assertEqual(portfolio_segments([Point({"1": 4}, 1, 2)], []), (None, ()))
        self.assertEqual(portfolio_segments([Point({"1": 0}, 1, 1)], []), (0, ()))


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "optional chart renderer")
class ReadmeChartLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.taxonomy = load_repository_groups()

    def render_series(self, periods, points, *, interval="daily", style="stacked-events"):
        from readme_charts import render_time_series

        with patch("readme_charts._save_png") as save:
            render_time_series(
                Path("unused.png"), periods, points, title="Commits by sector", interval=interval,
                unit="commits", style=style, series={"data": "Data"}, colors=self.taxonomy.sector_colors, wide=True,
            )
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        return figure

    def test_partial_months_keep_full_calendar_cells_without_extending_evidence(self):
        from readme_charts import _calendar_bounds

        for year, month, days, following in (
            (2026, 12, (1, 15, 31), date(2027, 1, 1)),
            (2027, 1, (1, 15, 31), date(2027, 2, 1)),
            (2028, 2, (1, 15, 29), date(2028, 3, 1)),
        ):
            for day in days:
                with self.subTest(year=year, month=month, day=day):
                    as_of = date(year, month, day)
                    period = reporting_periods(as_of)["monthly"][-1]
                    self.assertEqual(_calendar_bounds((period,), "monthly"), (
                        (date(year, month, 1), following),
                    ))
                    self.assertEqual(period.end, as_of + timedelta(days=1))

    def test_first_and_last_weeks_use_full_cells_while_daily_dates_stay_exact(self):
        from readme_charts import _calendar_bounds

        periods = reporting_periods(date(2027, 1, 5))
        self.assertEqual(_calendar_bounds(periods["weekly"], "weekly"), (
            (date(2026, 12, 28), date(2027, 1, 4)),
            (date(2027, 1, 4), date(2027, 1, 11)),
        ))
        self.assertEqual(periods["weekly"][0].start, date(2027, 1, 1))
        self.assertEqual(periods["weekly"][-1].end, date(2027, 1, 6))
        monday = reporting_periods(date(2026, 12, 7))["weekly"][-1]
        self.assertEqual(_calendar_bounds((monday,), "weekly"), (
            (date(2026, 12, 7), date(2026, 12, 14)),
        ))
        self.assertEqual(_calendar_bounds(periods["daily"], "daily"),
                         tuple((period.start, period.end) for period in periods["daily"]))

    def test_exclusive_year_end_and_padding_do_not_add_a_month_tick(self):
        from matplotlib import dates

        for as_of, count, first_label, last_label in (
            (date(2026, 12, 7), 12, "Jan", "Dec"),
            (date(2027, 1, 1), 13, "Jan\n2026", "Jan\n2027"),
        ):
            with self.subTest(as_of=as_of):
                periods = reporting_periods(as_of)["monthly"]
                figure = self.render_series(periods, (Point({}, 0, 1),) * len(periods), interval="monthly")
                axes = figure.axes[0]
                ticks = axes.get_xticks()
                self.assertEqual(len(ticks), count)
                self.assertTrue(all(dates.num2date(tick).day == 1 for tick in ticks))
                self.assertEqual(axes.xaxis.get_major_formatter()(ticks[0], 0), first_label)
                self.assertEqual(axes.xaxis.get_major_formatter()(ticks[-1], count - 1), last_label)

    def test_event_and_stock_bars_align_with_room_at_both_calendar_edges(self):
        from matplotlib.dates import date2num

        periods = (Period(date(2026, 11, 1), date(2026, 12, 1)),
                   Period(date(2026, 12, 1), date(2026, 12, 8)))
        points = (Point({"data": 5}, 1, 1), Point({"data": 7}, 1, 1))
        geometries = []
        for style in ("stacked-events", "stacked-stock"):
            figure = self.render_series(periods, points, interval="monthly", style=style)
            axes = figure.axes[0]
            left, right = axes.get_xlim()
            self.assertLess(left, date2num(date(2026, 11, 1)))
            self.assertGreater(right, date2num(date(2027, 1, 1)))
            self.assertAlmostEqual(date2num(date(2026, 11, 1)) - left,
                                   right - date2num(date(2027, 1, 1)))
            bars = [(bar.get_x(), bar.get_width(), bar.get_height()) for bar in axes.patches]
            self.assertEqual(len(bars), 2)
            self.assertEqual([height for _, _, height in bars], [5, 7])
            self.assertAlmostEqual(bars[0][0] + bars[0][1] / 2, date2num(date(2026, 11, 16)))
            self.assertAlmostEqual(bars[1][0] + bars[1][1] / 2, date2num(date(2026, 12, 16)) + 0.5)
            self.assertEqual([width for _, width, _ in bars], [22.5, 23.25])
            self.assertTrue(all(left < x < x + width < right for x, width, _ in bars))
            geometries.append(bars)
        self.assertEqual(*geometries)

    def test_zero_subtotal_and_gap_remain_distinct_at_their_calendar_centers(self):
        from math import isnan
        from matplotlib.collections import PathCollection
        from matplotlib.dates import date2num

        periods = tuple(Period(date(2026, 1, day), date(2026, 1, day + 1)) for day in range(1, 5))
        points = (Point({"data": 0}, 1, 1), Point({"data": 7}, 0, 1),
                  Point({}, 0, 1), Point({"data": 4}, 1, 1))
        positions = [date2num(period.start) + 0.5 for period in periods]
        for style in ("stacked-events", "stacked-stock", "line"):
            with self.subTest(style=style):
                axes = self.render_series(periods, points, style=style).axes[0]
                markers = sorted(tuple(offset) for collection in axes.collections
                                 if isinstance(collection, PathCollection) for offset in collection.get_offsets())
                self.assertEqual(markers, [(positions[0], 0), (positions[1], 7)])
                if style == "line":
                    values = axes.lines[0].get_ydata()
                    self.assertEqual(list(axes.lines[0].get_xdata()), positions)
                    self.assertEqual((values[0], values[3]), (0, 4))
                    self.assertTrue(isnan(values[1]) and isnan(values[2]))
                else:
                    self.assertEqual([bar.get_height() for bar in axes.patches], [7, 4])

    def test_daily_line_marks_internal_and_trailing_gaps_above_the_data(self):
        from math import isnan
        from matplotlib.collections import LineCollection
        from matplotlib.dates import date2num

        periods = reporting_periods(date(2026, 12, 14))["daily"][-7:]
        missing = Point({}, 0, 1)
        points = (missing, Point({"data": 0}, 1, 1), missing, missing,
                  Point({"data": 1}, 1, 1), Point({"data": 2}, 1, 1), missing)
        figure = self.render_series(periods, points, style="line")
        axes = figure.axes[0]
        self.assertIsNone(axes.lines[0].get_alpha())
        self.assertEqual(axes.collections[0].get_alpha(), 0.11)
        self.assertEqual([None if isnan(v) else v for v in axes.lines[0].get_ydata()],
                         [None, 0, None, None, 1, 2, None])
        marks, = [c for c in axes.collections if isinstance(c, LineCollection)]
        self.assertEqual([segment[0, 0] for segment in marks.get_segments()],
                         [date2num(periods[i].start) + 0.5 for i in (2, 3, 6)])
        self.assertIs(marks.get_transform(), axes.get_xaxis_transform())
        self.assertIn("Missing daily data", [text.get_text() for text in figure.legends[0].texts])
        empty = self.render_series(periods, (missing,) * len(periods), style="line")
        self.assertFalse(any(isinstance(c, LineCollection) for c in empty.axes[0].collections))

    def test_bar_opacity_matches_legends_and_preserves_partial_counts(self):
        from matplotlib.colors import to_hex
        from readme_charts import render_language_bars

        periods = (Period(date(2026, 1, 1), date(2026, 1, 2)),)
        series = self.render_series(periods, (Point({"data": 3}, 1, 1),))
        bar, = series.axes[0].patches
        self.assertEqual(to_hex(bar.get_facecolor()), self.taxonomy.sector_colors["data"])
        self.assertEqual(bar.get_facecolor(), series.legends[0].get_patches()[0].get_facecolor())
        self.assertTrue(0 < bar.get_alpha() < 1)
        with patch("readme_charts._save_png") as save:
            render_language_bars(Path("unused.png"), [("Python", 3, True), ("C", 2, False)], title="Languages")
        languages = save.call_args.args[0]
        self.addCleanup(languages.clear)
        full, partial = languages.axes[0].patches
        self.assertEqual(full.get_facecolor(), languages.legends[0].get_patches()[0].get_facecolor())
        self.assertEqual(full.get_alpha(), bar.get_alpha())
        self.assertTrue(0 < partial.get_alpha() < full.get_alpha())

    def test_language_header_has_fixed_height_for_empty_and_long_rankings(self):
        from readme_charts import render_language_bars

        for count, height in ((0, 540), (13, 1020)):
            with self.subTest(count=count), patch("readme_charts._save_png") as save:
                entries = [(f"Language {index}", 20 - index, True) for index in range(count)]
                render_language_bars(Path("unused.png"), entries, title="Implementation files by language")
                figure = save.call_args.args[0]
                self.addCleanup(figure.clear)
                self.assertAlmostEqual(figure.bbox.height, height)
                self.assertEqual([text.get_text() for text in figure.texts], ["Implementation files by language"])

    def test_portfolio_layers_use_uniform_opacity_and_stable_shades_and_leave_gaps(self):
        from math import isnan
        from matplotlib.colors import to_rgba
        from matplotlib.lines import Line2D
        from matplotlib.patches import Rectangle
        from readme_charts import _TOTAL_LINE, render_portfolio_total

        day = date(2026, 5, 15)
        periods = reporting_periods(day)["monthly"]
        mib = 1 << 20
        lin_core = "1124795931"
        points = (
            Point({TABULARIUM: mib}, 1, 1), Point({}, 0, 2), Point({lin_core: mib}, 1, 2),
            Point({TABULARIUM: mib, lin_core: mib}, 2, 2), Point({TABULARIUM: mib, lin_core: mib // 2}, 2, 2),
        )
        repositories = [RepositoryVolume(rid, name, "data", (), Mock())
                        for rid, name in ((TABULARIUM, "A"), (lin_core, "LongName" * 10))]
        latest, layers = portfolio_segments(points, repositories)
        with patch("readme_charts._save_png") as save:
            render_portfolio_total(Path("unused.png"), periods, points, layers, latest=latest,
                                   unit="MiB", title="Tracked file volume", taxonomy=self.taxonomy,
                                   observed_days=frozenset({day}))
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        axes, = figure.axes
        self.assertEqual([tick.get_text() for tick in axes.get_xticklabels()], ["Jan", "Feb", "Mar", "Apr", "May"])
        first, gap, partial, april, may = axes.lines[0].get_ydata()
        self.assertEqual((first, april, may), (1, 2, 1.5))
        self.assertTrue(isnan(gap) and isnan(partial))
        fills = [to_rgba(self.taxonomy.repository_color(rid), 0.60) for rid in (lin_core, TABULARIUM)]
        self.assertNotEqual(*fills)
        self.assertFalse(axes.images)
        for layer, fill, center in zip(axes.collections[:2], fills, (0.375, 1.25), strict=True):
            self.assertEqual(layer.get_facecolors().tolist(), [list(fill)])
            self.assertEqual(len(layer.get_edgecolors()), 0)
            self.assertFalse(any(path.contains_point((1.5, center)) for path in layer.get_paths()))
            self.assertTrue(any(path.contains_point((3.5, center)) for path in layer.get_paths()))
        self.assertEqual([bar.get_x() + bar.get_width() / 2 for bar in axes.patches], [0, 0])
        self.assertEqual([bar.get_facecolor() for bar in axes.patches], fills)
        self.assertTrue(all(bar.get_edgecolor()[3] == 0 for bar in axes.patches))
        swatches = [a.get_facecolor() for a in figure.artists if isinstance(a, Rectangle)]
        connectors = [a.get_color() for a in figure.artists if isinstance(a, Line2D) and len(a.get_xdata()) == 4]
        self.assertEqual(swatches, fills[::-1])
        self.assertEqual(connectors, swatches)
        self.assertEqual(list(axes.collections[2].get_offsets()[0]), [4, 1.5])
        self.assertEqual(axes.lines[0].get_color(), _TOTAL_LINE)
        self.assertNotEqual(_TOTAL_LINE, figure.texts[-1].get_color())
        self.assertEqual(tuple(axes.collections[2].get_facecolors()[0]), to_rgba(_TOTAL_LINE))
        self.assertEqual(tuple(axes.collections[3].get_edgecolors()[0]), to_rgba(_TOTAL_LINE))
        labels = [text.get_text() for text in figure.texts]
        self.assertIn("1.0", labels)
        self.assertIn("0.5", labels)
        self.assertEqual(labels[-2:], ["Total", "1.5"])
        self.assertTrue(any(label.endswith("…") for label in labels))

    def test_eight_leaders_and_remainder_fit_above_the_portfolio_total(self):
        from readme_charts import render_portfolio_total

        periods = reporting_periods(date(2026, 2, 1))["monthly"]
        repositories = [RepositoryVolume(str(i), f"Repo {i}", "others", (), Mock()) for i in range(1, 11)]
        points = (Point({str(i): 11 - i for i in range(1, 11)}, 10, 10),) * len(periods)
        latest, layers = portfolio_segments(points, repositories)
        with patch("readme_charts._save_png") as save:
            render_portfolio_total(Path("unused.png"), periods, points, layers, latest=latest,
                                   unit="Files", title="Tracked files", taxonomy=self.taxonomy)
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        renderer = figure.canvas.get_renderer()
        names = ["Repository", *(f"Repo {i}" for i in range(1, 9)), "Other repositories", "Total"]
        boxes = [text.get_window_extent(renderer) for text in figure.texts if text.get_text() in names]
        self.assertEqual(len(boxes), len(names))
        self.assertTrue(all(upper.y0 > lower.y1 for upper, lower in zip(boxes, boxes[1:])))
        self.assertGreater(boxes[-2].y0, figure.artists[-1].get_window_extent(renderer).y1)

    def test_portfolio_axis_keeps_both_endpoints_and_labels_readable_across_years(self):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from readme_charts import render_portfolio_total

        for day, last in ((date(2027, 1, 1), "Jan\n2027"), (date(2027, 10, 4), "Oct\n2027"),
                          (date(2028, 12, 31), "Dec\n2028")):
            with self.subTest(day=day), patch("readme_charts._save_png") as save:
                periods = reporting_periods(day)["monthly"]
                points = (Point({}, 0, 1),) * len(periods)
                render_portfolio_total(Path("unused.png"), periods, points, (), latest=None,
                                       unit="Files", title="Tracked files", taxonomy=self.taxonomy)
                figure = save.call_args.args[0]
                self.addCleanup(figure.clear)
                renderer = FigureCanvasAgg(figure).get_renderer()
                labels = figure.axes[0].get_xticklabels()
                self.assertEqual(labels[0].get_text(), "Jan\n2026")
                self.assertEqual(labels[-1].get_text(), last)
                borders = [label.get_window_extent(renderer) for label in labels]
                self.assertTrue(all(left.x1 < right.x0 for left, right in zip(borders, borders[1:])))

    def test_portfolio_marks_an_earlier_complete_checkpoint(self):
        from readme_charts import render_portfolio_total

        periods = reporting_periods(date(2026, 2, 1))["monthly"]
        points = (Point({"1": 1234}, 1, 1), Point({}, 0, 1))
        latest, layers = portfolio_segments(points, [RepositoryVolume("1", "A", "others", (), Mock())])
        with patch("readme_charts._save_png") as save:
            render_portfolio_total(Path("unused.png"), periods, points, layers, latest=latest,
                                   unit="Files", title="Tracked files", taxonomy=self.taxonomy)
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        self.assertFalse(figure.axes[0].images)
        labels = [text.get_text() for text in figure.texts]
        self.assertIn("Last complete · 31 Jan 2026", labels)
        self.assertEqual(labels[-2:], ["Total", "1,234"])

    def test_repository_volume_distinguishes_coverage_and_normalizes_each_activity_row(self):
        from math import log1p
        from matplotlib.colors import to_rgb, to_rgba
        from readme_charts import _DARK, render_repository_volume

        periods = reporting_periods(date(2026, 2, 15))["weekly"]
        rows = []
        for rid, multiplier, current in (("1", 1, 1_000_000), ("2", 10, 1)):
            activity = (None, Point({rid: 0}, 2, 2), Point({}, 0, 2),
                        Point({rid: 500 * multiplier}, 1, 2),
                        *(Point({rid: value * multiplier}, 2, 2) for value in (1, 10, 100)))
            observed = analytics.Scope("2026-02-15", rid, "", current, "complete",
                                       observed_at="2026-02-16T02:03:00Z", provenance="observed")
            rows.append(RepositoryVolume(rid, f"Repository {rid}", "others", activity, observed))
        with patch("readme_charts._save_png") as save:
            render_repository_volume(Path("unused.png"), periods, rows,
                                     taxonomy=self.taxonomy, title="Weekly changed file volume by repository")
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        labels = [text.get_text() for text in figure.texts]
        self.assertIn("MiB", labels)
        self.assertIn("1.0", labels)
        self.assertIn("0.0", labels)
        self.assertFalse(any("observed" in label.lower() for label in labels))
        self.assertNotIn("16 Feb 2026 UTC", labels)
        self.assertFalse(any("KiB" in label or "GiB" in label for label in labels))
        self.assertTrue(any("logarithmic" in label.lower() for label in labels))
        self.assertTrue(any("1 Jan 2026–15 Feb 2026 UTC" in label for label in labels))
        self.assertAlmostEqual(figure.axes[0].bbox.x0, 390)
        self.assertAlmostEqual(figure.axes[0].bbox.x1, 1610)
        cells = figure.axes[0].patches
        self.assertEqual(len(cells), 14)
        for index in range(7):
            self.assertEqual(cells[index].get_facecolor(), cells[index + 7].get_facecolor())
            self.assertEqual(cells[index].get_hatch(), cells[index + 7].get_hatch())
        self.assertEqual(cells[0].get_facecolor()[3], 0)
        self.assertGreater(cells[1].get_facecolor()[3], 0)
        self.assertFalse(cells[1].get_hatch())
        self.assertTrue(all(not cell.get_hatch() for cell in cells))
        self.assertEqual(len({cell.get_facecolor() for cell in cells[:4]}), 4)
        self.assertEqual(cells[6].get_facecolor(), to_rgba(self.taxonomy.sector_colors["others"]))
        base, peak = to_rgb(_DARK), to_rgb(self.taxonomy.sector_colors["others"])
        strengths = []
        for index, ratio in zip((4, 5, 6), (0.01, 0.1, 1.0), strict=True):
            strength = 0.30 + 0.70 * log1p(100 * ratio) / log1p(100)
            color = cells[index].get_facecolor()
            for actual, low, high in zip(color[:3], base, peak, strict=True):
                self.assertAlmostEqual(actual, low + (high - low) * strength)
            strengths.append((color[0] - base[0]) / (peak[0] - base[0]))
            if ratio < 1:
                self.assertGreater(strengths[-1], 0.30 + 0.70 * ratio)
        self.assertTrue(all(low < high for low, high in zip(strengths, strengths[1:])))
        self.assertGreater(strengths[0], 0.4)

    def test_repository_volume_uses_log_activity_ratios_and_keeps_zero_rows_dark(self):
        from matplotlib.colors import to_rgba
        from readme_charts import render_repository_volume

        periods = reporting_periods(date(2026, 1, 25))["weekly"]
        rows = []
        for rid, values in (("1", (100, 200, 150, 100)), ("2", (1000, 2000, 1500, 1000)),
                            ("3", (50, 50, 50, 50)), ("4", (0, 0, 0, 0))):
            activity = tuple(Point({rid: value}, 2, 2) for value in values)
            rows.append(RepositoryVolume(rid, rid, "others", activity,
                                         analytics.Scope("2026-01-25", rid, "", 1 << 30, "complete")))
        with patch("readme_charts._save_png") as save:
            render_repository_volume(Path("unused.png"), periods, rows,
                                     taxonomy=self.taxonomy, title="Weekly changed file volume by repository")
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        colors = [cell.get_facecolor() for cell in figure.axes[0].patches]
        self.assertEqual(colors[:4], colors[4:8])
        self.assertEqual(colors[0], colors[3])
        self.assertEqual(colors[8:12], [to_rgba(self.taxonomy.sector_colors["others"])] * 4)
        self.assertEqual(colors[12:], [colors[12]] * 4)
        self.assertNotEqual(colors[12], colors[0])
        self.assertNotEqual(colors[0], colors[1])
        self.assertEqual(colors[1], to_rgba(self.taxonomy.sector_colors["others"]))
        for low, high, middle in zip(colors[0][:3], colors[1][:3], colors[2][:3], strict=True):
            self.assertGreater(middle, (low + high) / 2)
            self.assertLess(middle, high)
        labels = [text.get_text() for text in figure.texts]
        self.assertIn("1,024.0", labels)
        self.assertIn("MiB", labels)

    def test_heatmap_mutes_smaller_peaks_without_losing_weak_weeks_or_coverage_marks(self):
        from dataclasses import replace
        from readme_charts import render_repository_volume

        periods = reporting_periods(date(2026, 2, 15))["weekly"]
        groups = replace(self.taxonomy, shades={"1": 0, "2": 48})
        rows = []
        for rid, scale in (("1", 1_000), ("2", 1)):
            activity = (None, Point({}, 0, 1), Point({rid: 2}, 1, 2),
                        *(Point({rid: scale * value}, 1, 1) for value in (0, 1, 100, 1_000)))
            rows.append(RepositoryVolume(rid, rid, "others", activity,
                                         analytics.Scope("2026-02-15", rid, "", scale, "complete")))
        with patch("readme_charts._save_png") as save:
            render_repository_volume(Path("unused.png"), periods, rows, taxonomy=groups, title="Weekly volume")
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        colors = [cell.get_facecolor() for cell in figure.axes[0].patches]
        large, small = colors[:7], colors[7:]
        self.assertEqual(large[:4], small[:4])
        self.assertEqual(len(set(small)), 7)
        self.assertLess(sum(small[4]), sum(small[5]))
        self.assertLess(sum(small[5]), sum(small[6]))
        self.assertLess(sum(small[6]), sum(large[6]))

    def test_overlapping_projects_share_one_row_and_use_the_configured_legend_and_shade(self):
        from matplotlib.colors import to_hex
        from matplotlib.lines import Line2D
        from readme_charts import render_repository_volume

        config = json.loads((RULES_ROOT / "repository_groups.json").read_text())
        config["repositories"][TABULARIUM].update(projects=["private", "capital_management"], shade=50)
        config["sectors"]["data"]["color"] = "#115599"
        config["project_color"] = "#ffeecc"
        config["projects"]["private"]["symbol"] = "★"
        with tempfile.TemporaryDirectory() as output:
            root = Path(output)
            (root / "classification").mkdir()
            (root / "classification" / "repository_groups.json").write_text(json.dumps(config))
            groups = read_dashboard(root).taxonomy
        periods = reporting_periods(date(2026, 1, 4))["weekly"]
        rows = [RepositoryVolume(TABULARIUM, "LongName" * 10, "data", (Point({TABULARIUM: 1}, 1, 1),),
                                 analytics.Scope("2026-01-04", TABULARIUM, "", 100, "complete"))]
        with patch("readme_charts._save_png") as save:
            render_repository_volume(Path("unused.png"), periods, rows, taxonomy=groups, title="Weekly volume")
        figure = save.call_args.args[0]
        self.addCleanup(figure.clear)
        cell, = figure.axes[0].patches
        self.assertEqual(groups.repository_color(TABULARIUM), "#88aacc")
        self.assertEqual(to_hex(cell.get_facecolor()), "#2e5a88")
        name, = [t for t in figure.texts if t.get_text().endswith("…")]
        self.assertEqual(to_hex(name.get_color()), "#4c78a6")
        renderer = figure.canvas.get_renderer()
        icons = [artist for artist in figure.artists if isinstance(artist, Line2D)]
        self.assertEqual(len(icons), 4)
        self.assertTrue(all(icon.get_markerfacecolor() == "#ffeecc" for icon in icons))
        marks = sorted((icon for icon in icons if icon.get_ydata()[0] == name.get_position()[1]),
                       key=lambda icon: icon.get_xdata()[0])
        self.assertEqual([m.get_label() for m in marks], ["capital_management", "private"])
        self.assertGreater(marks[0].get_window_extent(renderer).x0, 0)
        self.assertLess(marks[0].get_window_extent(renderer).x1, marks[1].get_window_extent(renderer).x0)
        self.assertLess(marks[1].get_window_extent(renderer).x1, name.get_window_extent(renderer).x0)
        for mark in marks:
            twin, = [icon for icon in icons if icon is not mark and icon.get_label() == mark.get_label()]
            self.assertIs(mark.get_marker(), twin.get_marker())
        legend, = [t for t in figure.texts if t.get_text() == "Area"]
        subtitle, = [t for t in figure.texts if "one cell" in t.get_text()]
        texts = [t.get_text() for t in figure.texts]
        self.assertIn("Capital Management", texts)
        self.assertIn("Private", texts)
        self.assertNotIn("Cybersecurity", texts)
        self.assertGreater(legend.get_window_extent(renderer).x0, subtitle.get_window_extent(renderer).x1)

    def test_repository_volume_accepts_empty_and_unmeasured_activity(self):
        from readme_charts import render_repository_volume

        periods = reporting_periods(date(2026, 1, 4))["weekly"]
        unknown = analytics.Scope("2026-01-04", "1", "", None, "not_observed")
        zero = analytics.Scope("2026-01-04", "2", "", 0, "complete")
        for calendar, rows in (
            ((), ()),
            (periods, (RepositoryVolume("1", "Unknown", "others", (Point({}, 0, 2),), unknown),
                       RepositoryVolume("2", "Empty", "others", (Point({"2": 0}, 2, 2),), zero))),
        ):
            with self.subTest(rows=len(rows)), patch("readme_charts._save_png") as save:
                render_repository_volume(Path("unused.png"), calendar, rows,
                                         taxonomy=self.taxonomy, title="Weekly changed file volume by repository")
            save.assert_called_once()
            figure = save.call_args.args[0]
            self.addCleanup(figure.clear)
            self.assertEqual(figure.bbox.width, 1800)
            if rows:
                self.assertTrue(all(not cell.get_hatch() for cell in figure.axes[0].patches))
                self.assertNotEqual(figure.axes[0].patches[0].get_facecolor(),
                                    figure.axes[0].patches[1].get_facecolor())
                self.assertNotIn("date unknown", [text.get_text() for text in figure.texts])


class ReadmeRepositoryVolumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence = root / "observations"
        appdock = "1252551768"
        repositories = (appdock, TABULARIUM, "1", "2", "3", "4")
        clock = "2026-01-12T02:03:00Z"
        metadata.write(metadata.path_for(evidence), [
            metadata.row(rid, repository=f"owner/{name}", visibility="public",
                         created_at=f"2026-01-{created:02d}T00:00:00Z")
            for rid, name, created in ((appdock, "renamed-app", 3), (TABULARIUM, "tabularium", 6),
                                       ("1", "omega", 1), ("2", "zero", 1), ("3", "new", 12),
                                       ("4", "missing", 1))
        ])

        def stock(rid, amount, *, partial=False):
            return [
                daily.row("coverage.stock_bytes", rid, value=1 if amount else 0,
                          status="partial" if partial else "complete", observed_at=clock,
                          time_basis="source_observation", expected=2 if partial else None),
                daily.row("file_bytes_present", rid, value=amount, **PYTHON_FILE),
            ]

        _, old_observed_checks = daily.merge_state(evidence, "2026-01-04", stock("4", 9))
        _, historical_checks = daily.merge_state(
            evidence, "2026-01-11", [*stock(TABULARIUM, 200), *stock("1", 60, partial=True), *stock("2", 0)],
            source="reconstructed",
        )
        observed = [
            row for rid, amount in ((appdock, 30), (TABULARIUM, 400), ("1", 50), ("2", 0), ("3", 7))
            for row in stock(rid, amount, partial=rid == "1")
        ]
        _, observed_checks = daily.merge_state(evidence, "2026-01-11", observed)
        for day in range(1, 12):
            ordinary, merge = {1: (3, 1), 4: (2, 3), 5: (1, 2), 11: (4, 1)}.get(day, (0, 0))
            before, after = {1: (10, 20), 4: (3, 7), 5: (4, 6), 11: (1, 3)}.get(day, (0, 0))
            rows = [
                *commit_counts(TABULARIUM, ordinary, merge), *commit_counts("2", 0, 0),
                *file_flow(TABULARIUM, int(bool(before + after)), before, after),
                *file_flow("2", 0, 0, 0),
            ]
            if day not in (2, 9):
                rows.extend(commit_counts("1", {3: 8, 10: 13}.get(day, 0), 0))
                before, after = {3: (3, 5), 10: (4, 9)}.get(day, (0, 0))
                rows.extend(file_flow("1", int(bool(before + after)), before, after))
            if day in (3, 4):
                before, after = {3: (2, 4), 4: (1, 2)}[day]
                rows.extend(commit_counts(appdock, {3: 2, 4: 1}[day], 0))
                rows.extend(file_flow(appdock, int(bool(before + after)), before, after))
            if day == 4:
                rows.extend([*old_observed_checks,
                             *file_flow(TABULARIUM, 1, 500, 700, channel="merge_first_parent")])
            if day == 11:
                rows.extend([
                    *historical_checks, *observed_checks,
                    observation("coverage.discovery", value=len(repositories)),
                    *(observation("repository_present", rid, value=1) for rid in repositories),
                ])
            daily.write_day(evidence, f"2026-01-{day:02d}", rows)
        cls.dashboard = read_dashboard(root, through=date(2026, 1, 11))
        cls.volumes = {entry.repository_id: entry for entry in cls.dashboard.repository_volume}
        cls.clock = clock

    def test_weekly_activity_sums_both_ordinary_endpoints_and_excludes_merges(self):
        self.assertEqual(self.dashboard.rows["weekly"].periods, (
            Period(date(2026, 1, 1), date(2026, 1, 5)), Period(date(2026, 1, 5), date(2026, 1, 12)),
        ))
        volume = self.volumes[TABULARIUM]
        self.assertEqual(volume.activity, (Point({TABULARIUM: 40}, 8, 8), Point({TABULARIUM: 14}, 14, 14)))
        self.assertEqual((volume.observed.value, volume.observed.provenance, volume.observed.observed_at),
                         (400, "observed", self.clock))

    def test_first_week_excludes_pre_creation_gaps_without_carrying_later_values(self):
        appdock = self.volumes["1252551768"]
        self.assertEqual(appdock.activity[0], Point({"1252551768": 9}, 4, 4))
        self.assertEqual(appdock.activity[1], Point({}, 0, 14))
        self.assertIsNone(appdock.activity[1].total)
        self.assertEqual(appdock.observed.value, 30)
        unknown = self.volumes["4"].observed
        self.assertIsNone(unknown.value)
        self.assertEqual(unknown.status, "not_observed")
        self.assertFalse(unknown.state_carried)

    def test_zero_partial_and_before_applicable_history_remain_distinct(self):
        zero = self.volumes["2"]
        self.assertTrue(all((point.total, point.complete) == (0, True) for point in zero.activity))
        self.assertEqual((zero.observed.value, zero.observed.status), (0, "complete"))
        partial = self.volumes["1"]
        self.assertEqual(partial.activity, (Point({"1": 8}, 6, 8), Point({"1": 13}, 12, 14)))
        self.assertTrue(all(not point.complete for point in partial.activity))
        self.assertEqual((partial.observed.value, partial.observed.status, partial.observed.observed_at),
                         (50, "partial", self.clock))
        newborn = self.volumes["3"]
        self.assertEqual(newborn.activity, (None, None))
        self.assertEqual((newborn.observed.value, newborn.observed.status, newborn.observed.observed_at),
                         (7, "complete", self.clock))

    def test_imported_history_precedes_creation_and_matches_weekly_sector_volume(self):
        imported = self.volumes[TABULARIUM].activity[0]
        self.assertEqual((imported.total, imported.complete), (40, True))
        for index, weekly in enumerate(self.dashboard.rows["weekly"].volume):
            totals = {}
            complete = expected = 0
            for row in self.dashboard.repository_volume:
                point = row.activity[index]
                if point is None:
                    continue
                if point.total is not None:
                    totals[row.sector] = totals.get(row.sector, 0) + point.total
                complete += point.complete_scopes
                expected += point.expected_scopes
            self.assertEqual(weekly, Point(totals, complete, expected))

    def test_portfolio_labels_groups_and_current_size_order(self):
        rows = self.dashboard.repository_volume
        self.assertEqual([(entry.repository_id, entry.name, entry.sector) for entry in rows], [
            ("1252551768", "AppDock", "platforms"), (TABULARIUM, "Tabularium", "data"),
            ("1", "omega", "others"), ("3", "new", "others"),
            ("2", "zero", "others"), ("4", "missing", "others"),
        ])

    def test_empty_archive_keeps_repository_volume_empty(self):
        with tempfile.TemporaryDirectory() as output:
            dashboard = read_dashboard(Path(output), through=date(2026, 1, 11))
        self.assertIsNone(dashboard.as_of)
        self.assertEqual(dashboard.repository_volume, ())


class ReadmeDashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        root = Path(directory.name)
        evidence = root / "observations"
        cls.evidence = evidence
        metadata.write(metadata.path_for(evidence), [
            metadata.row(OTHER_REPOSITORY, repository="owner/other", visibility="public",
                         created_at="2026-01-05T00:00:00Z"),
        ])
        daily.write_day(evidence, "2026-01-02", commit_counts(TABULARIUM, 0, 0))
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
            *file_flow(TABULARIUM, 3, 10, 20),
            *file_flow(TABULARIUM, 99, 500, 600, channel="merge_first_parent"),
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
            *file_flow(TABULARIUM, 0, 0, 0), *file_flow(OTHER_REPOSITORY, 0, 0, 0),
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
            *commit_counts(TABULARIUM, 1, 0), *commit_counts(OTHER_REPOSITORY, 0, 0),
            *file_flow(TABULARIUM, 1, 9), *file_flow(OTHER_REPOSITORY, 0, 0, 0),
        ])
        cls.dashboard = read_dashboard(root, through=date(2026, 1, 6))

    def test_current_evidence_keeps_zero_subtotal_and_gap_distinct(self):
        row = self.dashboard.rows["daily"]
        partial_zero, prior, reconstructed_day, zero, latest = row.commits[-5:]
        self.assertEqual((partial_zero.total, partial_zero.complete), (0, False))
        self.assertIsNone(prior.total)
        self.assertEqual((reconstructed_day.total, reconstructed_day.complete), (7, False))
        self.assertEqual((zero.total, zero.complete), (0, True))
        self.assertEqual((latest.total, latest.complete), (1, True))
        self.assertEqual(self.dashboard.rows["monthly"].commits[-1].total, 8)

    def test_daily_file_metrics_use_ordinary_paths_and_both_endpoint_scopes(self):
        row = self.dashboard.rows["daily"]
        for points, expected in (
            (row.files, [(None, False), (3, True), (0, True), (1, True)]),
            (row.volume, [(None, False), (30, True), (0, True), (9, False)]),
        ):
            self.assertEqual([(point.total, point.complete) for point in points[-4:]], expected)
        incomplete_volume = row.volume[-1]
        self.assertEqual((incomplete_volume.complete_scopes, incomplete_volume.expected_scopes), (3, 4))

    def test_period_file_metrics_keep_known_subtotals_and_endpoint_coverage(self):
        monthly = self.dashboard.rows["monthly"]
        weekly = self.dashboard.rows["weekly"]
        for points, expected in (
            (monthly.files, [Point({"data": 4, "others": 0}, 5, 7)]),
            (monthly.volume, [Point({"data": 39, "others": 0}, 9, 14)]),
            (weekly.files, [Point({"data": 3}, 1, 3), Point({"data": 1, "others": 0}, 4, 4)]),
            (weekly.volume, [Point({"data": 30}, 2, 6), Point({"data": 9, "others": 0}, 7, 8)]),
        ):
            self.assertEqual(list(points), expected)

    def test_portfolio_prefix_starts_in_2026_and_preserves_coverage_across_a_gap(self):
        with tempfile.TemporaryDirectory() as output:
            root = Path(output)
            evidence = root / "observations"
            metadata.write(metadata.path_for(evidence), [
                metadata.row(TABULARIUM, repository="owner/tabularium", visibility="public",
                             created_at="2026-01-04T00:00:00Z"),
                metadata.row(OTHER_REPOSITORY, repository="owner/other", visibility="public",
                             created_at="2026-01-06T00:00:00Z"),
            ])
            daily.write_day(evidence, "2025-10-29", [
                daily.row("coverage.reconstructed_range", TABULARIUM, item="history", status="complete",
                          observed_at=CLOCK, time_basis="git_reconstruction",
                          scope_start_utc="2025-10-28", scope_end_utc="2025-10-29"),
            ])
            daily.write_day(evidence, "2025-10-30", [
                *commit_counts(TABULARIUM, 4, 2), *file_flow(TABULARIUM, 2, 4, 8),
            ])
            daily.write_day(evidence, "2025-12-31", commit_counts(TABULARIUM, 3, 1))
            daily.write_day(evidence, "2026-01-23", [
                daily.row("coverage.reconstructed_range", TABULARIUM, item="flow", status="complete",
                          observed_at=CLOCK, time_basis="git_reconstruction",
                          scope_start_utc="2026-01-01", scope_end_utc="2026-01-23"),
            ])
            daily.write_day(evidence, "2026-01-24", [
                *commit_counts(TABULARIUM, 1, 0), *file_flow(TABULARIUM, 2, 4, 8),
            ])
            daily.write_day(evidence, "2026-01-25", [
                *commit_counts(TABULARIUM, 1, 0), *file_flow(TABULARIUM, 2, 8, 10),
            ])
            daily.write_day(evidence, "2026-01-30", [
                daily.row("coverage.reconstructed_range", repository, item="flow", status="complete",
                          observed_at=CLOCK, time_basis="git_reconstruction",
                          scope_start_utc=start, scope_end_utc="2026-01-30")
                for repository, start in ((TABULARIUM, "2026-01-26"), (OTHER_REPOSITORY, "2026-01-06"))
            ])
            daily.write_day(evidence, "2026-01-31", [
                *commit_counts(TABULARIUM, 2, 1), *file_flow(TABULARIUM, 2, 6, 20),
                *commit_counts(OTHER_REPOSITORY, 2, 0), *file_flow(OTHER_REPOSITORY, 1, 0, 13),
            ])
            reconstructed = []
            for repository, files, volume in ((TABULARIUM, 2, 25), (OTHER_REPOSITORY, 1, 10)):
                reconstructed.extend([
                    observation("coverage.stock_files_detail", repository, value=files),
                    dict(observation("files_present", repository, value=files), **PYTHON_FILE),
                    observation("coverage.stock_bytes", repository, value=files),
                    dict(observation("file_bytes_present", repository, value=volume), **PYTHON_FILE),
                ])
            _, checks = daily.merge_state(evidence, "2026-03-06", reconstructed, source="reconstructed")
            daily.write_day(evidence, "2026-03-06", [
                *checks,
                observation("coverage.discovery", value=2),
                observation("repository_present", TABULARIUM, value=1),
                observation("repository_present", OTHER_REPOSITORY, value=1),
                *commit_counts(TABULARIUM, 0, 0), *commit_counts(OTHER_REPOSITORY, 1, 0),
            ])
            dashboard = read_dashboard(root, through=date(2026, 3, 6))
        totals = dashboard.totals
        self.assertEqual(totals.periods, (
            Period(date(2026, 1, 1), date(2026, 2, 1)), Period(date(2026, 2, 1), date(2026, 3, 1)),
            Period(date(2026, 3, 1), date(2026, 3, 7)),
        ))
        monthly = dashboard.rows["monthly"]
        self.assertEqual(totals.periods, monthly.periods)
        self.assertEqual([(point.total, point.complete) for point in totals.commits],
                         [(7, True), (None, False), (8, False)])
        self.assertEqual(totals.commits[0].expected_scopes, (31 + 26) * 2)
        self.assertEqual(totals.commits[0].totals, {TABULARIUM: 5, OTHER_REPOSITORY: 2})
        self.assertEqual(totals.commits[-1].totals, {TABULARIUM: 5, OTHER_REPOSITORY: 3})
        row = dashboard.rows["daily"]
        imported = next(index for index, period in enumerate(row.periods) if period.start == date(2025, 10, 30))
        self.assertEqual((row.files[imported].total, row.files[imported].complete), (2, True))
        self.assertEqual((row.volume[imported].total, row.volume[imported].complete), (12, True))
        self.assertIsNone(totals.files[0].total)
        self.assertEqual((totals.files[-1].total, totals.files[-1].complete), (3, True))
        self.assertEqual((totals.volume[-1].total, totals.volume[-1].complete), (35, True))
        self.assertEqual(totals.files[-1].totals, {TABULARIUM: 2, OTHER_REPOSITORY: 1})
        self.assertEqual(totals.volume[-1].totals, {TABULARIUM: 25, OTHER_REPOSITORY: 10})
        self.assertFalse(dashboard.observed_stock_days)
        self.assertEqual((monthly.files[0].total, monthly.files[0].complete), (7, True))
        self.assertEqual((monthly.volume[0].total, monthly.volume[0].complete), (69, True))
        self.assertIsNone(monthly.files[1].total)
        self.assertIsNone(monthly.volume[1].total)

        weekly = dashboard.rows["weekly"]
        for start, paths, volume in ((date(2026, 1, 1), 0, 0), (date(2026, 1, 19), 4, 30)):
            index = next(i for i, period in enumerate(weekly.periods) if period.start == start)
            self.assertEqual((weekly.files[index].total, weekly.files[index].complete), (paths, True))
            self.assertEqual((weekly.volume[index].total, weekly.volume[index].complete), (volume, True))

    def test_incomplete_observed_snapshot_does_not_replace_missing_reconstruction(self):
        self.assertIsNone(self.dashboard.totals.files[-1].total)
        self.assertIsNone(self.dashboard.totals.volume[-1].total)
        self.assertFalse(self.dashboard.observed_stock_days)
        self.assertIn(("Python", 3, False), self.dashboard.languages)

    def test_stock_prefers_reconstruction_then_confirmed_observation_for_the_whole_day(self):
        with tempfile.TemporaryDirectory() as output:
            root = Path(output)
            evidence = root / "observations"
            for day, source, files, volume in (
                ("2026-01-31", "observed", 8, 80),
                ("2026-01-31", "reconstructed", 5, 50),
                ("2026-02-01", "reconstructed", 4, None),
                ("2026-02-01", "observed", 3, 35),
            ):
                rows = [
                    observation("coverage.stock_files_detail", TABULARIUM, value=files),
                    dict(observation("files_present", TABULARIUM, value=files), **PYTHON_FILE),
                ]
                if volume is not None:
                    rows.extend([
                        observation("coverage.stock_bytes", TABULARIUM, value=files),
                        dict(observation("file_bytes_present", TABULARIUM, value=volume), **PYTHON_FILE),
                    ])
                daily.merge_state(evidence, day, rows, source=source)
            for day in ("2026-01-31", "2026-02-01", "2026-02-02"):
                daily.write_day(evidence, day, [
                    observation("coverage.discovery", value=1),
                    observation("repository_present", TABULARIUM, value=1),
                ])
            report = read_dashboard(root, through=date(2026, 2, 1))
            self.assertEqual(report.observed_stock_days, {date(2026, 2, 1)})
            self.assertEqual([point.total for point in report.totals.files], [5, 3])
            self.assertEqual([point.total for point in report.totals.volume], [50, 35])
            following = read_dashboard(root, through=date(2026, 2, 2))
            self.assertIsNone(following.totals.files[-1].total)
            self.assertIsNone(following.totals.volume[-1].total)
            self.assertFalse(following.observed_stock_days)

    def test_tabularium_uses_only_admitted_daily_unique_viewers(self):
        self.assertEqual([point.total for point in self.dashboard.viewers[-4:]], [None, 2, 0, None])

    def test_dashboard_excludes_open_utc_day_even_when_requested_and_present_in_archive(self):
        from datetime import datetime, timezone

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for day, count in (("2026-01-05", 2), ("2026-01-06", 99)):
                daily.write_day(root / "observations", day, [
                    observation("coverage.discovery", value=1),
                    observation("repository_present", TABULARIUM, value=1),
                    observation("coverage.traffic_views", TABULARIUM),
                    observation("views", TABULARIUM, value=count),
                    observation("unique_views", TABULARIUM, value=count),
                ])
            with patch("readme_data.datetime") as clock:
                clock.now.return_value = datetime(2026, 1, 6, 23, 59, 59, tzinfo=timezone.utc)
                report = read_dashboard(root, through=date(2026, 1, 7))
                clock.now.assert_called_once_with(timezone.utc)
            self.assertEqual(report.as_of, date(2026, 1, 5))
            self.assertEqual(report.rows["daily"].periods[-1].start, report.as_of)
            self.assertEqual(report.viewers[-1].total, 2)

    def test_audience_summary_uses_latest_complete_day_including_zero(self):
        from dataclasses import replace
        from render_readme import dashboard_markdown

        summary = dashboard_markdown(self.dashboard)
        self.assertIn("**2 days observed**", summary)
        self.assertIn("**0 unique viewers on 5 January 2026**", summary)
        missing = (Point({}, 0, 1),) * len(self.dashboard.viewers)
        self.assertIn("No daily measurements available", dashboard_markdown(replace(self.dashboard, viewers=missing)))
        one = missing[:-1] + (Point({"tabularium": 1}, 1, 1),)
        latest = dashboard_markdown(replace(self.dashboard, viewers=one))
        self.assertIn("**1 day observed**", latest)
        self.assertIn("**1 unique viewer on 6 January 2026**", latest)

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
            "portfolio-total-commits.png", "portfolio-total-files.png", "portfolio-total-volume.png",
            *(f"{period}-{metric}.png" for period in ("monthly", "weekly", "daily")
              for metric in ("commits", "files", "volume")),
            "repository-volume.png", "tabularium-viewers.png", "material-roles.png", "implementation-languages.png",
        ])
        self.assertEqual([width for _, width in images], ["100%"] * 16)
        image_lines = [line for line in readme.splitlines() if "<img" in line]
        self.assertEqual(len(image_lines), 16)
        self.assertTrue(all(re.fullmatch(linked_image, line) for line in image_lines))
        self.assertEqual(readme.count("6 January 2026 UTC"), 1)
        self.assertEqual(readme.count("UTC"), 1)
        totals_section = readme[readme.index("### Portfolio totals"):readme.index("### Monthly")]
        self.assertIn("top 8 eligible repositories", totals_section)
        self.assertIn("January 2026", totals_section)
        for title, next_title in (("Monthly", "Weekly"), ("Weekly", "Daily"), ("Daily", "Repository file volume")):
            body = readme.split(f"### {title}\n", 1)[1]
            following = f"### {next_title}" if title != "Daily" else f"## {next_title}"
            section = body.split(following, 1)[0]
            content = [line for line in section.splitlines() if line.strip()]
            self.assertEqual(len(content), 4)
            self.assertTrue(all(re.fullmatch(linked_image, line) for line in content[1:]))
        repository_section = readme.split("## Repository file volume\n", 1)[1].split("## Tabularium audience\n", 1)[0]
        self.assertEqual(repository_section.count("<img"), 1)
        self.assertIn("repository-volume.png", repository_section)

    def test_portfolio_totals_and_nine_sector_bar_charts_dispatch(self):
        from render_readme import build_charts

        renderer = Mock()
        with tempfile.TemporaryDirectory() as output, patch.dict(sys.modules, {"readme_charts": renderer}):
            build_charts(self.dashboard, Path(output))
        renderer.render_repository_volume.assert_called_once()
        totals = self.dashboard.totals
        portfolio_calls = renderer.render_portfolio_total.call_args_list
        self.assertEqual(len(portfolio_calls), 3)
        for call, metric, unit in zip(portfolio_calls, ("commits", "files", "volume"), ("Commits", "Files", "MiB")):
            self.assertEqual((call.args[0].name, *call.args[1:3]),
                             (f"portfolio-total-{metric}.png", totals.periods, getattr(totals, metric)))
            self.assertEqual(call.kwargs["unit"], unit)
            self.assertIs(call.kwargs["taxonomy"], self.dashboard.taxonomy)
        repository_volume = renderer.render_repository_volume.call_args
        self.assertEqual((repository_volume.args[0].name, *repository_volume.args[1:]),
                         ("repository-volume.png", self.dashboard.rows["weekly"].periods,
                          self.dashboard.repository_volume))
        self.assertEqual(repository_volume.kwargs,
                         {"taxonomy": self.dashboard.taxonomy, "title": "Weekly changed file volume by repository"})
        calls = renderer.render_time_series.call_args_list
        self.assertEqual(len(calls), 11)
        for index, call in enumerate(calls[:9]):
            self.assertEqual(call.kwargs["style"], "stacked-events")
            self.assertEqual(call.kwargs["series"], self.dashboard.taxonomy.chart_labels)
            self.assertEqual(call.kwargs["colors"], self.dashboard.taxonomy.sector_colors)
            interval = ("monthly", "weekly", "daily")[index // 3]
            path_unit = "paths" if interval == "daily" else "path-days"
            metrics = ("commits", f"changed {path_unit}", "changed file endpoint volume")
            metric = metrics[index % 3]
            self.assertEqual(call.kwargs["unit"], ("commits", path_unit, "MiB")[index % 3])
            self.assertEqual(call.kwargs["interval"], interval)
            self.assertEqual(call.kwargs["title"], f"{interval.title()} {metric} by sector")
        for call in calls:
            self.assertTrue(call.kwargs["wide"])
            self.assertEqual(call.args[0].suffix, ".png")
        self.assertEqual((calls[9].kwargs["interval"], calls[9].kwargs["title"]),
                         ("daily", "Tabularium · Daily unique viewers"))
        self.assertEqual(calls[9].kwargs["colors"], {"tabularium": self.dashboard.taxonomy.repository_color(TABULARIUM)})
        self.assertEqual((calls[10].kwargs["interval"], calls[10].kwargs["title"]),
                         ("monthly", "Monthly file operations by material role"))
        renderer.render_language_bars.assert_called_once()
        self.assertEqual(renderer.render_language_bars.call_args.args[0].name, "implementation-languages.png")
        self.assertEqual(renderer.render_language_bars.call_args.kwargs["title"], "Implementation files by language")
        from render_readme import dashboard_markdown

        markdown = dashboard_markdown(self.dashboard)
        for call in [*portfolio_calls, repository_volume, *calls, renderer.render_language_bars.call_args]:
            self.assertIn(f'alt="{call.kwargs["title"]}"', markdown)

    @unittest.skipUnless(importlib.util.find_spec("matplotlib"), "optional chart renderer")
    def test_build_charts_writes_only_png_files(self):
        from matplotlib.colors import to_rgba
        import readme_charts
        from render_readme import ASSETS, build_charts

        with tempfile.TemporaryDirectory() as output, patch(
            "readme_charts._save_png", wraps=readme_charts._save_png,
        ) as save:
            build_charts(self.dashboard, Path(output))
            self.assertEqual(save.call_count, 16)
            for call in save.call_args_list:
                figure = call.args[0]
                self.addCleanup(figure.clear)
                with self.subTest(header=call.args[1].name):
                    if call.args[1].name == "repository-volume.png" or call.args[1].name.startswith("portfolio-total-"):
                        self.assertGreater(len(figure.texts), 1)
                    else:
                        self.assertEqual(len(figure.texts), 1)
                    title = figure.texts[0]
                    self.assertTrue(title.get_text())
                    self.assertEqual(to_rgba(title.get_color()), (1, 1, 1, 1))
                    bounds = title.get_window_extent(figure.canvas.get_renderer())
                    self.assertGreater(bounds.x0, 0)
                    self.assertLess(bounds.x0, figure.bbox.width / 10)
                    self.assertLess(bounds.x1, figure.bbox.width)
                    self.assertLess(bounds.y1, figure.bbox.height)
                    self.assertGreater(bounds.y0, figure.axes[0].bbox.y1)
            files = sorted((Path(output) / ASSETS).iterdir())
            self.assertEqual(len(files), 16)
            for path in files:
                with self.subTest(asset=path.name), path.open("rb") as image:
                    self.assertEqual(path.suffix, ".png")
                    self.assertEqual(image.read(8), b"\x89PNG\r\n\x1a\n")
                    chunk_size, chunk_type, width, height = struct.unpack(">I4sII", image.read(16))
                    self.assertEqual((chunk_size, chunk_type), (13, b"IHDR"))
                    self.assertEqual(width, 1800)
                    if path.name == "implementation-languages.png":
                        self.assertGreaterEqual(height, 540)
                    elif path.name == "repository-volume.png":
                        self.assertGreaterEqual(height, 400)
                    else:
                        self.assertEqual(height, 660)


if __name__ == "__main__":
    unittest.main()
