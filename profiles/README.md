# Repository profiles

Look up a repository name in `metadata/repositories.csv` and use its stable decimal `repository_id` across observations. Sort the files in `observations/repositories/<repository_id>/` by date to see when tree and Linguist blocks entered the history. Use `observations/YYYY/YYYY-MM-DD.csv` for evidence admitted on a particular day, including active snapshot references, historical labels, acquisition clocks and inline metrics. A repository observation file lists only the blocks anchored to its date.

In a daily partition, `repository_present` and `coverage.discovery` establish observed presence and the credential-visible denominator when the scan was complete. A retrospective partition may carry metrics with no recorded discovery.

Read [the observation contract](../SCHEMA.md) before interpreting states, Git events, or Traffic. Check the measure's expected repository/date/channel scopes and available coverage. A measured zero, a missing bucket, and a partial subtotal carry different evidence.

The read-side functions in `scripts/analytics.py` evaluate coverage for bounded queries. Query material by `file_type`, `role` and `kind`, or use the `language` and `format_group` mappings in `classification/` to group file types. `role_group=Data` combines the `data` and `collected_data` roles. `github_language_bytes` uses GitHub's supplied language name in `item`. The sectors and cohorts in `classification/repository_groups.json` apply to the selected history at read time.
