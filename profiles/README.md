# Repository profiles

Start here to inspect the repository portfolio. This directory routes readers to generated evidence rather than maintaining copies of metrics.

## Portfolio and repository views

Use `../observations/repositories.csv` to resolve stable repository IDs, mutable names, descriptions, visibility, archive state and discovery provenance. Discovery covers the credential-visible owner universe; absence does not prove deletion.

Read the required dates under `../observations/daily/`, using the date/year partition rule and filtering `repository_id`. Repository rows carry controls and source status; material-flow and material-stock rows carry joint composition. GitHub language and permitted public rolling Traffic observations have their own record types in the same daily file.

Use `../observations/_collection/` for attempt-level source availability and freshness. A present partition can still contain partial or unobserved families. A missing day is missing evidence, and measured zero differs from unknown.

## Interpretation

`../SCHEMA.md` owns exact meanings, merge and history-revision policy, valid aggregation, source windows and historical limits. Select one statistical grain before aggregation; repository controls and their material details must not be summed together. Source content, private paths, authors and effort cannot be inferred from aggregate observations.
