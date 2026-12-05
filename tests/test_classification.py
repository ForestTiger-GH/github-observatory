import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from classification import DIMENSIONS, RULES_ROOT, Classifier, content_kind, load_rules
from portfolio import load_repository_groups


class ClassificationTests(unittest.TestCase):
    def setUp(self):
        self.classifier = load_rules()

    def test_purpose_is_separate_from_format(self):
        research = self.classifier.classify("research/model.md")
        data = self.classifier.classify("reports/financial.md")
        self.assertEqual(research["format"], data["format"])
        self.assertEqual(research["material_type"], "research")
        self.assertEqual(data["material_type"], "data")
        self.assertEqual(self.classifier.classify("src/architecture.md")["material_type"], "unknown")
        self.assertEqual(self.classifier.classify("src/main.py")["material_type"], "implementation")

    def test_filename_conventions_take_precedence(self):
        expected = {
            "data/README.md": "documentation",
            "research/README.md": "documentation",
            "reports/Makefile.foo": "build",
            "docs/research/a.schema.json": "documentation",
            "research/fixtures/Foo.schema.json": "specification",
            "src/payload/test/nested/input.xlsx": "tests",
        }
        for path, role in expected.items():
            with self.subTest(path=path):
                self.assertEqual(self.classifier.classify(path)["material_type"], role)

    def test_known_names_and_compound_extensions(self):
        self.assertEqual(self.classifier.classify("Dockerfile")["format"], "dockerfile")
        self.assertEqual(self.classifier.classify("Makefile")["language"], "Makefile")
        self.assertEqual(self.classifier.classify(".env.example")["format"], "dotenv")
        self.assertEqual(self.classifier.classify("DATA.TAR.GZ")["extension"], "tar.gz")
        self.assertEqual(self.classifier.classify(".gitignore")["extension"], "none")

    def test_unknown_suffix_never_enters_public_categories(self):
        result = self.classifier.classify("report.internal-project-codename")
        self.assertEqual(result["extension"], "other")
        self.assertIn(result["extension"], self.classifier.extension_categories)

    def test_generated_observatory_rule_is_repository_scoped(self):
        path = "observations/daily/2026/2026-12-01.csv"
        ours = self.classifier.classify(path, "1381835317")
        other = self.classifier.classify(path, "2")
        self.assertEqual((ours["material_type"], ours["origin"], ours["generation"]), ("data", "first_party", "generated"))
        self.assertEqual((other["material_type"], other["origin"], other["generation"]), ("unknown", "unknown", "unknown"))

    def test_origin_and_generation_are_independent(self):
        cases = {
            "vendor/generated/code.py": ("vendored", "generated"),
            "imports/generated/source.csv": ("imported", "generated"),
            "nested/vendor/code.py": ("vendored", "unknown"),
            "imports/source.csv": ("imported", "unknown"),
            "src/generated/main.py": ("first_party", "generated"),
            "src/main.py": ("first_party", "unknown"),
            "misc.py": ("unknown", "unknown"),
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                material = self.classifier.classify(path)
                self.assertEqual((material["origin"], material["generation"]), expected)

    def test_stock_output_is_exactly_the_joint_tuple(self):
        self.assertEqual(tuple(self.classifier.classify("x.py")), DIMENSIONS)
        self.assertEqual(self.classifier.format_family("xlsx"), "office_documents")
        self.assertEqual(self.classifier.format_family("docx"), "office_documents")

    def test_content_kind_does_not_guess_from_filename(self):
        self.assertEqual(self.classifier.classify("image.png")["content_kind"], "unknown")
        self.assertEqual(content_kind(b""), "text")
        self.assertEqual(content_kind("Привет\n".encode()), "text")
        self.assertEqual(content_kind(b"\x89PNG\r\n\x1a\n"), "binary")
        self.assertEqual(content_kind(b"a\x00b"), "binary")
        self.assertEqual(content_kind(b"\xff\xfea\x00"), "unknown")
        self.assertEqual(content_kind(b"\xff"), "unknown")
        self.assertEqual(content_kind(None, "gitlink"), "not_applicable")

    def test_shebang_is_inspected_not_executed(self):
        classified = self.classifier.classify("run", content=b"#!/usr/bin/env python3\nprint(1)\n")
        self.assertEqual(classified["language"], "Python")
        self.assertEqual(classified["extension"], "none")
        unrelated = self.classifier.classify("run", content=b"#!/usr/bin/notpython\n")
        self.assertEqual(unrelated["language"], "unknown")

    def test_override_uses_conjunctive_repo_path_and_name_selectors(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overrides.json"
            path.write_text(json.dumps({"material_types": [{
                "id": "financial-material", "priority": 1, "value": "data",
                "match": [{"repository_ids": ["42"], "path_globs": ["special/*"], "extensions": ["md"]}],
            }]}))
            classifier = load_rules(overrides_path=path)
            self.assertEqual(classifier.classify("special/a.md", "42")["material_type"], "data")
            for name, repo_id in (("elsewhere/a.md", "42"), ("special/a.py", "42"),
                                  ("special/nested/a.md", "42"), ("special/a.md", "43")):
                with self.subTest(name=name, repo_id=repo_id):
                    self.assertEqual(classifier.classify(name, repo_id)["material_type"], "unknown")
            self.assertNotEqual(classifier.fingerprint, self.classifier.fingerprint)
            self.assertEqual(classifier.fingerprint, load_rules(overrides_path=path).fingerprint)

    def test_protected_rules_require_scope_and_public_values(self):
        rule = {"id": "restricted", "priority": 1, "value": "data", "match": [{"path_globs": ["special/**"]}]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overrides.json"
            path.write_text(json.dumps({"material_types": [rule]}))
            with self.assertRaisesRegex(ValueError, "require repository IDs"):
                load_rules(overrides_path=path)
            rule["match"][0]["repository_ids"] = ["42"]
            rule["value"] = "private-label"
            path.write_text(json.dumps({"material_types": [rule]}))
            with self.assertRaisesRegex(ValueError, "rule priority or value"):
                load_rules(overrides_path=path)

    def test_precedence_uses_only_the_winning_tier(self):
        formats = {"extensions": {}, "names": {}, "name_prefixes": {}}
        origins = {"origins": [], "generations": []}
        match = [{"path_globs": ["**"]}]
        a = {"id": "a", "priority": 1, "match": match, "value": "data"}
        b = {"id": "b", "priority": 1, "match": match, "value": "research"}
        c = {"id": "c", "priority": 2, "match": match, "value": "documentation"}
        for rules in ([a, b], [b, a]):
            self.assertEqual(Classifier(formats, {"material_types": rules}, origins).classify("x.md")["material_type"], "unknown")
        for rules in ([a, b, c], [c, a, b], [b, c, a]):
            self.assertEqual(Classifier(formats, {"material_types": rules}, origins).classify("x.md")["material_type"], "documentation")
        with self.assertRaisesRegex(ValueError, "valid and unique"):
            Classifier(formats, {"material_types": [a, a]}, origins)

    def test_backslash_is_a_filename_character(self):
        result = self.classifier.classify("tests\\main.py")
        self.assertEqual(result["material_type"], "unknown")

    def test_gitlink_has_no_blob_language_or_text(self):
        result = self.classifier.classify("vendor/module", git_entry_kind="gitlink")
        self.assertEqual(result["format"], "gitlink")
        self.assertEqual(result["language"], "none")
        self.assertEqual(result["content_kind"], "not_applicable")

    def test_unavailable_git_kind_stays_unknown(self):
        result = self.classifier.classify("src/main.py", git_entry_kind="unknown")
        self.assertEqual(result["git_kind"], "unknown")
        self.assertEqual(result["format"], "python")
        self.assertEqual(result["content_kind"], "unknown")

    def test_material_classifier_never_reads_portfolio_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("formats.json", "material_types.json", "origins.json"):
                shutil.copyfile(RULES_ROOT / name, root / name)
            sample = "observations/daily/2026/2026-12-01.csv"
            before = load_rules(root)
            (root / "repository_groups.json").write_text("intentionally invalid")
            after = load_rules(root)
            self.assertEqual(before.fingerprint, after.fingerprint)
            self.assertEqual(before.classify(sample, "1381835317"), after.classify(sample, "1381835317"))

    def test_duplicate_json_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overrides.json"
            path.write_text('{"origins":[],"origins":[]}')
            with self.assertRaisesRegex(ValueError, "Duplicate key"):
                load_rules(overrides_path=path)


class PortfolioClassificationTests(unittest.TestCase):
    def test_explicit_and_unassigned_other_repositories(self):
        groups = load_repository_groups()
        self.assertEqual({key: len(members) for key, members in groups.sectors.items()}, {
            "platforms": 3, "intelligent_architecture_infrastructure": 2, "cognitive_engineering": 14,
            "data": 6, "business": 3, "trading": 3, "others": 1,
        })
        self.assertEqual(groups.sector("1169689333"), "platforms")
        self.assertEqual(groups.sector("990158962"), "trading")
        self.assertEqual(groups.sector("1169689579"), "trading")
        self.assertEqual(groups.sector("1423739485"), "trading")
        self.assertEqual(groups.sector("347684425"), "business")
        self.assertEqual(groups.sector("1381835317"), "data")
        self.assertEqual(groups.sector("1144531837"), "data")
        self.assertEqual(groups.sector("1371796532"), "others")
        self.assertTrue(groups.assigned("1371796532"))
        self.assertEqual(list(groups.sector_labels)[-1], "others")
        for identifier in ("1457151892", "1460005411", "1463067557"):
            self.assertEqual(groups.sector(identifier), "others")
            self.assertFalse(groups.assigned(identifier))

    def test_taxonomy_version_tracks_sector_order_and_membership(self):
        config = json.loads((RULES_ROOT / "repository_groups.json").read_text())
        before = load_repository_groups()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "groups.json"
            path.write_text(json.dumps(config, separators=(",", ":")))
            self.assertEqual(load_repository_groups(path).version, before.version)

            sectors = config["sectors"]
            config["sectors"] = {"data": sectors["data"], **sectors}
            path.write_text(json.dumps(config))
            reordered = load_repository_groups(path)
            self.assertNotEqual(reordered.version, before.version)

            sectors["others"]["members"]["1463067557"] = "Tablinum"
            path.write_text(json.dumps(config))
            updated = load_repository_groups(path)
            self.assertNotEqual(updated.version, reordered.version)
            self.assertTrue(updated.assigned("1463067557"))

    def test_distinct_grouping_and_material_scope(self):
        groups = load_repository_groups()
        armada = groups.cohort_members("armada")
        methodology = groups.cohort_members("methodology")
        extended = groups.cohort_members("methodology_extended")
        self.assertEqual(armada, {"1124795931", "1423739485", "1169689579", "1169689333", "990158962"})
        self.assertEqual(methodology, {"1341646865", "1353779596", "1414868554", "1423739485"})
        self.assertEqual(len(extended), 15)
        self.assertTrue(methodology < extended)
        self.assertEqual(len(groups.cohort_members("armada", "methodology")), 8)
        knowledge = groups.material_views["cognitive_knowledge_bases"]
        self.assertEqual(knowledge.candidate_repositories, methodology | {"1252551768", "1169689579", "1124795931", "1144531837"})
        self.assertIsNone(groups.material_views["programming"].candidate_repositories)

    def test_primary_sector_is_unique(self):
        config = json.loads((RULES_ROOT / "repository_groups.json").read_text())
        config["sectors"]["trading"]["members"]["1169689333"] = "Lepilot"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "groups.json"
            path.write_text(json.dumps(config))
            with self.assertRaisesRegex(ValueError, "only one primary sector"):
                load_repository_groups(path)


if __name__ == "__main__":
    unittest.main()
