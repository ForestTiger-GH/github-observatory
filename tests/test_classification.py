import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from classification import Classifier, content_kind, load_rules


class ClassificationTests(unittest.TestCase):
    def setUp(self):
        self.classifier = load_rules()

    def test_purpose_is_separate_from_format(self):
        research = self.classifier.classify("research/model.md")
        data = self.classifier.classify("reports/financial.md")
        self.assertEqual(research["file_format"], data["file_format"])
        self.assertEqual(research["material_type"], "research")
        self.assertEqual(data["material_type"], "data")

    def test_readme_stays_documentation_inside_data_or_research(self):
        for path in ("data/README.md", "research/README.md"):
            self.assertEqual(self.classifier.classify(path)["material_type"], "documentation")

    def test_known_names_and_compound_extensions(self):
        self.assertEqual(self.classifier.classify("Dockerfile")["file_format"], "dockerfile")
        self.assertEqual(self.classifier.classify("Makefile")["language"], "Makefile")
        self.assertEqual(self.classifier.classify(".env.example")["file_format"], "dotenv")
        self.assertEqual(self.classifier.classify("DATA.TAR.GZ")["file_extension"], "tar.gz")
        self.assertEqual(self.classifier.classify(".gitignore")["file_extension"], "none")

    def test_unknown_suffix_never_enters_public_categories(self):
        result = self.classifier.classify("report.internal-project-codename")
        self.assertEqual(result["file_extension"], "other")
        self.assertIn(result["file_extension"], self.classifier.extension_categories)

    def test_generated_observatory_rule_is_repository_scoped(self):
        path = "observations/daily/2026/2026-12-01.csv"
        self.assertEqual(self.classifier.classify(path, "1381835317")["material_origin"], "generated")
        self.assertNotEqual(self.classifier.classify(path, "2")["material_origin"], "generated")

    def test_origin_precedence_and_no_whole_repository_guess(self):
        self.assertEqual(self.classifier.classify("vendor/generated/code.py")["material_origin"], "generated")
        self.assertEqual(self.classifier.classify("vendor/code.py")["material_origin"], "vendored")
        self.assertEqual(self.classifier.classify("imports/source.csv")["material_origin"], "imported")
        self.assertEqual(self.classifier.classify("src/main.py")["material_origin"], "first_party")
        self.assertEqual(self.classifier.classify("misc.py")["material_origin"], "unknown")

    def test_stock_output_is_exactly_the_joint_tuple(self):
        self.assertEqual(set(self.classifier.classify("x.py")), {
            "file_extension", "file_format", "language", "material_type",
            "material_origin", "git_entry_kind", "content_kind",
        })
        self.assertEqual(self.classifier.format_family("xlsx"), "office_documents")
        self.assertEqual(self.classifier.format_family("docx"), "office_documents")

    def test_content_kind_does_not_guess_from_filename(self):
        self.assertEqual(self.classifier.classify("image.png")["content_kind"], "unknown")
        self.assertEqual(content_kind(b""), "text")
        self.assertEqual(content_kind("\u041f\u0440\u0438\u0432\u0435\u0442\n".encode()), "text")
        self.assertEqual(content_kind(b"\x89PNG\r\n\x1a\n"), "binary")
        self.assertEqual(content_kind(b"a\x00b"), "binary")
        self.assertEqual(content_kind(b"\xff\xfea\x00"), "unknown")
        self.assertEqual(content_kind(b"\xff"), "unknown")
        self.assertEqual(content_kind(None, "gitlink"), "not_applicable")

    def test_shebang_is_inspected_not_executed(self):
        classified = self.classifier.classify("run", content=b"#!/usr/bin/env python3\nprint(1)\n")
        self.assertEqual(classified["language"], "Python")
        self.assertEqual(classified["file_extension"], "none")

    def test_override_is_repository_scoped_and_fingerprinted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overrides.json"
            path.write_text(json.dumps({"rules": [{
                "id": "financial-material", "priority": 1,
                "match": {"repository_ids": ["42"], "path_globs": ["special/*"]},
                "assign": {"material_type": "data", "material_origin": "imported"},
            }]}))
            classifier = load_rules(overrides_path=path)
            self.assertEqual(classifier.classify("special/a.md", "42")["material_type"], "data")
            self.assertEqual(classifier.classify("special/a.md", "43")["material_type"], "unknown")
            self.assertNotEqual(classifier.fingerprint, self.classifier.fingerprint)
            self.assertEqual(classifier.fingerprint, load_rules(overrides_path=path).fingerprint)

    def test_same_priority_conflict_fails_deterministically(self):
        rules = {"version": "test", "rules": [
            {"id": "a", "priority": 1, "match": {"path_globs": ["*"]}, "assign": {"material_type": "data"}},
            {"id": "b", "priority": 1, "match": {"path_globs": ["*"]}, "assign": {"material_type": "research"}},
        ]}
        with self.assertRaises(ValueError):
            Classifier(rules).classify("example.md")

    def test_backslash_is_a_filename_character(self):
        result = self.classifier.classify("tests\\main.py")
        self.assertEqual(result["material_type"], "unknown")

    def test_gitlink_has_no_blob_language_or_text(self):
        result = self.classifier.classify("vendor/module", git_entry_kind="gitlink")
        self.assertEqual(result["file_format"], "gitlink")
        self.assertEqual(result["language"], "none")
        self.assertEqual(result["content_kind"], "not_applicable")

    def test_unavailable_git_kind_stays_unknown(self):
        result = self.classifier.classify("src/main.py", git_entry_kind="unknown")
        self.assertEqual(result["git_entry_kind"], "unknown")
        self.assertEqual(result["file_format"], "python")
        self.assertEqual(result["content_kind"], "unknown")


if __name__ == "__main__":
    unittest.main()
