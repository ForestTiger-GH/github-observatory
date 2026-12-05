import io
import json
import pathlib
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import state


class StateTests(unittest.TestCase):
    def test_candidate_checkpoint_is_not_reused_before_push_ack(self):
        with tempfile.TemporaryDirectory() as root:
            value = {
                "census_membership": {
                    "2026-01-01/non_merge": {"fingerprint": "a" * 64, "basis": "b" * 64, "count": 3},
                },
                "pending_flow": {
                    "2026-01-01/non_merge": {"since": "2026-01-04", "runs": 1, "last_attempted": "", "counted_on": "2026-01-04"},
                },
            }
            state.stage_checkpoint(root, "123", value, "candidate")
            self.assertIsNone(state.load_checkpoint(root, "123"))
            self.assertEqual(state.pending_publications(root), ["candidate"])
            state.acknowledge_publication(root, "candidate", "b" * 40)
            checkpoint = state.load_checkpoint(root, "123")
            self.assertEqual(checkpoint["census_membership"], value["census_membership"])
            self.assertEqual(checkpoint["published_commit"], "b" * 40)
            self.assertEqual(state.acknowledge_publication(root, "candidate", "b" * 40), 0)

    def test_new_failed_candidate_never_overwrites_last_published_checkpoint(self):
        with tempfile.TemporaryDirectory() as root:
            state.stage_checkpoint(root, "123", {"measurement_policy": "a" * 64}, "first")
            state.acknowledge_publication(root, "first", "b" * 40)
            state.stage_checkpoint(root, "123", {"measurement_policy": "c" * 64}, "failed")
            self.assertEqual(state.load_checkpoint(root, "123")["measurement_policy"], "a" * 64)

    def test_durable_checkpoint_root_receives_only_acknowledged_evidence(self):
        with tempfile.TemporaryDirectory() as attempt, tempfile.TemporaryDirectory() as durable:
            state.stage_checkpoint(attempt, "123", {"measurement_policy": "a" * 64}, "candidate")
            self.assertIsNone(state.load_checkpoint(durable, "123"))
            state.acknowledge_publication(attempt, "candidate", "b" * 40, checkpoint_root=durable)
            self.assertEqual(state.load_checkpoint(durable, "123")["published_commit"], "b" * 40)
            self.assertIsNone(state.load_checkpoint(attempt, "123"))

    def test_journal_retains_start_and_terminal_state(self):
        with tempfile.TemporaryDirectory() as root:
            state.journal_attempt(root, "run1", {"started_at": "2026-12-01T00:00:00Z", "status": "running"})
            self.assertEqual(len(state.interrupted_attempts(root)), 1)
            state.journal_attempt(root, "run1", {"started_at": "2026-12-01T00:00:00Z", "status": "complete", "finished_at": "2026-12-01T00:01:00Z"})
            self.assertEqual(state.interrupted_attempts(root), [])

    def test_unknown_and_path_identity_fields_are_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError): state.stage_checkpoint(root, "123", {"paths": ["private"]}, "p")
            with self.assertRaises(ValueError): state.stage_checkpoint(root, "../escape", {}, "p")
            with self.assertRaises(ValueError):
                state.stage_checkpoint(root, "123", {
                    "census_membership": {"2026-01-01/non_merge": {"changed_paths": ["source/private.py"]}},
                }, "p")

    def test_stateless_mode_is_explicit_noop(self):
        state.stage_checkpoint(None, "123", {}, "p")
        self.assertIsNone(state.load_checkpoint(None, "123"))
        self.assertEqual(state.acknowledge_publication(None, "p", "b" * 40), 0)

    def test_one_object_update_uses_generation_and_only_acknowledged_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            attempt = root / "attempt"
            accepted = root / "accepted"
            response = mock.MagicMock()
            response.headers = {"ETag": '"generation-1"'}
            response.read.return_value = b'{"version":1,"checkpoints":{}}'
            response.status = 200
            response.__enter__.return_value = response
            with mock.patch.object(state, "_object_open", return_value=response) as opens:
                self.assertEqual(state.restore_object(accepted, "https://example.com/object", "bearer"), "cold_empty")
                state.stage_checkpoint(attempt, "123", {"measurement_policy": "a" * 64}, "candidate")
                state.stage_checkpoint(attempt, "456", {}, "unpublished")
                state.acknowledge_publication(attempt, "candidate", "b" * 40, checkpoint_root=accepted)
                response.status = 204
                self.assertEqual(state.save_object(accepted, "https://example.com/object", "bearer"), "saved")
                request = opens.call_args.kwargs
                self.assertEqual(request["condition"], {"If-Match": '"generation-1"'})
                record = json.loads(request["data"])["checkpoints"]
                self.assertEqual(list(record), ["123"])
                self.assertEqual(record["123"]["published_commit"], "b" * 40)

    def test_missing_object_is_created_conditionally_and_unavailable_restore_blocks_write(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            response = mock.MagicMock(status=204)
            response.__enter__.return_value = response
            error = urllib.error.HTTPError("https://example.com/object", 404, "missing", {}, io.BytesIO())
            with mock.patch.object(state, "_object_open", side_effect=[OSError, error, response]) as opens:
                self.assertEqual(state.restore_object(root, "url", "token"), "cold_unavailable")
                self.assertEqual(state.save_object(root, "url", "token"), "skipped_unavailable")
                self.assertEqual(state.restore_object(root, "url", "token"), "cold_missing")
                state.stage_checkpoint(root, "123", {}, "candidate")
                state.acknowledge_publication(root, "candidate", "b" * 40)
                self.assertEqual(state.save_object(root, "url", "token"), "saved")
                self.assertEqual(opens.call_args.kwargs["condition"], {"If-None-Match": "*"})

    def test_flow_progress_keeps_only_additive_measures_on_disjoint_membership_ranges(self):
        scope = "2026-01-01/non_merge"
        dimensions = ["Python", "py", "python", "implementation", "first_party", "unknown", "file", "text"]
        progress = {
            "basis": "a" * 64, "profile": "b" * 64, "total": 4,
            "ranges": [[0, 1], [2, 4]],
            "groups": [[dimensions, {"files_added": [2, 2, 0]}, {}]],
        }
        with tempfile.TemporaryDirectory() as root:
            state.stage_checkpoint(root, "123", {"flow_progress": {scope: progress}}, "valid")
            state.acknowledge_publication(root, "valid", "c" * 40)
            self.assertEqual(state.load_checkpoint(root, "123")["flow_progress"][scope], progress)
            for invalid in (
                {**progress, "ranges": [[0, 2], [1, 4]]},
                {**progress, "groups": [[dimensions, {"unique_changed_paths": [2, 2, 0]}, {}]]},
            ):
                with self.assertRaises(ValueError):
                    state.stage_checkpoint(root, "123", {"flow_progress": {scope: invalid}}, "invalid")


if __name__ == "__main__": unittest.main()
