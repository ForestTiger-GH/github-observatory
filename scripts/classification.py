"""Deterministic material classification without source execution or retained paths."""

from __future__ import annotations

import fnmatch
import hashlib
import json
from pathlib import Path
from typing import Any


DIMENSIONS = (
    "file_extension", "file_format", "language", "material_type",
    "material_origin", "git_entry_kind", "content_kind",
)
MATERIAL_TYPES = frozenset({
    "implementation", "tests", "documentation", "specification", "research",
    "knowledge", "data", "configuration", "automation", "build", "assets",
    "other", "unknown",
})
ORIGIN_ORDER = ("generated", "vendored", "imported", "first_party", "unknown")
DEFAULT_RULES = Path(__file__).resolve().parent.parent / "classification" / "rules.json"
ASSIGNABLE = frozenset({"file_format", "language", "material_type", "material_origin"})


def content_kind(content: bytes | None, git_entry_kind: str = "file") -> str:
    """Classify supplied bytes; filenames and absent patches are not binary evidence."""
    if git_entry_kind == "gitlink":
        return "not_applicable"
    if content is None:
        return "unknown"
    if content.startswith((b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")):
        return "unknown"  # These encodings are outside the UTF-8 text profile.
    magic = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"PK\x03\x04",
             b"%PDF-", b"\x7fELF", b"\x00asm", b"SQLite format 3\x00", b"Rar!\x1a\x07", b"\x1f\x8b")
    if b"\x00" in content or content.startswith(magic):
        return "binary"
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return "unknown"
    # UTF-8 decodability alone does not turn control-dominated content into text.
    controls = sum(ord(c) < 32 and c not in "\t\n\r\f" for c in text)
    return "binary" if text and controls / len(text) > 0.05 else "text"


class Classifier:
    """One fixed vocabulary and a fingerprint over public rules and private overrides."""

    def __init__(self, rules: dict[str, Any], overrides: dict[str, Any] | None = None):
        self._data = rules
        self._overrides = overrides or {}
        self.version = str(rules.get("version") or "classifier-v1")
        canonical = json.dumps({"rules": rules, "overrides": self._overrides},
                               sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        self.fingerprint = hashlib.sha256(canonical.encode()).hexdigest()
        self._formats = rules.get("formats", {})
        self._names = rules.get("known_names", {})
        self.extension_categories = frozenset(self._formats) | {"none", "other"}
        self._rules = [(r, False) for r in rules.get("rules", [])]
        self._rules += [(r, True) for r in self._overrides.get("rules", [])]
        self._families = {spec["format"]: spec["family"] for spec in self._formats.values()}
        self._families.update({"dockerfile": "build", "makefile": "build", "cmake": "build",
                               "dotenv": "configuration", "gitignore": "configuration",
                               "gitattributes": "configuration", "requirements": "configuration"})
        public_formats = {spec.get("format") for spec in (*self._formats.values(), *self._names.values())}
        public_languages = {spec.get("language") for spec in (*self._formats.values(), *self._names.values())}
        for rule in rules.get("rules", []):
            public_formats.add(rule.get("assign", {}).get("file_format"))
            public_languages.add(rule.get("assign", {}).get("language"))
        seen = set()
        for rule, private in self._rules:
            key = (private, rule.get("id"))
            if not rule.get("id") or key in seen:
                raise ValueError("Classification rule IDs must be unique and nonempty")
            seen.add(key)
            if not isinstance(rule.get("priority"), int) or not rule.get("match"):
                raise ValueError("Classification rule needs priority and a bounded matcher")
            if set(rule.get("match", {})) - {"repository_ids", "path_globs", "name_globs", "extensions", "format_families", "case_sensitive"}:
                raise ValueError("Unknown classification matcher")
            for dimension, value in rule.get("assign", {}).items():
                if dimension not in ASSIGNABLE or not isinstance(value, str) or not value:
                    raise ValueError("Unknown or empty classification assignment")
                if dimension == "material_type" and value not in MATERIAL_TYPES:
                    raise ValueError("Unknown material type")
                if dimension == "material_origin" and value not in ORIGIN_ORDER:
                    raise ValueError("Unknown material origin")
                if private and dimension == "file_format" and value not in public_formats | {"none", "unknown"}:
                    raise ValueError("Private overrides require a public file-format category")
                if private and dimension == "language" and value not in public_languages | {"none", "unknown"}:
                    raise ValueError("Private overrides require a public language category")

    def format_family(self, file_format: str) -> str:
        return self._families.get(file_format, "unknown")

    def classify(self, path: str, repo_id: str = "", git_entry_kind: str = "file",
                 content: bytes | None = None) -> dict[str, str]:
        if git_entry_kind not in {"file", "symlink", "gitlink", "unknown"}:
            raise ValueError("Unknown Git entry kind")
        if not isinstance(path, str) or not path or "\x00" in path:
            raise ValueError("A source path is required for temporary classification")
        # Backslashes are valid Git filename bytes, not Windows separators.
        name = path.rsplit("/", 1)[-1]
        lower = name.lower()
        suffixes = [key for key in self._formats if lower.endswith("." + key)]
        extension = max(suffixes, key=len) if suffixes else (
            lower.rsplit(".", 1)[-1] if "." in lower.lstrip(".") else "none")
        spec = self._formats.get(extension, {})
        known = self._names.get(lower, {})
        if lower.startswith("dockerfile."):
            known = self._names.get("dockerfile", {})
        if lower.startswith(".env."):
            known = self._names.get(".env", {})
        result = {
            "file_extension": extension, "file_format": known.get("format", spec.get("format", "unknown")),
            "language": known.get("language", spec.get("language", "unknown")),
            "material_type": known.get("material_type", "unknown"), "material_origin": "unknown",
            "git_entry_kind": git_entry_kind, "content_kind": content_kind(content, git_entry_kind),
        }
        choices: dict[str, tuple[int, str]] = {}
        if known.get("material_type"):
            choices["material_type"] = (10000, known["material_type"])
        origins = set()
        for rule, private in self._rules:
            if not self._matches(rule["match"], path, name, extension, result["file_format"], str(repo_id)):
                continue
            priority = rule["priority"] + (100000 if private else 0)
            for dimension, value in rule.get("assign", {}).items():
                if dimension == "material_origin":
                    origins.add(value)
                    continue
                previous = choices.get(dimension)
                if previous is not None and priority == previous[0] and value != previous[1]:
                    raise ValueError("Conflicting same-priority classification rules")
                if previous is None or priority > previous[0]:
                    choices[dimension] = (priority, value)
        for dimension, (_, value) in choices.items():
            result[dimension] = value
        result["material_origin"] = next((origin for origin in ORIGIN_ORDER if origin in origins), "unknown")
        if content is not None and result["language"] == "unknown" and content.startswith(b"#!"):
            line = content.split(b"\n", 1)[0].decode("ascii", errors="ignore").lower()
            for token, fmt, language in (("python", "python", "Python"), ("bash", "shell", "Bash"),
                                         ("node", "javascript", "JavaScript"), ("/sh", "shell", "Bash")):
                if token in line:
                    result["file_format"], result["language"] = fmt, language
                    break
        if git_entry_kind == "gitlink":
            result["file_format"], result["language"] = "gitlink", "none"
        if extension not in self.extension_categories:
            result["file_extension"] = "other"
        return result

    def _matches(self, match: dict[str, Any], path: str, name: str, extension: str,
                 file_format: str, repo_id: str) -> bool:
        ids = match.get("repository_ids")
        if ids and repo_id not in {str(value) for value in ids}:
            return False
        sensitive = match.get("case_sensitive", False)
        candidate_path, candidate_name = (path, name) if sensitive else (path.lower(), name.lower())
        conditions = []
        for key, candidate in (("path_globs", candidate_path), ("name_globs", candidate_name)):
            if key in match:
                patterns = match[key] if sensitive else [p.lower() for p in match[key]]
                conditions.append(any(fnmatch.fnmatchcase(candidate, pattern) for pattern in patterns))
        if "extensions" in match:
            conditions.append(extension in match["extensions"])
        if "format_families" in match:
            conditions.append(self.format_family(file_format) in match["format_families"])
        # Alternative path/name/format selectors express one rule's recognition set.
        return any(conditions) if conditions else bool(ids)


def load_rules(path: str | Path | None = None, overrides_path: str | Path | None = None) -> Classifier:
    rules = json.loads(Path(path or DEFAULT_RULES).read_text(encoding="utf-8"))
    overrides = json.loads(Path(overrides_path).read_text(encoding="utf-8")) if overrides_path else None
    return Classifier(rules, overrides)
