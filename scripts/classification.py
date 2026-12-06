"""Classify transient Git endpoints using bounded public material labels."""

from __future__ import annotations

import fnmatch
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path


DIMENSIONS = ("file_type", "role", "kind")
FILE_ROLES = frozenset({
    "implementation", "tests", "documentation", "specification", "research",
    "knowledge", "data", "collected_data", "configuration", "automation", "build", "assets",
    "other", "unknown",
})
_BLOB_KINDS = frozenset({"text", "binary", "unknown"})
_GIT_ENTRY_KINDS = frozenset({"file", "symlink", "gitlink", "unknown"})
KINDS = _BLOB_KINDS | {"symlink", "gitlink"}

RULES_ROOT = Path(__file__).resolve().parents[1] / "classification"
MEASUREMENT_RULE_FILES = ("file_types.json", "material_roles.json", "text_encodings.json")
_FILE_TYPE_SECTIONS = frozenset({"extensions", "names", "name_prefixes"})
_RULE_FIELDS = frozenset({"repository_ids", "path_globs", "name_globs", "file_types"})
_CODE = re.compile(r"[a-z0-9][a-z0-9_.-]*", re.ASCII)
_FILE_TYPE = re.compile(r"\.?[a-z0-9][a-z0-9_.-]{0,62}", re.ASCII)
_REPOSITORY_ID = re.compile(r"[1-9][0-9]*", re.ASCII)


def _json_object(contents: bytes) -> dict:
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate key in classification configuration")
            result[key] = value
        return result

    try:
        result = json.loads(contents.decode("utf-8"), object_pairs_hook=unique_object)
    except (UnicodeError, json.JSONDecodeError):
        raise ValueError("Malformed classification configuration") from None
    if not isinstance(result, dict):
        raise ValueError("Classification configuration requires a JSON object")
    return result


def read_json(path: Path) -> dict:
    return _json_object(path.read_bytes())


def measurement_rules_digest(contents: dict[str, bytes | None]) -> str:
    """Identify the loaded files, allowing Git's line-ending conversion on checkout."""
    digest = hashlib.sha256()
    for name in MEASUREMENT_RULE_FILES:
        data = contents[name]
        if data is not None:
            data = data.replace(b"\r\n", b"\n")
        digest.update(name.encode("ascii") + b"\0")
        if data is not None:
            digest.update(hashlib.sha256(data).digest())
    return digest.hexdigest()


ENCODING_MARKS = (
    (b"\xff\xfe\x00\x00", "utf-32-le"), (b"\x00\x00\xfe\xff", "utf-32-be"),
    (b"\xff\xfe", "utf-16-le"), (b"\xfe\xff", "utf-16-be"), (b"\xef\xbb\xbf", "utf-8"),
)
BINARY_MAGIC = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"PK\x03\x04",
                b"%PDF-", b"\x7fELF", b"\x00asm", b"SQLite format 3\x00", b"Rar!\x1a\x07", b"\x1f\x8b")
CONTROL_CHARACTERS = re.compile(r"[\x01-\x08\x0b\x0e-\x1f]")


def text_encoding(prefix: bytes, default: str = "utf-8") -> str:
    """Use a byte-order mark or an explicit source encoding."""
    return next((encoding for mark, encoding in ENCODING_MARKS if prefix.startswith(mark)), default)


def measured_content_kind(prefix: bytes, has_nul: bool, valid: bool, codepoints: int, controls: int) -> str:
    if prefix.startswith(BINARY_MAGIC) or has_nul:
        return "binary"
    if not valid:
        return "unknown"
    return "binary" if controls * 20 > codepoints else "text"


def content_kind(content: bytes | None, default_encoding: str = "utf-8") -> str:
    """Identify known content from supplied bytes, without interpreting a Git diff flag."""
    if content is None:
        return "unknown"
    encoding = text_encoding(content, default_encoding)
    try:
        text = content.decode(encoding).removeprefix("\ufeff")
    except UnicodeDecodeError:
        return measured_content_kind(content, encoding in ("utf-8", "cp1251") and b"\x00" in content, False, 0, 0)
    controls = sum(1 for _ in CONTROL_CHARACTERS.finditer(text))
    return measured_content_kind(content, "\x00" in text, True, len(text), controls)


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
    file_types: frozenset[str]
    case_sensitive: bool

    def matches(self, path: tuple[str, ...], lower_path: tuple[str, ...],
                file_type: str, repo_id: str) -> bool:
        candidate = path if self.case_sensitive else lower_path
        return (
            (not self.repository_ids or repo_id in self.repository_ids)
            and (not self.path_globs or any(_path_matches(candidate, pattern) for pattern in self.path_globs))
            and (not self.name_globs or any(pattern.fullmatch(candidate[-1]) for pattern in self.name_globs))
            and (not self.file_types or file_type in self.file_types)
        )


@dataclass(frozen=True)
class Rule:
    priority: tuple[bool, int]
    clauses: tuple[Clause, ...]
    value: str


class Classifier:
    """Resolve bounded formal types and contextual roles for transient Git paths."""

    def __init__(self, file_types: dict, material_roles: dict, overrides: dict | None = None,
                 text_encodings: dict | None = None, *, rules_digest: str = ""):
        self.rules_digest = rules_digest
        self._load_file_types(file_types)
        if set(material_roles) != {"roles"}:
            raise ValueError("Unexpected material role rule sections")
        protected = {} if overrides is None else overrides
        if set(protected) - {"roles"}:
            raise ValueError("Unexpected protected material role rule sections")
        seen: set[str] = set()
        self._rules = self._load_rules(material_roles["roles"], False, seen)
        self._rules.extend(self._load_rules(protected.get("roles", []), True, seen))
        self._text_encodings = {} if text_encodings is None else text_encodings
        if not isinstance(self._text_encodings, dict):
            raise ValueError("Invalid source text encoding rules")
        for repository_id, paths in self._text_encodings.items():
            if not isinstance(repository_id, str) or not _REPOSITORY_ID.fullmatch(repository_id) or not isinstance(paths, dict):
                raise ValueError("Invalid source text encoding rule")
            if any(not isinstance(path, str) or "\0" in path or encoding != "cp1251"
                   or any(part in ("", ".", "..") for part in path.split("/")) for path, encoding in paths.items()
            ):
                raise ValueError("Invalid source text encoding rule")
        self._text_encodings = {repository_id: paths.copy() for repository_id, paths in self._text_encodings.items()}
        basis = json.dumps(
            (file_types, material_roles, protected, self._text_encodings),
            sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        )
        policy = hashlib.sha256(Path(__file__).read_bytes())
        policy.update(b"\0")
        policy.update(basis.encode("ascii"))
        self.fingerprint = policy.hexdigest()

    def _load_file_types(self, file_types: dict) -> None:
        if set(file_types) != _FILE_TYPE_SECTIONS:
            raise ValueError("Unexpected file type sections")
        reserved = {"unknown", "other"}
        extensions = file_types["extensions"]
        if not isinstance(extensions, list) or any(
            not isinstance(value, str) or not _FILE_TYPE.fullmatch(value)
            or value.startswith(".") or value.endswith(".") or value in reserved for value in extensions
        ) or len(extensions) != len(set(extensions)):
            raise ValueError("Invalid file type extensions")
        for section in ("names", "name_prefixes"):
            table = file_types[section]
            if not isinstance(table, dict) or any(
                not isinstance(pattern, str) or not _FILE_TYPE.fullmatch(pattern) or not isinstance(value, str)
                or not _FILE_TYPE.fullmatch(value) or value.endswith(".") or value in reserved
                for pattern, value in table.items()
            ):
                raise ValueError("Invalid named file type")
        self._names = file_types["names"].copy()
        self._prefixes = file_types["name_prefixes"].copy()
        self.file_type_categories = frozenset(extensions) | set(self._names.values()) | set(self._prefixes.values()) | reserved
        self._suffix_order = tuple(sorted(extensions, key=lambda suffix: (-len(suffix), suffix)))
        self._prefix_order = tuple(sorted(self._prefixes, key=lambda prefix: (-len(prefix), prefix)))

    def _load_rules(self, rules, protected: bool, seen: set[str]) -> list[Rule]:
        if not isinstance(rules, list):
            raise ValueError("A material rule section requires a JSON array")
        result = []
        for rule in rules:
            if not isinstance(rule, dict) or set(rule) != {"id", "priority", "match", "value"}:
                raise ValueError("Unexpected material rule fields")
            rule_id, priority, matches, value = (rule[key] for key in ("id", "priority", "match", "value"))
            if not isinstance(rule_id, str) or not _CODE.fullmatch(rule_id) or rule_id in seen:
                raise ValueError("Material rule IDs must be valid and unique")
            seen.add(rule_id)
            if type(priority) is not int or priority < 0 or not isinstance(value, str) or value not in FILE_ROLES:
                raise ValueError("Invalid material rule priority or value")
            if not isinstance(matches, list) or not matches:
                raise ValueError("A material rule requires at least one match clause")
            clauses = tuple(self._load_clause(match, protected) for match in matches)
            result.append(Rule((protected, priority), clauses, value))
        return result

    def _load_clause(self, match, protected: bool) -> Clause:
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
        file_types = _validated_strings(match["file_types"]) if "file_types" in match else []
        if not all(_valid_path_glob(pattern) for pattern in paths) or any("/" in pattern for pattern in names):
            raise ValueError("Invalid Git path or filename glob")
        if set(file_types) - self.file_type_categories:
            raise ValueError("Unknown file type selector")
        if not sensitive:
            paths = [pattern.lower() for pattern in paths]
            names = [pattern.lower() for pattern in names]
        return Clause(
            frozenset(repos),
            tuple(tuple(None if part == "**" else re.compile(fnmatch.translate(part))
                        for part in pattern.split("/")) for pattern in paths),
            tuple(re.compile(fnmatch.translate(pattern)) for pattern in names),
            frozenset(file_types), sensitive,
        )

    def _file_type(self, name: str) -> str:
        if name in self._names:
            return self._names[name]
        for prefix in self._prefix_order:
            if name.startswith(prefix):
                return self._prefixes[prefix]
        return next((suffix for suffix in self._suffix_order if name.endswith("." + suffix)),
                    "other" if "." in name.lstrip(".") else "unknown")

    def encoding(self, path: str, repo_id: str = "") -> str:
        return self._text_encodings.get(str(repo_id), {}).get(path, "utf-8")

    def classify(self, path: str, repo_id: str = "", git_entry_kind: str = "file",
                 content: bytes | None = None, *, inspected_kind: str | None = None) -> dict[str, str]:
        if git_entry_kind not in _GIT_ENTRY_KINDS:
            raise ValueError("Unknown Git entry kind")
        if inspected_kind is not None and inspected_kind not in _BLOB_KINDS:
            raise ValueError("Unknown content kind")
        if not isinstance(path, str) or not path or "\x00" in path:
            raise ValueError("A Git path is required for temporary classification")
        segments = tuple(path.split("/"))
        if any(segment in ("", ".", "..") for segment in segments):
            raise ValueError("Invalid Git path")
        lower = tuple(segment.lower() for segment in segments)
        file_type = "unknown" if git_entry_kind == "gitlink" else self._file_type(lower[-1])
        kind = ((inspected_kind or content_kind(content, self.encoding(path, repo_id)))
                if git_entry_kind == "file" else git_entry_kind)
        return {
            "file_type": file_type,
            "role": self._resolve(segments, lower, file_type, str(repo_id)),
            "kind": kind,
        }

    def _resolve(self, path: tuple[str, ...], lower_path: tuple[str, ...],
                 file_type: str, repo_id: str) -> str:
        priority = None
        values = set()
        for rule in self._rules:
            if priority is not None and rule.priority < priority:
                continue
            if any(clause.matches(path, lower_path, file_type, repo_id) for clause in rule.clauses):
                if priority is None or rule.priority > priority:
                    priority = rule.priority
                    values.clear()
                values.add(rule.value)
        # A tie between distinct roles establishes ambiguity.
        return next(iter(values)) if len(values) == 1 else "unknown"


def load_rules(path: str | Path | None = None, overrides_path: str | Path | None = None) -> Classifier:
    directory = Path(path) if path is not None else RULES_ROOT
    overrides = read_json(Path(overrides_path)) if overrides_path is not None else None
    file_types, roles, encodings = MEASUREMENT_RULE_FILES
    contents = {name: (directory / name).read_bytes() for name in (file_types, roles)}
    encoding_path = directory / encodings
    contents[encodings] = encoding_path.read_bytes() if encoding_path.is_file() else None
    return Classifier(
        _json_object(contents[file_types]), _json_object(contents[roles]), overrides,
        _json_object(contents[encodings]) if contents[encodings] is not None else None,
        rules_digest=measurement_rules_digest(contents),
    )
