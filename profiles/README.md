# Repository profiles

Read `observations/daily/YYYY/YYYY-MM-DD.csv` at the repository root for each required UTC date. The daily file contains identity, source observations, and coverage for that date.

## Find a repository

Select `repository` rows and follow the stable `repository_id` across dates. Names and descriptions are dated evidence. Use the latest comparable completed discovery to establish scan presence. Use a repository's dated observations to trace changes in names, visibility, archive state, and description.

## Read activity, stock, and audience

Filter the daily files to the repository ID, then select the family appropriate to the question. `history` holds canonical event-day counts. `flow_total` and `stock_total` hold family controls, while `material_flow` and `material_stock` break down the same measurements. GitHub language and audience records have their own controls and measurement grain.

Check `day`, the relevant family control, and any `collection_run` or `collection_issue` records for completeness. A missing date, an incomplete source, and a measured zero convey different evidence. [SCHEMA.md](../SCHEMA.md) defines each grain and its supported comparisons.
