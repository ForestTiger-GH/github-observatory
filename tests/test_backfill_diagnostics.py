"""Public reconstruction diagnostics must never disclose private exception payloads."""
import contextlib
import csv
import datetime as dt
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import backfill
import daily
import metadata
import publish
import verify
from backfill_diagnostics import Diagnostics, exception_code, measurement_reasons, verification_code
from collections import Counter
from github_api import GitHubAPIError


class BackfillDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = pathlib.Path(temporary.name)
        self.diag = Diagnostics(self.root)
        self.diag.public_ids.add("17")

    def test_known_error_codes_and_untrusted_exception_payloads(self):
        self.assertEqual(exception_code(publish.PublicationError("main_changed_during_backfill"))[0],
                         "main_changed_during_backfill")
        self.assertEqual(exception_code(GitHubAPIError(403, "permission_denied", "https://private/token")),
                         ("github_permission_denied", {"http_status": 403}))
        self.assertEqual(exception_code(ValueError("Flow basis does not match the census channel"))[0],
                         "flow_basis_mismatch")
        self.assertEqual(exception_code(ValueError("secret_value"))[0], "invalid_value")
        self.assertEqual(exception_code(publish.PublicationError("secret_value"))[0], "publication_error")
        self.assertEqual(verification_code("secret_value"), "verification_failed")
        self.assertEqual(verification_code("verification_disk_budget"), "verification_disk_budget")
        self.assertEqual(verification_code("incomplete_source_graph"), "incomplete_source_graph")
        self.assertEqual(verification_code("coverage.history"), "coverage.history")

    def test_inner_stage_and_public_archive_coordinates(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            try:
                with self.diag.stage("archive_validation"):
                    with self.diag.stage("candidate_validation", repository_index=2):
                        with publish._archive_context(partition="observations/2026/2026-07-06.csv",
                                                      date="2026-07-06", repository_id="17", family="stock_tree"):
                            raise publish.PublicationError("state_check_has_no_prior_state")
            except publish.PublicationError as error:
                self.diag.failure(error, action="abort")
        events = [json.loads(line) for line in output.getvalue().splitlines() if line.startswith("{")]
        failure = events[-1]
        self.assertEqual(failure["stage"], "candidate_validation")
        self.assertEqual(failure["code"], "state_check_has_no_prior_state")
        self.assertEqual(failure["partition"], "observations/2026/2026-07-06.csv")
        self.assertEqual(failure["repository_id"], "17")
        self.assertEqual(failure["family"], "stock_tree")
        self.assertEqual(failure["repository_index"], 2)
        self.assertEqual(failure["exception_type"], "PublicationError")

    def test_unpublished_identity_and_private_path_are_suppressed(self):
        self.assertEqual(self.diag.context({"repository_id": "999", "repository_index": 1,
                                           "partition": "observations/repositories/999/2026/2026-07-06.csv"}),
                         {"repository_index": 1})
        self.assertEqual(self.diag.context({"repository_id": "17", "partition": "/tmp/private/file.txt",
                                           "date": "secret", "family": "private", "head_oid": "secret"}),
                         {"repository_id": "17"})

    def test_measurement_reasons_only_use_bounded_codes(self):
        self.assertEqual(measurement_reasons(Counter({"flow_limit_text_diff_timeout": 2,
                                                     "flow_limit_secret": 4,
                                                     "pending_measurements": 1}), False),
                         Counter(text_diff_timeout=2, pending_measurements=1, measurement_incomplete=1))

    def test_actual_archive_validation_preserves_path_and_original_error(self):
        archive = self.root / "observations"
        path = archive / "2026" / "2026-07-06.csv"
        path.parent.mkdir(parents=True)
        path.write_text("invalid header\n", encoding="utf-8")
        with self.assertRaises((ValueError, publish.PublicationError, csv.Error)) as raised:
            publish.validate_observations(archive)
        self.assertEqual(raised.exception._observatory_archive_context["partition"],
                         "observations/2026/2026-07-06.csv")

    def test_summary_retains_publication_counts_on_abort(self):
        summary = self.root / "summary.md"
        self.diag.totals["published_intervals"] = 1
        self.diag.totals["verified_scope_days"] = 8
        output = io.StringIO()
        with mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}), contextlib.redirect_stdout(output):
            self.diag.failure(publish.PublicationError("main_changed_during_backfill"),
                              action="abort", fallback="synchronization")
            self.diag.finish("publication_failed", 2)
        text = summary.read_text(encoding="utf-8")
        self.assertIn("| published intervals | 1 |", text)
        self.assertIn("| synchronization | `main_changed_during_backfill` | abort | 1 |", text)
        self.assertEqual(json.loads(output.getvalue().splitlines()[-1])["published_intervals"], 1)

    def test_main_reports_startup_abort_even_before_discovery(self):
        summary = self.root / "summary.md"
        workspace = self.root / "workspace"
        output = io.StringIO()
        with (mock.patch.dict(os.environ, {"OBSERVATORY_TOKEN": "private-token", "GITHUB_STEP_SUMMARY": str(summary)}),
              mock.patch.object(backfill.observatory, "_protected_root", side_effect=ValueError("private-path-secret")),
              contextlib.redirect_stdout(output), contextlib.redirect_stderr(io.StringIO())):
            self.assertEqual(backfill.main(["--workspace", str(workspace)]), 2)
        self.assertNotIn("private-path-secret", output.getvalue())
        self.assertNotIn("private-token", output.getvalue())
        self.assertIn('"stage": "workspace"', output.getvalue())
        self.assertIn('"code": "invalid_value"', output.getvalue())
        self.assertIn("not reached", summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
