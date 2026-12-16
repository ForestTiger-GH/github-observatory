"""Render chart values read from the Observatory archive as standalone PNGs."""

from __future__ import annotations

from datetime import date, timedelta
from math import ceil, log1p
from pathlib import Path
from typing import TYPE_CHECKING, Mapping, Sequence

import numpy as np
from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import LinearSegmentedColormap, to_rgb, to_rgba
from matplotlib.dates import date2num, num2date
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.image import BboxImage
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.path import Path as MarkerPath
from matplotlib.textpath import TextPath
from matplotlib.ticker import FixedLocator, FuncFormatter, MaxNLocator
from matplotlib.transforms import Affine2D

if TYPE_CHECKING:
    from portfolio import RepositoryGroups
    from readme_data import Period, Point, PortfolioSegment, RepositoryVolume


_INK = "#dce8f8"
_MUTED = "#b0c2d9"
_GRID = "#2c405b"
_MONTH_GRID = "#35516e"
_DARK = "#101c30"
_AMBER = "#f5bb70"
_BAR_OPACITY = 0.81
_LAYER_OPACITY = (0.58, 0.88)
_HEATMAP_PEAK_SLATE = "#4b5f77"
_HEATMAP_LABEL_SLATE = "#879bb3"
ROLE_COLORS = {
    "implementation": "#57dcd3",
    "documentation": "#b296f1",
    "data": "#599de9",
    "engineering_support": "#deaa68",
    "assets": "#df92aa",
    "other": "#9baabb",
    "unknown": "#71849d",
}
_MONTH_LABELS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
_RC = {"font.family": "DejaVu Sans"}
_PNG_DPI = 160
_TITLE_HEIGHT = 60 / _PNG_DPI
_BACKGROUND = LinearSegmentedColormap.from_list("observatory_background", ("#0c1627", "#172944"))
_GRADIENT_AXIS = np.linspace(0.0, 0.5, 64)


def _save_png(figure: Figure, path: Path) -> None:
    FigureCanvasAgg(figure).print_png(
        path, metadata={"Software": "GitHub Observatory"}, pil_kwargs={"compress_level": 9},
    )


def _figure(width: float, height: float, *, title: str) -> Figure:
    figure = Figure(figsize=(width, height + _TITLE_HEIGHT), dpi=_PNG_DPI, facecolor="none")
    background = BboxImage(figure.bbox, cmap=_BACKGROUND, interpolation="bilinear", origin="lower", zorder=-1)
    background.set_data(_GRADIENT_AXIS[:, None] + _GRADIENT_AXIS)
    figure.add_artist(background)
    figure.text(0.45 / width, 1 - 0.14 / figure.get_figheight(), title,
                ha="left", va="top", color="#ffffff", fontsize=16,
                fontweight="semibold", zorder=10)
    return figure


def _formatter(value: float, _position: int) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:g}M"
    if value >= 1_000:
        return f"{value / 1_000:g}k"
    return f"{value:g}"


def _style_axes(axes, *, fontsize: float) -> None:
    axes.set_facecolor("none")
    axes.tick_params(axis="both", length=0, pad=5, colors=_MUTED, labelsize=fontsize)
    axes.spines[:].set_visible(False)
    axes.set_axisbelow(True)


def _calendar_bounds(periods: Sequence[Period], interval: str) -> tuple[tuple[date, date], ...]:
    """Reserve full calendar cells without extending the underlying evidence periods."""
    if interval not in {"monthly", "weekly", "daily"}:
        raise ValueError(f"Unknown chart interval {interval}")
    bounds = []
    for period in periods:
        start, end = period.start, period.end
        if interval == "monthly":
            start = start.replace(day=1)
            end = date(start.year + start.month // 12, start.month % 12 + 1, 1)
        elif interval == "weekly":
            start -= timedelta(days=start.weekday())
            end = start + timedelta(days=7)
        bounds.append((start, end))
    return tuple(bounds)


def _date_axis(axes, bounds: Sequence[tuple[date, date]], *, wide: bool) -> None:
    if not bounds:
        axes.set_xticks([])
        return
    start, end = bounds[0][0], bounds[-1][1]
    first_day, last_day = date2num(start), date2num(end)
    padding = (last_day - first_day) * 0.015
    axes.set_xlim(first_day - padding, last_day + padding)
    last_month = end - timedelta(days=1)
    months = (last_month.year - start.year) * 12 + last_month.month - start.month + 1
    label_step = ceil(months / (20 if wide else 13))
    first_month = start.year * 12 + start.month - 1

    def label(value: float, _position: int) -> str:
        tick = num2date(value)
        offset = tick.year * 12 + tick.month - 1 - first_month
        if offset % label_step and not (months > 12 and tick.month == 1):
            return ""
        if months > 12 and tick.month == 1:
            return f"Jan\n{tick.year}"
        return _MONTH_LABELS[tick.month - 1]

    first = start.replace(day=1)
    ticks = []
    while first < end:
        if first >= start:
            ticks.append(date2num(first))
        first = date(first.year + first.month // 12, first.month % 12 + 1, 1)
    axes.xaxis.set_major_locator(FixedLocator(ticks))
    axes.xaxis.set_major_formatter(FuncFormatter(label))
    axes.grid(axis="x", color=_MONTH_GRID, linewidth=0.65)


def _coverage_handles(*, daily_gaps: bool = False) -> list[Line2D]:
    if daily_gaps:
        gap = Line2D([], [], linestyle="none", marker="|", markersize=7, markeredgewidth=1.8,
                     color=_AMBER, label="Missing daily data")
    else:
        gap = Line2D([], [], linestyle="none", marker="_", markersize=6, color=_MUTED, label="Gap · no evidence")
    return [
        Line2D([], [], linestyle="none", marker="o", markersize=4, color=_INK, label="Confirmed zero"),
        Line2D([], [], linestyle="none", marker="o", markersize=4,
               markerfacecolor=_DARK, markeredgecolor=_INK, label="Known subtotal"),
        gap,
    ]


def _coverage_marks(axes, positions: Sequence[float], points: Sequence[Point], divisor: int, *,
                    marker: str | None = None, color: str = _INK, size_scale: float = 1) -> None:
    known = [(x, point.total / divisor) for x, point in zip(positions, points)
             if point.total is not None and not point.complete]
    zeros = [x for x, point in zip(positions, points) if point.total == 0 and point.complete]
    if known:
        axes.scatter(*zip(*known), s=11 * size_scale, marker=marker, facecolors=_DARK, edgecolors=color,
                     linewidths=0.7, clip_on=False, zorder=5)
    if zeros:
        axes.scatter(zeros, [0] * len(zeros), s=9 * size_scale, marker=marker,
                     color=_INK, linewidths=0, clip_on=False, zorder=5)


def _stacks(axes, bounds: Sequence[tuple[date, date]], points: Sequence[Point], colors: Mapping[str, str],
            divisor: int) -> None:
    dates = [(date2num(start), date2num(end)) for start, end in bounds]
    widths = [(end - start) * 0.75 for start, end in dates]
    positions = [(start + end) / 2 for start, end in dates]
    bottom = [0.0] * len(points)
    for key, color in colors.items():
        values = [point.totals.get(key, 0) / divisor for point in points]
        if any(values):
            present = [i for i, value in enumerate(values) if value > 0]
            axes.bar([positions[i] for i in present], [values[i] for i in present],
                     width=[widths[i] for i in present], bottom=[bottom[i] for i in present],
                     color=color, alpha=_BAR_OPACITY, linewidth=0, zorder=3)
        bottom = [a + b for a, b in zip(bottom, values)]
    _coverage_marks(axes, positions, points, divisor)


def _time_line(axes, periods: Sequence[Period], points: Sequence[Point], color: str) -> None:
    positions = [date2num(period.end) - 0.5 for period in periods]
    values = [point.total if point.complete else float("nan") for point in points]
    axes.plot(positions, values, color=color, linewidth=1.6, marker="o", markersize=2.5, zorder=3)
    axes.fill_between(positions, 0, values, color=color, alpha=0.11)
    _coverage_marks(axes, positions, points, 1)
    # Keep the lead-in before observations began blank. A missing day has no y value.
    first = next((i for i, point in enumerate(points) if point.complete), len(points))
    gaps = [x for x, point in zip(positions[first:], points[first:]) if point.total is None]
    if gaps:
        for x in gaps:
            axes.axvspan(x - 0.5, x + 0.5, color=_AMBER, alpha=0.07, linewidth=0)
        axes.vlines(gaps, 0.96, 1, transform=axes.get_xaxis_transform(),
                    colors=_AMBER, linewidth=1.8, zorder=4)


def render_time_series(path: Path, periods: Sequence[Period], points: Sequence[Point], *,
                       title: str, interval: str, unit: str, style: str,
                       series: Mapping[str, str], colors: Mapping[str, str], wide: bool = False) -> None:
    """Draw independent time panels with aligned month boundaries and coverage marks."""
    if len(periods) != len(points):
        raise ValueError("Every chart period requires an evidence point")
    if style not in {"stacked-events", "stacked-stock", "line"}:
        raise ValueError(f"Unknown chart style {style}")
    if any(not point.totals.keys() <= series.keys() for point in points):
        raise ValueError("Chart series must include all point categories")
    if not series.keys() <= colors.keys() or (style == "line" and len(series) != 1):
        raise ValueError("Supply a color for each series and one series for a line chart")
    bounds = _calendar_bounds(periods, interval)
    divisor = 1_048_576 if unit == "MiB" else 1
    highest = max((point.total or 0 for point in points), default=0) / divisor
    with rc_context(_RC):
        width, height = (11.25, 3.75) if wide else (5.5, 3.45)
        figure = _figure(width, height, title=title)
        scale = height / figure.get_figheight()
        left, bottom, plot_width, plot_height = (0.090, 0.25, 0.88, 0.68) if wide else (0.15, 0.34, 0.81, 0.59)
        axes = figure.add_axes((left, bottom * scale, plot_width, plot_height * scale))
        _style_axes(axes, fontsize=11.5)
        _date_axis(axes, bounds, wide=wide)
        axes.set_ylim(0, highest * 1.12 if highest else 1)
        axes.set_ylabel(unit, color=_MUTED, fontsize=11 if wide else 10)
        axes.yaxis.set_major_locator(MaxNLocator(4, integer=(unit != "MiB"), min_n_ticks=2))
        axes.yaxis.set_major_formatter(FuncFormatter(_formatter))
        axes.grid(axis="y", color=_GRID, linewidth=0.6)
        if style == "line":
            key = next(iter(series))
            _time_line(axes, periods, points, colors[key])
            handles = [Line2D([], [], color=colors[key], label=series[key])]
        else:
            _stacks(axes, bounds, points, {key: colors[key] for key in series}, divisor)
            handles = [Patch(color=colors[key], alpha=_BAR_OPACITY, label=label) for key, label in series.items()]
        handles.extend(_coverage_handles(daily_gaps=style == "line"))
        figure.legend(handles=handles, loc="lower center",
                      bbox_to_anchor=(0.5, 0.015 * scale), fontsize=10.4 if wide else 10.0,
                      ncols=5 if wide else 3, columnspacing=1.1, handlelength=1.0,
                      handletextpad=0.45, frameon=False, labelcolor=_INK)
        _save_png(figure, path)


def _checkpoint_axis(axes, periods: Sequence[Period]) -> None:
    """Label each monthly checkpoint with its own month, including the current partial month."""
    count = len(periods)
    axes.set_xlim((-0.5, 0.5) if count <= 1 else (-0.12, count - 1 + 0.12))
    # Keep both ends visible and leave room for the second line of year labels.
    step = max(1, ceil(count / 12))
    ticks = np.linspace(0, count - 1, (count - 1) // step + 1).round().astype(int)
    axes.set_xticks(ticks, [
        _MONTH_LABELS[periods[i].start.month - 1] + (f"\n{periods[i].start.year}" if count > 12 else "")
        for i in ticks
    ])
    axes.grid(axis="x", color=_MONTH_GRID, linewidth=0.55)
    axes.grid(axis="y", color=_GRID, linewidth=0.6)
    axes.yaxis.set_major_formatter(FuncFormatter(_formatter))


def _portfolio_layer(axes, x, lower, upper, fill: str) -> None:
    """Fade each layer from bottom to top along its own changing boundaries."""
    area = axes.fill_between(x, lower, upper, facecolor="none", edgecolor=_DARK, linewidth=0.65, zorder=2)
    if not np.any(np.isfinite(upper[:-1]) & np.isfinite(upper[1:])):
        return

    # Sample the two boundaries at pixel centers. The original paths clip gaps and thin edges.
    width, height = round(axes.bbox.width), round(axes.bbox.height)
    top = axes.get_ylim()[1]
    xs = (np.arange(width) + 0.5) * x[-1] / width
    ys = (np.arange(height)[:, None] + 0.5) * top / height
    low, high = np.interp(xs, x, lower), np.interp(xs, x, upper)
    fraction = np.divide(ys - low, high - low, where=high > low,
                         out=np.zeros((height, width), dtype=np.float32))
    colors = LinearSegmentedColormap.from_list("layer", [to_rgba(fill, a) for a in _LAYER_OPACITY])
    image = axes.imshow(fraction, extent=(0, x[-1], 0, top), origin="lower", aspect="auto",
                        cmap=colors, vmin=0, vmax=1, interpolation="bilinear", zorder=1)
    image.set_clip_path(MarkerPath.make_compound_path(*area.get_paths()), axes.transData)


def render_portfolio_total(path: Path, periods: Sequence[Period], points: Sequence[Point],
                           segments: Sequence[PortfolioSegment], *, latest: int | None,
                           unit: str, title: str, taxonomy: RepositoryGroups,
                           observed_days: frozenset[date] = frozenset()) -> None:
    """Draw the total over a fixed stack, with the same top-to-bottom order in the value column."""
    if len(periods) != len(points) or any(len(segment.values) != len(points) for segment in segments):
        raise ValueError("Every portfolio segment requires one value per checkpoint")
    fills = [taxonomy.repository_color(s.repository_id) if s.repository_id is not None
             else taxonomy.remainder_color for s in segments]
    divisor = 1_048_576 if unit == "MiB" else 1

    def amount(value: int) -> str:
        return f"{value / divisor:,.1f}" if unit == "MiB" else f"{value:,}"

    with rc_context(_RC):
        width, height = 1800, 660
        figure = _figure(11.25, 3.75, title=title)

        def label(x, y, text, **kwargs):
            options = {"color": _INK, "fontsize": 11.5, "va": "center", **kwargs}
            return figure.text(x / width, 1 - y / height, text, **options)

        axes = figure.add_axes((120 / width, 112 / height, 985 / width, 448 / height))
        _style_axes(axes, fontsize=11.5)
        _checkpoint_axis(axes, periods)
        high = max((point.total or 0 for point in points), default=0) / divisor
        axes.set_ylim(0, high * 1.08 if high else 1)
        axes.yaxis.set_major_locator(MaxNLocator(5, integer=unit != "MiB", min_n_ticks=2))

        x = np.arange(len(points))
        totals = np.array([point.total / divisor if point.complete else np.nan for point in points])
        valid = np.isfinite(totals)
        # A single complete month between gaps needs a visible column of its own.
        padded = np.pad(valid, 1)
        isolated = valid & ~padded[:-2] & ~padded[2:]
        lower = np.zeros(len(points))
        centers = []
        for segment, fill in reversed(list(zip(segments, fills))):
            values = np.asarray(segment.values, dtype=float) / divisor
            upper = lower + values
            _portfolio_layer(axes, x, lower, upper, fill)
            if isolated.any():
                axes.bar(x[isolated], values[isolated], bottom=lower[isolated], width=0.2,
                         color=to_rgba(fill, sum(_LAYER_OPACITY) / 2), edgecolor=_DARK, linewidth=0.65)
            if latest is not None:
                centers.append((lower[latest] + upper[latest]) / 2)
            lower = upper
        axes.plot(x, totals, color=_INK, linewidth=1.65, marker="o", markersize=3.3, zorder=3)
        observed = [i for i, p in enumerate(periods) if p.end - timedelta(days=1) in observed_days]
        if observed:
            axes.scatter(observed, totals[observed], marker="D", s=38, color=_INK, zorder=6)
        _coverage_marks(axes, x, points, divisor, size_scale=2)
        if not valid.all():
            label(120, 636, "Hollow points show known subtotals. Gaps indicate missing data.",
                  color=_MUTED, fontsize=9)

        left, right = 1220, 1728
        if latest is None:
            label(left, 320, "No complete checkpoint", color=_MUTED)
        else:
            if latest != len(points) - 1:
                day = periods[latest].end - timedelta(days=1)
                label(right, 38, f"Last complete · {day.day} {_MONTH_LABELS[day.month - 1]} {day.year}",
                      ha="right", color=_MUTED, fontsize=10)
            label(left, 99, "Repository", color=_MUTED, fontsize=10)
            label(right, 99, unit, ha="right", color=_MUTED, fontsize=10)
            renderer = FigureCanvasAgg(figure).get_renderer()
            for i, (segment, fill, center) in enumerate(zip(segments, fills, reversed(centers))):
                y = 151 + i * 57
                if latest == len(points) - 1 and segment.values[latest]:
                    start, level = axes.transData.transform((latest, center))
                    figure.add_artist(Line2D(
                        [start / width, 1114 / width, 1200 / width, left / width],
                        [level / height] * 2 + [1 - y / height] * 2,
                        transform=figure.transFigure, color=fill, alpha=_LAYER_OPACITY[1], linewidth=1.2,
                    ))
                figure.add_artist(Rectangle((left / width, 1 - (y + 10) / height),
                                            20 / width, 20 / height, color=fill, alpha=_LAYER_OPACITY[1], linewidth=0))
                name = label(left + 34, y, segment.name)
                value = label(right, y, amount(segment.values[latest]), ha="right")
                limit = value.get_window_extent(renderer).x0 - 20
                while name.get_window_extent(renderer).x1 > limit and len(name.get_text()) > 2:
                    name.set_text(name.get_text().rstrip("…")[:-1] + "…")
            figure.add_artist(Line2D([left / width, right / width], [1 - 528 / height] * 2,
                                     transform=figure.transFigure, color=_MONTH_GRID, linewidth=0.8))
            label(left, 569, "Total", fontweight="semibold")
            label(right, 569, amount(points[latest].total), ha="right", fontweight="semibold")
        _save_png(figure, path)


def _project_marker(symbol: str) -> MarkerPath:
    """Use centered monochrome paths so the daily renderer needs no emoji font."""
    move, line, curve = MarkerPath.MOVETO, MarkerPath.LINETO, MarkerPath.CURVE3
    if symbol == "\N{SHIELD}":
        # A shield with an inset cutout on its right half.
        return MarkerPath(
            [(0, 10), (4, 8), (9, 7), (9, -5), (0, -10), (-9, -5), (-9, 7), (-4, 8), (0, 10),
             (0, 7), (0, -7), (6, -3), (6, 5), (0, 7)],
            [move] + [curve] * 8 + [move, line, curve, curve, line],
        )
    if symbol == "\N{LOCK}":
        # Wind the shackle opening and keyhole opposite to the filled body.
        return MarkerPath(
            [(-8, -9), (-8, 1), (-6, 1), (-6, 4), (-6, 10), (0, 10), (6, 10), (6, 4),
             (6, 1), (8, 1), (8, -9), (-8, -9),
             (-3.5, 1), (3.5, 1), (3.5, 4), (3.5, 7.5), (0, 7.5), (-3.5, 7.5), (-3.5, 4), (-3.5, 1),
             (-1, -7), (1, -7), (1, -4.5), (3, -1), (0, -1), (-3, -1), (-1, -4.5), (-1, -7)],
            [move, line, line, line] + [curve] * 4 + [line] * 4
            + [move, line, line, curve, curve, curve, curve, line] * 2,
        )
    glyph = TextPath((0, 0), symbol, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    box = glyph.get_extents()
    return glyph.transformed(Affine2D().translate(-box.x0 - box.width / 2, -box.y0 - box.height / 2))


def render_repository_volume(path: Path, periods: Sequence[Period], repositories: Sequence[RepositoryVolume], *,
                             taxonomy: RepositoryGroups, title: str) -> None:
    """Draw weekly changed file volume alongside current repository sizes."""
    if any(len(repository.activity) != len(periods) for repository in repositories):
        raise ValueError("Every repository requires one activity point per chart period")
    if any(row.sector != taxonomy.sector(row.repository_id) for row in repositories):
        raise ValueError("Repository rows must use the chart's sector assignments")

    def day_label(day: date) -> str:
        return f"{day.day} {_MONTH_LABELS[day.month - 1]} {day.year}"

    def size_label(value: int) -> str:
        return f"{value / (1 << 20):,.1f}"

    positions = []
    separators = []
    previous = None
    cursor = 0.0
    for repository in repositories:
        if previous is not None and previous != repository.sector:
            separators.append(cursor + 0.225)
            cursor += 0.45
        positions.append(cursor)
        cursor += 1
        previous = repository.sector
    row_height = 28
    plot_height = max(cursor, 3) * row_height
    width, header, footer = 1800, 190, 160
    height = ceil(header + plot_height + footer)
    left, right, value_right = 390, 1610, 1728
    project_marks = {row.repository_id: taxonomy.projects_for(row.repository_id) for row in repositories}
    visible_projects = set().union(*project_marks.values())
    zero_color = "#263b56"
    gap_color = "#152338"
    subtotal_color = "#344762"
    base = np.array(to_rgb(_DARK))
    peak_slate = np.array(to_rgb(_HEATMAP_PEAK_SLATE))
    label_slate = np.array(to_rgb(_HEATMAP_LABEL_SLATE))

    with rc_context(_RC):
        figure = _figure(width / _PNG_DPI, (height - 60) / _PNG_DPI, title=title)

        renderer = FigureCanvasAgg(figure).get_renderer()

        def label(x: float, y: float, text: str, **kwargs):
            options = {"color": _MUTED, "fontsize": 9, "va": "center", **kwargs}
            return figure.text(x / width, 1 - y / height, text, **options)

        markers = {code: _project_marker(symbol) for code, symbol in taxonomy.project_symbols.items()
                   if code in visible_projects}

        def badge(code: str, x: float, y: float, scale: float = 1) -> None:
            figure.add_artist(Line2D(
                [x / width], [1 - y / height], transform=figure.transFigure, linestyle="none",
                marker=markers[code], markersize=9 * scale, markeredgewidth=0,
                markerfacecolor=taxonomy.project_color, label=code,
            ))

        history_dates = (f"{day_label(periods[0].start)}–{day_label(periods[-1].end - timedelta(days=1))} UTC"
                         if periods else "No reporting weeks")
        subtitle = label(72, 81, f"{history_dates}  ·  {len(repositories)} repositories  ·  "
                         "one cell = weekly changed file volume")
        if markers:
            caption = label(0, 81, "Projects", ha="right")
            entries = [(code, label(0, 81, taxonomy.cohort_labels[code], ha="right")) for code in markers]
            needed = caption.get_window_extent(renderer).width + sum(
                item.get_window_extent(renderer).width + 48 for _, item in entries)
            space = value_right - subtitle.get_window_extent(renderer).x1 - 36
            scale = min(1, space / needed)
            edge = value_right
            for code, item in reversed(entries):
                item.set_fontsize(9 * scale)
                item.set_x(edge / width)
                start = item.get_window_extent(renderer).x0
                badge(code, start - 18 * scale, 81, scale)
                edge = start - 48 * scale
            caption.set_fontsize(9 * scale)
            caption.set_x(edge / width)
        handles = [Patch(color=taxonomy.sector_colors[key], label=name)
                   for key, name in taxonomy.chart_labels.items()]
        if handles:
            figure.legend(handles=handles, loc="center", bbox_to_anchor=(0.04, 1 - 127 / height, 0.92, 0),
                          mode="expand", ncols=len(handles), fontsize=8.1, handlelength=0.9,
                          handletextpad=0.5, borderaxespad=0, frameon=False, labelcolor=_INK)

        axes = figure.add_axes((left / width, footer / height, (right - left) / width, plot_height / height))
        axes.set_facecolor("none")
        axes.set_xlim(0, max(len(periods), 1))
        axes.set_ylim(max(cursor, 3), 0)
        axes.set_axis_off()
        label(left - 12, 170, "Repository", ha="right")
        label(value_right, 170, "MiB", ha="right")

        if periods:
            calendar_start = periods[0].start - timedelta(days=periods[0].start.weekday())
            month = periods[0].start.replace(day=1)
            end = periods[-1].end
            while month < end:
                following = date(month.year + month.month // 12, month.month % 12 + 1, 1)
                middle = max(month, periods[0].start) + (min(following, end) - max(month, periods[0].start)) / 2
                x = (middle - calendar_start).days / 7
                label(left + x / len(periods) * (right - left), 170,
                      _MONTH_LABELS[month.month - 1], ha="center")
                month = following

        for y in separators:
            axes.axhline(y, color=_MONTH_GRID, linewidth=0.6, alpha=0.7)
        for repository, y in zip(repositories, positions):
            # Use the pinned rank to mute peaks, keeping weak weeks visible and names legible.
            sector = np.array(to_rgb(taxonomy.sector_colors[repository.sector]))
            shade = taxonomy.shades.get(repository.repository_id, 0) / 100
            color = sector + (label_slate - sector) * shade
            peak = sector + (peak_slate - sector) * shade
            weak = base + (sector - base) * 0.30
            maximum = max((point.total for point in repository.activity if point is not None and point.complete),
                          default=0)
            for column, point in enumerate(repository.activity):
                if point is None:
                    face = "none"
                elif point.total is None:
                    face = gap_color
                elif not point.complete:
                    face = subtotal_color
                elif point.total == 0:
                    face = zero_color
                else:
                    # Log-scale the within-row ratio, independently of byte units.
                    ratio = point.total / maximum
                    strength = log1p(100 * ratio) / log1p(100)
                    face = weak * (1 - strength) + peak * strength
                axes.add_patch(Rectangle((column + 0.035, y + 0.055), 0.93, 0.89,
                                         facecolor=face, edgecolor=_GRID, linewidth=0.35))

            center = header + (y + 0.5) * row_height
            projects = project_marks[repository.repository_id]
            limit = 28 + 26 * len(projects)
            name = label(left - 12, center, repository.name, ha="right", color=color)
            while name.get_window_extent(renderer).x0 < limit and len(name.get_text()) > 2:
                name.set_text(name.get_text().rstrip("…")[:-1] + "…")
            for index, code in enumerate(reversed(projects)):
                badge(code, name.get_window_extent(renderer).x0 - 19 - 26 * index, center)
            scope = repository.observed
            amount = (size_label(scope.value) if scope.status == "complete" else "≥ " + size_label(scope.value)) \
                if isinstance(scope.value, int) else "—"
            label(value_right, center, amount, ha="right", color=_INK)
        if not repositories:
            axes.text(0.5, 0.5, "No repositories in this reporting portfolio", transform=axes.transAxes,
                      color=_MUTED, fontsize=10, ha="center", va="center")

        label(72, height - 122,
              "Intensity shows weekly volume relative to each row’s peak (logarithmic). Smaller repositories use muted sector colors.")
        coverage = [Patch(facecolor="none", edgecolor=_GRID, label="Before history"),
                    Patch(facecolor=zero_color, edgecolor=_GRID, label="Confirmed zero"),
                    Patch(facecolor=gap_color, edgecolor=_GRID, label="No evidence"),
                    Patch(facecolor=subtotal_color, edgecolor=_GRID, label="Known subtotal")]
        figure.legend(handles=coverage, loc="center left", bbox_to_anchor=(0.04, 1 - (height - 86) / height),
                      ncols=4, fontsize=8.3, columnspacing=2, handlelength=1.1,
                      handletextpad=0.6, borderaxespad=0, frameon=False, labelcolor=_INK)
        label(72, height - 49,
              "Cells: ordinary-commit file sizes before + after changes. Right: current file volume. Boundary weeks may be partial.")
        label(72, height - 22,
              "File volumes in MiB, rounded to one decimal place. ≥ denotes a known subtotal; — denotes a missing size.",
              fontsize=8)
        _save_png(figure, path)


def render_language_bars(path: Path, entries: Sequence[tuple[str, int, bool]], *, title: str) -> None:
    """Draw counts by language on a common scale with lower-bound markers."""
    color = "#af99f1"
    with rc_context(_RC):
        height = max(3.0, 1.45 + 0.35 * len(entries))
        figure = _figure(11.25, height, title=title)
        total_height = figure.get_figheight()
        axes = figure.add_axes((0.20, 0.68 / total_height, 0.74, (height - 0.94) / total_height))
        _style_axes(axes, fontsize=11)
        axes.grid(axis="x", color=_GRID, linewidth=0.6)
        axes.xaxis.set_major_locator(MaxNLocator(6, integer=True, min_n_ticks=2))
        axes.xaxis.set_major_formatter(FuncFormatter(_formatter))
        labels = [entry[0] for entry in entries]
        maximum = max((entry[1] for entry in entries), default=0)
        axes.set_yticks(range(len(labels)), labels)
        axes.set_ylim((len(labels) - 0.5, -0.5) if labels else (0, 1))
        axes.set_xlim(0, maximum * 1.15 if maximum else 1)
        for position, (_, count, complete) in enumerate(entries):
            axes.barh(position, count, color=color, height=0.56,
                      alpha=_BAR_OPACITY * (1 if complete else 0.58), zorder=3)
            if not complete or not count:
                axes.scatter(count, position, s=22, facecolors=_INK if complete else _DARK,
                             edgecolors=_INK, linewidths=0.7, clip_on=False, zorder=4)
            axes.annotate(f"{count:,}" if complete else f"≥ {count:,}", (count, position),
                          xytext=(6, 0), textcoords="offset points", va="center", color=_INK, fontsize=10)
        handles = [Patch(color=color, alpha=_BAR_OPACITY, label="Tracked files"), *_coverage_handles()[:2]]
        figure.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.021 * height / total_height),
                      ncols=3, fontsize=10, frameon=False, labelcolor=_INK)
        _save_png(figure, path)
