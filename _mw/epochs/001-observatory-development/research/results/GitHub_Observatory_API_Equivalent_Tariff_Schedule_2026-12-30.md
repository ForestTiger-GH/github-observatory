# GitHub Observatory · API-equivalent tariff schedule through December 2026

**Valuation date** 2026-12-30 · **Basis** UTC committer day · Standard API text prices · USD per million tokens

**The maximum agreed non-Astra tariff applies to Plus through 21 November and Pro USD 200 from 22 November through 2 December. GPT-6.2 Sol Max applies on 3–11 December 2026 inclusive. GPT-6.3 Astra Max applies from 12 December onward.** For identical token counts, cache treatment and context length, the 12 December switch multiplies the reference cost by **4** (+300%). Sol 6.1 and Sol 6.2 have identical Standard rates. [1–3]

This research note records the owner's model dates and supplies a calculation convention for Git-visible work. Git alone cannot establish actual token usage, routing or subscription charges.

## Contents

1. **Effective dates** — select the model for each UTC day.
2. **Token prices** — select the rates for each reference request.
3. **Calculation** — price tokens, apply the Excel shortcut or run the Git stress scenario.
4. **Price effect** — compare the same work across the switch.
5. **Sources** — verify the public rates and accounting rules.

## 1. Effective dates for portfolio valuation

| ID | First UTC day | Last UTC day, inclusive | Plan | Valuation basis |
| --- | --- | --- | --- | --- |
| TP-01 | Start of covered history | 2026-11-21 | Plus | Highest agreed eligible Plus tariff excluding Astra |
| TP-02 | 2026-11-22 | 2026-12-02 | Pro USD 200 | Highest agreed eligible Pro tariff excluding Astra |
| TP-02/S62 | 2026-12-03 | 2026-12-11 | Pro USD 200 | GPT-6.2 Sol Max, owner-confirmed |
| TP-02/A63 | 2026-12-12 | Open | Pro USD 200 | GPT-6.3 Astra Max, owner-confirmed |

**1.1.** The TP-02 subscription period continues across both December model changes. The model-specific rows take precedence on their dates. The Astra exclusion applies through 11 December inclusive. Keep TP-02/A63 until the next recorded change.

**1.2.** For TP-01 and TP-02 through 2 December, retain **GPT-6 Sol High for Chat** and **GPT-6.1 Sol Max for Work** as the valuation references. Both have the same ordinary input and output rates. Thus the plan change on 22 November leaves the zero-cache calculation unchanged. If cache reads are known but the surface is unknown, use the higher Chat cache-read rate for the maximum-price scenario only. [3]

## 2. Standard API rates per million text tokens

| Rate ID | API model | Total input | Ordinary | Cache read | Write 30 min | Write 12 h | Output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C-S | `gpt-6-sol` | ≤272000 | 2.00 | 0.20 | 2.50 | 5.00 | 10.00 |
| C-L | `gpt-6-sol` | >272000 | 4.00 | 0.40 | 5.00 | 10.00 | 15.00 |
| S-S | `gpt-6.1-sol` / `gpt-6.2-sol` | ≤272000 | 2.00 | 0.10 | 2.50 | 5.00 | 10.00 |
| S-L | `gpt-6.1-sol` / `gpt-6.2-sol` | >272000 | 4.00 | 0.20 | 5.00 | 10.00 | 15.00 |
| A-S | `gpt-6.3-astra` | ≤272000 | 8.00 | 0.40 | 10.00 | 20.00 | 40.00 |
| A-L | `gpt-6.3-astra` | >272000 | 16.00 | 0.80 | 20.00 | 40.00 | 60.00 |

**2.1.** Select the row using **all input tokens in one request**. Above 272,000, apply long rates to the entire request, including output. Price requests individually before summing by day. If only daily totals exist, report short and long scenarios separately. [1–3]

**2.2.** Max denotes reasoning effort and can affect output volume. This schedule uses Standard processing with no effort multiplier. Fast and Ultrafast are separate speed options. Tool fees and non-text charges are excluded. [1, 2, 4]

## 3. Calculation from tokens or Git activity

**3.1. Token counts.** Let `I` be total input, `H` cache reads, `W30` and `W12` cache writes by retention, and `Y` total output including reasoning once. Each input token has one price. Use the five price columns in order. [4, 5]

```text
U = I - H - W30 - W12
USD = (U*pOrdinary + H*pRead + W30*p30 + W12*p12 + Y*pOutput) / 1000000
```

All counts must be nonnegative, including `U`. Allocate tokens once across production, revision, context, structure and organization. Round only the final sum.

**3.2. Excel shortcut for all four periods.** One request per row, with UTC date in A2, total input in B2 and total output in C2. Assume zero cache reads and writes explicitly. All Sol periods share the same no-cache formula. The only change in this calculation is the fourfold price step on 12 December. Use English Excel syntax and restrict dates to covered history. [1–3]

```excel
=IF(OR(COUNT(A2:C2)<>3,A2<=0,MIN(B2:C2)<0,B2>922000,C2>128000),NA(),IF(A2<DATE(2026,12,12),1,4)*IF(B2<=272000,2*B2+10*C2,4*B2+15*C2)/1000000)
```

**3.3. Optional Git stress scenario.** For eligible added and deleted text tokens `A` and `D` and attributed commit count `N`, assume `I = 20A + 5D + 60000N` and `Y = 8A + 20000N`. Applying flat long rates with zero caching gives **Sol USD = 0.00020A + 0.00002D + 0.54N** and **Astra USD = 4 × Sol USD**. Split at the transition before summing. This separate high-workload estimate cannot bound actual usage. Never add it to reference cost.

## 4. Isolating the price effect

One illustrative request contains 45,000 ordinary input and 30,000 output tokens. The input comprises 8,000 revision, 32,000 context and 5,000 organization tokens. Output comprises 28,000 production and 2,000 structure tokens.

| UTC day | Rate ID | Input USD | Output USD | Period prices (PV-01) | Fixed Sol prices (PV-02) |
| --- | --- | ---: | ---: | ---: | ---: |
| 2026-12-11 | S-S | 0.09 | 0.30 | 0.39 | 0.39 |
| 2026-12-12 | A-S | 0.36 | 1.20 | 1.56 | 0.39 |

**4.1.** The same request costs USD 0.39 on 21 and 22 November and on 2 and 3 December. The entire USD 1.17 increase on 12 December comes from pricing. For 3–29 December, one such request per day gives **USD 31.59** at period prices (9 Sol days and 18 Astra days) versus **USD 10.53** at fixed Sol prices. This is an equal-work illustration through the last closed UTC day.

**4.2.** For any mix of the two December profiles starting on 3 December, take the Sol subtotal plus **one quarter of the Astra subtotal** to obtain PV-02. Apply this conversion only to the Standard text charges above. Use PV-02 to compare reference work volume and PV-01 to value the work at each period's rates.

## 5. External sources

1. [OpenAI · GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) gives the Sol rates, long-context multipliers, speed options and request limits.
2. [OpenAI · GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) lists both Astra price rows, fixed Max effort, speed support and request limits.
3. [GPT-6 Sol](https://developers.openai.com/api/docs/models/gpt-6-sol) and [GPT-6.1 Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol) establish the shared ordinary rates and different cache-read prices for the earlier proxies.
4. [OpenAI · Observability and usage](https://developers.openai.com/api/docs/guides/agents-api/observability) includes cached reads in total input and reasoning in total output.
5. [OpenAI · Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) separates ordinary input, reads and writes and specifies both write lifetimes.
