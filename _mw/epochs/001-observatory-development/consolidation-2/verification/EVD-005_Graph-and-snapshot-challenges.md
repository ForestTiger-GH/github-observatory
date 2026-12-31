# Reachability, time and membership challenges

S, H and the source keys resolve in SRC-001. This is author evidence for the current comparison in RSL-006. It compares old observations, the H archive, two graph algorithms, an elementary traversal and isolated transition functions. No source repository, service, workflow, collection job, reconstruction job or publication was invoked. All Git objects used for experimentation were created in temporary local stores without remotes. The Python and Git environment is the one in EVD-001.

## Stored records

At S parse repositories.csv, the repository-status table under _collection and all 28 sets of repository.csv, activity.csv and languages.csv as quoted CSV from Git. Choose the maximum reporting date per repository for stock. Compare by stable ID and date. Count populated activity dates within each ID separately.

- All 28 last file-count statuses are exact with counts from 2 through 1,966. There are 466 activity rows from 2021-03-05 through 2026-09-29, one to 104 rows per ID. The latest status is full closed-day history for all 28. No unknown changed-file contribution is reported. The retained files cannot demonstrate the completeness of the original pages.
- Latest reachable counts sum to 6,550. The included activity counts sum to 6,272. The differences are zero for 22 IDs, 55 for two and 17, 30, 44 and 77 for one each. These nonnegative differences are consistent with the cutoff. The snapshot and history queries did not use a shared immutable pin. The exact cause of the 278 difference is unproved.
- Of 213 repository snapshot rows, 82 have no language row for that day and ID. All 82 have an ok language status. This supports a successful empty representation under the old writer. A missing row on its own does not.

At H expand all 581 calendar partitions. Group direct census controls by date and ID. For each, reconcile the two channel counts with the control, inspect non-material operation controls and compare their basis with the channel proof. Check the separate legacy counts on the keys where they exist and join direct census dates against the flow ranges in EVD-001. Inspect physical dated state blocks across all 896 files separately from confirmations and ranges.

| H result | Scope |
| --- | --- |
| 2,197 direct census ID-days, all complete, 862 positive | Excludes dates with range evidence alone |
| 18,647 ordinary commits in 858 positive channels, 94 merges in 52 | 18,741 repository-relative commit occurrences. A shared commit across repositories would count per ID |
| 4,394 nonempty channel proofs | Each has a matching basis on the complete overall operation control. No completeness conclusion about text, bytes or granular details follows |
| 709 legacy count keys, all also direct, 14,684 commits on each side | Zero count disagreements. The archive comparison does not expose member identity |
| 24 direct ID-days also covered by a flow range | All 24 direct results are zero. Precedence with a later nonzero result needs a counterexample |
| 958 refresh controls | Verification ranges cannot by themselves supply missing counts |
| 184 observed language blocks | 23 complete with zero items and 161 complete with positive cardinality |
| 211 observed and 682 reconstructed explicit tree controls | All complete and positive in entry count. Tree entries include more than blob paths |

For one read-only example in H, visit dates in daily.list_days order, then expanded ID rows in read order and the metric channels in declared order. Take the first positive channel before Dec 1 with matching complete operations and a census stamp before Dec 10. Of 757 eligible channels, the first gives 3 commits. The ordinary query reports direct verification dated Dec 7. A watermark of Dec 12 00:00 UTC keeps the three and exposes Dec 31 verification. A watermark of Jan 1 2027 refuses the answer. The later clock belongs to reconciliation. The original acquisition is not moved to Dec 31. This is one query example, not a population-wide watermark test.

## Independent calculation and isolated fixtures

Run the 11 local tests in tests/test_history.py alone. They passed, including the mock transport and local Git cases. The additional 5,198 assertions below used local Python functions with neutral inputs. Counts describe the checks, not independent samples. The test corpus is specified here by its construction.

1. **14 historical and source checks.** Extract just get_canonical_head_and_total, get_canonical_file_count and aggregate_commits from S scripts/observatory.py. Supply missing repository, absent default with isEmpty false, and absent default with isEmpty true. S returns head absent, count zero and exact empty for all three. H rejects the first two and accepts the last. For a synthetic 2026-01-02T00:15:00+03:00 commit with missing provider file amount, S places it on Jan 2 and increments the unknown count, H uses Jan 1 UTC. This tests differing parser assumptions. No non-UTC provider example is claimed. A two-parent GraphQL node exposes only its first parent. Include the first and omit the other in a simulated two-node total and H accepts the page set. Omit the named first parent and it rejects it. A cyclic first-parent traversal fails.
2. **Five truncation checks.** Start with a truncated root, then supply a complete immediate listing of a blob and a directory. The directory has another path to the same blob. S withholds the count. H restores three entries, two blob paths. A truncated child leaves an incomplete two-entry prefix. A one-entry limit prevents a complete claim even on a full reply. Duplicate paths fail validation.
3. **5,120 first-parent comparisons.** Use five nodes in order with parent sets empty, [0], [0], [1,2], [3]. Assign each of the five dates independently from January 1–4 at noon UTC, 1,024 assignments including ties. Evaluate Dec 31 and Jan 1–4. The independent oracle starts at node 4 and takes the first parent until the first eligible node or exhaustion. Starting there, traverse all parents with a visited set. Compare the selected identity and size of that set to the last applicable entry from reconstruct.first_parent_states. All agree. These cases exhaust date combinations on this topology only.
4. **27 native checks across SHA-1 and SHA-256.** In each empty bare store use one empty tree. Give a root Jan 5, alternate children Jan 2 at 00:15 +03 and Jan 1 at 10:20 UTC, with an old tip Jan 2 from the former. Add a side child dated Dec 1 of the previous year, a Jan 3 merge from the second child then the side, and a Jan 6 tip. Compare the two pins through Jan 3. Check native_groups, full pinned nodes, the elementary traversal and verify._graph. The side enters Dec 1, the Jan 1 member changes, Jan 2 becomes empty, Jan 3 is a merge and Jan 5 is next eligible. The first-parent frontier begins Jan 1. Its successive reachable sizes are 2, 4 and 5. A false total of 4 for the final tip is rejected by both pin checks. Both formats agree on counts and frontier dates. Identities remain format-specific.
5. **29 membership and reader checks.** Use the three variants below, a fresh temporary partition for each and no measurement or source requests. Apply the local planner, public coverage validator, daily codec, refresh planner and analytics query. Only for the unproven variant also offer an empty replacement to the admission predicate. It refuses. A fixture with a numeric status-only Traffic control was rejected, as was a control without its explicit source pair. The valid fixture supplies both zeros before compaction.
6. **Three language checks.** On Jan 3 give one ID a complete zero-size language control. On Jan 4 retain membership but no confirmation. An explicit Python language-byte query on the first date returns exact zero. The second ordinary query has no exact value. Its as-of query reports last-known zero as subtotal.

## Membership challenge in detail

Use one ordinary Jan 3 event, no merge, one classified addition and a confirmed zero views pair. Supply complete summary controls with the same basis as the ordinary census. Stamp the partition Jan 4 02:03 UTC. Recheck at Jan 5 02:03 UTC. Keep count one and change only the event identity or availability of the prior member proof. Ask for the ordinary channel with and without a minimum verification time equal to the second check. Defer file remeasurement.

| Input | Ordinary addition | Addition at new watermark | Commits at new watermark |
| --- | --- | --- | --- |
| Same event and compatible prior membership | 1 | 1 | 1 |
| Changed event and compatible prior membership | unavailable as an amount, status not_observed | no amount | 1 |
| Changed test event, prior private membership unavailable | retained 1 | no amount | no amount |

The ordinary commit count remains one and views remain confirmed zero in every case. The third input intentionally withholds from the planner the information the test designer has. A different new token alone could also follow loss of the old key. Same counts cannot settle that question. In this fixture no prior covering refresh reaches the new watermark. Probe pre-existing overlapping refreshes separately under Conservation and Repair.

These checks share codecs and some primitives with the implementation. The elementary graph traversal is a different calculation, not an independent reviewer. Native checks use local object databases and Git on both sides. No provider fidelity, deployment, full production failure coverage, reliability estimate or proof of historical graph equivalence follows.
