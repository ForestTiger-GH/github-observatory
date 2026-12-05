"""Read the owner's portfolio taxonomy for analysis of existing observations."""

from __future__ import annotations

import hashlib
import json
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
    version: str
    sectors: Mapping[str, frozenset[str]]
    sector_labels: Mapping[str, str]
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


def _entries(section, fields: set[str]):
    if not isinstance(section, dict):
        raise ValueError("A portfolio section requires a JSON object")
    labels = set()
    for code, entry in section.items():
        if code == "pending" or not _CODE.fullmatch(code) or not isinstance(entry, dict) or set(entry) != fields:
            raise ValueError("Unexpected portfolio entry")
        label = entry["label"]
        if not _text(label) or label in labels:
            raise ValueError("Portfolio labels must be distinct and nonempty")
        labels.add(label)
        yield code, entry


def load_repository_groups(path: Path | str | None = None) -> RepositoryGroups:
    """Load portfolio sectors and cohorts without changing collection scope."""
    document = read_json(Path(path) if path is not None else RULES_ROOT / "repository_groups.json")
    if set(document) != {"sectors", "cohorts", "material_views"}:
        raise ValueError("Unexpected portfolio group sections")

    sectors = {}
    sector_labels = {}
    sector_by_repository = {}
    reference_labels = {}
    for code, entry in _entries(document["sectors"], {"label", "members"}):
        members = entry["members"]
        if not isinstance(members, dict) or any(not _text(label) for label in members.values()):
            raise ValueError("Sector members require ID keys and reference labels")
        identifiers = _members(list(members))
        if identifiers & sector_by_repository.keys():
            raise ValueError("A repository can have only one primary sector")
        sectors[code] = identifiers
        sector_labels[code] = entry["label"]
        sector_by_repository.update(dict.fromkeys(identifiers, code))
        reference_labels.update(members)
    if not sectors or next(reversed(sectors)) != _UNASSIGNED_SECTOR:
        raise ValueError("The Others sector must be declared last")

    cohorts = {}
    cohort_labels = {}
    for code, entry in _entries(document["cohorts"], {"label", "members"}):
        cohorts[code] = _members(entry["members"])
        cohort_labels[code] = entry["label"]

    views = {}
    for code, entry in _entries(document["material_views"], {"label", "candidate_repositories", "required_evidence"}):
        candidates = entry["candidate_repositories"]
        evidence = entry["required_evidence"]
        if not _text(evidence):
            raise ValueError("A material view declares its required evidence")
        views[code] = MaterialView(entry["label"], None if candidates is None else _members(candidates), evidence)

    payload = json.dumps(
        {"sector_order": list(sectors), "taxonomy": document},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    version = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return RepositoryGroups(
        version,
        MappingProxyType(sectors), MappingProxyType(sector_labels), MappingProxyType(cohorts),
        MappingProxyType(cohort_labels), MappingProxyType(views), MappingProxyType(reference_labels),
        MappingProxyType(sector_by_repository),
    )
