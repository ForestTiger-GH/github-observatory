import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from sys import path

path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import classification
import daily
import metadata
import publish

DAY = "2025-03-02"
NEXT = "2025-03-03"
STAMP = "2025-03-04T00:00:00Z"


def git(repository, *argv):
    return subprocess.run(["git", "-C", repository, *argv], check=True, capture_output=True, text=True).stdout.strip()


def zero_range(stamp=STAMP):
    return daily.row("coverage.reconstructed_range", "1", item="history", status="complete", observed_at=stamp,
                     time_basis="git_reconstruction", scope_start_utc=DAY, scope_end_utc=DAY)


class ReconstructionPublicationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.repository, self.origin, self.candidate = root / "checkout", root / "remote", root / "candidate"
        self.repository.mkdir()
        self.origin.mkdir()
        git(self.repository, "init", "-b", "main")
        git(self.origin, "init", "--bare", "-b", "main")
        git(self.repository, "config", "user.name", "Fixture")
        git(self.repository, "config", "user.email", "fixture@example.invalid")
        git(self.repository, "remote", "add", "origin", str(self.origin))
        self.data = self.repository / "observations"
        daily.write_day(self.data, DAY, [daily.row("coverage.discovery", status="not_observed")])
        metadata.write(metadata.path_for(self.data), [])
        self.rules = self.repository / "classification"
        self.rules.mkdir()
        for name in classification.MEASUREMENT_RULE_FILES:
            shutil.copyfile(classification.RULES_ROOT / name, self.rules / name)
        self.base = self._advance()
        self.candidate.mkdir()
        for directory in ("observations", "metadata"):
            shutil.copytree(self.repository / directory, self.candidate / directory)
        self.candidate_data = self.candidate / "observations"
        daily.write_day(self.candidate_data, DAY, [zero_range()])
        self.scopes = [{"repository_id": "1", "head_oid": "", "family": "history", "start": DAY, "end": DAY}]

    def _advance(self):
        git(self.repository, "add", "-A", "--", "observations", "metadata", "classification")
        git(self.repository, "commit", "-m", "Fixture")
        git(self.repository, "push", "origin", "main")
        return git(self.repository, "rev-parse", "HEAD")

    def _seal(self):
        publish.write_reconstruction_manifest(self.candidate, self.repository, self.base, self.scopes,
                                              measurement_rules=classification.load_rules(self.rules).rules_digest)
        manifest = self.candidate / publish.RECONSTRUCTION_MANIFEST
        receipt = {"manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(), "level": "full", "issues": [],
                   "verified_scopes": self.scopes}
        (self.candidate / publish.VERIFICATION_RECEIPT).write_text(json.dumps(receipt), encoding="utf-8")

    def test_merges_current_traffic_and_other_days_with_one_fast_forward(self):
        self._seal()
        traffic = [daily.row("coverage.traffic_views", "1", status="complete", observed_at=STAMP),
                   daily.row("views", "1", value=4), daily.row("unique_views", "1", value=3)]
        daily.write_day(self.data, DAY, traffic)
        daily.write_day(self.data, NEXT, [daily.row("coverage.discovery", status="not_observed")])
        current = self._advance()
        result = publish.publish_reconstruction(self.candidate, repository=self.repository)
        self.assertEqual(result.outcome, "committed")
        self.assertEqual(git(self.origin, "rev-parse", "main^"), current)
        self.assertEqual(git(self.repository, "rev-parse", "HEAD"), current)
        payload = subprocess.check_output(["git", "-C", self.origin, "show", f"main:observations/2025/{DAY}.csv"])
        rows = daily.expand_day(daily.decode_day(payload), DAY)
        self.assertIn(zero_range(), rows)
        self.assertEqual(daily.family_rows(rows, "1", "views"), daily.family_rows(daily.read_day(self.data, DAY), "1", "views"))
        self.assertTrue(git(self.origin, "cat-file", "-s", f"main:observations/2025/{NEXT}.csv"))
        self.assertEqual(publish.publish_reconstruction(self.candidate, repository=self.repository).outcome, "unchanged")

    def test_requires_the_measured_rules_and_accepts_them_after_main_advances(self):
        encodings = self.rules / "text_encodings.json"
        encoded = encodings.read_bytes()
        encodings.write_bytes(encoded + b"\n")
        self._seal()
        with self.assertRaisesRegex(publish.PublicationError, "measurement_rules_changed"):
            publish.publish_reconstruction(self.candidate, repository=self.repository)
        self.assertEqual(git(self.origin, "rev-parse", "main"), self.base)
        updated = self._advance()
        result = publish.publish_reconstruction(self.candidate, repository=self.repository)
        self.assertEqual(result.outcome, "committed")
        self.assertEqual(git(self.origin, "rev-parse", "main^"), updated)

    def test_rule_digest_tolerates_checkout_line_endings(self):
        contents = {}
        for name in classification.MEASUREMENT_RULE_FILES:
            rule = self.rules / name
            contents[name] = rule.read_bytes().replace(b"\r\n", b"\n")
            rule.write_bytes(contents[name])
        expected = classification.load_rules(self.rules).rules_digest
        for name, content in contents.items():
            (self.rules / name).write_bytes(content.replace(b"\n", b"\r\n"))
        self.assertEqual(classification.load_rules(self.rules).rules_digest, expected)

    def test_rejects_receipt_mismatch_and_undeclared_changes(self):
        self._seal()
        with self.assertRaisesRegex(publish.PublicationError, "full_verification_required"):
            (self.candidate / publish.VERIFICATION_RECEIPT).unlink()
            publish.publish_reconstruction(self.candidate, repository=self.repository)
        self._seal()
        daily.write_day(self.candidate_data, NEXT, [daily.row("coverage.discovery", status="not_observed")])
        with self.assertRaisesRegex(publish.PublicationError, "manifest_delta_mismatch"):
            publish.publish_reconstruction(self.candidate, repository=self.repository)

    def test_rejects_concurrent_changes_to_the_same_git_family(self):
        self._seal()
        daily.write_day(self.data, DAY, [zero_range("2025-03-05T00:00:00Z")])
        current = self._advance()
        with self.assertRaisesRegex(publish.PublicationError, "publication_conflict"):
            publish.publish_reconstruction(self.candidate, repository=self.repository)
        self.assertEqual(git(self.origin, "rev-parse", "main"), current)


if __name__ == "__main__":
    unittest.main()
