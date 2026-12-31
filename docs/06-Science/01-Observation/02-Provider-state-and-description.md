# Which state does a repository label describe?

A repository can appear in a day's population, have an older description, report a new push and lack a measured language distribution. Each statement can be true at once. A label helps find a repository. It carries no guarantee about the age of its measurements.

The distinctions below apply to the Observatory's 31 December 2026 edition. The clock conflict and counter examples use invented inputs. The dated comparisons concern the archive through 30 December.

1. Find the description that fits the question.
2. Resolve a rename and a tie in observation time.
3. Separate the four provider counters from the push instant.
4. Interpret provider language bytes and absent labels.

## 1. Three ways to name a repository

**1.1.** Resolve the [repository ID and observer](01-Owner-discovery-and-membership.md) first. Use the calendar label for the name attached to that day. For the descriptive state known by a reporting day, select the last dated change on or before that day for the ID. For present navigation use the latest catalog entry of the chosen edition. Applying that entry to every earlier day can project a rename, new visibility or a revised description into the past.

**1.2.** A descriptive vector comprises qualified name, description, creation instant, visibility, archive flag and fork flag. A change record dates an observed difference. The precise instant at which the owner made the change can fall between observations. A stable vector can retain the original clock across many later contacts. Its continued presence says little about a later scan. An archived proxy clock is weaker evidence than a source receipt.

**1.3.** Of 3,286 positive repository-days in 100 completed scans, 23 early positives have no previous or same-day descriptive change to select. Their calendar evidence remains usable. One repository has eight positive dates under one name and 34 under the next, starting 26 November. For 37 of the final 39 IDs the last membership is later than the final change. Three IDs first appear on reporting dates earlier than the UTC date of their recorded creation. A later acquisition assigned to an earlier reporting day permits this. It cannot demonstrate ownership at midnight, an earlier creation instant or the existence of a daily audience bucket.

## 2. Equal timestamps can conceal an ordering problem

**2.1.** A new descriptive record requires verified identity and visibility, an interpretable creation instant and both flags. The latest view can take a changed vector with a timestamp equal to the existing one. Replacing a different live entry for the same reporting date in history requires a strictly later live observation. A proxy history point has separate protection. An unchanged catalog vector keeps its clock. These rules answer different local questions. Applied in succession, they can disagree.

**2.2.** Consider ID 11 on a single reporting day, with live responses recorded in UTC seconds. Let a and b denote two labels. The following are possible outcomes of local update rules.

| Input | Latest catalog | Dated history | Explanation |
| --- | --- | --- | --- |
| a at second 10 | a at 10 | a at 10 | First observation |
| b at second 10 | b at 10 | a at 10 | Equality qualifies only for the catalog replacement |
| b at second 11 | b at 10 | b at 11 | The catalog value is unchanged. History now has a later witness. |
| Replay a at second 10 | a at 10 | b at 11 | The two guards still see different prior clocks |

**2.3.** Sorting labels would pick a deterministic winner without establishing recency. A common ordered observation or a trustworthy sequence could settle the conflict. Until then, restrict conclusions about the winning description. In four saved archive editions with both views, all shared terminal vectors agreed across 35, 36, 37 and 39 IDs respectively. In each edition 35 clocks differed. That finding limits the claim to a possible inconsistency. It gives no measured incidence of a conflicting public rename.

## 3. Provider counters and a reported push

**3.1.** Select the observed family for one ID and day before reading a component. An accepted complete counter family describes four nonnegative integers from a compatible snapshot. A malformed supplied value can reject a response. An omitted value can leave partial evidence. In the compact representation a complete control permits the specified omitted counter zeros. An incomplete control cannot turn an absent counter into zero.

| Field | Unit | What remains unknown |
| --- | --- | --- |
| `github_repository_size_kb` | Provider-reported kilobytes | Exact stored blob bytes, payload bytes and edited bytes |
| `stars` | Reported stargazer count | Individual gains, removals or continued use |
| `forks` | Reported fork count | Whether this repository is itself a fork, and activity in other copies |
| `subscribers` | Reported subscriber count | Reading activity and the identities behind the count |
| `github_pushed_at` | UTC instant in a separate family | A commit count, the times of all pushes or a historical default head |

**3.2.** For the same reporting day, an incomplete counter vector can gain observations if the new response preserves every recorded value and supplies more counters. Suppose only 7 stars are known. A response with 7 stars and 2 forks improves coverage. One with 8 stars and 2 forks cannot fill the same vector this way. Taking the old 7 and the new 2 could fabricate a snapshot that never occurred. A complete family is protected. A changed value may still be true at a different observation. A consumer seeking every change would need a separate time series of acquisitions.

**3.3.** A push instant can be admitted independently if missing and no later than its receipt. A malformed or future push time yields no new push measurement. A successful counter update and a successful push update need not coincide. Reading a last-known push also requires distinguishing the instant reported by the provider from the clock that supports it. In 30 two-day gaps following 30 November confirmations, both carried values agreed while the second returned acquisition clock was earlier. The reader had fallen back to a stored block rather than the intervening confirmation. An age calculation needs the intended [kind of clock](03-Closed-days-and-evidence-clocks.md).

**3.4.** For comparable stocks, subtraction gives net change. A count of 7 followed by 7 fits no turnover as well as a gain and a loss. Summing successive stocks double counts continued state. Historical Git alone cannot decide which trajectory the provider observed.

## 4. A language map has a specific kind of completeness

**4.1.** `github_language_bytes` is a provider language label and a reported byte quantity for a repository snapshot. The admitted dictionary has valid labels and nonnegative integer values. Identity is checked again after retrieval. The count in `coverage.github_languages` measures distinct admitted items. A complete family short-circuits another acquisition for that day. A metadata problem can coexist with usable language evidence when identity is still established. An identity failure can affect both.

**4.2.** A complete empty dictionary supports zero bytes for any particular language within this provider classification. Missing or failed retrieval cannot. A last-known empty map answers a weaker question about an earlier measurement. This scope is exhaustive for the returned language composition. A truncated popularity ranking, by contrast, cannot give an omitted item a value.

**4.3.** In a complete map with 600 bytes of one language and 400 of another, the first share is 600 / 1,000 = 60%. For the empty map the total is zero and the share is undefined. For several repositories combine like measured bytes before dividing if the question concerns all their bytes. Equal weighting of repository shares answers a different question and needs a rule for empty maps.

**4.4.** The provider can filter content and lag a selected Git tree. Its bytes, a local classification of tracked paths and a classification of changed text answer distinct questions. A tree can contain documentation or generated material outside the reported languages. A changed mapping can change a local breakdown without a new observation. Reproducing the provider's historical map requires the provider evidence for that time or a demonstrated equivalent model with the same inputs and version.
