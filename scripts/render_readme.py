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
    ('files', 'Tracked files', 'files'),
    ('volume', 'Tracked file volume', 'MiB'),
)
ROWS = (
    ('monthly', 'Monthly', 'Calendar months from January 2026. The current month can be partial.'),
    ('weekly', 'Weekly', 'Monday-to-Sunday weeks from the start of the reporting year. The first and last weeks can be partial.'),
    ('daily', 'Daily', 'Daily measurements for the last six calendar months.'),
)
TABULARIUM = 'tabularium-viewers'
ROLES = 'material-roles'
LANGUAGES = 'implementation-languages'
TABULARIUM_TITLE = 'Tabularium · Daily unique viewers'
ROLES_TITLE = 'Monthly file operations by material role'
LANGUAGES_TITLE = 'Implementation files by language'


def chart_path(name: str) -> Path:
    return ASSETS / f'{name}.png'


def wide_image(name: str, alt: str) -> str:
    path = chart_path(name).as_posix()
    return f'<a href="{RAW_ROOT}/{path}"><img src="{path}" width="100%" alt="{alt}"></a>'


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
    parts.append(
        'The historical charts follow the reporting portfolio. '
        'File counts and volume come from the reconstructed Git tree at the close of each period. '
        'Volume counts stored blob bytes per tracked path. '
        'Bars occupy full calendar intervals; values cover only the reporting window.'
    )
    for key, title, description in ROWS:
        parts.extend([f'### {title}', description])
        parts.extend(
            wide_image(f'{key}-{metric}', f'{title} {metric_title.lower()} by sector')
            for metric, metric_title, _ in METRICS
        )

    observed_viewer_days = sum(point.complete for point in dashboard.viewers)
    parts.extend([
        '## Tabularium audience',
        'Daily unique viewers over the last six calendar months, from archived GitHub Traffic. '
        f'**{observed_viewer_days:,} days observed**.',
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
    from readme_charts import render_language_bars, render_time_series

    (output / ASSETS).mkdir(parents=True, exist_ok=True)
    for key, row_title, _ in ROWS:
        row = dashboard.rows[key]
        for metric, metric_title, unit in METRICS:
            render_time_series(
                output / chart_path(f'{key}-{metric}'), row.periods, getattr(row, metric), unit=unit,
                style='stacked-events' if metric == 'commits' else 'stacked-stock', series=dashboard.sector_labels,
                title=f'{row_title} {metric_title.lower()} by sector', interval=key, wide=True,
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
