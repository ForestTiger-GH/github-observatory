# Why did an earlier answer change?

In the target design a revised reading can reflect a new selection, a correction to an old observation or a new reconstruction. Begin with the two editions, the repository ID, day, source and field. These examples show what an authorized operator needs to check before accepting a revised answer.

1. Distinguish compact storage from new evidence.
2. Follow a correction across a year boundary.
3. Check what changed when two commit counts agree.

## 1. Did a blank really change the answer?

**1.1.** A compact archive can store an amount once and refer to it elsewhere. Read each record under its own rules. For example, in the [three repeatable columns](../../02-What/04-Evidence-preservation/01-Public-records-and-identity.md#2-calendar-evidence) a literal, a blank and an equals sign for the same ID and day mean the literal, a blank and the earlier literal. A blank neither copies nor clears that literal. Decoding a measured zero or taking a clock from a coverage record needs separate evidence. For an overall count of 100 with a partial breakdown of 60, use the [appropriate level of detail](../../03-How/07-Archive-queries/05-Statistical-operations-and-item-lookups.md#2-bind-one-contribution). Adding them gives a fictitious 160.

**1.2.** An authorized operator can check a [preserved observation](../../02-What/04-Evidence-preservation/07-Historical-observations-and-admissible-recovery.md#2-source-eligibility) against the exact earlier archive revision. A required missing column invalidates the source table even if the totals still look right. A list item needs its own [matching parent record](../../03-How/05-Repair-and-verification/04-Preserved-tables-and-evidence-recovery.md#2-read-the-preserved-population). The earlier run start can serve as a proxy clock where allowed. It gives no exact source receipt.

**1.3.** A [qualified archived pair](../../03-How/05-Repair-and-verification/04-Preserved-tables-and-evidence-recovery.md#3-translate-each-family-independently) can supply a missing clone observation beyond the normal window. This uses earlier evidence. The live late-fill rule applies only to views. An old partial empty list stays partial. The [restoration check](../../03-How/05-Repair-and-verification/04-Preserved-tables-and-evidence-recovery.md#4-preserve-admissions-across-repair) protects existing admissions, including measured zeros, and tests for a competing write before claiming recovery.

## 2. Why four can follow five after a correction

**2.1.** Suppose a group of observed counters contained four forks on 30 December. There is a gap on 31 December. On 1 January a later confirmation refers to the same stored values without repeating them. An authorized correction changes **only** 30 December to five. A [last-known reading](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#4-resolve-missing-dates) on 31 December may now return five. The gap itself still has no measurement.

**2.2.** The 1 January answer must remain four. If it would otherwise refer to five, the [correction procedure](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#5-preserve-later-observations) writes the original group at the confirmation date with its original supporting time and precision. Repeat the check at every affected confirmation, even across files. A repository excluded from a shared confirmation needs its own evidence. An independent reconstructed state retains its own authority. Withhold the edit if the [protected readings](../../02-What/04-Evidence-preservation/04-State-vectors-and-dated-confirmations.md#5-effect-of-an-earlier-correction) cannot be preserved.

## 3. Two commits before and after a rewrite

**3.1.** Suppose the ordinary commits on a date were a and b. Independent verification now establishes b and c. The count remains two. Under the [whole-day decision](../../03-How/04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#2-choose-one-supported-generation), a verified replacement requires a complete new count for ordinary commits and merges together and authority over the affected changes. Remove [file work tied to the displaced set](../../03-How/04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#3-replace-file-evidence) from the revised reading. If new file measurement is still due, show it as pending. Views and clones survive independently.

**3.2.** Consider a different day with two ordinary commits, one measured file addition and no merges. The new verified counts are still two and zero. We cannot compare the ordinary membership with the earlier set and have no fresh file measurements. [Keep the earlier day without renewing its check time](../../02-What/04-Evidence-preservation/06-Git-census-replacement-and-verification.md#3-lost-comparison-evidence). Now change one condition. A complete authorized replacement establishes two ordinary commits and **one merge** against the earlier zero merges. The new total is three. The changed merge count requires a new census for both groups. With ordinary membership unresolved, the old addition cannot move into the new reading. It remains visible in the earlier one.

**3.3.** Ask when membership was verified. A later receipt for files alone cannot renew it. A supported historical file count lacking a membership key may answer its original question but cannot pass a [minimum verification time](../../03-How/07-Archive-queries/04-State-selection-and-history-thresholds.md#3-establish-applicable-verification). A conflicting key defeats even that exception. The operator needs the comparison evidence before crediting a new check.
