import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import publish


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.repository = pathlib.Path(self.temporary.name)
        self.data = self.repository / "observations"
        self.data.mkdir()
        self.state = self.repository / "protected"
        self.state.mkdir()
        (self.state / "publication.json").write_text(json.dumps({
            "publication_id": "attempt_1", "outcome": "degraded"
        }))

    def invoke(self, *, changed=True, remote="old", fail_push=False):
        calls = []
        committed = False

        def git(arguments, repository):
            nonlocal committed
            self.assertEqual(repository, self.repository)
            calls.append(arguments)
            if arguments[:3] == ["diff", "--cached", "--name-only"]:
                return "observations/daily/2026/2026-12-01.csv\0" if changed else ""
            if arguments == ["rev-parse", "HEAD"]:
                return "new" if committed else "old"
            if arguments == ["rev-parse", "FETCH_HEAD"]:
                return remote
            if arguments[0] == "commit":
                committed = True
            if arguments[0] == "push" and fail_push:
                raise publish.PublicationError("git_push_failed")
            return ""

        with mock.patch.object(publish, "validate_observations"), mock.patch.object(publish, "_acknowledge") as acknowledge:
            try:
                result = publish.publish(self.data, self.state, "Publish observations", repository=self.repository, git=git)
            except Exception:
                self.assertFalse(acknowledge.called)
                raise
            self.assertEqual(acknowledge.call_args.args, (self.state, "attempt_1", result))
            if changed:
                self.assertEqual(calls[-1], ["push", "origin", "HEAD:refs/heads/main"])
            return result, calls

    def test_degraded_evidence_publishes_before_acknowledgment(self):
        result, calls = self.invoke()
        self.assertEqual(result, "new")
        self.assertLess(next(i for i, x in enumerate(calls) if x[0] == "fetch"), next(i for i, x in enumerate(calls) if x[0] == "commit"))

    def test_failed_push_does_not_advance_checkpoints(self):
        with self.assertRaisesRegex(publish.PublicationError, "git_push_failed"):
            self.invoke(fail_push=True)

    def test_remote_change_requires_new_collection(self):
        with self.assertRaisesRegex(publish.PublicationError, "remote_changed_retry_collection"):
            self.invoke(remote="another_writer")

    def test_no_change_acknowledges_existing_remote_revision(self):
        result, calls = self.invoke(changed=False)
        self.assertEqual(result, "old")
        self.assertFalse(any(x[0] in {"commit", "push"} for x in calls))

    def test_unrelated_staged_changes_are_never_committed(self):
        def git(arguments, repository):
            if arguments[0] == "diff":
                return "scripts/private.py\0observations/daily/2026/2026-12-01.csv\0"
            return ""
        with mock.patch.object(publish, "validate_observations"), mock.patch.object(publish, "_acknowledge") as acknowledge:
            with self.assertRaisesRegex(publish.PublicationError, "unrelated_staged_changes"):
                publish.publish(self.data, self.state, "message", repository=self.repository, git=git)
            acknowledge.assert_not_called()

    def test_protected_state_cannot_enter_observations(self):
        with self.assertRaisesRegex(publish.PublicationError, "protected_state_inside_observations"):
            publish.publish(self.data, self.data / "private", "message", repository=self.repository)

    def test_failed_collection_is_not_publishable(self):
        (self.state / "publication.json").write_text(json.dumps({"publication_id": "attempt_1", "outcome": "failed"}))
        with self.assertRaisesRegex(publish.PublicationError, "collection_not_publishable"):
            self.invoke()

    def test_unvalidated_partition_prevents_any_git_work(self):
        git = mock.Mock()
        with mock.patch.object(publish, "validate_observations", side_effect=ValueError("invalid")):
            with self.assertRaises(ValueError):
                publish.publish(self.data, self.state, "message", repository=self.repository, git=git)
        git.assert_not_called()


if __name__ == "__main__":
    unittest.main()
