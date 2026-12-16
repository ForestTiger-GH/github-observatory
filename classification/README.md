# Classification

Classification separates the coordinates recorded during measurement from analytical mappings applied when reading the archive. The owner-assigned portfolio taxonomy does not control repository discovery.

## Measurement rules

| Owner | Responsibility |
| --- | --- |
| [file_types.json](file_types.json) | Bounded extension and special-filename types. |
| [material_roles.json](material_roles.json) | Functional roles selected by repository and path/name/file-type rules. |
| [text_encodings.json](text_encodings.json) | Confirmed non-default text encodings for specific repository paths. |

The collector stores the joint `file_type`, `role` and `kind` tuple for applicable material measurements. The classifier resolves types and roles from transient Git evidence and uses bounded categories for unknown or other material. Content/object kind distinguishes text, binary, unknown, symlink and gitlink.

Changing measurement rules can require remeasurement of the affected history: the archive does not retain the underlying source inventory. Protected role overrides, where authorized, remain outside published observations.

## Read-time mappings

| Owner | Responsibility |
| --- | --- |
| [languages.json](languages.json) | Maps stored file types to language labels. |
| [format_groups.json](format_groups.json) | Maps stored file types to broader format groups. |
| [repository_groups.json](repository_groups.json) | Defines portfolio sectors, projects, repository shades and chart symbols. |

These mappings apply to existing observations at query time and do not require changing stored quantities. The language mapping is file-type based, not GitHub Linguist; official Linguist bytes remain independent provider evidence. The read interface also groups `data` and `collected_data` as `role_group="Data"`.

## Edit the portfolio

Edit [repository_groups.json](repository_groups.json) to change the grouping and appearance of existing observations. The daily README refresh applies the current settings to the whole time series. Preview locally with `python scripts/render_readme.py --output /tmp/observatory-preview`.

| Setting | Effect |
| --- | --- |
| `sectors` | Sets display order, label, optional short `chart_label` and base `color` in `#RRGGBB`. Keep `others` last. |
| `repositories` | One entry per stable GitHub ID. Edit the display `name`, one primary `sector`, a `shade` and the list of `projects`. An unknown ID or a null sector falls in Others and stays identifiable as unassigned. |
| `shade` | Integer percentage pinned by repository ID. Within each sector the largest by tracked bytes starts at zero and smaller repositories have higher values. Portfolio charts mix this percentage of white into the sector color. The weekly heatmap mixes in slate for peaks and a lighter slate for names. Each row keeps its own logarithmic scale. |
| `projects` | Defines labels and distinct single-character symbols in legend order. The renderer draws 🛡 and 🔒 as monochrome paths. Other symbols, including $, use DejaVu Sans. A repository can belong to multiple projects across sectors. |
| `project_color`, `remainder_color` | Set the shared symbol color and the color of the Other repositories layer. |
| `remainder_prefixes` | Case-insensitive name prefixes, without wildcards. Matches against the repository name or display label go directly into Other repositories on the three portfolio totals charts. Eligible repositories fill the positions up to [the ranking limit](../scripts/readme_data.py). All metrics, sector totals and heatmap rows retain the matched repositories. |

[The chart renderer](../scripts/readme_charts.py) sets bar opacity, uniform portfolio layer opacity and the two heatmap slate tones. These display settings leave the underlying palette unchanged.

Use the existing `cohorts` selector for projects and analytical cohorts. For example, `cohorts=("capital_management", "private")` selects their union once per repository. Adding `sectors=("business",)` restricts the result to Business. Only projects receive symbols. Material views describe candidate scopes and required evidence.

See [the observation contract](../SCHEMA.md) for coordinate semantics and [the query guide](../profiles/README.md) for applicable selectors. [classification.py](../scripts/classification.py) implements measurement classification; [portfolio.py](../scripts/portfolio.py) and [analytics.py](../scripts/analytics.py) implement read-time interpretation.
