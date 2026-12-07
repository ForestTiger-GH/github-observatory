"""Verify a reconstruction candidate directly against its pinned Git objects."""

from __future__ import annotations

import argparse
import codecs
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter, OrderedDict, defaultdict
from functools import lru_cache, partial

import daily
import publish
from classification import content_kind, load_rules, text_encoding
from materials import GitObjects, LFS_MAX_BYTES, _lfs_size
from metrics import CHANNELS, MATERIAL_AXES
from native_work import OID, NativeWork, check_disk, git_process, isolated_env
from reconstruct import _positive, default_workspace
from state import _atomic_json


OPERATIONS = {
    "A": "files_added", "D": "files_deleted", "M": "files_modified", "R": "files_renamed",
    "C": "files_copied", "T": "files_type_changed",
}
FLOW_TEXT = {
    "removed": ("lines_deleted", "characters_deleted", "text_bytes_deleted"),
    "inserted": ("lines_added", "characters_added", "text_bytes_added"),
}
STOCK_TEXT = ("text_lines_present", "text_characters_present", "lfs_declared_payload_bytes_present")
FLOW_PHYSICAL = (*OPERATIONS.values(), "files_unknown", "file_bytes_before", "file_bytes_after")
HUNK = re.compile(rb"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
STOCK_BLOB_CACHE_SIZE = 65_536


class SourceMismatch(ValueError):
    """An independently checked candidate quantity disagrees with primary evidence."""


class VerificationLimit(SourceMismatch):
    """A resource limit prevented completion of an independent check."""


def _must(condition: bool, code: str) -> None:
    if not condition:
        raise SourceMismatch(code)


def _digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git(args, *, repo=None, cwd=None, valid=(0,), input_data=None, output=subprocess.PIPE,
         git_timeout=300, deadline=None, disk_limits=None, memory=None):
    env = isolated_env()
    env.pop("OBSERVATORY_NATIVE_TOKEN", None)
    env.pop("OBSERVATORY_TOKEN", None)
    command = ["git", "--no-pager", "-c", "protocol.allow=never", "-c", f"core.attributesFile={os.devnull}"]
    if repo is not None:
        command.extend(("-C", str(repo)))
    if cwd is not None:
        env["GIT_CEILING_DIRECTORIES"] = str(cwd.parent)
    end = time.monotonic() + git_timeout
    timeout_code = "verification_git_timeout"
    if deadline is not None and deadline <= end:
        end, timeout_code = deadline, "verification_run_budget"
    try:
        with git_process([*command, *args], cwd=cwd, env=env, input_data=input_data,
                         deadline=end, timeout_code=timeout_code, memory=memory,
                         disk=disk_limits[0] if disk_limits else None,
                         disk_limits=disk_limits) as (process, errors):
            if output == subprocess.PIPE:
                result = process.stdout.read()
            else:
                shutil.copyfileobj(process.stdout, output)
            status = process.wait()
            errors.seek(0)
            _must(status in valid and not errors.read(1), "verification_git_failed")
    except RuntimeError as error:
        reason = str(error)
        if reason == timeout_code:
            raise VerificationLimit(reason) from None
        if reason == "disk_budget":
            raise VerificationLimit("verification_disk_budget") from None
        raise SourceMismatch("verification_git_unavailable") from None
    except OSError:
        raise SourceMismatch("verification_git_unavailable") from None
    return result if output == subprocess.PIPE else status


def _utc_day(timestamp: str) -> str:
    return dt.datetime.fromtimestamp(int(timestamp), tz=dt.timezone.utc).date().isoformat()


def _graph(git, head, pinned):
    if not head:
        _must(pinned.get("total_commits") == 0, "empty_source_unproven")
        return {}, {}
    _must(bool(OID.fullmatch(head)), "invalid_source_pin")
    _must(git("rev-parse", "--is-shallow-repository").strip() == b"false", "shallow_source_graph")
    actual_tree = git("rev-parse", "--verify", f"{head}^{{tree}}").decode("ascii").strip()
    _must(actual_tree == pinned["tree_oid"], "source_tree_pin_mismatch")
    dates, members = {}, defaultdict(list)
    all_parents = set()
    for line in git("rev-list", "--timestamp", "--parents", head, "--").decode("ascii").splitlines():
        stamp, oid, *parents = line.split()
        _must(oid not in dates, "duplicate_source_commit")
        day = _utc_day(stamp)
        dates[oid] = day
        all_parents.update(parents)
        members[day, CHANNELS[int(len(parents) > 1)]].append((oid, parents[0] if parents else None))
    total = int(git("rev-list", "--count", head, "--"))
    _must(head in dates and total == len(dates) == pinned["total_commits"]
          and all_parents <= dates.keys(), "incomplete_source_graph")
    # Git supplies the first-parent order itself. Prefix minima retain only dates
    # on which an older commit can actually become the selected day-end state.
    states = {}
    upper = "9999-12-31"
    for oid in git("rev-list", "--first-parent", head, "--").decode("ascii").splitlines():
        day = dates[oid]
        if day < upper:
            states[day] = oid
            upper = day
    return members, states


def _rows_by_key(rows):
    return {row["metric"]: row for row in rows if not any(row[axis] for axis in MATERIAL_AXES)}


def _required_amount(rows, metric, expected):
    row = _rows_by_key(rows).get(metric, {})
    _must(row.get("status") == "complete" and row.get("value") == str(expected), metric)


def _control(rows, name, measured, missing=0, *, empty=False):
    row = _rows_by_key(rows).get(name, {})
    status = "partial" if missing else "complete" if measured or empty else "not_applicable"
    amount = str(measured) if measured or status == "complete" else ""
    _must(row.get("status") == status and row.get("value") == amount, name)
    if missing:
        _must(row.get("expected") == str(measured + missing)
              and row.get("reason", "") in {"", "unsupported_encoding"}, name)


def _vectors(rows, expected, metrics, *, detailed):
    actual = Counter()
    for row in rows:
        metric = row["metric"]
        if metric in metrics and row["file_type"]:
            dimensions = tuple(row[axis] for axis in MATERIAL_AXES)
            actual[(metric, dimensions if detailed else dimensions[:2])] += int(row["value"])
    for metric in metrics:
        _must({key: value for key, value in actual.items() if key[0] == metric and value}
              == {key: value for key, value in expected.items() if key[0] == metric and value}, metric)


def _dimensions(classifier, endpoint, rid, kind, detailed):
    mode, _oid, path = endpoint
    entry_kind = {"120000": "symlink", "160000": "gitlink"}.get(mode, "file")
    selected = classifier.classify(path, rid, entry_kind, inspected_kind=kind)
    return tuple(selected[axis] for axis in MATERIAL_AXES[:3 if detailed else 2])


def _blobs(git, sizes):
    """Read exact immutable blob bytes, bounding the amount held in each Git result."""
    batch, total = [], 0

    def read_batch(oids):
        response = git("cat-file", "--batch", input_data=("\n".join(oids) + "\n").encode("ascii"))
        position = 0
        for oid in oids:
            cutoff = response.find(b"\n", position)
            size = sizes[oid]
            _must(cutoff >= 0 and response[position:cutoff].split() == [oid.encode(), b"blob", str(size).encode()],
                  "missing_source_blob")
            end = cutoff + 1 + size
            _must(response[end:end + 1] == b"\n", "invalid_source_blob")
            yield oid, response[cutoff + 1:end]
            position = end + 1
        _must(position == len(response), "invalid_source_blob")

    for oid, size in sizes.items():
        if batch and (len(batch) == 128 or total + size > 16 * 1024**2):
            yield from read_batch(batch)
            batch, total = [], 0
        batch.append(oid)
        total += size
    if batch:
        yield from read_batch(batch)


def _blob_sizes(git, oids, fetch_blobs=None):
    if not oids:
        return {}

    def read(wanted):
        requested = sorted(wanted)
        _must(all(OID.fullmatch(oid) for oid in requested), "invalid_source_blob")
        query = ("\n".join(requested) + "\n").encode("ascii")
        lines = git("cat-file", "--batch-check", input_data=query).decode("ascii").splitlines()
        _must(len(lines) == len(requested), "invalid_source_blob")
        found = {}
        for oid, line in zip(requested, lines, strict=True):
            columns = line.split()
            if columns == [oid, "missing"]:
                continue
            _must(len(columns) == 3 and columns[:2] == [oid, "blob"] and columns[2].isdecimal(),
                  "invalid_source_blob")
            found[oid] = int(columns[2])
        return found

    sizes = read(oids)
    missing = sorted(oids - sizes.keys())
    if missing and fetch_blobs is not None:
        try:
            for offset in range(0, len(missing), 64):
                fetch_blobs(missing[offset:offset + 64])
        except RuntimeError as error:
            if str(error) == "run_budget":
                raise VerificationLimit("verification_run_budget") from None
            if str(error) == "disk_budget":
                raise VerificationLimit("verification_disk_budget") from None
            raise SourceMismatch("verification_blob_acquisition_failed") from None
        sizes.update(read(missing))
    _must(sizes.keys() == oids, "missing_source_blob")
    return sizes


def _text(content, default):
    # Reuse the encoding and content admission policy, while measuring the
    # actual bytes independently from the collector's streaming counters.
    kind = content_kind(content, default)
    encoding = text_encoding(content[:4], default)
    return kind, content.decode(encoding) if kind == "text" else "", encoding


def _line_count(text):
    return text.count("\n") + int(bool(text) and not text.endswith("\n"))


def _line_amounts(source, encoding):
    decoder = codecs.getincrementaldecoder("utf-8")()
    characters, size = 0, 0
    while chunk := source.readline(128 * 1024):
        text = decoder.decode(chunk)
        characters += len(text)
        size += len(text.encode(encoding))
        if text.endswith("\n"):
            yield characters, size
            characters, size = 0, 0
    if characters:
        yield characters, size


def _hunks(patch):
    while line := patch.readline(4096):
        if match := HUNK.match(line):
            yield zip(match.groups()[::2], match.groups()[1::2], strict=True)
        while line and not line.endswith(b"\n"):
            line = patch.readline(4096)


def _text_edits(before, after, scratch, diff_git=_git):
    absence = (0, 0, 0)
    if before == after:
        return absence, absence
    if before is None or after is None:
        return tuple(reading[2] if reading else absence for reading in (before, after))
    totals = [[0, 0, 0], [0, 0, 0]]
    old, old_encoding, _ = before
    new, new_encoding, _ = after
    consumed = [0, 0]
    with (tempfile.TemporaryFile(dir=scratch) as patch,
          old.open("rb") as old_lines, new.open("rb") as new_lines):
        code = diff_git(("diff", "--no-index", "--text", "--no-ext-diff", "--no-textconv", "--no-renames",
                         "--diff-algorithm=myers", "--no-indent-heuristic", "--no-color", "--unified=0",
                         "--inter-hunk-context=0", "--", str(old), str(new)), cwd=scratch, valid=(0, 1), output=patch)
        if code == 0:
            return absence, absence
        patch.seek(0)
        readers = _line_amounts(old_lines, old_encoding), _line_amounts(new_lines, new_encoding)
        for ranges in _hunks(patch):
            for side, (start, count) in enumerate(ranges):
                count = int(count) if count else 1
                if not count:
                    continue
                start = int(start) - 1
                _must(start >= consumed[side], "invalid_source_diff")
                for position in range(consumed[side], start + count):
                    amounts = next(readers[side], None)
                    _must(amounts is not None, "invalid_source_diff")
                    if position >= start:
                        totals[side][0] += 1
                        totals[side][1] += amounts[0]
                        totals[side][2] += amounts[1]
                consumed[side] = start + count
    _must(totals[0][0] or totals[1][0], "invalid_source_diff")
    return totals


def _tree(git, oid, classifier, rid, detailed, blob_cache, fetch_blobs=None):
    topology, facts, coverage = Counter(), Counter(), Counter()
    blobs = []
    for token in git("ls-tree", "-r", "-t", "-z", "--full-tree", oid).split(b"\0")[:-1]:
        header, path = token.split(b"\t", 1)
        mode, kind, blob = header.decode("ascii").split()
        topology["total"] += 1
        if kind == "tree":
            topology["directories_present"] += 1
        elif kind == "commit":
            topology["gitlinks_present"] += 1
        else:
            _must(kind == "blob", "invalid_source_tree")
            topology["symlinks_present"] += mode == "120000"
            blobs.append((mode, blob, path.decode("utf-8", "surrogateescape")))
    paths = defaultdict(list)
    sizes = _blob_sizes(git, {endpoint[1] for endpoint in blobs}, fetch_blobs)
    for endpoint in blobs:
        size = sizes[endpoint[1]]
        if detailed and endpoint[0] != "120000":
            key = endpoint[1], classifier.encoding(endpoint[2], rid)
            paths[key].append((endpoint, size))
        else:
            dimensions = _dimensions(classifier, endpoint, rid, None, detailed)
            facts["files_present", dimensions] += 1
            facts["file_bytes_present", dimensions] += size
    requested, defaults = {}, defaultdict(list)
    for (blob, default), entries in paths.items():
        if (blob, default) in blob_cache:
            blob_cache.move_to_end((blob, default))
        else:
            requested[blob] = entries[0][1]
            defaults[blob].append(default)
    for blob, content in _blobs(git, requested):
        declaration = (_lfs_size(content) or 0) if len(content) < LFS_MAX_BYTES else 0
        for default in defaults[blob]:
            kind, text, _ = _text(content, default)
            blob_cache[blob, default] = kind, _line_count(text), len(text), declaration
    for key, entries in paths.items():
        kind, lines, characters, declaration = blob_cache[key]
        for endpoint, size in entries:
            dimensions = _dimensions(classifier, endpoint, rid, kind, detailed)
            facts["files_present", dimensions] += 1
            facts["file_bytes_present", dimensions] += size
            coverage["lfs"] += 1
            facts[STOCK_TEXT[2], dimensions] += declaration
            if kind == "text":
                coverage["text"] += 1
                facts[STOCK_TEXT[0], dimensions] += lines
                facts[STOCK_TEXT[1], dimensions] += characters
            elif kind == "unknown":
                coverage["unknown_text"] += 1
    while len(blob_cache) > STOCK_BLOB_CACHE_SIZE:
        blob_cache.popitem(last=False)
    coverage["files"] = len(blobs)
    return topology, facts, coverage


def _changed(git, before, after, *, exact_moves=True):
    options = ("-M100%", "-C100%", "--find-copies-harder") if exact_moves else ("--no-renames",)
    roots = (f"{before}^{{tree}}", f"{after}^{{tree}}") if before else ("--root", after)
    source = git("diff-tree", "--no-commit-id", "--no-abbrev", "-r", "-z", "--raw", "--no-ext-diff",
                 "--no-textconv", "--ignore-submodules=none", *options, *roots, "--")
    fields = iter(source.split(b"\0")[:-1])
    for header in fields:
        old_mode, new_mode, old_oid, new_oid, action = header[1:].decode("ascii").split()
        old_path = next(fields).decode("utf-8", "surrogateescape")
        new_path = next(fields).decode("utf-8", "surrogateescape") if action[0] in "RC" else old_path
        yield action[0], (old_mode, old_oid, old_path) if old_mode != "000000" else None, \
            (new_mode, new_oid, new_path) if new_mode != "000000" else None


def _net_change(git, before, after, fetch_blobs=None):
    changes = list(_changed(git, before, after, exact_moves=False))
    groups = [[entry for change in changes if (entry := change[side]) and entry[0] != "160000"] for side in (1, 2)]
    sizes = _blob_sizes(git, {entry[1] for group in groups for entry in group}, fetch_blobs)
    return len(groups[1]) - len(groups[0]), sum(sizes[entry[1]] for entry in groups[1]) - sum(
        sizes[entry[1]] for entry in groups[0])


def _flow(git, members, classifier, rid, detailed, scratch, *, fetch_blobs=None, diff_git=_git, disk_limits=None):
    changes = [change for oid, parent in members for change in _changed(git, parent, oid)]
    endpoints = {entry for _action, *sides in changes for entry in sides if entry}
    sizes = _blob_sizes(git, {oid for mode, oid, _path in endpoints if mode != "160000"}, fetch_blobs)
    by_oid = defaultdict(list)
    for endpoint in endpoints:
        by_oid[endpoint[1]].append(endpoint)
    readings, kinds = {}, {}
    if detailed:
        defaults = {oid: {classifier.encoding(path, rid) for mode, _, path in entries
                          if mode not in {"120000", "160000"}}
                    for oid, entries in by_oid.items()}
        requested = {oid: size for oid, size in sizes.items()
                     if defaults[oid]}
        # Retain no ordinary binary contents. Text is staged locally so the
        # day/channel scope need not retain all decoded blobs in memory.
        for oid, content in _blobs(git, requested):
            for default in defaults[oid]:
                kind, decoded, encoding = _text(content, default)
                key = oid, default
                kinds[key] = kind
                if kind == "text":
                    path = scratch / f"{oid}-{default}"
                    if disk_limits is not None:
                        try:
                            check_disk(scratch, incoming=4 * len(decoded), limits=disk_limits)
                        except (OSError, RuntimeError):
                            raise VerificationLimit("verification_disk_budget") from None
                    with path.open("wb") as normalized:
                        for offset in range(0, len(decoded), 128 * 1024):
                            normalized.write(decoded[offset:offset + 128 * 1024].encode("utf-8"))
                    readings[key] = path, encoding, (_line_count(decoded), len(decoded), len(content))

    def content_key(endpoint):
        return endpoint[1], classifier.encoding(endpoint[2], rid)

    @lru_cache(maxsize=256)
    def dimensions(endpoint):
        return _dimensions(classifier, endpoint, rid, kinds.get(content_key(endpoint)), detailed)

    @lru_cache(maxsize=256)
    def edit_amounts(left, right):
        return _text_edits(readings.get(left), readings.get(right), scratch, diff_git)

    facts, coverage, paths = Counter(), Counter(), set()
    for action, old, new in changes:
        primary = new or old
        paths.add(primary[2])
        facts[OPERATIONS.get(action, "files_unknown"), dimensions(primary)] += 1
        for side, name in ((old, "before"), (new, "after")):
            if side and side[0] != "160000":
                facts[f"file_bytes_{name}", dimensions(side)] += sizes[side[1]]
                coverage[name] += 1
        if not detailed:
            continue
        left, right = tuple(dimensions(side)[2] if side else "" for side in (old, new))
        eligible = {"text", "unknown"}
        if left not in eligible and right not in eligible:
            continue
        unknown = "unknown" in (left, right)
        if not unknown:
            amounts = edit_amounts(content_key(old) if left == "text" else None,
                                   content_key(new) if right == "text" else None)
        for index, (name, endpoint, kind) in enumerate((("removed", old, left), ("inserted", new, right))):
            if kind in eligible:
                coverage[(name, "unknown" if unknown else "measured")] += 1
                if not unknown:
                    for metric, amount in zip(FLOW_TEXT[name], amounts[index], strict=True):
                        facts[metric, dimensions(endpoint)] += amount
    coverage.update(operations=len(changes), paths=len(paths))
    return facts, coverage


def _sample(identity):
    return hashlib.sha256(identity.encode("ascii")).digest()[0] < 16


def _days(first, last):
    start, end = dt.date.fromisoformat(first), dt.date.fromisoformat(last)
    yield from ((start + dt.timedelta(days=offset)).isoformat() for offset in range((end - start).days + 1))


def _check_census(rows, members, day, ranges, rid, family, source_start):
    counts = {channel: len(members.get((day, channel), ())) for channel in CHANNELS}
    census = [row for row in rows if row["metric"] in {"commits", "coverage.history"}]
    if not census and not any(counts.values()):
        if day >= source_start:
            evidence = daily.reconstruction_range(ranges, rid, "flow", day)
            if family == "history" and not evidence:
                evidence = daily.reconstruction_range(ranges, rid, "history", day)
            _must(evidence is not None, "zero_census_unproven")
        return False
    _required_amount(census, "coverage.history", sum(counts.values()))
    for channel in CHANNELS:
        _required_amount([row for row in census if row["channel"] == channel], "commits", counts[channel])
    return True


def _check_flow(git, scoped_rows, members, day, rid, classifier, detailed, stage, **options):
    counts = Counter()
    for channel in CHANNELS:
        rows = [row for row in scoped_rows if row["channel"] == channel]
        channel_members = members.get((day, channel), ())
        if not rows and not channel_members:
            continue
        with tempfile.TemporaryDirectory(dir=stage, prefix="blobs-") as temporary:
            facts, coverage = _flow(git, channel_members, classifier, rid, detailed, pathlib.Path(temporary), **options)
        _control(rows, "coverage.flow_operations", coverage["operations"], empty=True)
        _control(rows, "coverage.flow_paths", coverage["paths"], empty=True)
        _required_amount(rows, "unique_changed_paths", coverage["paths"])
        for side in ("before", "after"):
            _control(rows, f"coverage.flow_{side}", coverage[side], empty=True)
        metrics = FLOW_PHYSICAL
        if detailed:
            for name in FLOW_TEXT:
                measured, unknown = coverage[name, "measured"], coverage[name, "unknown"]
                _control(rows, f"coverage.flow_text_{name}", measured, unknown, empty=not coverage["operations"])
                counts["flow_text_measured"] += measured
                counts["flow_text_eligible"] += measured + unknown
            metrics = (*metrics, *(metric for names in FLOW_TEXT.values() for metric in names))
            counts["flow_text_scopes_checked"] += 1
        _vectors(rows, facts, metrics, detailed=detailed)
        counts["flow_channels_checked"] += 1
        counts["flow_operations_checked"] += coverage["operations"]
    return counts


def _tree_amounts(facts):
    return tuple(sum(value for (metric, _axes), value in facts.items() if metric == name)
                 for name in ("files_present", "file_bytes_present"))


def _check_tree(rows, independently_measured, detailed):
    topology, facts, coverage = independently_measured
    _required_amount(rows, "coverage.stock_tree", topology["total"])
    for metric in ("directories_present", "symlinks_present", "gitlinks_present"):
        if metric == "symlinks_present" and metric not in _rows_by_key(rows):
            # The compact contract allows omission when exact symlink buckets exist.
            observed = sum(int(row["value"]) for row in rows if row["metric"] == "files_present"
                           and row["kind"] == "symlink" and row["status"] == "complete")
            _must(observed == topology[metric], metric)
        else:
            _required_amount(rows, metric, topology[metric])
    for metric in ("coverage.stock_files_detail", "coverage.stock_bytes"):
        _control(rows, metric, coverage["files"], empty=True)
    metrics = ("files_present", "file_bytes_present")
    if detailed:
        _control(rows, "coverage.stock_text", coverage["text"], coverage["unknown_text"], empty=not coverage["files"])
        _control(rows, "coverage.stock_lfs", coverage["lfs"], empty=not coverage["files"])
        metrics = (*metrics, *STOCK_TEXT)
    _vectors(rows, facts, metrics, detailed=detailed)
    return coverage


def _verify_scope(root, scope, pinned, git, ranges, classifier, level, stage, saved, progress, *,
                  graph=None, fetch_blobs=None, diff_git=_git, deadline=None, disk_limits=None):
    rid, head, family = (scope[name] for name in ("repository_id", "head_oid", "family"))
    first, last = scope["start"], scope["end"]
    members, states = _graph(git, head, pinned) if graph is None else graph
    source_start = pinned.get("history_start") or first
    stock_start = pinned.get("stock_start") or first
    totals = Counter(saved.get("coverage", {}))
    completed_through = saved.get("through", "")
    dates, state_cache = daily.state_dates(root, rid), {}
    state_days = iter(sorted(states))
    next_day, anchor, previous_anchor, previous_amounts = next(state_days, None), None, None, None
    issues = []
    serial_progress = True
    stock_blob_cache = OrderedDict()

    @lru_cache(maxsize=32)
    def measured_tree(tree, detailed):
        return _tree(git, tree, classifier, rid, detailed, stock_blob_cache, fetch_blobs)

    @lru_cache(maxsize=32)
    def reachable(commit):
        return int(git("rev-list", "--count", commit, "--"))

    @lru_cache(maxsize=32)
    def tree_oid(commit):
        return git("rev-parse", "--verify", f"{commit}^{{tree}}").decode("ascii").strip()

    for day in _days(first, last):
        if deadline is not None and time.monotonic() >= deadline:
            raise VerificationLimit("verification_run_budget")
        while next_day and next_day <= day:
            anchor = states[next_day]
            next_day = next(state_days, None)
        if day <= completed_through:
            if family == "stock" and anchor and day >= stock_start:
                previous_anchor = anchor
            continue
        added = Counter()
        detailed = level == "full" or day in (first, last) or _sample(f"{rid}:{family}:{day}")
        try:
            if family in {"history", "flow"}:
                rows = [row for row in daily.read_day(root, day) if row["repository_id"] == rid]
                explicit = _check_census(rows, members, day, ranges, rid, family, source_start)
                added["commits_checked"] += sum(len(members.get((day, channel), ())) for channel in CHANNELS)
                if family == "flow" and explicit:
                    flow_rows = [row for row in rows if row["metric"].startswith("coverage.flow_")
                                 or row["metric"] in {*FLOW_PHYSICAL, "unique_changed_paths", *FLOW_TEXT["removed"],
                                                      *FLOW_TEXT["inserted"]}]
                    added.update(_check_flow(git, flow_rows, members, day, rid, classifier, detailed, stage,
                                             fetch_blobs=fetch_blobs, diff_git=diff_git, disk_limits=disk_limits))
            else:
                blocks = daily.read_state_at(root, day, rid, source="reconstructed", confirmed=True,
                                             range_index=ranges, state_cache=state_cache, dates=dates)
                while len(state_cache) > 32:
                    del state_cache[next(iter(state_cache))]
                if anchor and day >= stock_start:
                    stock_rows = blocks.get("stock_tree", ("", []))[1]
                    reachable_rows = blocks.get("stock_reachable", ("", []))[1]
                    _required_amount(reachable_rows, "reachable_commits", reachable(anchor))
                    result = measured_tree(tree_oid(anchor), detailed)
                    coverage = _check_tree(stock_rows, result, detailed)
                    amounts = _tree_amounts(result[1])
                    if previous_anchor and previous_anchor != anchor:
                        if previous_amounts is None:
                            previous_amounts = _tree_amounts(measured_tree(tree_oid(previous_anchor), False)[1])
                        delta = tuple(new - old for new, old in zip(amounts, previous_amounts, strict=True))
                        _must(_net_change(git, previous_anchor, anchor, fetch_blobs) == delta,
                              "stock_mainline_transition")
                        added["stock_transitions_checked"] += 1
                    if previous_anchor != anchor:
                        added["stock_states_checked"] += 1
                        added["stock_blob_paths_checked"] += coverage["files"]
                    if detailed:
                        added["stock_text_days_checked"] += 1
                        added["stock_text_measured_file_days"] += coverage["text"]
                        added["stock_text_eligible_file_days"] += coverage["text"] + coverage["unknown_text"]
                    previous_anchor, previous_amounts = anchor, amounts
                else:
                    _must(not blocks, "stock_without_applicable_source_commit")
            added["days_checked"] += 1
            totals.update(added)
            if serial_progress and (day == last or day[-2:] in {"01", "08", "15", "22"} or added["commits_checked"]
                                    or added["stock_states_checked"]):
                progress({"through": day, "coverage": dict(totals)})
        except VerificationLimit:
            raise
        except SourceMismatch as error:
            serial_progress = False
            issues.append({"repository_id": rid, "family": family, "date": day, "reason": str(error)})
    return dict(totals), issues


def _arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--all", action="store_true", help="Verify all scopes in the candidate (default)")
    selection.add_argument("--repository", action="append", help="Repository name, qualified name or ID")
    parser.add_argument("--full-history", action="store_true", help="Verify all pinned candidate dates (default)")
    parser.add_argument("--start", type=dt.date.fromisoformat)
    parser.add_argument("--end", type=dt.date.fromisoformat)
    parser.add_argument("--workspace", type=pathlib.Path, default=default_workspace())
    parser.add_argument("--candidate", type=pathlib.Path, help="Use the candidate at this path")
    parser.add_argument("--level", choices=("standard", "full"), default="standard")
    parser.add_argument("--timeout-seconds", type=_positive, default=12600)
    parser.add_argument("--max-diff-seconds", type=_positive, default=300)
    parser.add_argument("--report", type=pathlib.Path, help="Optional JSON coverage and mismatches")
    parser.add_argument("--quiet", action="store_true", help="Print only aggregate verification results")
    args = parser.parse_args(argv)
    if args.start and args.end and args.end < args.start or args.full_history and (args.start or args.end):
        parser.error("Select full history or an ordered UTC date interval")
    return args


def _scope_slice(scopes, repositories, args):
    labels = {str(repo["id"]).casefold(): str(repo["id"]) for repo in repositories}
    for repo in repositories:
        for field in ("name", "full_name"):
            if repo.get(field):
                labels[repo[field].casefold()] = str(repo["id"])
    wanted = {name.casefold() for name in args.repository or ()}
    _must(wanted <= labels.keys(), "repository_not_in_reconstruction_plan")
    selected = {labels[name] for name in wanted}
    checks = []
    for scope in scopes:
        if selected and scope["repository_id"] not in selected:
            continue
        start_at = max(scope["start"], args.start.isoformat()) if args.start else scope["start"]
        end_at = min(scope["end"], args.end.isoformat()) if args.end else scope["end"]
        if start_at <= end_at:
            checks.append({**scope, "start": start_at, "end": end_at})
    _must(bool(checks), "no_verifiable_candidate_scopes")
    return checks


def verify_candidate(candidate, checkout, repositories, *, git_paths, level="full", deadline=None, git_timeout=300,
                     blob_fetchers=None, progress_directory=None, selection=None, disk_limits=None, diff_memory=None,
                     report_progress=None):
    """Verify candidate scopes and write the protected full-verification receipt.

    Repositories and Git paths are keyed by repository ID. An optional blob fetcher
    accepts a list of exact missing object IDs for its pinned source. The report
    contains source pins and belongs only to the protected workspace.
    """
    manifest_path = candidate / "reconstruction.json"
    digest = _digest(manifest_path)
    manifest = publish.read_reconstruction_manifest(candidate, repository=checkout)
    root = candidate / "observations"
    publish.validate_observations(root)
    checks = _scope_slice(manifest["scopes"], repositories.values(), selection) if selection else manifest["scopes"]
    ranges = daily.reconstruction_ranges(root)
    classifier = load_rules()
    _must(manifest["measurement_rules"] == classifier.rules_digest, "verification_measurement_rules_changed")
    progress_path = None
    if progress_directory is not None:
        fingerprint = hashlib.sha256(json.dumps(repositories, sort_keys=True).encode("utf-8"))
        for value in (digest, level, classifier.fingerprint, _digest(pathlib.Path(__file__))):
            fingerprint.update(value.encode("ascii"))
        progress_path = progress_directory / f"verification-{fingerprint.hexdigest()}.json"
    saved = json.loads(progress_path.read_text(encoding="utf-8")) if progress_path and progress_path.exists() else {}
    report = {"manifest_sha256": digest, "level": level, "issues": [], "verified_scopes": [], "coverage": []}
    run_git = partial(_git, git_timeout=git_timeout, deadline=deadline, disk_limits=disk_limits)
    diff_git = partial(run_git, memory=diff_memory)
    graph_key, graph = None, None
    for scope in checks:
        rid, head = scope["repository_id"], scope["head_oid"]
        ident = ":".join(scope[name] for name in ("repository_id", "head_oid", "family", "start", "end"))

        def git(*args, **kwargs):
            return run_git(args, repo=git_paths.get(rid), **kwargs)

        def checkpoint(progress):
            if report_progress is not None:
                report_progress(progress["through"], progress["coverage"])
            if progress_path is not None:
                saved[ident] = progress
                _atomic_json(progress_path, saved)

        try:
            pinned = repositories.get(rid, {})
            _must((pinned.get("head_oid") or "") == head and "total_commits" in pinned,
                  "candidate_pin_not_in_workspace")
            _must(not head or git_paths.get(rid) is not None, "candidate_pin_not_in_workspace")
            if graph_key != (rid, head):
                graph = _graph(git, head, pinned)
                graph_key = rid, head
            with tempfile.TemporaryDirectory(dir=progress_directory or candidate.parent, prefix="verify-") as temporary:
                coverage, issues = _verify_scope(
                    root, scope, pinned, git, ranges, classifier, level, pathlib.Path(temporary), saved.get(ident, {}),
                    checkpoint, graph=graph, fetch_blobs=(blob_fetchers or {}).get(rid), diff_git=diff_git,
                    deadline=deadline, disk_limits=disk_limits,
                )
            report["coverage"].append({**scope, **coverage})
        except SourceMismatch as error:
            issues = [{"repository_id": rid, "family": scope["family"], "reason": str(error)}]
        report["issues"].extend(issues)
        if not issues:
            report["verified_scopes"].append(scope)
        if deadline is not None and time.monotonic() >= deadline:
            if not any(issue["reason"] == "verification_run_budget" for issue in issues):
                report["issues"].append({"reason": "verification_run_budget"})
            break
    if not report["issues"] and level == "full" and checks == manifest["scopes"]:
        _must(digest == _digest(manifest_path), "verification_candidate_changed")
        _must(publish.read_reconstruction_manifest(candidate, repository=checkout) == manifest,
              "verification_candidate_changed")
        receipt = {key: value for key, value in report.items() if key != "coverage"}
        _atomic_json(candidate / "verification.json", receipt)
    return report


def main(argv=None):
    args = _arguments(argv)
    native = None
    try:
        workspace = args.workspace.expanduser().resolve()
        state_dir = workspace / "state"
        plan = json.loads((state_dir / "plan.json").read_bytes())
        candidate = (args.candidate or pathlib.Path(plan["output"])).expanduser().resolve()
        checkout = pathlib.Path(__file__).resolve().parents[1]
        repositories = {str(repo["id"]): repo for repo in plan["repositories"]}
        git_paths = {rid: workspace / "git" / rid for rid in repositories}
        deadline = time.monotonic() + args.timeout_seconds
        public_only = plan.get("request", {}).get("public_only", False)
        token = "" if public_only else os.environ.get("OBSERVATORY_TOKEN", "")
        fetchers = {}
        if token or public_only:
            native = NativeWork(token, deadline, workspace=workspace)
            context = {"deadline": native.deadline, "native_env": native.env, "native_promisor": True,
                       "native_disk_limits": native.disk_limits, "native_stop": native.stop}

            def fetch(pinned, oids):
                source = native(pinned, pinned["head_oid"])
                GitObjects(source, context).fetch_blobs(oids)

            fetchers = {rid: partial(fetch, pinned) for rid, pinned in repositories.items()
                        if pinned.get("head_oid") and git_paths[rid].is_dir()}
        report = verify_candidate(candidate, checkout, repositories, git_paths=git_paths, blob_fetchers=fetchers,
                                  level=args.level, deadline=deadline, git_timeout=args.max_diff_seconds,
                                  progress_directory=state_dir, selection=args)
        if args.report:
            _atomic_json(args.report, report)
        if args.quiet:
            print(json.dumps({"level": report["level"], "verified_scopes": len(report["verified_scopes"]),
                              "issues": len(report["issues"])}))
        else:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        return int(bool(report["issues"]))
    except (OSError, ValueError, KeyError, publish.PublicationError) as error:
        reason = str(error) if isinstance(error, (SourceMismatch, publish.PublicationError)) else "verification_input_unavailable"
        print(f"Verification aborted: {reason}", file=sys.stderr)
        return 2
    finally:
        if native is not None:
            native.close()


if __name__ == "__main__":
    sys.exit(main())
