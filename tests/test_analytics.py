import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import analytics
import daily
import portfolio

DAY = "2026-01-03"
NEXT = "2026-01-04"
WHEN = "2026-01-04T02:03:00Z"
LATER = "2026-01-05T02:03:00Z"

PYTHON = dict(file_type="py", role="implementation", kind="text")


class AnalyticsTests(unittest.TestCase):
    basis = "a" * 64

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = directory.name

    def row(self, metric, rid="1", *, clock=WHEN, status="complete", **kwargs):
        return daily.row(
            metric, rid, status=status, observed_at=clock,
            time_basis="source_observation" if clock else "", **kwargs,
        )

    def scope(self, *repo_ids, clock=WHEN, status="complete"):
        return [
            self.row("coverage.discovery", "", clock=clock, status=status, value=len(repo_ids)),
            *(
                self.row("repository_present", rid, clock=clock, value=1, repository=f"owner/repo-{rid}")
                for rid in repo_ids
            ),
        ]

    def census(self, *, count, rid="1", clock=WHEN):
        return [
            self.row("coverage.history", rid, clock=clock, value=count),
            self.row("commits", rid, clock=clock, value=count, channel="non_merge"),
            self.row("commits", rid, clock=clock, value=0, channel="merge_first_parent"),
        ]

    def flow_proof(self, *, clock=WHEN):
        return self.row("coverage.history_channel", channel="non_merge", clock=clock, basis=self.basis)

    def flow_control(self, metric, *, clock=WHEN, value):
        return self.row(metric, clock=clock, value=value, channel="non_merge", basis=self.basis)

    def write(self, day, *rows):
        states, events = [], []
        for row in rows:
            (states if daily.state_family(row) else events).append(row)
        _, checks = daily.merge_state(self.root, day, states) if states else ((), ())
        daily.write_day(self.root, day, [*events, *checks])

    def test_strict_scope_does_not_skip_missing_days(self):
        self.write(DAY, *self.scope("1"), *self.census(count=7))
        self.write(NEXT, *self.scope("1", clock=LATER))
        result = analytics.query(self.root, "commits", DAY, NEXT, channel="non_merge")
        self.assertEqual((result.exact, result.subtotal, result.status), (None, 7, "partial"))
        self.assertEqual((result.measured_scopes, result.expected_scopes), (1, 2))
        self.assertEqual(result.scopes[1].reason, "history_not_verified")

    def test_unknown_cohort_and_explicit_repository_have_different_denominators(self):
        self.write(DAY, *self.scope("1", status="partial"), *self.census(count=7))
        result = analytics.query(self.root, "commits", DAY, channel="non_merge")
        self.assertEqual((result.exact, result.subtotal, result.expected_scopes), (None, 7, None))
        result = analytics.query(self.root, "commits", DAY, repository_ids=[1])
        self.assertEqual((result.exact, result.expected_scopes), (7, 2))
        result = analytics.query(self.root, "commits", DAY, repository_ids=[1], history_after=LATER)
        self.assertEqual(result.status, "not_observed")
        self.assertTrue(all(scope.reason == "history_outside_requested_reconciliation" for scope in result.scopes))

    def test_unique_and_path_days_have_separate_reducers(self):
        self.write(
            DAY, *self.scope("1"), *self.census(count=2), self.flow_proof(),
            self.row("coverage.traffic_views"),
            self.row("views", value=7), self.row("unique_views", value=4),
            self.flow_control("coverage.flow_paths", value=3),
            self.row("unique_changed_paths", channel="non_merge", value=3),
        )
        self.write(
            NEXT, *self.scope("1", clock=LATER), *self.census(count=1, clock=LATER), self.flow_proof(clock=LATER),
            self.row("coverage.traffic_views", clock=LATER),
            self.row("views", clock=LATER, value=5),
            self.row("unique_views", clock=LATER, value=3),
            self.flow_control("coverage.flow_paths", clock=LATER, value=2),
            self.row("unique_changed_paths", clock=LATER, channel="non_merge", value=2),
        )
        self.assertEqual(analytics.query(self.root, "views", DAY, NEXT).exact, 12)
        self.assertEqual(analytics.query(self.root, "unique_views", DAY, repository_ids=[1]).exact, 4)
        with self.assertRaises(ValueError):
            analytics.query(self.root, "unique_views", DAY, NEXT, repository_ids=[1])
        with self.assertRaises(ValueError):
            analytics.query(self.root, "unique_changed_paths", DAY, NEXT, channel="non_merge")
        result = analytics.query(
            self.root, "unique_changed_paths", DAY, NEXT, channel="non_merge", operator="path_days",
        )
        self.assertEqual(result.exact, 5)

    def test_language_vector_selects_latest_snapshot_before_filtering(self):
        self.write(
            DAY, *self.scope("1"),
            self.row("coverage.github_languages", value=1),
            daily.row("github_language_bytes", "1", item="Rust", value=93),
        )
        self.write(
            NEXT, *self.scope("1", clock=LATER),
            self.row("coverage.github_languages", clock=LATER, value=0),
        )
        result = analytics.query(
            self.root, "github_language_bytes", DAY, NEXT, dimensions={"item": "Rust"},
            snapshot="latest_per_repository",
        )
        self.assertEqual((result.exact, result.scopes[0].day), (0, NEXT))
        result = analytics.query(
            self.root, "github_language_bytes", DAY, NEXT, dimensions={"item": "Rust"},
            snapshot="first_per_repository",
        )
        self.assertEqual((result.exact, result.scopes[0].day), (93, DAY))
        with self.assertRaises(ValueError):
            analytics.query(self.root, "github_language_bytes", DAY, NEXT)
        with self.assertRaises(ValueError):
            analytics.query(self.root, "github_language_bytes", DAY, dimensions={"language": "Rust"})

    def test_languages_empty_and_unavailable_have_different_results(self):
        self.write(
            DAY, *self.scope("1", "2"),
            self.row("coverage.github_languages", "1", value=0),
            self.row("coverage.github_languages", "2", status="unavailable"),
        )
        exact = analytics.query(self.root, "github_language_bytes", DAY, repository_ids=[1])
        missing = analytics.query(self.root, "github_language_bytes", DAY, repository_ids=[2])
        total = analytics.query(self.root, "github_language_bytes", DAY)
        self.assertEqual((exact.exact, exact.status), (0, "complete"))
        self.assertEqual((missing.exact, missing.subtotal, missing.status), (None, None, "unavailable"))
        self.assertEqual((total.exact, total.subtotal, total.status), (None, 0, "partial"))

    def test_snapshot_confirmation_and_last_known_state_are_distinct(self):
        for day, clock in ((DAY, WHEN), (NEXT, LATER)):
            self.write(day, *self.scope("1", clock=clock),
                       self.row("coverage.github_languages", clock=clock, value=1),
                       daily.row("github_language_bytes", "1", item="Rust", value=93))
        missed = "2026-01-05"
        self.write(missed, *self.scope("1", clock="2026-01-06T02:03:00Z"))

        confirmed = analytics.query(self.root, "github_language_bytes", NEXT)
        strict = analytics.query(self.root, "github_language_bytes", missed)
        carried = analytics.query(self.root, "github_language_bytes", missed, snapshot="as_of")
        self.assertEqual((confirmed.exact, confirmed.scopes[0].observed_at), (93, LATER))
        self.assertEqual(confirmed.scopes[0].state_day, DAY)
        self.assertFalse(confirmed.scopes[0].state_carried)
        self.assertEqual((strict.exact, strict.subtotal, strict.status), (None, None, "not_observed"))
        self.assertEqual((carried.exact, carried.subtotal, carried.status), (None, 93, "last_known"))
        self.assertEqual((carried.scopes[0].state_day, carried.scopes[0].provenance), (DAY, "observed"))
        self.assertTrue(carried.scopes[0].state_carried)

    def test_as_of_uses_the_selected_family_and_skips_a_wholly_failed_attempt(self):
        self.write(DAY, *self.scope("1"), self.row("coverage.github_languages", value=1),
                   daily.row("github_language_bytes", "1", item="Rust", value=93))
        self.write(NEXT, *self.scope("1", clock=LATER),
                   self.row("coverage.github_languages", clock=LATER, status="unavailable"),
                   self.row("stars", clock=LATER, value=2))

        strict = analytics.query(self.root, "github_language_bytes", NEXT)
        carried = analytics.query(self.root, "github_language_bytes", NEXT, snapshot="as_of")
        self.assertEqual(strict.status, "unavailable")
        self.assertEqual((carried.subtotal, carried.status), (93, "last_known"))
        self.assertEqual(analytics.query(self.root, "stars", NEXT).exact, 2)

    def test_as_of_does_not_fill_missing_text_from_an_older_tree_measurement(self):
        self.write(DAY, *self.scope("1"), self.row("coverage.stock_text", value=1),
                   daily.row("text_lines_present", "1", value=93, **PYTHON))
        self.write(NEXT, *self.scope("1", clock=LATER),
                   self.row("coverage.stock_files_detail", clock=LATER, value=2),
                   self.row("coverage.stock_text", clock=LATER, status="unavailable"),
                   daily.row("files_present", "1", value=2, **PYTHON))

        result = analytics.query(self.root, "text_lines_present", NEXT, snapshot="as_of")
        self.assertEqual((result.exact, result.subtotal, result.status), (None, None, "unavailable"))
        self.assertEqual(result.scopes[0].state_day, NEXT)
        self.assertFalse(result.scopes[0].state_carried)

    def test_reconstructed_and_observed_tree_states_are_selected_independently(self):
        self.write(DAY, *self.scope("1"), self.row("coverage.stock_files_detail", value=3),
                   daily.row("files_present", "1", value=3, **PYTHON))
        _, checks = daily.merge_state(
            self.root, DAY, [self.row("coverage.stock_files_detail", value=5),
                             daily.row("files_present", "1", value=5, **PYTHON)],
            source="reconstructed",
        )
        if checks:
            daily.write_day(self.root, DAY, [*daily.read_day(self.root, DAY), *checks])

        observed = analytics.query(self.root, "files_present", DAY)
        rebuilt = analytics.query(self.root, "files_present", DAY, snapshot_source="reconstructed")
        self.assertEqual((observed.exact, observed.scopes[0].provenance), (3, "observed"))
        self.assertEqual((rebuilt.exact, rebuilt.scopes[0].provenance), (5, "reconstructed"))

    def test_last_push_is_a_single_repository_timestamp(self):
        pushed = "2026-01-02T18:00:00Z"
        self.write(DAY, *self.scope("1"), self.row("github_pushed_at", value=pushed))
        with self.assertRaises(ValueError):
            analytics.query(self.root, "github_pushed_at", DAY)
        exact = analytics.query(self.root, "github_pushed_at", DAY, repository_ids=[1])
        carried = analytics.query(self.root, "github_pushed_at", NEXT, repository_ids=[1], snapshot="as_of")
        self.assertEqual(exact.exact, pushed)
        self.assertEqual((carried.exact, carried.subtotal, carried.status), (None, pushed, "last_known"))

    def test_independent_stock_scalar_and_partial_vector(self):
        self.write(
            DAY, *self.scope("1"),
            self.row("coverage.stock_files_detail", status="partial", value=1),
            self.row("coverage.stock_files_detail", value=1, **PYTHON),
            self.row("files_present", value=3),
            daily.row("files_present", "1", value=1, **PYTHON),
        )
        total = analytics.query(self.root, "files_present", DAY)
        selected = analytics.query(self.root, "files_present", DAY, dimensions={"language": "Python"})
        exact_tuple = analytics.query(self.root, "files_present", DAY, dimensions=PYTHON | {"language": "Python"})
        self.assertEqual(total.exact, 3)
        self.assertEqual((selected.exact, selected.subtotal), (None, 1))
        self.assertEqual(exact_tuple.exact, 1)

    def test_unknown_labels_do_not_prove_underlying_classification(self):
        self.write(
            DAY, *self.scope("1"),
            self.row("coverage.stock_files_detail", value=2),
            daily.row("files_present", "1", value=1, **PYTHON),
            daily.row("files_present", "1", value=1, **(PYTHON | {"file_type": "other"})),
        )
        total = analytics.query(self.root, "files_present", DAY)
        assigned = analytics.query(self.root, "files_present", DAY, dimensions={"language": "Python"})
        resolved = analytics.query(
            self.root, "files_present", DAY, dimensions={"language": "Python"}, require_resolved=True,
        )
        self.assertEqual((total.exact, assigned.exact), (2, 1))
        self.assertEqual((resolved.exact, resolved.subtotal), (None, 1))

    def test_material_groups_apply_at_read_time_without_rewriting_observations(self):
        self.write(
            DAY, *self.scope("1"), self.row("coverage.stock_files_detail", value=5),
            daily.row("files_present", "1", value=1, file_type="yaml", role="configuration", kind="text"),
            daily.row("files_present", "1", value=2, file_type="yml", role="configuration", kind="text"),
            daily.row("files_present", "1", value=1, file_type="json", role="configuration", kind="text"),
            daily.row("files_present", "1", value=1, file_type="ipynb", role="research", kind="text"),
        )
        select = {"language": "YAML", "format_group": "Structured Text", "role": "configuration"}
        joined = analytics.query(self.root, "files_present", DAY, dimensions=select)
        self.assertEqual(joined.exact, 3)
        self.assertEqual(analytics.query(self.root, "files_present", DAY, dimensions={"language": "JSON"}).exact, 1)
        original = daily.read_day(self.root, DAY)
        with tempfile.TemporaryDirectory() as rules_dir:
            rules = pathlib.Path(rules_dir)
            (rules / "languages.json").write_text('{"yaml":"YAML","yml":"Custom"}', encoding="utf-8")
            with patch.object(analytics, "RULES_ROOT", rules):
                result = analytics.query(self.root, "files_present", DAY, dimensions={"language": "YAML"})
        self.assertEqual(result.exact, 1)
        self.assertEqual(daily.read_day(self.root, DAY), original)

    def test_data_role_group_combines_collected_and_other_data(self):
        self.write(
            DAY, *self.scope("1"), self.row("coverage.stock_files_detail", value=8),
            daily.row("files_present", "1", value=2, file_type="csv", role="data", kind="text"),
            daily.row("files_present", "1", value=3, file_type="json", role="collected_data", kind="text"),
            daily.row("files_present", "1", value=3, file_type="csv", role="research", kind="text"),
        )
        grouped = analytics.query(self.root, "files_present", DAY, dimensions={"role_group": "Data"}, require_resolved=True)
        collected = analytics.query(
            self.root, "files_present", DAY, dimensions={"role_group": "Data", "role": "collected_data"},
        )
        self.assertEqual(grouped.exact, 5)
        self.assertEqual(collected.exact, 3)

    def test_flow_ignores_observations_without_matching_census(self):
        rows = [
            *self.scope("1"), *self.census(count=2), self.flow_proof(),
            self.row("coverage.flow_operations", clock=LATER, channel="non_merge", value=2, basis="b" * 64),
            daily.row("files_added", "1", value=2, channel="non_merge", **PYTHON),
        ]
        with patch.object(daily, "read_day", return_value=rows):
            result = analytics.query(self.root, "files_added", DAY, channel="non_merge")
        self.assertEqual((result.exact, result.subtotal), (None, None))
        self.assertEqual(result.scopes[0].reason, "flow_basis_not_verified")

    def test_occurrences_derive_from_disjoint_operation_counts(self):
        self.write(
            DAY, *self.scope("1"), *self.census(count=2), self.flow_proof(),
            self.flow_control("coverage.flow_operations", value=3),
            daily.row("files_added", "1", value=2, channel="non_merge", **PYTHON),
            daily.row("files_modified", "1", value=1, channel="non_merge", **PYTHON),
        )
        result = analytics.query(self.root, "file_change_occurrences", DAY, channel="non_merge")
        self.assertEqual(result.exact, 3)

    def test_refresh_verifies_old_membership_without_replacing_measurement_clock(self):
        self.write(DAY, *self.scope("1"), *self.census(count=2), self.flow_proof(),
                   self.flow_control("coverage.flow_operations", value=2),
                   daily.row("files_added", "1", value=2, channel="non_merge", **PYTHON))
        self.write(NEXT, self.row("coverage.history_refresh", clock=LATER,
                                  scope_start_utc=DAY, scope_end_utc=NEXT))
        result = analytics.query(self.root, "files_added", DAY, channel="non_merge", history_after=LATER)
        self.assertEqual(result.exact, 2)
        self.assertEqual((result.scopes[0].observed_at, result.scopes[0].verified_at), (WHEN, LATER))
        missing = analytics.query(self.root, "commits", NEXT, repository_ids=[1], history_after=LATER)
        self.assertEqual(missing.status, "not_observed")

    def test_preserved_archival_flow_is_readable_without_claiming_reconciliation(self):
        self.write(DAY, *self.scope("1"), *self.census(count=2), self.flow_proof(),
                   self.row("coverage.flow_operations", channel="non_merge", value=2),
                   daily.row("files_added", "1", value=2, channel="non_merge", **PYTHON))
        result = analytics.query(self.root, "files_added", DAY, channel="non_merge")
        self.assertEqual(result.exact, 2)
        self.assertEqual(result.scopes[0].verified_at, "")
        reconciled = analytics.query(self.root, "files_added", DAY, channel="non_merge", history_after=WHEN)
        self.assertIsNone(reconciled.exact)
        self.write(NEXT, *self.census(count=1, clock=LATER), self.flow_proof(clock=LATER),
                   self.flow_control("coverage.flow_operations", clock=LATER, value=3),
                   daily.row("files_added", "1", value=3, channel="non_merge", **PYTHON))
        mixed = analytics.query(self.root, "files_added", DAY, NEXT, repository_ids=[1], channel="non_merge")
        self.assertEqual((mixed.exact, mixed.subtotal, mixed.status), (5, None, "complete"))
        self.assertEqual([scope.verified_at for scope in mixed.scopes], ["", LATER])
        reconciled = analytics.query(
            self.root, "files_added", DAY, NEXT, repository_ids=[1], channel="non_merge", history_after=WHEN,
        )
        self.assertEqual((reconciled.exact, reconciled.subtotal, reconciled.status), (None, 3, "partial"))

    def test_rolling_lists_retain_rank_and_never_fill_missing_items(self):
        self.write(
            DAY, *self.scope("1"),
            self.row("coverage.traffic_referrers", value=1),
            daily.row("referrer_views", "1", item="example.org", value=12),
            daily.row("referrer_unique_views", "1", item="example.org", value=4),
            daily.row("referrer_rank", "1", item="example.org", value=1),
        )
        listed = analytics.read_items(self.root, "referrer_views", DAY, 1)
        self.assertEqual(listed.items, (("example.org", 12),))
        absent = analytics.query(
            self.root, "referrer_views", DAY, repository_ids=[1], dimensions={"item": "absent.org"},
        )
        self.assertEqual((absent.exact, absent.subtotal), (None, None))
        self.assertEqual(absent.scopes[0].reason, "item_not_admitted")

    def test_cohort_union_deduplicates_an_overlapping_member(self):
        repo_ids = ("1124795931", "1423739485", "1341646865", "1381835317")
        self.write(
            DAY, *self.scope(*repo_ids),
            *(self.row("coverage.traffic_views", rid) for rid in repo_ids),
            *(self.row("views", rid, value=1) for rid in repo_ids),
            *(self.row("unique_views", rid, value=1) for rid in repo_ids),
        )
        result = analytics.query(self.root, "views", DAY, cohorts=("capital_management", "methodology"))
        self.assertEqual((result.exact, result.expected_scopes), (3, 3))

    def test_overlapping_projects_count_once_and_intersect_with_the_sector_filter(self):
        repo_ids = ("1124795931", "1423739485", "1485145222", "1381835317")
        self.write(
            DAY, *self.scope(*repo_ids),
            *(self.row("coverage.traffic_views", rid) for rid in repo_ids),
            *(self.row("views", rid, value=1) for rid in repo_ids),
            *(self.row("unique_views", rid, value=1) for rid in repo_ids),
        )
        config = json.loads((portfolio.RULES_ROOT / "repository_groups.json").read_text())
        config["repositories"]["1423739485"]["projects"] = ["private", "capital_management"]
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "groups.json"
            path.write_text(json.dumps(config))
            taxonomy = portfolio.load_repository_groups(path)
        self.assertEqual(taxonomy.projects_for("1423739485"), ("capital_management", "private"))
        options = dict(cohorts=("capital_management", "private"), taxonomy=taxonomy)
        combined = analytics.query(self.root, "views", DAY, **options)
        trading = analytics.query(self.root, "views", DAY, sectors=("trading",), **options)
        self.assertEqual((combined.exact, combined.expected_scopes), (3, 3))
        self.assertEqual((trading.exact, trading.expected_scopes), (1, 1))
        self.assertEqual(trading.scopes[0].repository_id, "1423739485")

    def test_others_includes_both_explicit_and_unassigned_members(self):
        repo_ids = ("1371796532", "1463067557", "1381835317", "1375017353")
        self.write(
            DAY, *self.scope(*repo_ids),
            *(self.row("coverage.traffic_views", rid) for rid in repo_ids),
            *(self.row("views", rid, value=1) for rid in repo_ids),
            *(self.row("unique_views", rid, value=1) for rid in repo_ids),
        )
        taxonomy = portfolio.load_repository_groups()
        result = analytics.query(self.root, "views", DAY, sectors=("others",), taxonomy=taxonomy)
        self.assertEqual((result.exact, result.expected_scopes), (3, 3))

        config = json.loads((portfolio.RULES_ROOT / "repository_groups.json").read_text())
        config["repositories"]["1463067557"]["sector"] = "platforms"
        original = daily.read_day(self.root, DAY)
        with tempfile.TemporaryDirectory() as rules_dir:
            rules = pathlib.Path(rules_dir)
            (rules / "repository_groups.json").write_text(json.dumps(config), encoding="utf-8")
            with patch.object(portfolio, "RULES_ROOT", rules):
                others = analytics.query(self.root, "views", DAY, sectors=("others",))
                platforms = analytics.query(self.root, "views", DAY, sectors=("platforms",))
        self.assertEqual((others.exact, platforms.exact), (2, 1))
        self.assertEqual(daily.read_day(self.root, DAY), original)


if __name__ == "__main__":
    unittest.main()
