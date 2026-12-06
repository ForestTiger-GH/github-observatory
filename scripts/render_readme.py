"""Render the README dashboard from an already published Observatory checkout."""

from __future__ import annotations

import argparse
import calendar
import tempfile
from datetime import date
from pathlib import Path

from readme_data import Dashboard, Point, read_dashboard


START = '<!-- readme-dashboard:start -->'
END = '<!-- readme-dashboard:end -->'
ASSETS = Path('assets/readme')
METRICS = (
    ('commits', 'Commits', 'commits'),
    ('files', 'Tracked files', 'files'),
    ('volume', 'Tracked file volume', 'MiB'),
)
ROWS = (
    ('monthly', 'Monthly', 'Commits cover each calendar month. Files and volume show the closing Git tree.'),
    ('weekly', 'Weekly', 'Weeks run Monday to Sunday. The first and last weeks follow the displayed date bounds.'),
    ('daily', 'Daily', 'Six calendar months of UTC days, with the same sector breakdown as the rows above.'),
)
TABULARIUM = 'tabularium-viewers'
ROLES = 'material-roles'
LANGUAGES = 'implementation-languages'


def chart_path(name: str) -> Path:
    return ASSETS / f'{name}.svg'


def date_range(first: date, last: date) -> str:
    start = f'{first.day} {calendar.month_abbr[first.month]}'
    finish = f'{last.day} {calendar.month_abbr[last.month]} {last.year}'
    if first == last:
        return finish
    if first.year != last.year:
        start = f'{start} {first.year}'
    return f'{start}–{finish}'


def period_note(resolution: str, as_of: date) -> str:
    if resolution == 'monthly' and as_of.day != calendar.monthrange(as_of.year, as_of.month)[1]:
        return ' · latest month to date'
    if resolution == 'weekly' and as_of.weekday() != calendar.SUNDAY:
        return ' · latest week to date'
    return ''


def latest_summary(point: Point, unit: str) -> str:
    if point.total is None:
        return 'No measurement for this period'
    if unit == 'MiB':
        # Round a known subtotal down so the displayed amount stays a lower bound.
        tenths = point.total * 10 // (1024 ** 2)
        value = f'{tenths // 10:,}.{tenths % 10} MiB'
    else:
        value = f'{point.total:,}'
    if point.complete:
        return f'**{value}**'
    coverage = f'{point.complete_scopes:,}/{point.expected_scopes:,} scopes complete'
    return f'**≥ {value}** · {coverage}'


def thumbnail(name: str, alt: str) -> str:
    path = chart_path(name).as_posix()
    return f'<a href="{path}"><img src="{path}" width="224" alt="{alt}"></a>'


def wide_image(name: str, alt: str) -> str:
    path = chart_path(name).as_posix()
    return f'<a href="{path}"><img src="{path}" width="100%" alt="{alt}"></a>'


def dashboard_markdown(dashboard: Dashboard) -> str:
    parts = ['## Portfolio activity and material stock']
    as_of = dashboard.as_of
    if as_of is None:
        parts.append('The dashboard will appear after the first complete discovery observation is published.')
        return '\n\n'.join(parts)

    report_date = f'{as_of.day} {calendar.month_name[as_of.month]} {as_of.year}'
    parts.append(
        f'**Reporting day: {report_date} UTC** · **{dashboard.repository_count:,} repositories** '
        'in the reporting portfolio. Historical charts follow the repositories discovered on the reporting day.'
    )
    for key, title, description in ROWS:
        row = dashboard.rows[key]
        label = date_range(row.periods[0].start, as_of)
        parts.extend([
            f'### {title}',
            f'**{label} UTC{period_note(key, as_of)}.** {description}',
        ])
        headers = [label for _, label, _ in METRICS]
        charts = [thumbnail(f'{key}-{metric}', f'{title} {label.lower()} by sector') for metric, label, _ in METRICS]
        values = [latest_summary(getattr(row, metric)[-1], unit) for metric, _, unit in METRICS]
        parts.append('\n'.join(
            '| ' + ' | '.join(cells) + ' |'
            for cells in (headers, (':---:',) * len(METRICS), charts, values)
        ))

    parts.append(
        'The figures below each row describe its last period. Commit coverage counts repository-day '
        'and commit-class scopes. Stock coverage counts applicable repositories at the period close. '
        'The file and volume charts use reconstructed Git trees. Volume counts stored blob bytes per tracked path. '
        'Open markers indicate known subtotals. Gaps indicate missing evidence.'
    )

    daily = dashboard.rows['daily']
    daily_range = date_range(daily.periods[0].start, as_of)
    observed_viewer_days = sum(point.complete for point in dashboard.viewers)
    parts.extend([
        '## Tabularium audience',
        f'**{daily_range} UTC.** Daily unique viewers from admitted GitHub Traffic observations. '
        f'**{observed_viewer_days:,} days observed** in the window. '
        f'Latest day: {latest_summary(dashboard.viewers[-1], "viewers")}.',
        wide_image(TABULARIUM, 'Tabularium daily unique viewers from archived GitHub Traffic'),
        '## Material work by role',
        f'**{date_range(dashboard.rows["monthly"].periods[0].start, as_of)} UTC'
        f'{period_note("monthly", as_of)}.** Monthly file operations in ordinary commits, grouped '
        'by material purpose. Documentation and research, implementation, and data are shown separately.',
        wide_image(ROLES, 'Monthly ordinary-commit file operations by material role'),
        '## Implementation languages',
        f'**{report_date} UTC.** Tracked implementation files by classified language in the '
        f'observed stock on that date. Implementation files: {latest_summary(dashboard.language_total, "files")}.',
        wide_image(LANGUAGES, 'Implementation file count by classified language'),
    ])
    return '\n\n'.join(parts)


def update_readme(template: str, dashboard: Dashboard) -> str:
    if template.count(START) != 1 or template.count(END) != 1:
        raise ValueError('README must contain one pair of dashboard markers')
    before, _, remaining = template.partition(START)
    if END in before:
        raise ValueError('README dashboard markers must be ordered')
    _, _, after = remaining.partition(END)
    return before + START + '\n\n' + dashboard_markdown(dashboard) + '\n\n' + END + after


def build_charts(dashboard: Dashboard, output: Path) -> None:
    from readme_charts import render_language_bars, render_time_series

    (output / ASSETS).mkdir(parents=True, exist_ok=True)
    for key, _, _ in ROWS:
        row = dashboard.rows[key]
        for metric, _, unit in METRICS:
            render_time_series(
                output / chart_path(f'{key}-{metric}'), row.periods, getattr(row, metric), unit=unit,
                style='stacked-events' if metric == 'commits' else 'stacked-stock', series=dashboard.sector_labels,
            )
    render_time_series(
        output / chart_path(TABULARIUM), dashboard.rows['daily'].periods, dashboard.viewers,
        unit='unique viewers', style='line', series={'tabularium': 'Tabularium'}, wide=True,
    )
    render_time_series(
        output / chart_path(ROLES), dashboard.rows['monthly'].periods, dashboard.roles,
        unit='file operations', style='stacked-events', series=dashboard.role_labels, wide=True,
    )
    render_language_bars(output / chart_path(LANGUAGES), dashboard.languages)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1], help='published checkout')
    parser.add_argument('--output', type=Path, help='write the preview tree here (default: update the checkout)')
    parser.add_argument('--through', type=date.fromisoformat, help='latest permitted UTC reporting date (YYYY-MM-DD)')
    args = parser.parse_args(argv)
    repo = args.root.resolve()
    out = args.output.resolve() if args.output is not None else repo
    template = (repo / 'README.md').read_text(encoding='utf-8')
    dashboard = read_dashboard(repo, through=args.through)
    rendered = update_readme(template, dashboard)

    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.readme-render-', dir=out) as stage_dir:
        staging = Path(stage_dir)
        readme = staging / 'README.md'
        readme.write_text(rendered, encoding='utf-8')
        if dashboard.as_of is not None:
            build_charts(dashboard, staging)
            target = out / ASSETS
            target.mkdir(parents=True, exist_ok=True)
            for source in sorted((staging / ASSETS).glob('*.svg')):
                destination = target / source.name
                if not destination.is_file() or source.read_bytes() != destination.read_bytes():
                    source.replace(destination)
        destination_readme = out / 'README.md'
        if not destination_readme.is_file() or readme.read_bytes() != destination_readme.read_bytes():
            readme.replace(destination_readme)

    if dashboard.as_of is None:
        print('No reporting day in the evidence supplied')
    else:
        print(f'Readme dashboard through {dashboard.as_of} UTC ({dashboard.repository_count} repositories)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
