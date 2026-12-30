# OpenAI model prices and token efficiency, 2023–2026

**GitHub Observatory research** · 30 December 2026 · Selected public text API releases · Standard processing · USD per million tokens

**GPT-6.3 Astra kept GPT-6.2 Astra’s API prices while eligible plans gained roughly three times the included usage at Standard speed.** For 45,000 ordinary input and 30,000 output tokens, both cost USD 1.56, down from USD 1.95 on GPT-6 Astra. The same basket fell from USD 1.125 at GPT-5.6 Sol launch to USD 0.39 on GPT-6 Sol (−65.3%). OpenAI also cut prices within existing models, including an 80% reduction for o3. [D, H–N, Q]

This study follows provider announcements and API availability. The tables separate the price of a fixed token quantity, the tokens consumed to complete a task, and the allowance supplied by a subscription. They cover major general, coding and reasoning releases plus the Sol, Terra, Luna and Astra lines. The basket is a controlled comparison. Benchmark and customer results apply to the stated tests.

## Contents

1. **Price history** — look up rates, context capacity and the cost of a common workload.
2. **Billing changes** — account for cache reuse, long requests, speed and included usage.
3. **Efficiency evidence** — identify which token counts fell and what the tests measured.
4. **Cost per result** — separate price effects from changes in consumption.
5. **Evidence** — trace each series and evaluation to its source.

## 1. Standard text API prices by event

**1.1. Reading the grid.** Dates mark API releases or pricing events, independently of account rollout. Read each model or snapshot separately. The next row may introduce a different model that coexisted with it. Input means ordinary input. Read is the price for a cache hit. A dash means no separate read price is used for that event. Context is capacity per request, in tokens. K and M denote approximate thousands and millions. [R]

**1.2. Fixed basket.** Thirty short requests each use 1,500 ordinary input and 1,000 output tokens. This keeps the comparison within early context limits. The basket totals 45,000 input and 30,000 output with zero cache reads or writes and no tool charges. **Basket USD = 0.045 × Input + 0.030 × Output.** It measures price alone. For a spreadsheet with the columns below, use `=0.045*D2+0.030*F2` in H2.

### 1.3. From single-rate chat to separate reasoning and cache prices

| ID | API date | Model or change | Input | Read | Output | Context | Basket USD | Ref |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| T01 | 2023-03-01 | GPT-3.5 Turbo | 2.00 | — | 2.00 | 4K | 0.15 | A |
| T02 | 2023-03-14 | GPT-4 | 30.00 | — | 60.00 | 8,192 | 3.15 | B |
| T03 | 2023-06-13 | GPT-3.5 Turbo · input cut | 1.50 | — | 2.00 | 4K | 0.1275 | A |
| T04 | 2023-11-06 | GPT-3.5 Turbo · 1106 | 1.00 | — | 2.00 | 16K | 0.105 | B |
| T05 | 2023-11-06 | GPT-4 Turbo preview | 10.00 | — | 30.00 | 128K | 1.35 | B |
| T06 | 2024-02-01 | GPT-3.5 Turbo · 0125 | 0.50 | — | 1.50 | 16K | 0.0675 | A |
| T07 | 2024-05-13 | GPT-4o · May | 5.00 | — | 15.00 | 128K | 0.675 | C |
| T08 | 2024-08-06 | GPT-4o · August | 2.50 | — | 10.00 | 128K | 0.4125 | C |
| T09 | 2024-10-01 | GPT-4o · cache reads | 2.50 | 1.25 | 10.00 | 128K | 0.4125 | C |
| T10 | 2024-12-17 | o1 | 15.00 | 7.50 | 60.00 | 200K | 2.475 | D |
| T11 | 2025-04-14 | GPT-4.1 | 2.00 | 0.50 | 8.00 | 1,047,576 | 0.33 | E |
| T12 | 2025-04-16 | o3 | 10.00 | 2.50 | 40.00 | 200K | 1.65 | D |
| T13 | 2025-06-10 | o3 · price cut | 2.00 | 0.50 | 8.00 | 200K | 0.33 | D |
| T14 | 2025-08-07 | GPT-5 | 1.25 | 0.125 | 10.00 | 400K | 0.35625 | F |
| T15 | 2025-11-13 | GPT-5.1 | 1.25 | 0.125 | 10.00 | 400K | 0.35625 | F |
| T16 | 2025-12-11 | GPT-5.2 | 1.75 | 0.175 | 14.00 | 400K | 0.49875 | F |

### 1.4. The 2026 split into model families and performance levels

| ID | API date | Model or change | Input | Read | Output | Context | Basket USD | Ref |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| T17 | 2026-02-24 | GPT-5.3-Codex | 1.75 | 0.175 | 14.00 | 400K | 0.49875 | G |
| T18 | 2026-03-05 | GPT-5.4 | 2.50 | 0.25 | 15.00 | 1.05M | 0.5625 | G |
| T19 | 2026-04-24 | GPT-5.5 | 5.00 | 0.50 | 30.00 | 1.05M | 1.125 | G |
| T20 | 2026-07-09 | GPT-5.6 Sol | 5.00 | 0.50 | 30.00 | 1.05M | 1.125 | H |
| T21 | 2026-07-09 | GPT-5.6 Terra | 2.50 | 0.25 | 15.00 | 1.05M | 0.5625 | H |
| T22 | 2026-07-09 | GPT-5.6 Luna | 1.00 | 0.10 | 6.00 | 1.05M | 0.225 | H |
| T23 | 2026-07-30 | GPT-5.6 Terra · cut | 2.00 | 0.20 | 12.00 | 1.05M | 0.45 | H |
| T24 | 2026-07-30 | GPT-5.6 Luna · cut | 0.20 | 0.02 | 1.20 | 1.05M | 0.045 | H |
| T25 | 2026-08-21 | GPT-5.6 Sol · promotion | 4.00 | 0.40 | 20.00 | 1.05M | 0.78 | I |
| T26 | 2026-09-03 | GPT-6 Astra | 10.00 | 1.00 | 50.00 | 1.05M | 1.95 | J |
| T27 | 2026-09-22 | GPT-6 Sol | 2.00 | 0.20 | 10.00 | 1.05M | 0.39 | K |
| T28 | 2026-09-22 | GPT-6 Luna | 0.10 | 0.01 | 0.50 | 1.05M | 0.0195 | K |
| T29 | 2026-09-29 | GPT-6.1 Sol | 2.00 | 0.10 | 10.00 | 1.05M | 0.39 | L |
| T30 | 2026-10-26 | GPT-6.1 Terra | 1.00 | 0.05 | 5.00 | 1.05M | 0.195 | L |
| T31 | 2026-11-17 | GPT-6.2 Sol | 2.00 | 0.10 | 10.00 | 1.05M | 0.39 | M |
| T32 | 2026-11-17 | GPT-6.2 Astra | 8.00 | 0.40 | 40.00 | 1.05M | 1.56 | M |
| T33 | 2026-11-30\* | GPT-5.6 Sol · restored | 5.00 | 0.50 | 30.00 | 1.05M | 1.125 | I |
| T34 | 2026-12-11 | GPT-6.3 Astra | 8.00 | 0.40 | 40.00 | 1.05M | 1.56 | N |

\* **T33 is a reported boundary.** The 21 August offer guaranteed promotional pricing at least through 21 November. A subsequent pricing notice named 30 November, and a developer reported the return to list rates starting that day. The December model card confirms the restored amounts. For an exact invoice near the cutover, use billing records. [I]

**1.5. Sol, Terra and Luna price changes.** The July cuts on the same GPT-5.6 models were 20% for Terra and 80% for Luna. The August Sol promotion cut input by 20% and output by 33.3%, worth **30.7%** on the basket. GPT-6 Sol then halved the basket cost relative to that promotion. Its input and output rates held through 6.2. Sol 6.1 halved the cache-read rate. [H–M]

## 2. Changes to token accounting and available usage

### 2.1. API billing rules

| ID | Date | Change and calculation consequence |
| --- | --- | --- |
| B1 | 2024-10-01 | GPT-4o cache hits cost 50% of ordinary input. GPT-4.1 lowered that share to 25%, GPT-5 to 10% and GPT-6.1 Sol to 5%. Each fraction is model-specific. [C, E, F, L] |
| B2 | 2025-11-13 | GPT-5.1 offered extended caching up to 24 hours with no extra write or storage fee. [F] |
| B3 | 2026-03-05 | GPT-5.4 expanded the main GPT-5 window from 400K to 1.05M. Above **272,000 input tokens**, its long rates multiply input by 2 and output by 1.5 across the full priced session. GPT-4.1 had offered a million-token window without that premium. [E, G] |
| B4 | 2026-07-09 and 2026-10-20 | GPT-5.6 introduced separate cache writes at 1.25× ordinary input for 30 minutes. October added 12-hour writes at 2.5× for eligible requests. Each token receives exactly one input rate. [H, P, R] |
| B5 | 2026-07-30 and 2026-11-17 | Fast replaced Priority. For GPT-6.2 Sol and Astra, Fast costs 2× Standard and December Ultrafast costs 3×. Eligible background completion windows introduced in November discount Standard by 30% for two hours or 40% for eight. These are separate service choices. [P, R] |
| B6 | 2026-12-11 | GPT-6.3 Astra retained Standard and Fast, with no Ultrafast option. OpenAI reported a 25% increase in serving speed for both modes. [N] |

For the GPT-6 models listed here, use long pricing only when **one request** exceeds 272,000 total input tokens, including cache hits and writes. Double all three types of input prices and multiply output by 1.5 for the entire request. At 272,000 exactly, use short rates. Daily totals cannot identify the long-context share. [J–N, P]

**Capacity and actual usage.** The maximum API output increased from 16,384 tokens on the later GPT-4o to 32,768 on GPT-4.1. The listed GPT-5 and GPT-6 models allow up to 128,000 output tokens. GPT-6.3 Astra permits up to 922,000 input within a 1,050,000-token window. Reasoning consumes part of output. ChatGPT and Codex can expose different limits, for example a default 500,000-token context on GPT-6.1 Sol. [C, E–N, P, Q]

### 2.2. Included usage and purchased credits

| ID | Announcement | What changed for a fixed plan |
| --- | --- | --- |
| U1 | 2026-07-30 | Lower Terra and Luna rates also affected how paid Codex and ChatGPT Work usage was counted. [H] |
| U2 | 2026-08-21 | The GPT-5.6 Sol promotion covered API charges and eligible purchased credits. Included Plus, Pro and Business usage stayed level. [I] |
| U3 | 2026-10-29 | Work and Codex allowances doubled on Pro 100 and Pro 500. Only Pro 200 accounts on the lower allowance doubled. Accounts already on the higher allowance kept it. [Q] |
| U4 | 2026-12-11 | At Standard speed, GPT-6.3 Astra provides about **3×** the included usage of 6.2 Astra on Plus, Pro and eligible Business seats. Purchased credit rates stayed equal. [N, Q] |
| U5 | 2026-12-14 | Combined Chat and Work began rolling out. On accounts with shared usage, ChatGPT and Codex draw from one allowance. Instant text remains unlimited under that announcement. [Q] |

The 30 December Plus, Pro and Business card quotes **50 / 2.5 / 250** credits per million ordinary input / cached input / output tokens for GPT-6.2 Sol and **200 / 10 / 1,000** for both GPT-6.2 and 6.3 Astra at Standard speed. The basket costs **9.75** and **39** purchased credits respectively. Codex has no separate cache-write charge. The allowance multiplier in U4 gives no fixed count of tokens or completed tasks. [Q]

## 3. What the published efficiency tests measured

Each row names its comparison and unit. OpenAI evaluations and customer reports have different coverage. Percentages from different rows cannot be chained into a time series of total usage.

| ID | Comparison and test | Result and scope | Ref |
| --- | --- | --- | --- |
| E1 | GPT-4o tokenizer, one Russian example | Identical text went from 39 tokens to 23, a 41% reduction. Other texts and languages have different ratios. | C |
| E2 | o1 vs o1-preview | OpenAI reported 60% fewer **reasoning tokens** on average for a given request. Visible output and input have separate counts. | D |
| E3 | GPT-5 vs o3 at high effort, SWE-bench Verified | **22% fewer output tokens** and 45% fewer tool calls. Score rose from 69.1% to 74.9%. | F |
| E4 | GPT-5.1 vs GPT-5, medium effort | One simple npm question fell from about 250 to 50 tokens. Harder tasks can use more reasoning. | F |
| E5 | GPT-5.4 with tool search vs direct tool definitions | **47% fewer total tokens** at equal accuracy on 250 MCP Atlas tasks with 36 servers. Only the tool configuration changed. | G |
| E6 | GPT-5.5 vs GPT-5.4 | OpenAI reported fewer tokens with higher scores on Terminal-Bench 2.0, SWE-Bench Pro and Expert-SWE. No common percentage was specified. | G |
| E7 | GPT-5.6 vs GPT-5.5, Base44 | Across 30 app-building conversations, input fell 22% and output 23%. This is a customer sample. | H |
| E8a | GPT-5.6 vs GPT-5.5, Qodo | About one-third as many tokens per pull request with improved review F1 in customer evaluations. | H |
| E8b | GPT-5.6, Rogo financial analysis | Programmatic tool calling matched quality on the reported finance test with 24% fewer output tokens and 28% less time. Customer result. | H |
| E9 | GPT-5.6 Sol with retained reasoning and compaction, public ARC-AGI-3 | About one-sixth as many **output tokens**. Score rose from 13.3% to 38.3% on the same model. | H |
| E10 | GPT-6 Astra vs GPT-5.6 Sol, Terminal-Bench 4.0 | Score rose from 37.3% to 57.9% while estimated API cost per task fell about 9%, despite higher unit prices. | J |
| E11 | GPT-6.1 Sol vs GPT-6 Sol, OSWorld 2.0 offline at maximum effort | Seven percentage points higher at less than half the task cost. The ordinary input and output prices were identical. | L |
| E12 | GPT-6.2 Astra vs GPT-6 Astra, OpenAI GDPval v2 | **22% fewer output tokens** and 6.2 percentage points higher. On a separate test, Agents’ Last Exam, task cost fell below one-third. | M |
| E13 | GPT-6.3 Astra, Datadog report | Nearly half as many tokens against unspecified comparable frontier models. The report supplies no direct 6.3-to-6.2 coefficient. | N |

## 4. Separating prices, consumption and completed work

**4.1. Price and volume multiply.** On GDPval v2 (E12), the output price fell from USD 50 to USD 40 per million and output volume fell 22%. At the same context tier the output charge becomes `0.80 × 0.78 = 0.624` of the original, down **37.6%**. Computing the total bill also requires the input mix and tool usage.

**4.2. Cache savings depend on the workload.** Replace 36,000 of the basket's 45,000 ordinary input tokens with cache hits, leaving output unchanged and excluding writes. The charge falls from **USD 0.3252** on GPT-6 Sol to **USD 0.3216** on GPT-6.1 Sol. Halving the read price saves only **1.1%** of this output-heavy basket. [K, L]

**4.3. Break-even test.** GPT-5.5 doubled GPT-5.4's three Standard token rates. At a fixed mix and context tier, consuming half as many tokens gives equal charges. For GPT-6.3 Astra versus GPT-6.2 Sol, every corresponding Standard text rate is four times higher. Matching cost requires one-quarter of the same weighted token workload. The 3× allowance in U4 compares consecutive Astra releases.

**4.4. Observatory calculation.** For each model call, split input into ordinary tokens `U`, cache reads `H`, and writes `W30` and `W12`. Let `Y` include all output, counting reasoning once. Use applicable USD rates per million after context and service selection. [P]

```text
USD = (U*pInput + H*pRead + W30*p30 + W12*p12 + Y*pOutput) / 1000000
```

Sum across attempts and subagents, then add separately priced tools. Divide by the number of accepted results under one quality criterion, retaining failed attempts in the numerator. For price comparisons, hold quantities fixed. For efficiency comparisons, hold prices and the task set fixed. Git changes alone cannot recover actual token use. Until matched traces exist, keep efficiency factors as named scenarios outside the baseline.

## 5. External evidence

| ID | Claim and supporting publication |
| --- | --- |
| A | GPT-3.5 Turbo's [March release](https://community.openai.com/t/introducing-chatgpt-and-whisper-apis/80485), [original flat rate](https://openai.com/index/introducing-chatgpt-and-whisper-apis/), [June input cut](https://openai.com/index/function-calling-and-other-api-updates/) and [0125 rates](https://openai.com/index/new-embedding-models-and-api-updates/) establish the early price steps. The [model card](https://developers.openai.com/api/docs/models/gpt-3.5-turbo) gives the later window. |
| B | [GPT-4 launch](https://openai.com/index/gpt-4-research/) and [DevDay](https://openai.com/index/new-models-and-developer-products-announced-at-devday/) give the 8K, 16K and 128K options and prices originally quoted per thousand. |
| C | The [May API announcement](https://community.openai.com/t/announcing-gpt-4o-in-the-api/744700), [August snapshot](https://openai.com/index/introducing-structured-outputs-in-the-api/) and [October cache schedule](https://openai.com/index/api-prompt-caching/) give the GPT-4o prices. [Language examples](https://openai.com/index/hello-gpt-4o/) and the [model card](https://developers.openai.com/api/docs/models/gpt-4o) support E1 and the later output cap. |
| D | The [o1 launch](https://openai.com/index/o1-and-new-tools-for-developers/) reports the reasoning reduction. [Ars Technica](https://arstechnica.com/ai/2025/04/openai-releases-new-simulated-reasoning-models-with-full-tool-access/) records the April o3 rates and [OpenAI’s June notice](https://community.openai.com/t/o3-is-80-cheaper-and-introducing-o3-pro/1284925) confirms the 80% cut. [o1](https://developers.openai.com/api/docs/models/o1) and [o3](https://developers.openai.com/api/docs/models/o3) cards give limits and subsequent rates. |
| E | [GPT-4.1 pricing](https://openai.com/index/gpt-4-1/) gives the cache discount and flat long-context treatment. Its [model card](https://developers.openai.com/api/docs/models/gpt-4.1) gives capacity. |
| F | [GPT-5 coding tests](https://openai.com/index/introducing-gpt-5-for-developers/) and [GPT-5.1 adaptive reasoning](https://openai.com/index/gpt-5-1-for-developers/) support E3–E4. The [GPT-5.2 release](https://openai.com/index/introducing-gpt-5-2/) and [5](https://developers.openai.com/api/docs/models/gpt-5), [5.1](https://developers.openai.com/api/docs/models/gpt-5.1) and [5.2](https://developers.openai.com/api/docs/models/gpt-5.2) cards supply the price and capacity sequence. |
| G | The [5.3-Codex](https://developers.openai.com/api/docs/models/gpt-5.3-codex), [5.4](https://developers.openai.com/api/docs/models/gpt-5.4) and [5.5](https://developers.openai.com/api/docs/models/gpt-5.5) cards supply rates and limits. [Tool search](https://openai.com/index/introducing-gpt-5-4/) and [coding evaluations](https://openai.com/index/introducing-gpt-5-5/) document E5–E6. |
| H | [GPT-5.6 launch](https://openai.com/index/gpt-5-6/) gives initial prices and Base44, Qodo and Rogo reports. The [July cuts](https://openai.com/index/advancing-the-price-performance-frontier-with-gpt-5-6/) and [ARC-AGI-3 experiment](https://openai.com/index/how-two-settings-tripled-our-arc-agi-3-scores/) establish the repricing and same-model comparison. [Terra](https://developers.openai.com/api/docs/models/gpt-5.6-terra) and [Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna) cards confirm the revised prices. |
| I | The [August announcement and November follow-up](https://community.openai.com/t/20-price-reduction-for-gpt-5-6-sol-api-codex-credits-and-chatgpt-work/1391726) distinguish API and credit discounts from included usage. The [API pricing page](https://developers.openai.com/api/docs/pricing?context-length=long) carried the 30 November end date during the promotion. Its contents change over time. The [Sol card](https://developers.openai.com/api/docs/models/gpt-5.6-sol) gives the restored rates. |
| J | [GPT-6 Astra launch](https://openai.com/index/gpt-6-astra-next-generation-work/) reports the Terminal-Bench comparison. The [API card](https://developers.openai.com/api/docs/models/gpt-6-astra) gives prices and the long-request rule. |
| K | [GPT-6 Sol and Luna launch](https://openai.com/index/introducing-gpt-6-sol-and-luna/) compares prices with GPT-5.6. [Sol](https://developers.openai.com/api/docs/models/gpt-6-sol) and [Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) cards specify cached input and limits. |
| L | The GPT-6.1 [Sol release](https://openai.com/index/introducing-gpt-6-1-sol/) reports the cache cut and OSWorld comparison. The [Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol) and [Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) cards give exact rates and limits. |
| M | [GPT-6.2 launch](https://openai.com/index/introducing-gpt-6-2-astra-sol/) supplies GDPval v2, Agents’ Last Exam and price changes. [Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) and [Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra) cards specify context and service prices. |
| N | [GPT-6.3 Astra launch](https://openai.com/index/introducing-gpt-6-3-astra/) gives price continuity, speed, included usage and Datadog’s comparison. The [model card](https://developers.openai.com/api/docs/models/gpt-6.3-astra) sets rate and capacity limits. |
| P | [API pricing](https://developers.openai.com/api/docs/pricing), [prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) and [agent usage accounting](https://developers.openai.com/api/docs/guides/agents-api/observability) define rate selection, mutually exclusive input categories and reasoning treatment. |
| Q | [ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes) date the October and December allowance changes. [Agentic tools in ChatGPT](https://help.openai.com/en/articles/20001275-agentic-tools-in-chatgpt) specifies eligible accounts and the 3× comparison. The [credit rate card](https://help.openai.com/en/articles/12642688-chatgpt-rate-card-for-plus-pro-and-business) lists rates and the Codex write exemption. |
| R | The [API changelog](https://developers.openai.com/api/docs/changelog) dates API availability, o3 repricing, the GPT-5.6 promotion, cache lifetimes and processing options. |
