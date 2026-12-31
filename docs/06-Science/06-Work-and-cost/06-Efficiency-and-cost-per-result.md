# Which efficiency gains transfer to a completed task?

Reducing output tokens by 22% and reducing their unit price by 20% can lower the output charge by 37.6%. The total cost may still rise if inputs or unsuccessful attempts grow. The denominator for cost per result is the number of results that satisfy the same quality test.

This reading compares selected reported evaluations available through December 30, 2026. They concern different tasks, instruments, settings and populations. None establishes a coefficient for converting Observatory commits into model usage.

1. Distinguish tokenizer, model, tools and task effects.
2. Check the denominator of a percentage.
3. Reconcile attempts and results.

## 1. What changed in each comparison?

**1.1.** Keep the experimental unit and intervention together. The following reported examples illustrate the limits of combining results. They are separate observations and have not been independently replicated for this portfolio.

| Comparison | Reported result | Limit on transfer |
| --- | --- | --- |
| GPT-4o tokenizer on one Russian example | 39 tokens became 23 for the same text | One string cannot set the conversion for code or a multilingual corpus. |
| o1 versus o1-preview | About 60% fewer reasoning tokens on average per request | Visible output and input have separate counts. |
| GPT-5 versus o3 at high effort on SWE-bench Verified | Score 69.1% to 74.9%, output down 22%, tool calls down 45% | Calls, output and accepted solutions have different units. |
| GPT-5.1 versus GPT-5 at medium effort | One npm answer went from about 250 to 50 tokens | Harder tasks can use more reasoning. |
| GPT-5.4 with tool search versus direct tool definitions | Total tokens down 47% at equal accuracy across 250 tasks with 36 servers | Tool exposure changed within the model. |
| GPT-5.5 versus 5.4 on three coding evaluations | Higher scores and fewer tokens on Terminal-Bench 2.0, SWE-Bench Pro and Expert-SWE | No common proportional reduction was established. |
| GPT-5.6 Sol with retained reasoning and compaction on ARC-AGI-3 | Score 13.3% to 38.3% with about one sixth of the output | A settings comparison cannot identify a model-price effect. |
| GPT-6 Astra versus 5.6 Sol on Terminal-Bench 4.0 | Score 37.3% to 57.9%, estimated cost per task down about 9% | Higher unit prices can coexist with lower task cost. |
| GPT-6.1 Sol versus 6 Sol on OSWorld 2.0 offline at maximum effort | Seven percentage points higher at less than half the task cost | Ordinary rates coincide. Quantity and mix still matter. |
| GPT-6.2 Astra versus 6 Astra on GDPval v2 | Score up 6.2 percentage points with 22% less output | The reported cost below one third belongs to a different test, Agents' Last Exam. |

**1.2.** Customer reports bring different evidence. In 30 Base44 conversations comparing 5.6 and 5.5, input fell 22% and output 23%. Qodo reported about one third the tokens per reviewed change with improved review F1. A Rogo finance example with 5.6 and programmatic calling reported 24% fewer output tokens at matched quality and a 28% speed gain. A Datadog report for 6.3 Astra described nearly half as many tokens against unspecified comparable models. An unnamed comparator cannot yield a 6.3-to-6.2 adjustment. Repetition of a customer result in another account does not supply a second sample.

## 2. Check the arithmetic and the units

**2.1.** Compare the output charge for the GDPval example at equal context tier. USD 40 versus 50 per million multiplied by 78% of prior output gives 0.80 × 0.78 = 0.624. The implied reduction of 37.6% applies to that component alone. If the original output cost USD 1 and input USD 1, raising input to USD 1.50 gives 0.624 + 1.50 = USD 2.124. Total cost in this hypothetical example rises 6.2%. That percentage is unrelated to the score gain.

**2.2.** Speed and duration are reciprocal for fixed work. If 28% faster means throughput multiplied by 1.28, duration falls by 1 − 1/1.28 ≈ 21.9%. A duration reduction of 28% would instead imply throughput rising about 38.9%. Without the denominator retain a reported speed change only.

**2.3.** If the whole price vector doubles as in the short GPT-5.4 to 5.5 comparison, halving all corresponding quantities preserves cost under the same band. A [fourfold price step](03-Request-pricing-and-effective-dates.md#4-one-price-index-or-two-different-questions) needs one quarter of the same weighted workload. A shift in cache treatment, output share or long-context eligibility can defeat this shortcut. Compare at fixed quantities for price effects and fixed prices for quantity effects.

## 3. Count all attempts for a matched task set

**3.1.** Keep the task population, allowed resources, quality criterion, measurement horizon and accounting boundary fixed. Reconcile request, turn and task records. Count attempts, retries and delegated calls once each, including failed attempts for the selected tasks. If a parent total already includes a child, do not add that child again. A later usage update can replace a provisional value. A missing turn is unresolved. Price each request's [disjoint charge classes](03-Request-pricing-and-effective-dates.md#2-count-each-token-once) and add separately metered tools, compute and other charges under their own terms.

**3.2.** Suppose three tasks meet the agreed test and a fourth fails. Charges of USD 1, 2 and 3 for the successes and USD 6 for the failed task give USD 12 / 3 = 4 per accepted result. Counting only successful attempts would give 2. Dividing by all four tasks would give 3 per attempted task. When no result passes, cost can be positive but cost per accepted result has no ordinary value.

**3.3.** Report task mix, successes, failures and missing meters alongside the ratio. A changing denominator can reflect different difficulty or selection. Estimates calibrated on a representative, permitted sample can support a bounded sensitivity with uncertainty. Without that bridge, preserve the [Git scenarios](04-Workload-scenarios-and-sensitivity.md) separately from actual consumption and expenses.
