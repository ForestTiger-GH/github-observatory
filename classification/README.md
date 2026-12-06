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
| [repository_groups.json](repository_groups.json) | Assigns stable repository IDs to owner-defined portfolio categories. |

These mappings apply to existing observations at query time and do not require changing stored quantities. The language mapping is file-type based, not GitHub Linguist; official Linguist bytes remain independent provider evidence. The read interface also groups `data` and `collected_data` as `role_group="Data"`.

Primary sectors are mutually exclusive. Unassigned repositories fall in Others and can be identified as unassigned. Cohorts may overlap; combined selections use set union. Material views describe candidate scopes and required evidence, rather than automatically computed views or additional discovery filters.

See [the observation contract](../SCHEMA.md) for coordinate semantics and [the query guide](../profiles/README.md) for applicable selectors. [classification.py](../scripts/classification.py) implements measurement classification; [portfolio.py](../scripts/portfolio.py) and [analytics.py](../scripts/analytics.py) implement read-time interpretation.
