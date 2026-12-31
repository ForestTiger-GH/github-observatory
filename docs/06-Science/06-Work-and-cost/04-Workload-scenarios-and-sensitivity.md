# When does a size estimate exceed a per-commit estimate?

With one attributed commit and no removed text, two high-workload scenarios agree at 45,300 added token equivalents. Below that point the per-commit amount is higher. Above it the result reverses. A high assumption does not establish an upper bound on actual use.

This is a sensitivity analysis on the evidence through December 30, 2026. Currency denotes hypothetical Standard text API equivalents. Neither scenario measures requests, implementation difficulty or expenditure.

1. Reproduce the event-only fallback.
2. Give changes, removals and repeated work separate weights.
3. Hold the evidence fixed while changing the model.
4. Interpret derived comparisons and their denominators.

## 1. Four calls per attributed event

**1.1.** Suppose every eligible event is attributed and each receives four hypothetical calls of 300,000 ordinary input and 80,000 output tokens including reasoning, with no caching or tools. At the [long Sol rates](03-Request-pricing-and-effective-dates.md#2-count-each-token-once) each costs (4 × 300,000 + 15 × 80,000) / 1,000,000 = USD 2.40. For N attributed commits the assumed input is 1,200,000N, output 320,000N, total 1,520,000N and charge USD 9.60N.

| Example | Events | Hypothetical tokens | Conditional USD |
| --- | ---: | ---: | ---: |
| Day one | 48 | 72,960,000 | 460.80 |
| Day two | 363 | 551,760,000 | 3,484.80 |
| Day three | 424 | 644,480,000 | 4,070.40 |
| All three | 835 | 1,269,200,000 | 8,016.00 |

**1.2.** This activity comparison remains calculable when history is complete but material amounts are unknown. It assigns the same to one typo and one bulk addition. A single task split into five commits receives five times the allocation. Operations per known event, unresolved shares and discontinuities can reveal a poor match. They supply no reason to multiply the amount again. The four calls are an assumption. More than four, no calls at all and work without a commit are possible.

## 2. Gross production and revision

**2.1.** Let A and D be eligible gross added and removed text token equivalents and N the corresponding attributed event count. A size-sensitive alternative assumes repeated reads and tool context, later review of removed material, multiple drafts and reasoning, and a fixed overhead. The coefficients below specify that hypothesis completely at the aggregate level.

```text
Input  = 20A + 5D + 60,000N
Output =  8A      + 20,000N
USD    = (4 × Input + 15 × Output) / 1,000,000
       = (200A + 20D + 540,000N) / 1,000,000
```

These **flat** long prices apply by convention even when the quantities could not form one admissible long request. They model a workload directly. Applying actual request thresholds to a day or adding this amount to the [five-component reference cost](02-Reference-representation-and-token-counts.md) would change the experiment.

**2.2.** Prefer exact token counts of eligible changed segments for a specified encoding when available. At half a token equivalent per Unicode code point, with one event and D = 0, the following supplied examples show how much a fixed count conceals. Keep fractions until the end. These inputs illustrate differing densities and sizes, with no attribution proof.

| Added lines | Included characters | A | Conditional USD |
| ---: | ---: | ---: | ---: |
| 10,283 | 622,864 | 311,432 | 62.8264 |
| 11,488 | 906,452 | 453,226 | 91.1852 |
| 11,366 | 921,441 | 460,720.5 | 92.6841 |

The last comparison excludes an additional 64 lines of separate documentation. Rounding A first gives 460,721 and changes the exact result. Treating a mixed-format file as if every character were generated is a further assumption. A quarter-equivalent convention is another sensitivity. Neither factor is a guaranteed conversion for code, prose and structured data.

**2.3.** Equate the two models by setting 200A + 20D = 9,060,000N, or A + D/10 = 45,300N. An extra 10,000 removed equivalents reduce the break-even added amount by 1,000. Reverting an earlier addition can leave net growth zero while the gross model charges both changes. A copied payload, generated export or wholesale reformat can drive the size model above a plausible task cost. Select the size model for sensitivity to differing edit volume and the count model for sensitivity to package frequency. Neither identifies the cause of the work.

## 3. A controlled comparison across recorded history

**3.1.** Take only the [725 ID-days with both character sides complete](01-Observed-work-and-attribution.md#3-how-much-text-is-comparable). Include every represented role and attribute every ordinary event as a deliberately broad assumption. Use half a token equivalent per code point. At fixed Sol the size model gives

```text
(100 × 2,461,472,606 + 10 × 1,022,137,595 + 540,000 × 18,247)
  / 1,000,000 = USD 266,222.01655
```

The count fallback gives 18,247 × 9.60 = USD 175,171.20. The size result exceeds the count result on 176 ID-days, equals it on none and falls below it on 549. The larger total therefore comes from a minority of comparisons. The selection omits 400 ordinary events and all integrations. No extrapolation to these events follows.

**3.2.** The following subtotals make repricing reproducible. Dates use the recorded comparison calendar. The first column divides the full evidence universe. The amount columns use the strict ordinary subset only.

| UTC attribution slice | All recorded commits | Strict ID-days | Their ordinary events | Size USD at fixed Sol |
| --- | ---: | ---: | ---: | ---: |
| Before 2026 | 348 | 79 | 326 | 1,647.21231 |
| January 1–November 21, 2026 | 13,775 | 494 | 13,486 | 105,765.91539 |
| November 22–December 2 | 1,194 | 46 | 1,184 | 64,974.16035 |
| December 3–11 | 1,005 | 37 | 992 | 16,404.42848 |
| December 12–30 | 2,419 | 69 | 2,259 | 77,430.30002 |

**3.3.** Multiplying only the final slice by four gives USD 498,512.91661 for the size convention and USD 240,230.40 for the count convention. The positive multiplier preserves each day's ordering. Reducing the text factor from one half to one quarter gives USD 256,012.938305 at the same period prices, about 51.36% of the earlier size estimate. Overhead remains. All these amounts are scenarios, including application of later rates to earlier history.

**3.4.** Suppose one ordinary event dated December 12 is replaced by another at unchanged count. A valid graph comparison withdraws the old text amounts. Conditional on continued attribution N = 1, the count proxy stays USD 9.60 at fixed Sol. The size proxy now lacks inputs. Only if the replacement has proved eligible A = D = 0 does its fixed amount become USD 0.54, or USD 2.16 at flat Astra. Neither an unmeasured side nor an inapplicable side supplies that proof. A sector reassignment can later move the result between groups without repricing it.

## 4. What a valuation panel could report

**4.1.** A proposed report could separate cumulative activity from a fixed starting date, calendar months, Monday weeks, recent days, five-part composition, material purpose, ranked repositories and a mean per active ID-day. A current-year monthly view differs from the [actual dashboard calendar](../01-Observation/03-Closed-days-and-evidence-clocks.md#4-a-figure-has-a-separate-cutoff). Label partial periods and missing components. A cumulative subtotal remains partial until the earlier gap is resolved. An ordering of known amounts may differ from the true rank.

**4.2.** A sector-by-component matrix should recover the same selected total along either axis. For functional analysis distinguish implementation, tests, research, knowledge, documentation, specification, automation, configuration, data processing and residual work. Account explicitly for build, assets, unknowns and shared terms in any mapping. Do not assign arbitrary difficulty premiums by file type. Keep a supported direct-AI subset separate from all eligible changes. Overlapping groups require an [ID union](../05-Comparison-and-display/01-Profiles-and-comparable-populations.md#3-sector-project-and-cohort-are-different-relations).

**4.3.** Divide by eligible packages, operation occurrences, path-days, thousands of added lines, active ID-days or calendar days only with a positive known denominator and matched evidence. Two commits changing one path once each on the same day give two operations, one path-day and one active ID-day. A qualifying operation and a qualifying commit can define different active sets. With an unobserved day, calendar length is known but the full numerator may be missing. A gap cannot supply inactivity.

**4.4.** For a reproducible transformation comparison prefer a defined representation with conserved components. For the archive alone give measured quantities first and label conditional sensitivities separately. Better evidence about origins, text, metering or task acceptance can change which calculation is defensible. None belongs among the primary observations.
