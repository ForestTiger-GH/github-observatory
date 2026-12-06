"""The finite observation catalog and its statistical scope."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


MATERIAL_AXES = ("file_type", "role", "kind")
CHANNELS = ("non_merge", "merge_first_parent")
STATUSES = ("complete", "partial", "unavailable", "not_observed", "not_applicable")
KEY_FIELDS = ("repository_id", "metric", *MATERIAL_AXES, "channel", "item")
OPERATIONS = (
    "files_added", "files_modified", "files_deleted", "files_renamed", "files_copied",
    "files_type_changed", "files_unknown",
)


@dataclass(frozen=True)
class Metric:
    """One unit of evidence with a defined population and legal reduction."""

    family: str
    grain: str
    temporal: str
    reduction: str
    unit: str
    coverage: str = ""

    @property
    def control(self) -> bool:
        return self.reduction == "control"

    @property
    def material(self) -> bool:
        return self.grain in ("material", "material_channel")

    @property
    def channel(self) -> bool:
        return self.grain in ("channel", "material_channel")


def _catalog() -> dict[str, Metric]:
    result: dict[str, Metric] = {}

    def add(
        names: str | tuple[str, ...], family: str, grain: str, temporal: str,
        reduction: str, unit: str, coverage: str = "",
    ) -> None:
        descriptor = Metric(family, grain, temporal, reduction, unit, coverage)
        for name in (names,) if isinstance(names, str) else names:
            result[name] = descriptor

    add("coverage.discovery", "discovery", "portfolio", "discovery", "control", "repositories")
    add("repository_present", "discovery", "repository", "discovery", "identity", "presence", "coverage.discovery")

    add("coverage.metadata", "metadata", "repository", "snapshot", "control", "status")
    add("github_repository_size_kb", "metadata", "repository", "snapshot", "selection", "github_kb", "coverage.metadata")
    add("github_pushed_at", "github_push", "repository", "snapshot", "selection", "instant")
    for metric, unit in (("stars", "stars"), ("forks", "forks"), ("subscribers", "subscribers")):
        add(metric, "metadata", "repository", "snapshot", "selection", unit, "coverage.metadata")

    add("coverage.history", "history", "repository", "event", "control", "commits")
    add("coverage.history_channel", "history", "channel", "event", "control", "status")
    add("commits", "history", "channel", "event", "additive", "commits", "coverage.history")
    add("coverage.history_refresh", "history_refresh", "repository", "event", "control", "status")
    add("coverage.reconstructed_range", "reconstructed_range", "reconstructed_range", "event", "control", "status")
    add("history.empty", "history", "channel", "event", "form", "marker")

    for name in ("legacy_observed_commits", "legacy_commits_with_unknown_changed_files"):
        add(name, "legacy", "repository", "event", "additive", "commits")
    add("legacy_changed_file_occurrences", "legacy", "repository", "event", "additive", "occurrences")
    add("legacy_reachable_commits", "legacy", "repository", "snapshot", "selection", "commits")

    add("coverage.stock_reachable", "stock", "repository", "snapshot", "control", "status")
    add("coverage.stock_tree", "stock", "repository", "snapshot", "control", "tree_entries")
    add("coverage.stock_files_detail", "stock", "material", "snapshot", "control", "files")
    add("coverage.stock_bytes", "stock", "material", "snapshot", "control", "files")
    add("coverage.stock_text", "stock", "material", "snapshot", "control", "files")
    add("coverage.stock_lfs", "stock", "material", "snapshot", "control", "files")

    add("reachable_commits", "stock", "repository", "snapshot", "selection", "commits", "coverage.stock_reachable")
    add("directories_present", "stock", "repository", "snapshot", "selection", "directories", "coverage.stock_tree")
    add("symlinks_present", "stock", "repository", "snapshot", "selection", "files", "coverage.stock_tree")
    add("gitlinks_present", "stock", "repository", "snapshot", "selection", "gitlinks", "coverage.stock_tree")
    add("files_present", "stock", "material", "snapshot", "selection", "files", "coverage.stock_files_detail")
    add("file_bytes_present", "stock", "material", "snapshot", "selection", "bytes", "coverage.stock_bytes")
    add("text_lines_present", "stock", "material", "snapshot", "selection", "lines", "coverage.stock_text")
    add("text_characters_present", "stock", "material", "snapshot", "selection", "codepoints", "coverage.stock_text")
    add("lfs_declared_payload_bytes_present", "stock", "material", "snapshot", "selection", "bytes", "coverage.stock_lfs")

    add("coverage.flow_operations", "flow", "material_channel", "event", "control", "occurrences")
    add("coverage.flow_paths", "flow", "channel", "event", "control", "paths")
    for side in ("before", "after"):
        add(f"coverage.flow_{side}", "flow", "material_channel", "event", "control", "endpoints")
        add(f"file_bytes_{side}", "flow", "material_channel", "event", "additive", "bytes", f"coverage.flow_{side}")
    for direction, policy in (("added", "inserted"), ("deleted", "removed")):
        control = f"coverage.flow_text_{policy}"
        add(control, "flow", "material_channel", "event", "control", "endpoints")
        for prefix, unit in (("lines", "lines"), ("characters", "codepoints"), ("text_bytes", "bytes")):
            add(f"{prefix}_{direction}", "flow", "material_channel", "event", "additive", unit, control)
    add(OPERATIONS + ("file_change_occurrences",), "flow", "material_channel", "event", "additive", "occurrences", "coverage.flow_operations")
    add("unique_changed_paths", "flow", "channel", "event", "path_days", "paths", "coverage.flow_paths")
    add("flow.empty", "flow", "channel", "event", "form", "marker")

    add("coverage.github_languages", "languages", "repository", "snapshot", "control", "items")
    add("github_language_bytes", "languages", "language", "snapshot", "selection", "bytes", "coverage.github_languages")
    add(("coverage.state", "coverage.state_reconstructed"), "state_check", "state_family",
        "snapshot", "control", "status")
    add("coverage.state_cohort", "state_check", "state_cohort", "snapshot", "form", "marker")
    for family in ("views", "clones"):
        control = f"coverage.traffic_{family}"
        add(control, family, "repository", "event", "control", "status")
        add(family, family, "repository", "event", "additive", family, control)
        add(f"unique_{family}", family, "repository", "event", "unique", family, control)
    for family, prefix in (("referrers", "referrer"), ("paths", "path")):
        control = f"coverage.traffic_{family}"
        add(control, family, "repository", "rolling", "control", "items")
        add(f"{prefix}_views", family, "item", "rolling", "selection", "views", control)
        add(f"{prefix}_unique_views", family, "item", "rolling", "unique", "visitors", control)
        add(f"{prefix}_rank", family, "item", "rolling", "selection", "position", control)
    return result


METRICS = MappingProxyType(_catalog())
FAMILIES = frozenset(metric.family for metric in METRICS.values())

# Fixed scalar populations whose complete control makes an omitted amount zero.
# Vectors use their own population coverage and never invent an item coordinate.
SPARSE_SCALARS = MappingProxyType({
    "coverage.metadata": ("github_repository_size_kb", "stars", "forks", "subscribers"),
    "coverage.stock_tree": ("directories_present", "symlinks_present", "gitlinks_present"),
    "coverage.stock_reachable": ("reachable_commits",),
    "coverage.history": ("commits",),
    "coverage.traffic_views": ("views", "unique_views"),
    "coverage.traffic_clones": ("clones", "unique_clones"),
})


def observation_key(row: Mapping[str, str]) -> tuple[str, ...]:
    return tuple(row.get(field, "") for field in KEY_FIELDS)


def coverage_key(row: Mapping[str, str], *, material: bool = False) -> tuple[str, ...] | None:
    """Address the common scope, or its optional joint material exception."""
    coverage = METRICS[row["metric"]].coverage
    if not coverage:
        return None
    descriptor = METRICS[coverage]
    key = {
        "metric": coverage,
        "repository_id": row.get("repository_id", "") if descriptor.grain != "portfolio" else "",
        "channel": row.get("channel", "") if descriptor.channel else "",
    }
    if material and descriptor.material:
        key.update({axis: row.get(axis, "") for axis in MATERIAL_AXES})
    return observation_key(key)
