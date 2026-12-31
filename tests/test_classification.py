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

    def test_file_type_and_functional_role_are_independent(self):
        research = self.classifier.classify("research/model.md")
        data = self.classifier.classify("reports/financial.md")
        self.assertEqual(research["file_type"], data["file_type"])
        self.assertEqual(research["role"], "research")
        self.assertEqual(data["role"], "data")
        self.assertEqual(self.classifier.classify("src/architecture.md")["role"], "unknown")
        self.assertEqual(self.classifier.classify("src/main.py")["role"], "implementation")
        self.assertEqual(self.classifier.classify("logo.png")["role"], "unknown")
        self.assertEqual(self.classifier.classify("assets/logo.png")["role"], "assets")
        self.assertEqual(self.classifier.classify("docs/logo.png")["role"], "documentation")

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
                self.assertEqual(self.classifier.classify(path)["role"], role)

    def test_known_names_and_compound_extensions(self):
        for path, file_type in {
            "Dockerfile": "dockerfile", "dockerfile.private.md": "dockerfile",
            "Makefile": "makefile", "CMakeLists.txt": "cmake", "README.md": "md",
            ".env.example": "dotenv", ".gitignore": ".gitignore", ".editorconfig": ".editorconfig",
            "DATA.TAR.GZ": "tar.gz", "config.YAML": "yaml", "config.yml": "yml",
        }.items():
            with self.subTest(path=path):
                self.assertEqual(self.classifier.classify(path)["file_type"], file_type)

    def test_unknown_suffix_never_enters_public_categories(self):
        result = self.classifier.classify("report.internal-project-codename")
        self.assertEqual(result["file_type"], "other")
        self.assertIn(result["file_type"], self.classifier.file_type_categories)
        self.assertEqual(self.classifier.classify(".private-project")["file_type"], "unknown")

    def test_collected_data_role_is_repository_and_path_scoped(self):
        for path in ("observations/2026/2026-12-01.csv", "observations/repositories/2/2026-12-01.csv",
                     "observations/daily/2026/2026-12-01.csv", "metadata/repositories.csv"):
            with self.subTest(path=path):
                self.assertEqual(self.classifier.classify(path, "1381835317")["role"], "collected_data")
                self.assertEqual(self.classifier.classify(path, "2")["role"], "unknown")
        self.assertEqual(self.classifier.classify("observations/README.md", "1381835317")["role"], "documentation")

    def test_stock_output_is_exactly_the_joint_tuple(self):
        self.assertEqual(tuple(self.classifier.classify("x.py")), DIMENSIONS)
        self.assertEqual(self.classifier.classify("x.xlsx")["file_type"], "xlsx")
        self.assertEqual(self.classifier.classify("x.docx")["file_type"], "docx")

    def test_content_kind_does_not_guess_from_filename(self):
        self.assertEqual(self.classifier.classify("image.png")["kind"], "unknown")
        self.assertEqual(content_kind(b""), "text")
        self.assertEqual(content_kind("Привет\n".encode()), "text")
        self.assertEqual(content_kind(b"\x89PNG\r\n\x1a\n"), "binary")
        self.assertEqual(content_kind(b"a\x00b"), "binary")
        self.assertEqual(content_kind(b"\xff\xfea\x00"), "text")
        self.assertEqual(content_kind(b"\xff\xfea"), "unknown")
        self.assertEqual(content_kind(b"\xff"), "unknown")
        self.assertEqual(content_kind(None), "unknown")

    def test_shebang_content_does_not_change_formal_file_type(self):
        classified = self.classifier.classify("run", content=b"#!/usr/bin/env python3\nprint(1)\n")
        self.assertEqual(classified["file_type"], "unknown")
        self.assertEqual(classified["kind"], "text")

    def test_override_uses_conjunctive_repo_path_and_name_selectors(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overrides.json"
            path.write_text(json.dumps({"roles": [{
                "id": "financial-material", "priority": 1, "value": "data",
                "match": [{"repository_ids": ["42"], "path_globs": ["special/*"], "file_types": ["md"]}],
            }]}))
            classifier = load_rules(overrides_path=path)
            self.assertEqual(classifier.classify("special/a.md", "42")["role"], "data")
            for name, repo_id in (("elsewhere/a.md", "42"), ("special/a.py", "42"),
                                  ("special/nested/a.md", "42"), ("special/a.md", "43")):
                with self.subTest(name=name, repo_id=repo_id):
                    self.assertEqual(classifier.classify(name, repo_id)["role"], "unknown")
            self.assertNotEqual(classifier.fingerprint, self.classifier.fingerprint)
            self.assertEqual(classifier.fingerprint, load_rules(overrides_path=path).fingerprint)

    def test_protected_rules_require_scope_and_public_values(self):
        rule = {"id": "restricted", "priority": 1, "value": "data", "match": [{"path_globs": ["special/**"]}]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overrides.json"
            path.write_text(json.dumps({"roles": [rule]}))
            with self.assertRaisesRegex(ValueError, "require repository IDs"):
                load_rules(overrides_path=path)
            rule["match"][0]["repository_ids"] = ["42"]
            rule["value"] = "private-label"
            path.write_text(json.dumps({"roles": [rule]}))
            with self.assertRaisesRegex(ValueError, "rule priority or value"):
                load_rules(overrides_path=path)

    def test_precedence_uses_only_the_winning_tier(self):
        file_types = {"extensions": [], "names": {}, "name_prefixes": {}}
        match = [{"path_globs": ["**"]}]
        a = {"id": "a", "priority": 1, "match": match, "value": "data"}
        b = {"id": "b", "priority": 1, "match": match, "value": "research"}
        c = {"id": "c", "priority": 2, "match": match, "value": "documentation"}
        for rules in ([a, b], [b, a]):
            self.assertEqual(Classifier(file_types, {"roles": rules}).classify("x.md")["role"], "unknown")
        for rules in ([a, b, c], [c, a, b], [b, c, a]):
            self.assertEqual(Classifier(file_types, {"roles": rules}).classify("x.md")["role"], "documentation")
        with self.assertRaisesRegex(ValueError, "valid and unique"):
            Classifier(file_types, {"roles": [a, a]})

    def test_backslash_is_a_filename_character(self):
        result = self.classifier.classify("tests\\main.py")
        self.assertEqual(result["role"], "unknown")

    def test_reference_kinds_take_precedence_over_blob_content(self):
        gitlink = self.classifier.classify("vendor/module.py", git_entry_kind="gitlink")
        self.assertEqual((gitlink["file_type"], gitlink["kind"]), ("unknown", "gitlink"))
        symlink = self.classifier.classify("link.py", git_entry_kind="symlink", content=b"target\n")
        self.assertEqual((symlink["file_type"], symlink["kind"]), ("py", "symlink"))

    def test_unavailable_git_kind_stays_unknown(self):
        result = self.classifier.classify("src/main.py", git_entry_kind="unknown")
        self.assertEqual((result["file_type"], result["kind"]), ("py", "unknown"))

    def test_material_classifier_never_reads_analytical_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("file_types.json", "material_roles.json"):
                shutil.copyfile(RULES_ROOT / name, root / name)
            sample = "observations/2026/2026-12-01.csv"
            before = load_rules(root)
            for name in ("repository_groups.json", "languages.json", "format_groups.json"):
                (root / name).write_text("intentionally invalid")
            after = load_rules(root)
            self.assertEqual(before.fingerprint, after.fingerprint)
            self.assertEqual(before.classify(sample, "1381835317"), after.classify(sample, "1381835317"))

    def test_duplicate_json_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "overrides.json"
            path.write_text('{"roles":[],"roles":[]}')
            with self.assertRaisesRegex(ValueError, "Duplicate key"):
                load_rules(overrides_path=path)


class PortfolioClassificationTests(unittest.TestCase):
    def test_explicit_and_unassigned_other_repositories(self):
        groups = load_repository_groups()
        self.assertEqual({key: len(members) for key, members in groups.sectors.items()}, {
            "platforms": 6, "intelligent_architecture_infrastructure": 2, "cognitive_engineering": 15,
            "data": 3, "business": 3, "trading": 5, "others": 3,
        })
        self.assertEqual(groups.chart_labels["platforms"], "Platforms & Systems")
        self.assertEqual(groups.sector("1169689333"), "platforms")
        self.assertEqual(groups.sector("1457151892"), "platforms")
        self.assertEqual(groups.sector("1144531837"), "platforms")
        self.assertEqual(groups.sector("1518780296"), "platforms")
        self.assertEqual(groups.sector("1518496066"), "cognitive_engineering")
        self.assertEqual(groups.sector("990158962"), "trading")
        self.assertEqual(groups.sector("1169689579"), "trading")
        self.assertEqual(groups.sector("1423739485"), "trading")
        self.assertEqual(groups.sector("347684425"), "trading")
        self.assertEqual(groups.sector("344921764"), "trading")
        self.assertEqual(groups.sectors["business"], {"1016958961", "1485145222", "1493781934"})
        self.assertEqual(groups.sector("1381835317"), "others")
        self.assertIn("1169024420", groups.sectors["others"])
        self.assertTrue(groups.assigned("1381835317"))
        self.assertEqual(groups.sector("1371796532"), "others")
        self.assertTrue(groups.assigned("1371796532"))
        self.assertEqual(list(groups.sector_labels)[-1], "others")
        for identifier in ("1460005411", "1463067557", "9999999999"):
            self.assertEqual(groups.sector(identifier), "others")
            self.assertFalse(groups.assigned(identifier))
        self.assertEqual(groups.repository_color("9999999999"), groups.sector_colors["others"])
        self.assertEqual(groups.projects_for("9999999999"), ())

    def test_repository_groups_follow_sector_order_and_membership(self):
        config = json.loads((RULES_ROOT / "repository_groups.json").read_text())
        before = load_repository_groups()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "groups.json"
            path.write_text(json.dumps(config, separators=(",", ":")))
            self.assertEqual(load_repository_groups(path), before)

            sectors = config["sectors"]
            config["sectors"] = {"data": sectors["data"], **sectors}
            path.write_text(json.dumps(config))
            reordered = load_repository_groups(path)
            self.assertEqual(next(iter(reordered.sector_labels)), "data")
            self.assertEqual(reordered.sectors, before.sectors)

            config["repositories"]["1463067557"]["sector"] = "others"
            path.write_text(json.dumps(config))
            updated = load_repository_groups(path)
            self.assertFalse(reordered.assigned("1463067557"))
            self.assertTrue(updated.assigned("1463067557"))

    def test_distinct_grouping_and_material_scope(self):
        groups = load_repository_groups()
        capital = groups.cohort_members("capital_management")
        methodology = groups.cohort_members("methodology")
        extended = groups.cohort_members("methodology_extended")
        self.assertEqual(capital, {"1124795931", "1169024420", "1423739485", "1169689579", "1169689333", "990158962"})
        self.assertEqual(groups.projects_for("1169024420"), ("capital_management",))
        self.assertEqual(groups.cohort_members("cybersecurity"), {"1414868554"})
        self.assertEqual(groups.cohort_members("private"), {"1463067557", "1485145222", "1371796532", "1493781934"})
        self.assertEqual(groups.projects_for("1423739485"), ("capital_management",))
        self.assertEqual(groups.projects_for("1414868554"), ("cybersecurity",))
        self.assertEqual(groups.projects_for("1463067557"), ("private",))
        self.assertEqual(groups.projects_for("1341646865"), ())
        self.assertEqual(methodology, {"1341646865", "1353779596", "1414868554", "1423739485"})
        self.assertEqual(len(extended), 16)
        self.assertIn("1518496066", extended)
        self.assertTrue(methodology < extended)
        self.assertEqual(groups.cohort_members("capital_management", "methodology"), capital | methodology)
        knowledge = groups.material_views["cognitive_knowledge_bases"]
        self.assertEqual(knowledge.candidate_repositories, methodology | {"1252551768", "1169689579", "1124795931", "1144531837"})
        self.assertIsNone(groups.material_views["programming"].candidate_repositories)

    def test_shades_follow_the_sector_and_stay_fixed_across_renames_and_reordering(self):
        config = json.loads((RULES_ROOT / "repository_groups.json").read_text())
        rid = "1169689333"
        config["repositories"][rid].update(name="Renamed", shade=50)
        config["repositories"]["1252551768"]["shade"] = 0
        config["repositories"] = dict(reversed(config["repositories"].items()))
        config["sectors"]["platforms"]["color"] = "#115599"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "groups.json"
            path.write_text(json.dumps(config))
            changed = load_repository_groups(path)
            self.assertEqual(changed.repository_color(rid), "#88aacc")
            self.assertEqual(changed.repository_color("1252551768"), "#115599")
            self.assertEqual(changed.projects_for(rid), ("capital_management",))
            config["repositories"][rid]["sector"] = "data"
            config["sectors"]["data"]["color"] = "#ff1133"
            path.write_text(json.dumps(config))
            moved = load_repository_groups(path)
            self.assertEqual(moved.repository_color(rid), "#ff8899")
            self.assertEqual(moved.projects_for(rid), changed.projects_for(rid))

    def test_portfolio_rejects_bad_colors_sectors_and_project_memberships(self):
        original = (RULES_ROOT / "repository_groups.json").read_text()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "groups.json"
            for section, key, field, value, reason in (
                ("repositories", "1169689333", "sector", ["trading", "platforms"], "one known primary sector"),
                ("repositories", "1169689333", "sector", "missing", "one known primary sector"),
                ("repositories", "1169689333", "shade", 101, "shade percentage"),
                ("repositories", "1169689333", "shade", True, "shade percentage"),
                ("repositories", "1169689333", "projects", ["private", "private"], "duplicate project"),
                ("repositories", "1169689333", "projects", ["unknown"], "unknown"),
                ("sectors", "platforms", "color", "#abcxy0", "RRGGBB"),
                ("projects", "private", "symbol", "", "visible symbol"),
                ("projects", "private", "symbol", json.loads(original)["projects"]["capital_management"]["symbol"],
                 "visible symbol"),
            ):
                with self.subTest(field=field, value=value):
                    config = json.loads(original)
                    config[section][key][field] = value
                    path.write_text(json.dumps(config))
                    with self.assertRaisesRegex(ValueError, reason):
                        load_repository_groups(path)

    def test_remainder_prefixes_are_case_insensitive_and_cannot_match_everything_by_accident(self):
        config = json.loads((RULES_ROOT / "repository_groups.json").read_text())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "groups.json"
            for bad in ([""], [" "], [" padded"], "pilot", [42]):
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "remainder prefixes"):
                    path.write_text(json.dumps({**config, "remainder_prefixes": bad}))
                    load_repository_groups(path)
            path.write_text(json.dumps({**config, "remainder_prefixes": ["My-Pilot"]}))
            self.assertEqual(load_repository_groups(path).remainder_prefixes, ("my-pilot",))


if __name__ == "__main__":
    unittest.main()
