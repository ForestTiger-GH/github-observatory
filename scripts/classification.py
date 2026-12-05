"""Classify transient Git endpoints using bounded public material labels."""

from __future__ import annotations

import fnmatch
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path


DIMENSIONS = (
    "language", "extension", "format", "material_type", "origin", "generation",
    "git_kind", "content_kind",
)
MATERIAL_TYPES = frozenset({
    "implementation", "tests", "documentation", "specification", "research",
    "knowledge", "data", "configuration", "automation", "build", "assets",
    "other", "unknown",
})
ORIGINS = frozenset({"first_party", "vendored", "imported", "unknown"})
GENERATIONS = frozenset({"generated", "not_generated", "unknown"})
GIT_KINDS = frozenset({"file", "symlink", "gitlink", "unknown"})
CONTENT_KINDS = frozenset({"text", "binary", "not_applicable", "unknown"})

RULES_ROOT = Path(__file__).resolve().parents[1] / "classification"
_FORMAT_TABLES = frozenset({"extensions", "names", "name_prefixes"})
_RULE_FIELDS = frozenset({"repository_ids", "path_globs", "name_globs", "extensions", "format_families"})
_RULE_AXES = {
    "material_types": MATERIAL_TYPES,
    "origins": ORIGINS,
    "generations": GENERATIONS,
}
_CODE = re.compile(r"[a-z0-9][a-z0-9_.-]*", re.ASCII)
_REPOSITORY_ID = re.compile(r"[1-9][0-9]*", re.ASCII)
_LANGUAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 +#.\-]{0,62}", re.ASCII)


def read_json(path: Path) -> dict:
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate key in classification configuration")
            result[key] = value
        return result

    try:
        result = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (UnicodeError, json.JSONDecodeError):
        raise ValueError("Malformed classification configuration") from None
    if not isinstance(result, dict):
        raise ValueError("Classification configuration requires a JSON object")
    return result


ENCODING_MARKS = (b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")
BINARY_MAGIC = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"PK\x03\x04",
                b"%PDF-", b"\x7fELF", b"\x00asm", b"SQLite format 3\x00", b"Rar!\x1a\x07", b"\x1f\x8b")
CONTROL_CHARACTERS = re.compile(r"[\x01-\x08\x0b\x0e-\x1f]")


def measured_content_kind(prefix: bytes, has_nul: bool, utf8: bool, codepoints: int, controls: int) -> str:
    if prefix.startswith(ENCODING_MARKS):
        return "unknown"
    if has_nul or prefix.startswith(BINARY_MAGIC):
        return "binary"
    if not utf8:
        return "unknown"
    return "binary" if controls * 20 > codepoints else "text"


def content_kind(content: bytes | None, git_entry_kind: str = "file") -> str:
    """Identify known content from supplied bytes, without interpreting a Git diff flag."""
    if git_entry_kind == "gitlink":
        return "not_applicable"
    if content is None:
        return "unknown"
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return measured_content_kind(content, b"\x00" in content, False, 0, 0)
    controls = sum(1 for _ in CONTROL_CHARACTERS.finditer(text))
    return measured_content_kind(content, "\x00" in text, True, len(text), controls)



def _shebang_format(content: bytes | None) -> tuple[str, str] | None:
    if content is None or not content.startswith(b"#!"):
        return None
    tokens = content[2:256].split(b"\n", 1)[0].split()
    if not tokens:
        return None
    program = tokens[0].rsplit(b"/", 1)[-1]
    if program == b"env":
        arguments = tokens[2:] if tokens[1:2] == [b"-S"] else tokens[1:]
        program = arguments[0] if arguments else b""
    if re.fullmatch(rb"python(?:[23](?:\.[0-9]+)?)?", program):
        return "python", "Python"
    if program in (b"bash", b"sh"):
        return "shell", "Bash"
    if program in (b"node", b"nodejs"):
        return "javascript", "JavaScript"
    return None


def _validated_strings(values, pattern: re.Pattern | None = None) -> list[str]:
    if not isinstance(values, list) or not values or any(
        not isinstance(value, str) or not value or len(value) > 256 or "\x00" in value
        or (pattern and not pattern.fullmatch(value)) for value in values
    ) or len(values) != len(set(values)):
        raise ValueError("Classification selectors require distinct valid strings")
    return values


def _valid_path_glob(pattern: str) -> bool:
    return all(
        segment not in ("", ".", "..") and ("**" not in segment or segment == "**")
        for segment in pattern.split("/")
    )


def _path_matches(segments: tuple[str, ...], pattern: tuple[re.Pattern | None, ...]) -> bool:
    """Match '*' within one segment and '**' across zero or more segments."""
    positions = {0}
    for matcher in pattern:
        if matcher is None:
            positions = set(range(min(positions), len(segments) + 1))
        else:
            positions = {index + 1 for index in positions
                         if index < len(segments) and matcher.fullmatch(segments[index])}
        if not positions:
            return False
    return len(segments) in positions


@dataclass(frozen=True)
class Clause:
    repository_ids: frozenset[str]
    path_globs: tuple[tuple[re.Pattern | None, ...], ...]
    name_globs: tuple[re.Pattern, ...]
    extensions: frozenset[str]
    format_families: frozenset[str]
    case_sensitive: bool

    def matches(self, path: tuple[str, ...], lower_path: tuple[str, ...],
                extension: str, family: str, repo_id: str) -> bool:
        candidate = path if self.case_sensitive else lower_path
        return (
            (not self.repository_ids or repo_id in self.repository_ids)
            and (not self.path_globs or any(_path_matches(candidate, pattern) for pattern in self.path_globs))
            and (not self.name_globs or any(pattern.fullmatch(candidate[-1]) for pattern in self.name_globs))
            and (not self.extensions or extension in self.extensions)
            and (not self.format_families or family in self.format_families)
        )


@dataclass(frozen=True)
class Rule:
    priority: tuple[bool, int]
    clauses: tuple[Clause, ...]
    value: str


class Classifier:
    """Resolve each material axis against all matching clauses at its winning priority."""

    def __init__(self, formats: dict, material_types: dict, origins: dict, overrides: dict | None = None):
        self._families = {"gitlink": "unknown", "unknown": "unknown"}
        self._load_formats(formats)
        self.extension_categories = frozenset(self._extensions) | {"none", "other"}
        self.format_categories = frozenset(self._families)
        self.language_categories = frozenset(
            value["language"] for table in (self._extensions, self._names, self._prefixes)
            for value in table.values()
        ) | {"none", "unknown"}
        if set(material_types) != {"material_types"} or set(origins) != {"origins", "generations"}:
            raise ValueError("Unexpected material rule sections")
        protected = {} if overrides is None else overrides
        if set(protected) - _RULE_AXES.keys():
            raise ValueError("Unexpected protected material rule sections")
        seen = set()
        public = {**material_types, **origins}
        self._rules = {
            axis: tuple(self._load_rules(public[axis], False, values, seen)
                        + self._load_rules(protected.get(axis, []), True, values, seen))
            for axis, values in _RULE_AXES.items()
        }
        basis = json.dumps(
            (formats, material_types, origins, protected), sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        )
        policy = hashlib.sha256(Path(__file__).read_bytes())
        policy.update(b"\0")
        policy.update(basis.encode("ascii"))
        self.fingerprint = policy.hexdigest()

    def _load_formats(self, formats: dict) -> None:
        if set(formats) != _FORMAT_TABLES:
            raise ValueError("Unexpected material format sections")
        for table_name, table in formats.items():
            if not isinstance(table, dict):
                raise ValueError("A material format section requires a JSON object")
            for pattern, entry in table.items():
                if not _CODE.fullmatch(pattern.lstrip(".")) or pattern != pattern.lower():
                    raise ValueError("Invalid material format pattern")
                if table_name == "extensions" and (pattern.startswith(".") or pattern in {"none", "other"}):
                    raise ValueError("Invalid material extension")
                if not isinstance(entry, dict) or set(entry) != {"format", "language", "family"} or any(
                    not isinstance(value, str) for value in entry.values()
                ):
                    raise ValueError("Invalid material format entry")
                if (not _CODE.fullmatch(entry["format"]) or not _CODE.fullmatch(entry["family"])
                        or not _LANGUAGE.fullmatch(entry["language"]) or entry["format"] in {"gitlink", "unknown"}):
                    raise ValueError("Invalid material format classification")
                if self._families.setdefault(entry["format"], entry["family"]) != entry["family"]:
                    raise ValueError("A material format requires one format family")
        self._extensions = formats["extensions"].copy()
        self._names = formats["names"].copy()
        self._prefixes = formats["name_prefixes"].copy()
        self._suffix_order = tuple(sorted(self._extensions, key=lambda suffix: (-len(suffix), suffix)))
        self._prefix_order = tuple(sorted(self._prefixes, key=lambda prefix: (-len(prefix), prefix)))

    def _load_rules(self, rules, protected: bool, vocabulary: frozenset[str], seen: set[str]) -> list[Rule]:
        if not isinstance(rules, list):
            raise ValueError("A material rule section requires a JSON array")
        result = []
        families = set(self._families.values())
        for rule in rules:
            if not isinstance(rule, dict) or set(rule) != {"id", "priority", "match", "value"}:
                raise ValueError("Unexpected material rule fields")
            rule_id, priority, matches, value = (rule[key] for key in ("id", "priority", "match", "value"))
            if not isinstance(rule_id, str) or not _CODE.fullmatch(rule_id) or rule_id in seen:
                raise ValueError("Material rule IDs must be valid and unique")
            seen.add(rule_id)
            if type(priority) is not int or priority < 0 or not isinstance(value, str) or value not in vocabulary:
                raise ValueError("Invalid material rule priority or value")
            if not isinstance(matches, list) or not matches:
                raise ValueError("A material rule requires at least one match clause")
            clauses = tuple(self._load_clause(match, protected, families) for match in matches)
            result.append(Rule((protected, priority), clauses, value))
        return result

    def _load_clause(self, match, protected: bool, families: set[str]) -> Clause:
        if not isinstance(match, dict) or set(match) - (_RULE_FIELDS | {"case_sensitive"}) or not (
            match.keys() & _RULE_FIELDS
        ):
            raise ValueError("A material rule clause requires a known selector")
        sensitive = match.get("case_sensitive", False)
        if type(sensitive) is not bool:
            raise ValueError("Case sensitivity must be Boolean")
        if protected and ("repository_ids" not in match or "path_globs" not in match):
            raise ValueError("Protected clauses require repository IDs and Git path selectors")
        repos = _validated_strings(match["repository_ids"], _REPOSITORY_ID) if "repository_ids" in match else []
        paths = _validated_strings(match["path_globs"]) if "path_globs" in match else []
        names = _validated_strings(match["name_globs"]) if "name_globs" in match else []
        extensions = _validated_strings(match["extensions"]) if "extensions" in match else []
        format_families = _validated_strings(match["format_families"]) if "format_families" in match else []
        if not all(_valid_path_glob(pattern) for pattern in paths) or any("/" in pattern for pattern in names):
            raise ValueError("Invalid Git path or filename glob")
        if set(extensions) - self.extension_categories or set(format_families) - families:
            raise ValueError("Unknown format selector category")
        if not sensitive:
            paths = [pattern.lower() for pattern in paths]
            names = [pattern.lower() for pattern in names]
        return Clause(
            frozenset(repos),
            tuple(tuple(None if part == "**" else re.compile(fnmatch.translate(part))
                        for part in pattern.split("/")) for pattern in paths),
            tuple(re.compile(fnmatch.translate(pattern)) for pattern in names),
            frozenset(extensions), frozenset(format_families), sensitive,
        )

    def format_family(self, file_format: str) -> str:
        return self._families.get(file_format, "unknown")

    def classify(self, path: str, repo_id: str = "", git_entry_kind: str = "file",
                 content: bytes | None = None, *, inspected_kind: str | None = None) -> dict[str, str]:
        if git_entry_kind not in GIT_KINDS:
            raise ValueError("Unknown Git entry kind")
        if inspected_kind is not None and inspected_kind not in CONTENT_KINDS:
            raise ValueError("Unknown content kind")
        if not isinstance(path, str) or not path or "\x00" in path:
            raise ValueError("A Git path is required for temporary classification")
        segments = tuple(path.split("/"))
        if any(segment in ("", ".", "..") for segment in segments):
            raise ValueError("Invalid Git path")
        lower = tuple(segment.lower() for segment in segments)
        name = lower[-1]
        default = "other" if "." in name.lstrip(".") else "none"
        extension = next((suffix for suffix in self._suffix_order if name.endswith("." + suffix)), default)
        named = self._names.get(name)
        if named is None:
            named = next((self._prefixes[prefix] for prefix in self._prefix_order if name.startswith(prefix)), None)
        detected = named or self._extensions.get(extension)
        file_format = detected["format"] if detected else "unknown"
        language = detected["language"] if detected else "unknown"
        if git_entry_kind == "gitlink":
            file_format, language = "gitlink", "none"
        elif language == "unknown":
            shebang = _shebang_format(content)
            if shebang and shebang[0] in self.format_categories and shebang[1] in self.language_categories:
                file_format, language = shebang
        family = self.format_family(file_format)
        repository_id = str(repo_id)
        purpose, origin, generation = (
            self._resolve(axis, segments, lower, extension, family, repository_id) for axis in _RULE_AXES
        )
        return {
            "language": language, "extension": extension, "format": file_format,
            "material_type": purpose, "origin": origin, "generation": generation,
            "git_kind": git_entry_kind,
            "content_kind": content_kind(content, git_entry_kind) if inspected_kind is None else inspected_kind,
        }

    def _resolve(self, axis: str, path: tuple[str, ...], lower_path: tuple[str, ...],
                 extension: str, family: str, repo_id: str) -> str:
        priority = None
        values = set()
        for rule in self._rules[axis]:
            if priority is not None and rule.priority < priority:
                continue
            if any(clause.matches(path, lower_path, extension, family, repo_id) for clause in rule.clauses):
                if priority is None or rule.priority > priority:
                    priority = rule.priority
                    values.clear()
                values.add(rule.value)
        # Multiple top-priority values establish ambiguity on this axis.
        return next(iter(values)) if len(values) == 1 else "unknown"


def load_rules(path: str | Path | None = None, overrides_path: str | Path | None = None) -> Classifier:
    directory = Path(path) if path is not None else RULES_ROOT
    overrides = read_json(Path(overrides_path)) if overrides_path is not None else None
    return Classifier(
        read_json(directory / "formats.json"),
        read_json(directory / "material_types.json"),
        read_json(directory / "origins.json"),
        overrides,
    )
