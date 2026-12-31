# Reading repository activity, viewers, roles and languages

A bright week, an empty point and an absent language label arise from different selection rules. These four panels accompany the [twelve sector and portfolio charts](05-Sector-bars-and-portfolio-totals.md). Examples refer to the report through December 30, 2026 unless marked as hypothetical.

1. Read the intensity and the size next to it.
2. Follow a missing audience point through a correction.
3. Separate role assignment from coverage.
4. Distinguish language counts from the selected total.

## 1. Weekly changed file volume by repository

**1.1.** Each row follows one stable ID. A cell sums ordinary full endpoint bytes for the part of the reporting week within applicable history. The size on the right is a separate **observed** stock at the reporting date with no reconstructed fallback. A larger stock can coexist with a quiet week. The right edge shows a dash for no amount and a lower-bound sign for a known subtotal. One byte rounds to 0.0 MiB. Rounding can even move the printed subtotal above the precise known amount. Use bytes for a strict bound.

**1.2.** Order by primary sector, numeric size present before absent, decreasing size, case-folded label and finally numeric ID. Even a partial numeric size can affect order. A long label can be shortened. Symbols identify potentially overlapping projects. Two symbols give neither two quantities nor a determination of confidentiality.

**1.3.** A cell entirely before history has no fill. Within history the colors distinguish missing amount, known subtotal, complete zero and complete positive. Only complete values set a row's maximum M. For positive complete v the fraction of peak color is

```text
ln(1 + 100 × v / M) / ln(101)
```

A week at one tenth of the maximum reaches about 52% of the color range. The weak end mixes 30% sector color with 70% background. The peak and label use separate slate blends with the configured repository shade. Other charts can lighten a sector toward white. A configured shade can persist after a change of size.

**1.4.** Multiplying every week by ten leaves the intensities unchanged. Raising only the peak can dim all other weeks. A row of equal positive complete weeks stays at peak color. To compare absolute volumes across repositories use a common scale or the quantities themselves. A common scale can lose small local peaks, the reason to retain the relative view for timing. Changing the measure to commits would reveal frequency while losing endpoint volume.

**1.5.** The 39 × 53 grid has 1,199 cells before applicable history, 634 confirmed zeros and 234 complete positives. The latter sum to 21,561,562,602 bytes, matching the weekly sector total. The absence of a partial cell here says nothing about whether other editions or other panels have partial coverage.

## 2. Daily unique viewers

**2.1.** The Tabularium panel uses a single designated repository regardless of leader rank. Read `unique_views` separately on each closed date of the six-month row. Out of 184 dates, 114 supplied complete results including 37 zeros. The latest was three on December 30. The summary counts complete dates and quotes the **last complete date** with its amount. A later report can still quote an earlier measurement. The sum of the daily values cannot identify unique visitors across the period.

**2.2.** The line connects adjacent complete values. An incomplete amount can have a separate subtotal mark. A missing amount breaks the line. The amber span and upper tick apply only to gaps after measurements begin. All 70 missing positions here precede the first complete result. Lack of amber cannot establish complete coverage.

**2.3.** Suppose a January 14 report includes this ID and January 1 has an explicit omitted views bucket. With an unresolved target, valid identity, creation by January 1 and a qualifying January 1 pair of four views and three distinct viewers received at 23:59:59 UTC on January 15, the corrected point is **three on January 1**. The target need not have an amount. At midnight on January 16 the earlier hole remains a gap. A protected earlier pair of zero and zero gives zero in both cases. Changing a clone count would be a different and unauthorized correction.

Follow the [eligibility calculation](../01-Observation/04-Daily-traffic-and-late-views.md), [compact zero](../03-Evidence/03-Calendar-state-and-compact-records.md#3-from-stored-records-to-usable-quantities) and [publication outcome](../04-Recovery-and-disclosure/04-Lost-replies-and-checkpoints.md#3-reconcile-the-january-correction) before predicting what a released image can show. A moved pair on January 2 could preserve the two-day known total of four while placing the point on the wrong day. A correct archive and a still blank old image can also coexist.

## 3. Monthly file operations by material role

**3.1.** Count non-merge file change occurrences by their [measured primary role](../02-Git-measurement/05-Material-roles-and-aggregation.md). This display has its own grouping. Reusing the analytical role group by name alone can change the numbers.

| Stack | Contributing roles |
| --- | --- |
| Implementation | Implementation |
| Docs & research | Documentation, research, knowledge and specification |
| Data | Data and collected data |
| Engineering support | Automation, build, configuration and tests |
| Assets | Assets |
| Unknown | Measured unknown |
| Other | Other and any roles left outside the named sets |

**3.2.** Count one expected unit per ID-day in the full reporting rectangle with applicable role scopes. Any required role slice incomplete or missing its amount makes that unit incomplete. Sum known contributions. Over the twelve months this gives 213,835 recorded operations with 5,801 of 14,196 ID-days complete. For December, 1,098 of 1,170 ID-days are complete and 50,260 of the 83,544 recorded operations have unknown role. That is about 60% of the recorded operations. It is not the fraction of missing scopes.

**3.3.** A share computed only across assigned roles would use 33,284 in the December denominator. Use that conditional denominator to describe the mix among assigned operations only. To compare overall composition include unknown and qualify the unmeasured population separately. An operation is neither a person nor a time interval.

## 4. Implementation files by language

**4.1.** Use observed files confirmed on the reporting date. Restrict to implementation role and regroup the recorded file types by the reading edition's language map. Count paths. Sort positive named amounts by decreasing count, then by label. Display up to ten. Pool the remaining positive named amounts as Other languages with complete status only if each included amount is complete. Positive Unknown and No language mapping have separate entries. Unknown includes both explicit `unknown` language values and file types without a key. No language mapping denotes the explicit `none` value. Neither competes for the ten named places. A partial displayed bar carries a lower-bound sign.

**4.2.** Compute all implementation files separately. The three complete named values are Python 4,667, C# 25 and SQL 22. They sum to 4,714, with all 39 repository scopes complete. Relaxing the role filter yields 7,784 Python files [across roles](02-Selection-coverage-and-reduction.md#4-how-classification-can-change-a-zero). The provider's Python quantity uses bytes. These three readings cannot rank developer proficiency or measure language use in time.

**4.3.** In a hypothetical comparison let eleven named languages have one complete file each. Ten appear separately and the eleventh goes to the residual. Let a twelfth have a partial zero or no amount. No positive bar represents it. All displayed entries could still be complete and sum to the known eleven while the overall implementation count remains partial. Verify the total and coverage independently of the visible bars.
