# Provider counters, push time and language coverage

A repository can have a new description, four complete counters, an older push observation and an unavailable language map on the same reporting date. Answer each question from its own evidence.

The candidate inherits the [provider fields](01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state) of December 2026. The admission and replacement choices below are FIXED for the candidate. They apply to new observations. Retained earlier evidence keeps its own qualifications.

1. Establish the eligible response and time.
2. Select comparable counter evidence.
3. Identify the last reported push.
4. Interpret the provider's language map.

## 1. Independent acquisitions

**1.1.** `W-PROVIDER-OBSERVATION` **Inherited.** GitHub supplies the provider measures. Use an authorized ID, the [normal reporting date](../02-Repository-population/03-Reporting-days-and-evidence-time.md#2-closed-date-selection) and the response's own acquisition clock. Select observed state separately for counters, push and languages. A reconstruction of Git objects cannot recover these measurements.

**Check.** The same selected head can have different reported repository sizes and language snapshots at two acquisitions. A new measurement of that head supplies neither a missing historical map nor the missing push instant.

**1.2.** `W-PROVIDER-VALIDITY` **Proposed.** Require a successful unambiguous response from the selected identity within its grant. For name-addressed data apply [the identity and name test](../02-Repository-population/01-Repository-identity-and-discovery.md#1-stable-identity-and-mutable-lookup). Require identity verification on both sides of a separate language acquisition. Reject all dependent observations on a failed shared check. A malformed field defeats its dependent family. Other independently valid families remain eligible. In particular a missing description does not defeat valid counters.

**Check.** A malformed star count blocks the counter snapshot. A valid push in the same response can still qualify. A mismatch of repository ID blocks both. Rejecting every field together would make a simpler failure report but lose observations for which all premises hold. Reject the combined result whenever a shared failure makes that independence impossible.

## 2. Four counters from one response

**2.1.** `W-COUNTER-VALUES` **Inherited.** Retain GitHub's reported repository size in its own kilobytes, the stargazer count, the fork count and the subscriber count. Each is a nonnegative integer stock. A subscriber count is not interchangeable with another reported watcher or star field. Counter coverage describes this set of four even if the description or last push is unavailable. A missing counter cannot supply a measured zero.

**Check.** Three values 0 kB, 7 stars and 2 forks with subscribers omitted support three readings, including zero size. They do not establish subscriber count or complete coverage. A later count of 7 stars cannot establish that the same seven accounts remained.

**2.2.** `W-COUNTER-ADMISSION` **Proposed.** Treat an absent or null counter as unmeasured. Reject the family for any other invalid supplied counter, including a Boolean, fraction, negative number or numeric string. With at least one valid counter, admit the supplied set as a single vector, complete only with all four. An otherwise valid response with none leaves no measured counter. For a repeat on that date retain a complete vector. Replace a partial vector only with a single independently admissible strict extension, preserving every observed value and supplying at least one more. Use the extending response's clock. Equality of values alone supplies no new vector.

**Check.** Starting with 7 stars, a response containing 7 stars and 2 forks can extend coverage. A response containing only 2 forks cannot. Neither can a complete response with 8 stars. The latter is a valuable observation of a changed state but cannot corroborate the old seven. Using the newest complete snapshot would maximize same-day coverage at the cost of revising an admitted counter. It would require an explicit revision policy and access to the prior edition.

## 3. A reported instant

**3.1.** `W-PUSH-INSTANT` **Proposed.** Admit the first valid reported push for the ID and reporting date, with an explicit zone and an instant no later than its source receipt. Compare using the available precision, preserve the UTC value without rounding it into validity and require representable evidence of that ordering. A missing, malformed, future or unrepresentable instant yields no new push observation. Preserve an earlier valid result. A new day permits a different report even if the four counters are unchanged.

**Check.** At a receipt of 10:00:00 UTC, 13:00:00 at UTC+03 is eligible and 13:00:01 at UTC+03 is too late. If a push occurs at second 00.500 and a receipt at 00.800 retains only second 00, the retained evidence cannot support this push without additional precision. Do not select the greatest value across responses. That alternative would favor the newest claimed event while potentially hiding a later provider correction. Use it only for an explicitly different question about a maximum over retained observations.

## 4. A complete map can be empty

**4.1.** `W-LANGUAGE-INPUT` **Proposed.** Require one complete dictionary of distinct, case-sensitive provider labels and nonnegative integer byte counts. Reject duplicate keys, invalid counts and malformed labels for that response. Each label has one to 100 Unicode code points drawn from alphanumerics, underscore, ordinary space and the characters `+ . # * ' / ( ) & ! $ @ , : -`. Require at least one non-space character. The item count equals the number of admitted labels. Keep the first complete result for that ID and reporting date, including an empty dictionary. Never append a missing label from another acquisition. For retained partial maps accept a complete replacement on the same date only if every retained item agrees and the new map is a verified whole.

**Check.** A dictionary with C++ at 400 and Python at 600 bytes has two items. A second Python entry prevents acceptance even if a permissive parser would silently keep one. An entry with a Boolean value invalidates the response. Keeping only valid entries as a full map would manufacture zeros. Partial acquisition would need a separate explicit indication of the omitted scope.

**4.2.** `W-LANGUAGE-SCOPE` **Inherited.** Select the whole map before any item. A complete map covers the returned provider classification, including zero for an absent valid label within that scope. A missing or incomplete map gives no such complement. Use the exact provider spelling. Do not substitute locally assigned file types, extensions, decoded bytes, source lines or analytical language groups. Retain the possibility of filtering and lag relative to an observed tree.

**Check.** The two-item map above gives Python a share of 600 out of 1,000 or 60%. A confirmed empty dictionary gives zero reported Python bytes and no defined share. An unavailable dictionary supplies neither answer. Neither confirms the absence of a particular type of file in a pinned tree.
