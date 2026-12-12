"""Render chart values read from the Observatory archive as standalone PNGs."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from math import ceil
from pathlib import Path
from typing import TYPE_CHECKING, Mapping, Sequence

import numpy as np
from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.dates import date2num, num2date
from matplotlib.figure import Figure
from matplotlib.image import BboxImage
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FixedLocator, FuncFormatter, MaxNLocator

if TYPE_CHECKING:
    from readme_data import Period, Point, RepositoryVolume


_INK = "#dce8f8"
_MUTED = "#b0c2d9"
_GRID = "#2c405b"
_MONTH_GRID = "#35516e"
_DARK = "#101c30"
_ACCENT = "#79bcff"
_VOLUME_ACCENT = "#f5bb70"
_ROLE_COLORS = {
    "implementation": "#57dcd3",
    "documentation": "#b296f1",
    "data": "#599de9",
    "engineering_support": "#deaa68",
    "assets": "#df92aa",
    "other": "#9baabb",
    "unknown": "#71849d",
}
_SECTOR_COLORS = {
    "platforms": "#13b8cb",
    "intelligent_architecture_infrastructure": "#26b785",
    "cognitive_engineering": "#9566df",
    "data": "#4384df",
    "business": "#db805d",
    "trading": "#e9b64e",
    "others": "#8495ad",
}
_SECTOR_LABELS = {"intelligent_architecture_infrastructure": "Architecture & Infrastructure"}
_EXTRA_COLORS = ("#df92aa", "#9dd6ac", "#90a5ef", "#e6bca0")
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


def _date_axis(axes, bounds: Sequence[tuple[date, date]], *, wide: bool, year_labels: bool = False) -> None:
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
        if year_labels and months > 24:
            return str(tick.year) if tick.month == 1 or (_position == 0 and tick.month <= 9) else ""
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


def _series_colors(series: Mapping[str, str], *, roles: bool) -> dict[str, str]:
    palette = _ROLE_COLORS if roles else _SECTOR_COLORS
    spare_colors = iter(_EXTRA_COLORS)
    colors = {}
    for key in series:
        colors[key] = palette[key] if key in palette else next(spare_colors, _MUTED)
    return colors


def _coverage_handles() -> list[Line2D]:
    return [
        Line2D([], [], linestyle="none", marker="o", markersize=4, color=_INK, label="Confirmed zero"),
        Line2D([], [], linestyle="none", marker="o", markersize=4,
               markerfacecolor=_DARK, markeredgecolor=_INK, label="Known subtotal"),
        Line2D([], [], linestyle="none", marker="_", markersize=6, color=_MUTED, label="Gap · no evidence"),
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
                     color=color, linewidth=0, zorder=3)
        bottom = [a + b for a, b in zip(bottom, values)]
    _coverage_marks(axes, positions, points, divisor)


def _time_line(axes, periods: Sequence[Period], points: Sequence[Point]) -> None:
    positions = [date2num(period.end) - 0.5 for period in periods]
    values = [point.total if point.complete else float("nan") for point in points]
    axes.plot(positions, values, color=_ACCENT, linewidth=1.6, marker="o", markersize=2.5, zorder=3)
    axes.fill_between(positions, 0, values, color=_ACCENT, alpha=0.11)
    _coverage_marks(axes, positions, points, 1)


def render_time_series(path: Path, periods: Sequence[Period], points: Sequence[Point], *,
                       title: str, interval: str, unit: str, style: str,
                       series: Mapping[str, str], wide: bool = False) -> None:
    """Draw independent time panels with aligned month boundaries and coverage marks."""
    if len(periods) != len(points):
        raise ValueError("Every chart period requires an evidence point")
    if style not in {"stacked-events", "stacked-stock", "line"}:
        raise ValueError(f"Unknown chart style {style}")
    if any(not point.totals.keys() <= series.keys() for point in points):
        raise ValueError("Chart series must include all point categories")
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
            _time_line(axes, periods, points)
            handles = [Line2D([], [], color=_ACCENT, label=label) for label in series.values()]
        else:
            colors = _series_colors(series, roles=(unit == "file operations"))
            _stacks(axes, bounds, points, colors, divisor)
            handles = [Patch(color=colors[key], label=_SECTOR_LABELS.get(key, label))
                       for key, label in series.items()]
        figure.legend(handles=[*handles, *_coverage_handles()], loc="lower center",
                      bbox_to_anchor=(0.5, 0.015 * scale), fontsize=10.4 if wide else 10.0,
                      ncols=5 if wide else 3, columnspacing=1.1, handlelength=1.0,
                      handletextpad=0.45, frameon=False, labelcolor=_INK)
        _save_png(figure, path)


def _portfolio_figure(periods: Sequence[Period], title: str, *, dual_axis: bool = False):
    width, height = 11.25, 3.75
    figure = _figure(width, height, title=title)
    scale = height / figure.get_figheight()
    axes = figure.add_axes((0.09, 0.26 * scale, 0.82 if dual_axis else 0.88, 0.67 * scale))
    _style_axes(axes, fontsize=15)
    _date_axis(axes, tuple((period.start, period.end) for period in periods), wide=True, year_labels=True)
    axes.grid(axis="y", color=_GRID, linewidth=0.6)
    return figure, axes


def _portfolio_line(axes, periods: Sequence[Period], points: Sequence[Point], *,
                    unit: str, label: str, color: str, marker: str) -> Line2D:
    if len(periods) != len(points):
        raise ValueError("Every chart period requires an evidence point")
    divisor = 1_048_576 if unit == "MiB" else 1
    positions = [date2num(period.end - timedelta(days=1)) for period in periods]
    values = [point.total / divisor if point.complete else float("nan") for point in points]
    highest = max((point.total or 0 for point in points), default=0) / divisor
    axes.set_ylim(0, highest * 1.12 if highest else 1)
    axes.set_ylabel(unit, color=color, fontsize=15)
    axes.tick_params(axis="y", colors=color)
    axes.yaxis.set_major_locator(MaxNLocator(4, integer=(unit != "MiB"), min_n_ticks=2))
    axes.yaxis.set_major_formatter(FuncFormatter(_formatter))
    line, = axes.plot(positions, values, color=color, label=label, linewidth=2.2,
                      marker=marker, markersize=3.2, zorder=3)
    _coverage_marks(axes, positions, points, divisor, marker=marker, color=color, size_scale=3)
    return line


def _portfolio_legend(figure: Figure, *series: Line2D) -> None:
    handles = [*series, *_coverage_handles()]
    figure.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.025),
                  fontsize=14, ncols=len(handles), columnspacing=1.1, handlelength=1.4,
                  handletextpad=0.45, frameon=False, labelcolor=_INK)


def render_portfolio_commits(path: Path, periods: Sequence[Period], points: Sequence[Point], *, title: str) -> None:
    """Draw cumulative commit evidence at the last reporting day of each month."""
    with rc_context(_RC):
        figure, axes = _portfolio_figure(periods, title)
        line = _portfolio_line(axes, periods, points, unit="commits", label="Commits", color=_ACCENT, marker="o")
        _portfolio_legend(figure, line)
        _save_png(figure, path)


def render_portfolio_stock(path: Path, periods: Sequence[Period], files: Sequence[Point],
                           volume: Sequence[Point], *, title: str) -> None:
    """Draw file counts and blob sizes on independent scales sharing one calendar."""
    with rc_context(_RC):
        figure, left = _portfolio_figure(periods, title, dual_axis=True)
        right = left.twinx()
        _style_axes(right, fontsize=15)
        files_line = _portfolio_line(left, periods, files, unit="files", label="Tracked files",
                                     color=_ACCENT, marker="o")
        volume_line = _portfolio_line(right, periods, volume, unit="MiB", label="Blob volume",
                                      color=_VOLUME_ACCENT, marker="D")
        _portfolio_legend(figure, files_line, volume_line)
        _save_png(figure, path)


def render_repository_volume(path: Path, periods: Sequence[Period], repositories: Sequence[RepositoryVolume], *,
                             series: Mapping[str, str], title: str) -> None:
    """Draw weekly reconstructed stock separately from the latest observed sizes."""
    if any(len(repository.history) != len(periods) for repository in repositories):
        raise ValueError("Every repository requires one state per chart period")
    if any(repository.sector not in series for repository in repositories):
        raise ValueError("Chart series must include all repository groups")

    def day_label(day: date) -> str:
        return f"{day.day} {_MONTH_LABELS[day.month - 1]} {day.year}"

    def size_label(value: int) -> str:
        for unit, divisor in (("GiB", 1 << 30), ("MiB", 1 << 20), ("KiB", 1 << 10)):
            if value >= divisor:
                return f"{value / divisor:,.2f} {unit}"
        return f"{value:,} B"

    observed_dates = []
    for repository in repositories:
        scope = repository.observed
        instant = datetime.fromisoformat(scope.observed_at) if scope.observed_at else None
        observed_dates.append(instant.astimezone(timezone.utc).date() if instant is not None else None)
    numeric_dates = [day for day, repository in zip(observed_dates, repositories)
                     if isinstance(repository.observed.value, int)]
    shared_date = numeric_dates[0] if numeric_dates and len(set(numeric_dates)) == 1 else None
    dated_rows = bool(numeric_dates) and shared_date is None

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
    row_height = 38 if dated_rows else 28
    plot_height = max(cursor, 3) * row_height
    width, header, footer = 1800, 190, 160
    height = ceil(header + plot_height + footer)
    left, right, value_right = 390, 1550, 1728
    colors = _series_colors(series, roles=False)
    zero_color = "#263b56"
    gap_color = "#152338"
    hatch_color = "#6e839f"
    base = np.array(to_rgb(_DARK))

    with rc_context(_RC):
        figure = _figure(width / _PNG_DPI, (height - 60) / _PNG_DPI, title=title)

        def label(x: float, y: float, text: str, **kwargs) -> None:
            options = {"color": _MUTED, "fontsize": 9, "va": "center", **kwargs}
            figure.text(x / width, 1 - y / height, text, **options)

        history_dates = (f"{day_label(periods[0].start)}–{day_label(periods[-1].end - timedelta(days=1))} UTC"
                         if periods else "No reporting weeks")
        label(72, 81, f"{history_dates}  ·  {len(repositories)} repositories  ·  one cell = week-end file size")
        handles = [Patch(color=colors[key], label=_SECTOR_LABELS.get(key, name))
                   for key, name in series.items()]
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
        label(value_right, 147, "Latest observed", ha="right", fontsize=8)
        label(value_right, 170,
              day_label(shared_date) + " UTC" if shared_date else
              "Dates below · UTC" if dated_rows else "Date unavailable", ha="right", fontsize=7.4)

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
        for repository, y, observed_day in zip(repositories, positions, observed_dates):
            color = colors[repository.sector]
            maximum = max((scope.value for scope in repository.history
                           if scope is not None and scope.status == "complete" and isinstance(scope.value, int)),
                          default=0)
            for column, scope in enumerate(repository.history):
                hatch = None
                edge = _GRID
                if scope is None:
                    face = "none"
                elif not isinstance(scope.value, int):
                    face, edge, hatch = gap_color, hatch_color, "///"
                elif scope.status != "complete":
                    face, edge, hatch = gap_color, hatch_color, "..."
                elif scope.value == 0:
                    face = zero_color
                else:
                    strength = 0.18 + 0.82 * scope.value / maximum
                    face = base + (np.array(to_rgb(color)) - base) * strength
                axes.add_patch(Rectangle((column + 0.035, y + 0.055), 0.93, 0.89,
                                         facecolor=face, edgecolor=edge, linewidth=0.35, hatch=hatch))

            center = header + (y + 0.5) * row_height
            label(left - 12, center, repository.name, ha="right", color=color)
            scope = repository.observed
            amount = (size_label(scope.value) if scope.status == "complete" else "≥ " + size_label(scope.value)) \
                if isinstance(scope.value, int) else "—"
            label(value_right, center - 6 if dated_rows else center, amount, ha="right", color=_INK)
            if dated_rows and isinstance(scope.value, int):
                label(value_right, center + 11, day_label(observed_day) if observed_day else "date unknown",
                      ha="right", fontsize=6.4)
        if not repositories:
            axes.text(0.5, 0.5, "No repositories in this reporting portfolio", transform=axes.transAxes,
                      color=_MUTED, fontsize=10, ha="center", va="center")

        label(72, height - 122,
              "Color: repository group. Intensity: weekly size / that repository's maximum (linear).")
        coverage = [Patch(facecolor="none", edgecolor=_GRID, label="Before creation"),
                    Patch(facecolor=zero_color, edgecolor=_GRID, label="Confirmed zero"),
                    Patch(facecolor=gap_color, edgecolor=hatch_color, hatch="///", label="No evidence"),
                    Patch(facecolor=gap_color, edgecolor=hatch_color, hatch="...", label="Known subtotal")]
        figure.legend(handles=coverage, loc="center left", bbox_to_anchor=(0.04, 1 - (height - 86) / height),
                      ncols=4, fontsize=8.3, columnspacing=2, handlelength=1.1,
                      handletextpad=0.6, borderaxespad=0, frameon=False, labelcolor=_INK)
        label(72, height - 49,
              "History: reconstructed Git trees at week close; boundary weeks may be partial. Sizes: stored blob bytes per path.")
        label(72, height - 22,
              "Right column: latest observed state, dated by acquisition. ≥ denotes a known subtotal; — denotes missing evidence.",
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
            axes.barh(position, count, color=color, height=0.56, alpha=1 if complete else 0.58, zorder=3)
            if not complete or not count:
                axes.scatter(count, position, s=22, facecolors=_INK if complete else _DARK,
                             edgecolors=_INK, linewidths=0.7, clip_on=False, zorder=4)
            axes.annotate(f"{count:,}" if complete else f"≥ {count:,}", (count, position),
                          xytext=(6, 0), textcoords="offset points", va="center", color=_INK, fontsize=10)
        handles = [Patch(color=color, label="Tracked files"), *_coverage_handles()[:2]]
        figure.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.021 * height / total_height),
                      ncols=3, fontsize=10, frameon=False, labelcolor=_INK)
        _save_png(figure, path)
