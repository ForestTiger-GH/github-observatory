"""Read the owner's portfolio taxonomy for analysis of existing observations."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

from classification import RULES_ROOT, read_json


_CODE = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)
_REPOSITORY_ID = re.compile(r"[1-9][0-9]*", re.ASCII)
_UNASSIGNED_SECTOR = "others"


@dataclass(frozen=True)
class MaterialView:
    label: str
    candidate_repositories: frozenset[str] | None
    required_evidence: str


@dataclass(frozen=True)
class RepositoryGroups:
    sectors: Mapping[str, frozenset[str]]
    sector_labels: Mapping[str, str]
    chart_labels: Mapping[str, str]
    sector_colors: Mapping[str, str]
    shades: Mapping[str, int]
    project_symbols: Mapping[str, str]
    project_color: str
    remainder_color: str
    remainder_prefixes: tuple[str, ...]
    cohorts: Mapping[str, frozenset[str]]
    cohort_labels: Mapping[str, str]
    material_views: Mapping[str, MaterialView]
    reference_labels: Mapping[str, str]
    _sector_by_repository: Mapping[str, str]

    def sector(self, repository_id: str | int) -> str:
        return self._sector_by_repository.get(_repository_id(repository_id), _UNASSIGNED_SECTOR)

    def assigned(self, repository_id: str | int) -> bool:
        """Report whether the owner explicitly placed this repository in a sector."""
        return _repository_id(repository_id) in self._sector_by_repository

    def cohort_members(self, *cohort_ids: str) -> frozenset[str]:
        return frozenset().union(*(self.cohorts[code] for code in cohort_ids))

    def projects_for(self, repository_id: str | int) -> tuple[str, ...]:
        """Return memberships in legend order, independently of the primary sector."""
        rid = _repository_id(repository_id)
        return tuple(code for code in self.project_symbols if rid in self.cohorts[code])

    def repository_color(self, repository_id: str | int) -> str:
        """Mix a fixed percentage of white into the owning sector's RGB color."""
        rid = _repository_id(repository_id)
        color = self.sector_colors[self.sector(rid)]
        shade = self.shades.get(rid, 0)
        channels = bytes.fromhex(color[1:])
        return "#" + bytes(round(c + (255 - c) * shade / 100) for c in channels).hex()


def _text(value) -> bool:
    return isinstance(value, str) and bool(value.strip()) and all(ord(character) >= 32 for character in value)


def _repository_id(value: str | int) -> str:
    identifier = str(value)
    if not _REPOSITORY_ID.fullmatch(identifier):
        raise ValueError("A positive decimal repository ID is required")
    return identifier


def _members(values) -> frozenset[str]:
    if not isinstance(values, list) or any(
        not isinstance(value, str) or not _REPOSITORY_ID.fullmatch(value) for value in values
    ) or len(values) != len(set(values)):
        raise ValueError("Portfolio members require distinct positive decimal repository IDs")
    return frozenset(values)


def _color(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Portfolio colors must use #RRGGBB")
    return value.lower()


def _entries(section, fields: set[str], *, optional: tuple[str, ...] = ()):
    if not isinstance(section, dict):
        raise ValueError("A portfolio section requires a JSON object")
    labels = set()
    for code, entry in section.items():
        if (code == "pending" or not _CODE.fullmatch(code) or not isinstance(entry, dict)
                or set(entry).difference(optional) != fields):
            raise ValueError("Unexpected portfolio entry")
        label = entry["label"]
        if not _text(label) or label in labels:
            raise ValueError("Portfolio labels must be distinct and nonempty")
        labels.add(label)
        yield code, entry


def load_repository_groups(path: Path | str | None = None) -> RepositoryGroups:
    """Load one read-time taxonomy. Projects are also selectable as analytical cohorts."""
    document = read_json(Path(path) if path is not None else RULES_ROOT / "repository_groups.json")
    if set(document) != {"sectors", "projects", "repositories", "project_color", "remainder_color",
                         "remainder_prefixes", "cohorts", "material_views"}:
        raise ValueError("Unexpected portfolio group sections")

    prefixes = document["remainder_prefixes"]
    if not isinstance(prefixes, list) or any(not _text(p) or p != p.strip() for p in prefixes):
        raise ValueError("Portfolio remainder prefixes must be a list of nonempty names")

    sector_labels = {}
    chart_labels = {}
    sector_colors = {}
    for code, entry in _entries(document["sectors"], {"label", "color"}, optional=("chart_label",)):
        sector_labels[code] = entry["label"]
        chart_label = entry.get("chart_label", entry["label"])
        if not _text(chart_label) or chart_label in chart_labels.values():
            raise ValueError("Sector chart labels must be distinct and nonempty")
        chart_labels[code] = chart_label
        sector_colors[code] = _color(entry["color"])
    if not sector_labels or next(reversed(sector_labels)) != _UNASSIGNED_SECTOR:
        raise ValueError("The Others sector must be declared last")

    project_symbols = {}
    cohort_labels = {}
    for code, entry in _entries(document["projects"], {"label", "symbol"}):
        symbol = entry["symbol"]
        if not _text(symbol) or len(symbol) != 1 or not symbol.isprintable() or symbol in project_symbols.values():
            raise ValueError("Each project requires a distinct single visible symbol")
        project_symbols[code] = symbol
        cohort_labels[code] = entry["label"]

    sectors = {code: set() for code in sector_labels}
    projects = {code: set() for code in project_symbols}
    sector_by_repository = {}
    reference_labels = {}
    shades = {}
    if not isinstance(document["repositories"], dict):
        raise ValueError("Repositories must be keyed by stable ID")
    for rid, row in document["repositories"].items():
        _repository_id(rid)
        if (not isinstance(row, dict) or set(row) != {"name", "sector", "shade", "projects"}
                or not _text(row["name"])):
            raise ValueError(f"Invalid portfolio entry for repository {rid}")
        sector = row["sector"]
        if sector is not None:
            if not isinstance(sector, str) or sector not in sectors:
                raise ValueError(f"Repository {rid} requires one known primary sector or null")
            sectors[sector].add(rid)
            sector_by_repository[rid] = sector
        if type(row["shade"]) is not int or not 0 <= row["shade"] <= 100:
            raise ValueError(f"Repository {rid} requires an integer shade percentage from 0 to 100")
        shades[rid] = row["shade"]
        reference_labels[rid] = row["name"]
        if not isinstance(row["projects"], list):
            raise ValueError(f"Repository {rid} requires a project list")
        for project in row["projects"]:
            if not isinstance(project, str) or project not in projects or rid in projects[project]:
                raise ValueError(f"Repository {rid} has an unknown or duplicate project")
            projects[project].add(rid)

    cohorts = {code: frozenset(ids) for code, ids in projects.items()}
    for code, entry in _entries(document["cohorts"], {"label", "members"}):
        if code in cohorts or entry["label"] in cohort_labels.values():
            raise ValueError("Project and cohort codes and labels must be distinct")
        cohorts[code] = _members(entry["members"])
        cohort_labels[code] = entry["label"]

    views = {}
    for code, entry in _entries(document["material_views"], {"label", "candidate_repositories", "required_evidence"}):
        candidates = entry["candidate_repositories"]
        evidence = entry["required_evidence"]
        if not _text(evidence):
            raise ValueError("A material view declares its required evidence")
        views[code] = MaterialView(entry["label"], None if candidates is None else _members(candidates), evidence)

    return RepositoryGroups(
        sectors=MappingProxyType({code: frozenset(ids) for code, ids in sectors.items()}),
        sector_labels=MappingProxyType(sector_labels), chart_labels=MappingProxyType(chart_labels),
        sector_colors=MappingProxyType(sector_colors), shades=MappingProxyType(shades),
        project_symbols=MappingProxyType(project_symbols), project_color=_color(document["project_color"]),
        remainder_color=_color(document["remainder_color"]), remainder_prefixes=tuple(p.casefold() for p in prefixes),
        cohorts=MappingProxyType(cohorts),
        cohort_labels=MappingProxyType(cohort_labels), material_views=MappingProxyType(views),
        reference_labels=MappingProxyType(reference_labels), _sector_by_repository=MappingProxyType(sector_by_repository),
    )
