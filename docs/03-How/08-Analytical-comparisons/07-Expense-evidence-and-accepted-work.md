# Which costs and outcomes have evidence?

A hypothetical reference cost, metered use, a funding instrument, an actual expense and the value of completed work are distinct answers. The candidate analyst stops at the strongest supported one.

1. Reconcile consumption and payment.
2. Count the cost of unsuccessful work too.
3. Test the claimed efficiency or value.

## 1. Identify the accounting question

**1.1.** `H-FUNDING-TEST` **FIXED.** Guard [W-FUNDING](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#4-claims-outside-the-price-comparison). Label a price under [H-PRICE-IDENTIFICATION](04-Request-prices-and-cache-classes.md#3-decide-whether-one-price-follows) as a hypothetical API amount. To report consumption require separately authorized final usage records covering the specified service times, payer scope, meters, charge classes, retries and separately metered tools and resources. Keep included use, purchased credits and additional charges separate. Require the actual contract, coverage, entitlement, adjustments and charge or settlement evidence for incurred expense. Never retrieve account data under an ordinary observation grant. With no adequate input withhold the accounting claim and retain the conditional calculation.

**Check.** At 50 input and 250 output credits per million, 45,000 ordinary input and 30,000 output yield 9.75 credits. At 200 and 1,000 they yield 39 credits. Neither is a dollar charge. An assumed subscription level would make a simple allocation possible only with a separately supported entitlement and allocation rule.

## 2. Establish the numerator and successes

**2.1.** `H-ACCEPTED-COST` **FIXED.** Realize [W-TASK-COST](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#4-claims-outside-the-price-comparison) only when [H-FUNDING-TEST](07-Expense-evidence-and-accepted-work.md#1-identify-the-accounting-question) supports the requested resource unit. Bind stable tasks, their attempted work, inclusion horizon, quality test and acceptance evidence. Link all attributable calls including failures, retries and delegated work once. Replace provisional records by their final records. Reconcile an inclusive parent with its children and any exclusive remainder. Use either the parent or the disjoint expansion. Resolve shared work by an explicit conserving allocation across the compared population.

Keep failure counts and missing meters. With unresolved overlap, inadequate horizon, unknown acceptance or incomplete costs withhold the exact result. Otherwise divide all attributable cost by the positive count passing the test. Give no ratio at zero successes. A mean among successful attempts alone has a different cost boundary.

**Check.** Three accepted tasks cost 1, 2 and 3. A failed task costs 6. The cost per accepted result is 4 and per attempted task 3. Counting successful costs alone gives 2. If the last task includes two child charges of 3, counting both levels would raise the first answer to 6.

## 3. Limit the interpretation

**3.1.** `H-EFFORT-TEST` **FIXED.** Guard [W-EFFORT-LIMIT](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#4-claims-outside-the-price-comparison). Require matched work, quality and observation windows for an efficiency claim. Separate changes in input, output, rate, resource use, throughput and duration. Use [H-DURATION-TEST](03-Attribution-outcomes-and-timing-evidence.md#3-distinguish-clocks-and-samples) for comparable intervals. For labor require attributed active person-time, handling of waiting and parallel work and the applicable rate. For asset value require independently justified benefits, time horizon and alternatives. A benchmark elsewhere needs a demonstrated transfer before it can modify this comparison. With only Git quantities preserve [H-WORK-SET](05-Git-evidence-and-reference-requests.md#1-establish-the-work-population) and any permitted scenarios. Withhold labor, productivity and value.

**Check.** Reducing output quantity 22% and its price 20% changes an output charge of 1 to 0.624. Raising input cost from 1 to 1.5 raises the total from 2 to 2.124. Working hours may have moved either way. A proxy based on cost alone could describe the resource mix but would require separate evidence to explain time.
