"""Render chart values read from the Observatory archive as standalone SVGs."""

from __future__ import annotations

from datetime import date
from io import StringIO
from math import ceil
from pathlib import Path
from typing import TYPE_CHECKING, Mapping, Sequence

from matplotlib import rc_context
from matplotlib.backends.backend_svg import FigureCanvasSVG
from matplotlib.dates import date2num, num2date
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, FuncFormatter, MaxNLocator

if TYPE_CHECKING:
    from readme_data import Period, Point


_INK = "#dce8f8"
_MUTED = "#b0c2d9"
_GRID = "#2c405b"
_MONTH_GRID = "#35516e"
_DARK = "#101c30"
_ACCENT = "#79bcff"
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
_RC = {"svg.hashsalt": "observatory-readme", "svg.fonttype": "path", "font.family": "DejaVu Sans"}
_BACKGROUND = '''
  <linearGradient id="observatory-background" x1="0%" y1="100%" x2="100%" y2="0%">
   <stop offset="0%" stop-color="#0c1627"/>
   <stop offset="100%" stop-color="#172944"/>
  </linearGradient>
 </defs>
 <rect width="100%" height="100%" fill="url(#observatory-background)"/>'''


def _save_svg(figure: Figure, path: Path) -> None:
    output = StringIO()
    FigureCanvasSVG(figure).print_svg(output, metadata={"Creator": "GitHub Observatory", "Date": None})
    svg = output.getvalue().replace("</defs>", _BACKGROUND, 1)
    normalized = "\n".join(line.rstrip() for line in svg.splitlines()) + "\n"
    path.write_text(normalized, encoding="utf-8", newline="\n")


def _figure(width: float, height: float) -> Figure:
    return Figure(figsize=(width, height), facecolor="none")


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


def _date_axis(axes, periods: Sequence[Period], *, wide: bool) -> None:
    if not periods:
        axes.set_xticks([])
        return
    start, end = periods[0].start, periods[-1].end
    axes.set_xlim(date2num(start), date2num(end))
    months = (end.year - start.year) * 12 + end.month - start.month + 1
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


def _coverage_marks(axes, positions: Sequence[float], points: Sequence[Point], divisor: int) -> None:
    known = [(x, point.total / divisor) for x, point in zip(positions, points)
             if point.total is not None and not point.complete]
    zeros = [x for x, point in zip(positions, points) if point.total == 0 and point.complete]
    if known:
        axes.scatter(*zip(*known), s=11, facecolors=_DARK, edgecolors=_INK,
                     linewidths=0.7, clip_on=False, zorder=5)
    if zeros:
        axes.scatter(zeros, [0] * len(zeros), s=9, color=_INK, linewidths=0, clip_on=False, zorder=5)


def _stacks(axes, periods: Sequence[Period], points: Sequence[Point], colors: Mapping[str, str],
            divisor: int, *, stock: bool) -> None:
    dates = [(date2num(period.start), date2num(period.end)) for period in periods]
    widths = [(end - start) * (0.62 if stock else 0.79) for start, end in dates]
    positions = [end - width / 2 - 0.10 if stock else (start + end) / 2
                 for (start, end), width in zip(dates, widths)]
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
                       unit: str, style: str, series: Mapping[str, str], wide: bool = False) -> None:
    """Draw independent time panels with aligned month boundaries and coverage marks."""
    if len(periods) != len(points):
        raise ValueError("Every chart period requires an evidence point")
    if style not in {"stacked-events", "stacked-stock", "line"}:
        raise ValueError(f"Unknown chart style {style}")
    if any(not point.totals.keys() <= series.keys() for point in points):
        raise ValueError("Chart series must include all point categories")
    divisor = 1_048_576 if unit == "MiB" else 1
    highest = max((point.total or 0 for point in points), default=0) / divisor
    with rc_context(_RC):
        figure = _figure(11.25, 3.75) if wide else _figure(5.5, 3.45)
        axes = figure.add_axes((0.090, 0.25, 0.88, 0.68) if wide else (0.15, 0.34, 0.81, 0.59))
        _style_axes(axes, fontsize=11.5)
        _date_axis(axes, periods, wide=wide)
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
            _stacks(axes, periods, points, colors, divisor, stock=(style == "stacked-stock"))
            handles = [Patch(color=colors[key], label=_SECTOR_LABELS.get(key, label))
                       for key, label in series.items()]
        figure.legend(handles=[*handles, *_coverage_handles()], loc="lower center",
                      bbox_to_anchor=(0.5, 0.015), fontsize=10.4 if wide else 10.0,
                      ncols=5 if wide else 3, columnspacing=1.1, handlelength=1.0,
                      handletextpad=0.45, frameon=False, labelcolor=_INK)
        _save_svg(figure, path)


def render_language_bars(path: Path, entries: Sequence[tuple[str, int, bool]]) -> None:
    """Draw counts by language on a common scale with lower-bound markers."""
    color = "#af99f1"
    with rc_context(_RC):
        height = max(3.0, 1.45 + 0.35 * len(entries))
        figure = _figure(11.25, height)
        axes = figure.add_axes((0.20, 0.68 / height, 0.74, 1 - 0.94 / height))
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
        figure.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.021),
                      ncols=3, fontsize=10, frameon=False, labelcolor=_INK)
        _save_svg(figure, path)
