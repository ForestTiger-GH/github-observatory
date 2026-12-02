import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import state


class StateTests(unittest.TestCase):
    def test_candidate_checkpoint_is_not_reused_before_push_ack(self):
        with tempfile.TemporaryDirectory() as root:
            value = {
                "flow_membership": {"2026-01-01/non_merge": "a" * 64},
                "pending_ranges": [["2026-01-01", "2026-01-02"]],
            }
            state.stage_checkpoint(root, "123", value, "candidate")
            self.assertIsNone(state.load_checkpoint(root, "123"))
            self.assertEqual(state.pending_publications(root), ["candidate"])
            state.acknowledge_publication(root, "candidate", "b" * 40)
            checkpoint = state.load_checkpoint(root, "123")
            self.assertEqual(checkpoint["flow_membership"], value["flow_membership"])
            self.assertEqual(checkpoint["published_commit"], "b" * 40)
            self.assertEqual(state.acknowledge_publication(root, "candidate", "b" * 40), 0)

    def test_new_failed_candidate_never_overwrites_last_published_checkpoint(self):
        with tempfile.TemporaryDirectory() as root:
            state.stage_checkpoint(root, "123", {"measurement_policy": "a" * 64, "pending_ranges": []}, "first")
            state.acknowledge_publication(root, "first", "b" * 40)
            state.stage_checkpoint(root, "123", {"measurement_policy": "c" * 64, "pending_ranges": []}, "failed")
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

    def test_stateless_mode_is_explicit_noop(self):
        state.stage_checkpoint(None, "123", {}, "p")
        self.assertIsNone(state.load_checkpoint(None, "123"))
        self.assertEqual(state.acknowledge_publication(None, "p", "b" * 40), 0)


if __name__ == "__main__": unittest.main()
