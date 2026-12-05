# Repository profiles

Look up a repository name in `metadata/repositories.csv` and use its stable decimal `repository_id` across observations. Sort the files in `observations/state/<repository_id>/` by date to see when tree and Linguist blocks entered the history. Use `observations/daily/YYYY/YYYY-MM-DD.csv` for evidence admitted on a particular day, including active snapshot references, historical labels, acquisition clocks and inline metrics. A state file lists only the blocks anchored to its date.

In a daily partition, `repository_present` and `coverage.discovery` establish observed presence and the credential-visible denominator when the scan was complete. A retrospective partition may carry metrics with no recorded discovery.

Read [the observation contract](../SCHEMA.md) before interpreting states, Git events, or Traffic. Check the measure's expected repository/date/channel scopes and available coverage. A measured zero, a missing bucket, and a partial subtotal carry different evidence.

The read-side functions in `scripts/analytics.py` evaluate coverage for bounded queries. They can apply the owner's independently maintained sectors and cohorts in `classification/repository_groups.json`. These rules apply to the selected history at read time.
