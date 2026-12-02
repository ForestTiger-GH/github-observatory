import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import daily
import metadata
import publish
import state


DAY = "2026-12-01"
OLD_DAY = "2026-10-23"
ATTEMPT = "actions-123-1"
PUBLICATION = "publication-123-1"


class PublicationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = pathlib.Path(temporary.name)
        self.remote = self.root / "remote.git"
        self.repository = self.root / "collect"
        self.data = self.repository / "observations"
        self.state = self.root / "protected"
        self.root_git(["init", "--bare", "--initial-branch=main", str(self.remote)])
        self.root_git(["clone", "--quiet", str(self.remote), str(self.repository)])
        self.configure(self.repository)
        self.write(OLD_DAY)
        self.write_metadata("Original description")
        self.git(["add", "--", "observations", "metadata"])
        self.git(["commit", "--message", "Initial observations"])
        self.git(["push", "origin", "HEAD:refs/heads/main"])
        self.base = publish.capture_base(self.repository)

    def root_git(self, arguments):
        return publish._git(arguments, self.root)

    def git(self, arguments):
        return publish._git(arguments, self.repository)

    def configure(self, repository):
        publish._git(["config", "user.email", "test@example.com"], repository)
        publish._git(["config", "user.name", "Observatory Test"], repository)

    def write(self, day=DAY, **fields):
        row = daily.row("coverage.discovery", status=fields.pop("status", "complete"), **fields)
        if row["status"] == "complete":
            row["value"] = "0"
        return daily.write_day(self.data, day, [row])

    def write_metadata(self, description):
        return metadata.write(metadata.path_for(self.data), [
            metadata.row("1", repository="owner/repo", visibility="private", description=description),
        ])

    def stage(self, outcome=1, days=(DAY,), metadata_path=None, mode="collect"):
        publish.write_manifest(
            self.data, self.state, publication_id=PUBLICATION, run_id=ATTEMPT, mode=mode,
            outcome=outcome, changed_days=days, base_commit=self.base, start_date=DAY, end_date=DAY,
            metadata_path=metadata_path,
        )
        state.stage_checkpoint(self.state, "1", {"pending_ranges": []}, PUBLICATION)

    def invoke(self, outcome=1, git=None):
        return publish.publish(self.data, self.state, outcome, repository=self.repository, git=git)

    def remote_tip(self):
        return publish.capture_base(self.remote)

    def peer(self):
        repository = self.root / "peer"
        self.root_git(["clone", "--quiet", str(self.remote), str(repository)])
        self.configure(repository)
        return repository

    def advance_remote(self, repository):
        (repository / "note.md").write_text("Concurrent independent change.\n", encoding="utf-8")
        publish._git(["add", "--", "note.md"], repository)
        publish._git(["commit", "--message", "Concurrent upstream change"], repository)
        publish._git(["push", "origin", "HEAD:refs/heads/main"], repository)

    def test_partial_or_coverage_only_publication_acknowledges_after_fast_forward(self):
        self.write(status="unavailable")
        self.stage(outcome=3)
        commit = self.invoke(outcome=3)
        self.assertNotEqual(commit, self.base)
        self.assertEqual(self.remote_tip(), commit)
        self.assertEqual(self.git(["rev-parse", "HEAD^"]).decode().strip(), self.base)
        self.assertEqual(self.git(["diff", "--name-only", self.base, commit]).decode().splitlines(),
                         ["observations/daily/2026/2026-12-01.csv"])
        self.assertEqual(state.load_checkpoint(self.state, "1")["published_commit"], commit)

    def test_explicit_corpus_validation_rejects_noncanonical_file_and_targeted_publish_does_not_read_old_day(self):
        self.write()
        bad = self.data / "repositories.csv"
        bad.write_text("legacy", encoding="utf-8")
        with self.assertRaises(publish.PublicationError):
            publish.validate_observations(self.data)
        bad.unlink()
        self.stage()
        with mock.patch.object(daily, "read_day", wraps=daily.read_day) as reads:
            self.invoke()
        self.assertEqual([call.args[1] for call in reads.call_args_list], [DAY])
        publish.validate_observations(self.data)

    def test_remote_change_rejects_candidate_without_acknowledgment(self):
        self.write()
        self.stage()
        self.advance_remote(self.peer())
        with self.assertRaisesRegex(publish.PublicationError, "remote_changed_retry_collection"):
            self.invoke()
        self.assertEqual(publish.capture_base(self.repository), self.base)
        self.assertIsNone(state.load_checkpoint(self.state, "1"))

    def test_push_ref_race_after_fetch_preserves_upstream_and_checkpoint(self):
        self.write()
        self.stage()
        peer = self.peer()

        def git(arguments, repository):
            if arguments[0] == "push":
                self.advance_remote(peer)
            return publish._git(arguments, repository)

        with self.assertRaisesRegex(publish.PublicationError, "git_push_failed"):
            self.invoke(git=git)
        self.assertNotEqual(self.remote_tip(), publish.capture_base(self.repository))
        self.assertIsNone(state.load_checkpoint(self.state, "1"))

    def test_lease_refuses_recreation_if_main_disappears_after_fetch(self):
        self.write()
        self.stage()

        def git(arguments, repository):
            if arguments[0] == "push":
                publish._git(["update-ref", "-d", publish.TARGET_REF], self.remote)
            return publish._git(arguments, repository)

        with self.assertRaisesRegex(publish.PublicationError, "git_push_failed"):
            self.invoke(git=git)
        with self.assertRaisesRegex(publish.PublicationError, "git_rev-parse_failed"):
            self.remote_tip()
        self.assertIsNone(state.load_checkpoint(self.state, "1"))

    def test_lost_push_receipt_confirms_remote_commit_before_acknowledgment(self):
        self.write()
        self.stage()

        def git(arguments, repository):
            output = publish._git(arguments, repository)
            if arguments[0] == "push":
                raise publish.PublicationError("git_push_timed_out")
            return output

        commit = self.invoke(git=git)
        self.assertEqual(self.remote_tip(), commit)
        self.assertEqual(state.load_checkpoint(self.state, "1")["published_commit"], commit)
        self.assertEqual(self.invoke(), commit)

    def test_lost_push_receipt_proves_reachability_without_acking_against_changed_tip(self):
        self.write()
        self.stage()

        def git(arguments, repository):
            output = publish._git(arguments, repository)
            if arguments[0] == "push":
                self.advance_remote(self.peer())
                raise publish.PublicationError("git_push_timed_out")
            return output

        commit = self.invoke(git=git)
        self.assertNotEqual(self.remote_tip(), commit)
        publish._git(["merge-base", "--is-ancestor", commit, self.remote_tip()], self.remote)
        self.assertIsNone(state.load_checkpoint(self.state, "1"))

    def test_verified_no_change_uses_current_remote_without_new_commit(self):
        self.stage(days=())
        self.assertEqual(self.invoke(), self.base)
        self.assertEqual(self.remote_tip(), self.base)
        self.assertEqual(state.load_checkpoint(self.state, "1")["published_commit"], self.base)

    def test_rejects_modified_candidate_and_unlisted_observation_file(self):
        path = self.write()
        self.stage()
        original = path.read_bytes()
        path.write_bytes(original + b"\n")
        with self.assertRaisesRegex(publish.PublicationError, "candidate_digest_mismatch"):
            self.invoke()
        path.write_bytes(original)
        (self.data / "diagnostics.tmp").write_text("source details", encoding="utf-8")
        with self.assertRaisesRegex(publish.PublicationError, "unexpected_observation_change"):
            self.invoke()
        self.assertEqual(self.remote_tip(), self.base)
        self.assertIsNone(state.load_checkpoint(self.state, "1"))

    def test_fails_closed_on_symlink_or_unrelated_staged_changes(self):
        path = self.write()
        self.stage()
        target = self.root / "copy.csv"
        target.write_bytes(path.read_bytes())
        path.unlink()
        path.symlink_to(target)
        with self.assertRaisesRegex(publish.PublicationError, "invalid_observation_path"):
            self.invoke()
        path.unlink()
        path.write_bytes(target.read_bytes())
        (self.repository / "note.md").write_text("Unrelated staged work.", encoding="utf-8")
        self.git(["add", "--", "note.md"])
        with self.assertRaisesRegex(publish.PublicationError, "unexpected_staged_path"):
            self.invoke()
        self.assertIsNone(state.load_checkpoint(self.state, "1"))

    def test_manifest_binds_outcome_attempt_schema_and_paths(self):
        self.write()
        self.stage()
        with self.assertRaisesRegex(publish.PublicationError, "collection_exit_mismatch"):
            self.invoke(outcome=3)
        with mock.patch.dict(publish.os.environ, {"OBSERVATORY_RUN_ID": "other-run"}):
            with self.assertRaisesRegex(publish.PublicationError, "collection_attempt_mismatch"):
                self.invoke()
        path = self.state / publish.MANIFEST_NAME
        document = json.loads(path.read_text(encoding="utf-8"))
        document["files"]["../../private.csv"] = {"size": 1, "sha256": "a" * 64}
        path.write_text(json.dumps(document), encoding="utf-8")
        with self.assertRaisesRegex(publish.PublicationError, "invalid_partition_layout"):
            self.invoke()

    def test_metadata_and_observations_are_published_in_the_same_commit(self):
        self.write()
        path = self.write_metadata("Revised, quoted \"description\"\r\nwith two lines")
        self.stage(metadata_path=path)
        commit = self.invoke()
        self.assertEqual(self.git(["diff", "--name-only", self.base, commit]).decode().splitlines(), [
            "metadata/repositories.csv", "observations/daily/2026/2026-12-01.csv",
        ])
        self.assertEqual(metadata.read(path)[0]["description"], "Revised, quoted \"description\"\r\nwith two lines")

    def test_backfill_rejects_partitions_outside_the_range_and_metadata(self):
        self.write()
        with self.assertRaisesRegex(publish.PublicationError, "candidate_partition_outside_scope"):
            self.stage(days=(OLD_DAY,), mode="backfill")
        with self.assertRaisesRegex(publish.PublicationError, "backfill_metadata_change"):
            self.stage(metadata_path=metadata.path_for(self.data), mode="backfill")

    def test_retry_reuses_completed_candidate_and_refuses_mismatched_attempt(self):
        self.write()
        self.stage(outcome=1)
        arguments = dict(base_commit=self.base, start_date=DAY, end_date=DAY, mode="collect")
        manifest_path = self.state / publish.MANIFEST_NAME
        initial = manifest_path.read_bytes()
        self.assertEqual(publish.resume_candidate(self.data, self.state, run_id=ATTEMPT, **arguments), 1)
        with self.assertRaisesRegex(publish.PublicationError, "unfinished_publication_candidate"):
            publish.resume_candidate(self.data, self.state, run_id="different", **arguments)
        self.assertEqual(manifest_path.read_bytes(), initial)
        self.assertEqual(self.invoke(), self.remote_tip())

    def test_interrupted_write_before_manifest_cannot_be_read_as_admitted(self):
        self.write()
        with self.assertRaisesRegex(publish.PublicationError, "incomplete_candidate_requires_clean_checkout"):
            publish.resume_candidate(
                self.data, self.state, run_id=ATTEMPT, mode="collect",
                base_commit=self.base, start_date=DAY, end_date=DAY,
            )
        self.assertEqual(self.remote_tip(), self.base)


if __name__ == "__main__":
    unittest.main()
