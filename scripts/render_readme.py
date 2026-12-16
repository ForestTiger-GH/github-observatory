"""Render the README dashboard from an already published Observatory checkout."""

from __future__ import annotations

import argparse
import calendar
import tempfile
from datetime import date
from pathlib import Path

from readme_data import Dashboard, read_dashboard


START = '<!-- readme-dashboard:start -->'
END = '<!-- readme-dashboard:end -->'
ASSETS = Path('assets/readme')
RAW_ROOT = 'https://raw.githubusercontent.com/ForestTiger-GH/github-observatory/main'
METRICS = (
    ('commits', 'Commits', 'commits'),
    ('files', 'Changed path-days', 'path-days'),
    ('volume', 'Changed file endpoint volume', 'MiB'),
)
DAILY_METRICS = (
    METRICS[0],
    ('files', 'Changed paths', 'paths'),
    METRICS[2],
)
ROWS = (
    ('monthly', 'Monthly', 'Calendar months from January 2026. The current month can be partial. '
     'File activity uses ordinary commits. Path-days sum the number of distinct paths for each repository and day. '
     'Volume sums full Git blob sizes before and after each operation.'),
    ('weekly', 'Weekly', 'Monday-to-Sunday weeks from the start of the reporting year. '
     'The first and last weeks can be partial. File activity uses the same path-day and blob-volume measures as Monthly.'),
    ('daily', 'Daily', 'Daily measurements for the last six calendar months. File charts cover ordinary commits. '
     'Paths are distinct within each repository and day. '
     'Volume sums full Git blob sizes before and after each operation.'),
)
TOTAL_COMMITS = 'portfolio-total-commits'
TOTAL_FILES = 'portfolio-total-files'
REPOSITORY_VOLUME = 'repository-volume'
TABULARIUM = 'tabularium-viewers'
ROLES = 'material-roles'
LANGUAGES = 'implementation-languages'
TOTAL_COMMITS_TITLE = 'Cumulative commits'
TOTAL_FILES_TITLE = 'Portfolio tracked files and volume'
REPOSITORY_VOLUME_TITLE = 'Weekly changed file volume by repository'
TABULARIUM_TITLE = 'Tabularium · Daily unique viewers'
ROLES_TITLE = 'Monthly file operations by material role'
LANGUAGES_TITLE = 'Implementation files by language'


def chart_path(name: str) -> Path:
    return ASSETS / f'{name}.png'


def wide_image(name: str, alt: str) -> str:
    path = chart_path(name).as_posix()
    return f'<a href="{RAW_ROOT}/{path}"><img src="{path}" width="100%" alt="{alt}"></a>'


def _audience_summary(dashboard: Dashboard) -> str:
    observed = [(period.start, point.total)
                for period, point in zip(dashboard.rows['daily'].periods, dashboard.viewers, strict=True)
                if point.complete]
    if not observed:
        return 'No daily measurements available in this period.'
    day, viewers = observed[-1]
    day_label = f'{day.day} {calendar.month_name[day.month]} {day.year}'
    days = 'day' if len(observed) == 1 else 'days'
    unit = 'viewer' if viewers == 1 else 'viewers'
    return (f'**{len(observed)} {days} observed**. '
            f'The latest measurement was **{viewers:,} unique {unit} on {day_label}**.')


def dashboard_markdown(dashboard: Dashboard) -> str:
    parts = ['## Portfolio activity and material stock']
    as_of = dashboard.as_of
    if as_of is None:
        parts.append('The dashboard will appear after the first complete discovery observation is published.')
        return '\n\n'.join(parts)

    report_date = f'{as_of.day} {calendar.month_name[as_of.month]} {as_of.year}'
    parts.append(
        f'**Reporting day: {report_date} UTC** · **{dashboard.repository_count:,} repositories** '
        'in the reporting portfolio.'
    )
    parts.extend([
        '### Portfolio totals',
        'The series start on 1 January 2026 and use month-end checkpoints, with the latest point on the reporting day. '
        'The file chart uses the reconstructed Git tree at the close of each period. '
        'Tracked file volume sums stored Git blob sizes per path.',
        wide_image(TOTAL_COMMITS, TOTAL_COMMITS_TITLE),
        wide_image(TOTAL_FILES, TOTAL_FILES_TITLE),
    ])
    for key, title, description in ROWS:
        parts.extend([f'### {title}', description])
        parts.extend(
            wide_image(f'{key}-{metric}', f'{title} {metric_title.lower()} by sector')
            for metric, metric_title, _ in (DAILY_METRICS if key == 'daily' else METRICS)
        )

    parts.extend([
        '## Repository file volume',
        'Weekly changed file volume in ordinary commits, using the same before-and-after blob sizes as the Weekly charts. '
        'Each row uses a logarithmic scale relative to its own maximum weekly volume. '
        'The right-hand column shows current observed file volume in MiB, rounded to one decimal place.',
        wide_image(REPOSITORY_VOLUME, REPOSITORY_VOLUME_TITLE),
        '## Tabularium audience',
        'Daily unique viewers from GitHub Traffic over the last six calendar months. '
        + _audience_summary(dashboard),
        wide_image(TABULARIUM, TABULARIUM_TITLE),
        '## Material work by role',
        'Monthly file operations in ordinary commits, grouped by material purpose.',
        wide_image(ROLES, ROLES_TITLE),
        '## Implementation languages',
        'Tracked implementation files by classified language in the observed stock.',
        wide_image(LANGUAGES, LANGUAGES_TITLE),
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
    from readme_charts import (
        render_language_bars, render_portfolio_commits, render_portfolio_stock, render_repository_volume,
        render_time_series,
    )

    (output / ASSETS).mkdir(parents=True, exist_ok=True)
    totals = dashboard.totals
    render_portfolio_commits(
        output / chart_path(TOTAL_COMMITS), totals.periods, totals.commits, title=TOTAL_COMMITS_TITLE,
    )
    render_portfolio_stock(
        output / chart_path(TOTAL_FILES), totals.periods, totals.files, totals.volume, title=TOTAL_FILES_TITLE,
    )
    for key, row_title, _ in ROWS:
        row = dashboard.rows[key]
        daily = key == 'daily'
        for metric, metric_title, unit in (DAILY_METRICS if daily else METRICS):
            render_time_series(
                output / chart_path(f'{key}-{metric}'), row.periods, getattr(row, metric), unit=unit,
                style='stacked-events',
                series=dashboard.sector_labels,
                title=f'{row_title} {metric_title.lower()} by sector', interval=key, wide=True,
            )
    render_repository_volume(
        output / chart_path(REPOSITORY_VOLUME), dashboard.rows['weekly'].periods, dashboard.repository_volume,
        series=dashboard.sector_labels, title=REPOSITORY_VOLUME_TITLE,
    )
    render_time_series(
        output / chart_path(TABULARIUM), dashboard.rows['daily'].periods, dashboard.viewers,
        unit='unique viewers', style='line', series={'tabularium': 'Tabularium'},
        title=TABULARIUM_TITLE, interval='daily', wide=True,
    )
    render_time_series(
        output / chart_path(ROLES), dashboard.rows['monthly'].periods, dashboard.roles,
        unit='file operations', style='stacked-events', series=dashboard.role_labels,
        title=ROLES_TITLE, interval='monthly', wide=True,
    )
    render_language_bars(output / chart_path(LANGUAGES), dashboard.languages, title=LANGUAGES_TITLE)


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
            for source in sorted((staging / ASSETS).glob('*.png')):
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
