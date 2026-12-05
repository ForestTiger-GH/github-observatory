import csv
import datetime as dt
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import daily


DAY = "2026-12-31"
NEXT = "2027-01-01"
CLOCK = "2027-01-01T04:30:20Z"
LATER = "2027-01-02T04:30:20Z"
LABEL = "owner/Project"
BASIS = "b" * 64


def stock(clock):
    fields = {"repository": LABEL, "observed_at": clock}
    return [
        daily.row("coverage.stock_tree", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_files_detail", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_bytes", "1", value=0, status="complete", **fields),
        daily.row("coverage.stock_text", "1", status="not_observed", reason="text_disabled", **fields),
        daily.row("coverage.stock_reachable", "1", status="complete", **fields),
        daily.row("reachable_commits", "1", value=1, status="complete", **fields),
    ]


def linguist(clock, byte_count=None, *, status="complete", expected=None):
    rows = [daily.row("coverage.github_languages", "1", repository=LABEL, observed_at=clock,
                      status=status, value=None if status == "unavailable" else int(byte_count is not None),
                      expected=expected)]
    if byte_count is not None:
        rows.append(daily.row("github_language_bytes", "1", item="Python", value=byte_count))
    return rows


def source_clock(day):
    return f"{dt.date.fromisoformat(day) + dt.timedelta(days=1)}T04:30:20Z"


def snapshot_addresses(root, day):
    return {(row["repository_id"], row["metric"].removeprefix("snapshot.")): row["item"]
            for row in daily.read_planning_rows(root, day) if row["metric"].startswith("snapshot.")}


def census(rows_count=0):
    return [
        daily.row("coverage.history", "1", value=rows_count, status="complete", observed_at=CLOCK),
        daily.row("coverage.history_channel", "1", channel="non_merge", status="complete",
                  observed_at=CLOCK, basis=BASIS),
        daily.row("commits", "1", channel="non_merge", value=rows_count),
        daily.row("commits", "1", channel="merge_first_parent", value=0),
    ]


def empty_flow(*, measure_text=True):
    fields = {"repository": LABEL, "observed_at": CLOCK, "channel": "non_merge"}
    result = []
    for scope in ("operations", "paths", "before", "after", "text_inserted", "text_removed"):
        disabled = scope.startswith("text") and not measure_text
        result.append(daily.row(f"coverage.flow_{scope}", "1", **fields, basis=BASIS,
                                value=None if disabled else 0, status="not_observed" if disabled else "complete",
                                reason="text_disabled" if disabled else ""))
    result.append(daily.row("unique_changed_paths", "1", value=0, status="complete", **fields))
    return result


def physical(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_physical(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, daily.DAILY_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class CompactDailyTests(unittest.TestCase):
    def test_equal_bodies_share_storage_across_years_and_keep_clocks(self):
        first = stock(CLOCK) + linguist(CLOCK)
        second = stock(LATER) + linguist(LATER)
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            first_file = daily.write_day(root, DAY, first)
            daily.write_day(root, NEXT, second, previous=snapshot_addresses(root, DAY))
            references = daily.body_references(root, DAY)
            self.assertEqual(len(references), 2)
            self.assertEqual(references, daily.body_references(root, NEXT))
            self.assertEqual({path for path, _, _ in references}, {f"repositories/1/{DAY}.csv"})
            self.assertEqual({family for _, family, _ in references}, {"stock_tree", "languages"})
            self.assertTrue(all(daily.is_body_path(path) for path, _, _ in references))
            self.assertEqual({row["metric"] for row in physical(first_file)}, {
                "snapshot.stock_tree", "snapshot.languages", "reachable_commits", "coverage.stock_reachable",
            })
            self.assertEqual(daily.read_day(root, DAY), sorted(first, key=daily.row_key))
            self.assertEqual(daily.read_day(root, NEXT), sorted(second, key=daily.row_key))

    def test_independent_family_episodes_reuse_only_the_preceding_address(self):
        days = (DAY, NEXT, "2027-01-02", "2027-01-03", "2027-01-04", "2027-01-05")
        text_pending = (False, False, True, False, False, False)
        language_bytes = (2048, 2048, 2048, 4096, 4096, 2048)
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            previous = {}
            for day, pending, byte_count in zip(days, text_pending, language_bytes):
                clock = source_clock(day)
                rows = stock(clock) + linguist(clock, byte_count)
                if pending:
                    next(row for row in rows if row["metric"] == "coverage.stock_text")["reason"] = "pending_replay"
                daily.write_day(root, day, reversed(rows), previous=previous)
                previous = snapshot_addresses(root, day)
                self.assertEqual(daily.read_day(root, day), sorted(rows, key=daily.row_key))

            first, repeated, tree_only, both, no_change, language_only = (
                snapshot_addresses(root, day) for day in days
            )
            tree, language = ("1", "stock_tree"), ("1", "languages")
            self.assertEqual(first, repeated)
            self.assertEqual(tree_only[language], first[language])
            self.assertEqual(tree_only[tree].split("@")[0], days[2])
            self.assertEqual(both[tree], f"{days[3]}@{first[tree].split('@')[1]}")
            self.assertEqual(no_change, both)
            self.assertEqual(language_only[tree], both[tree])
            self.assertEqual(language_only[language], f"{days[5]}@{first[language].split('@')[1]}")
            expected_families = ({"stock_tree", "languages"}, set(), {"stock_tree"},
                                 {"stock_tree", "languages"}, set(), {"languages"})
            for day, families in zip(days, expected_families):
                path = daily.body_path(root, "1", day)
                if families:
                    blocks = daily.decode_state(path.relative_to(root).as_posix(), path.read_bytes())
                    self.assertEqual(blocks.keys(), families)
                else:
                    self.assertFalse(path.exists())

    def test_gap_unavailability_and_partial_linguist_keep_distinct_evidence(self):
        days = (DAY, NEXT, "2027-01-02", "2027-01-03", "2027-01-04")
        with tempfile.TemporaryDirectory() as root:
            empty_day, gap, unavailable, partial, repeated = days
            daily.write_day(root, empty_day, linguist(source_clock(empty_day)))
            original = snapshot_addresses(root, empty_day)
            daily.write_day(root, gap, [daily.row("coverage.discovery", status="not_observed")],
                            previous=original)
            missing = linguist(source_clock(unavailable), status="unavailable")
            known = linguist(source_clock(partial), 64, status="partial", expected=2)
            daily.write_day(root, unavailable, missing, previous=original)
            daily.write_day(root, partial, known, previous=original)
            daily.write_day(root, repeated, linguist(source_clock(repeated)), previous=original)
            self.assertEqual(daily.read_day(root, empty_day)[0]["value"], "0")
            self.assertFalse(daily.family_rows(daily.read_day(root, gap), "1", "languages"))
            self.assertEqual(daily.read_day(root, unavailable), missing)
            self.assertEqual(daily.read_day(root, partial), known)
            self.assertEqual(snapshot_addresses(root, repeated), original)
            for day in (gap, unavailable, partial):
                self.assertEqual(daily.body_references(root, day), set())

    def test_same_day_rewrite_keeps_digests_and_inline_snapshot_form(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            inline = linguist(CLOCK, 2048)
            daily.write_day(root, DAY, inline, allow_new_snapshots=False)
            base = stock(CLOCK) + inline
            day_file = daily.write_day(root, DAY, base)
            state_file = daily.body_path(root, "1", DAY)
            original_refs = daily.body_references(root, DAY)
            self.assertEqual([family for _, family, _ in original_refs], ["stock_tree"])
            original_day, original_state = day_file.read_bytes(), state_file.read_bytes()
            daily.write_day(root, DAY, reversed(base))
            self.assertEqual(day_file.read_bytes(), original_day)
            self.assertEqual(state_file.read_bytes(), original_state)

            renamed = [dict(row, repository="owner/Renamed", observed_at=LATER)
                       if row["repository"] else row for row in base]
            daily.write_day(root, DAY, renamed)
            self.assertEqual(daily.body_references(root, DAY), original_refs)
            self.assertEqual(state_file.read_bytes(), original_state)
            self.assertEqual(daily.read_day(root, DAY), sorted(renamed, key=daily.row_key))
            physical_metrics = {row["metric"] for row in physical(day_file)}
            self.assertIn("github_language_bytes", physical_metrics)
            self.assertNotIn("snapshot.languages", physical_metrics)

    def test_digest_binds_scope_and_rejects_mutation_and_inline_conflict(self):
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            rows = stock(CLOCK)
            day_file = daily.write_day(root, DAY, rows)
            body, = (root / path for path, _, _ in daily.body_references(root, DAY))
            payload = body.read_bytes()
            on_disk = physical(day_file)
            expanded = daily.read_day(root, DAY)
            reference = next(item for item in on_disk if item["metric"] == "snapshot.stock_tree")
            source = next(item for item in expanded if item["metric"] == "coverage.stock_tree")
            reference = dict(reference, repository=LABEL, observed_at=source["observed_at"],
                             time_basis=source["time_basis"])
            other = daily.body_path(root, "2", DAY)
            other.parent.mkdir(parents=True)
            other.write_bytes(payload)
            future_item = f"{NEXT}@{reference['item'].split('@')[1]}"
            for change in ({"repository_id": "2"}, {"item": future_item}, {"item": f"{DAY}@{'f' * 64}"}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    save_physical(day_file, [{**reference, **change}])
                    daily.read_day(root, DAY)
            save_physical(day_file, [reference, dict(reference, item=f"{DAY}@{'f' * 64}")])
            with self.assertRaisesRegex(ValueError, "Duplicate compact observation scope"):
                daily.read_day(root, DAY)
            save_physical(day_file, [*on_disk, source])
            with self.assertRaisesRegex(ValueError, "Inline scope"):
                daily.read_day(root, DAY)
            save_physical(day_file, on_disk)
            body.write_bytes(payload + b"\n")
            with self.assertRaises(ValueError):
                daily.read_day(root, DAY)
            with self.assertRaises(ValueError):
                daily.write_day(root, DAY, rows)
            body.unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                daily.read_day(root, DAY)

    def test_state_csv_rejects_malformed_blocks_even_without_daily_references(self):
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            daily.write_day(root, DAY, linguist(CLOCK, 2048))
            path = daily.body_path(root, "1", DAY)
            relative = path.relative_to(root).as_posix()
            payload = path.read_bytes()
            header, opening, continuation = payload.splitlines(keepends=True)
            digest, _ = daily.decode_state(relative, payload)["languages"]
            snapshot = daily.snapshot_candidate(sorted(linguist(CLOCK, 256), key=daily.row_key), "languages")
            other_digest = daily.snapshot_digest(*snapshot)
            duplicate = daily.state_bytes({"languages": (other_digest, snapshot[1])}).splitlines(keepends=True)[1:]
            malformed = {
                "header only": header,
                "duplicate family with different digest": payload + b"".join(duplicate),
                "leading continuation": header + continuation + opening,
                "partial opening": payload.replace(b",,github_language_bytes", b"languages,,github_language_bytes"),
                "invalid digest": payload.replace(digest.encode(), b"invalid"),
                "noncanonical line endings": payload.replace(b"\n", b"\r\n"),
            }
            for issue, content in malformed.items():
                with self.subTest(issue=issue), self.assertRaises(ValueError):
                    daily.decode_state(relative, content)

    def test_same_day_state_replacement_keeps_one_block_and_protects_later_references(self):
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            daily.write_day(root, DAY, linguist(CLOCK, 2048))
            daily.write_day(root, DAY, linguist(CLOCK, 4096))
            path = daily.body_path(root, "1", DAY)
            blocks = daily.decode_state(path.relative_to(root), path.read_bytes())
            self.assertEqual(blocks.keys(), {"languages"})
            addresses = snapshot_addresses(root, DAY)
            daily.write_day(root, NEXT, linguist(LATER, 4096), previous=addresses)
            with self.assertRaisesRegex(ValueError, "Shared snapshot replacement"):
                daily.write_day(root, DAY, linguist(CLOCK, 8192))
            self.assertEqual(daily.read_day(root, DAY), linguist(CLOCK, 4096))
            self.assertEqual(daily.read_day(root, NEXT), linguist(LATER, 4096))

    def test_failed_daily_replacement_preserves_the_prior_body(self):
        with tempfile.TemporaryDirectory() as working:
            root = pathlib.Path(working)
            path = daily.write_day(root, DAY, linguist(CLOCK, 2048))
            write = daily._write_bytes

            def fail_daily(target, payload):
                if target == path:
                    raise OSError("Daily observation is not writable")
                write(target, payload)

            with mock.patch.object(daily, "_write_bytes", fail_daily), self.assertRaises(OSError):
                daily.write_day(root, DAY, linguist(CLOCK, 4096))
            self.assertEqual(daily.read_day(root, DAY), linguist(CLOCK, 2048))

    def test_empty_marker_preserves_disabled_text_and_requires_zero_census(self):
        with tempfile.TemporaryDirectory() as root:
            for enabled in (True, False):
                base = census() + empty_flow(measure_text=enabled)
                day_file = daily.write_day(root, DAY, base)
                physical_rows = physical(day_file)
                self.assertEqual(sum(row["metric"] == "flow.empty" for row in physical_rows), 1)
                self.assertEqual(daily.read_day(root, DAY), sorted(base, key=daily.row_key))
                self.assertEqual(sum(row["metric"].startswith("coverage.flow_")
                                     for row in daily.read_planning_rows(root, DAY)), 6)
                changed_count = census(rows_count=1)
                physical_rows = [dict(row, value="1") if row["metric"] == "coverage.history"
                                 or row["metric"] == "commits" and row["channel"] == "non_merge"
                                 else row for row in physical_rows]
                save_physical(day_file, physical_rows)
                with self.assertRaisesRegex(ValueError, "matching zero census"):
                    daily.read_day(root, DAY)
                daily.write_day(root, DAY, changed_count + empty_flow(measure_text=enabled))
                self.assertFalse(any(row["metric"] == "flow.empty" for row in physical(day_file)))

    def test_repeated_values_are_scoped_and_blank_cells_remain_blank(self):
        rows = [
            daily.row("coverage.discovery", status="complete", value=2, observed_at=CLOCK),
            daily.row("repository_present", "1", repository=LABEL, value=1),
            daily.row("repository_present", "2", repository=LABEL, value=1),
            daily.row("stars", "1", repository=LABEL, status="complete", value=1, observed_at=CLOCK),
            daily.row("subscribers", "1", status="complete", value=0, observed_at=CLOCK),
        ]
        with tempfile.TemporaryDirectory() as root:
            path = daily.write_day(root, DAY, rows)
            before = path.read_bytes()
            daily.write_day(root, DAY, reversed(rows))
            self.assertEqual(path.read_bytes(), before)
            on_disk = physical(path)
            self.assertEqual(on_disk[2]["repository"], "=")
            self.assertEqual(on_disk[3]["repository"], "")
            self.assertEqual(on_disk[3]["observed_at"], "=")
            self.assertEqual(on_disk[3]["time_basis"], "=")
            self.assertEqual(daily.read_day(root, DAY), sorted(rows, key=daily.row_key))
            on_disk[-1]["repository"] = "="
            save_physical(path, on_disk)
            with self.assertRaisesRegex(ValueError, "repository scope"):
                daily.read_day(root, DAY)

    def test_refresh_only_admits_an_ordered_closed_date_range(self):
        good = daily.row("coverage.history_refresh", "1", status="complete", observed_at=CLOCK,
                         scope_start_utc="2026-01-01", scope_end_utc=DAY)
        self.assertEqual(daily.validate_day([good], DAY), [good])
        with self.assertRaisesRegex(ValueError, "verified closed UTC date range"):
            daily.validate_day([dict(good, scope_end_utc=NEXT)], DAY)

    def test_partial_coverage_keeps_a_known_denominator(self):
        rows = stock(CLOCK)
        rows[3] = dict(rows[3], status="partial", reason="blob_size_limit", value="1", expected="3")
        with tempfile.TemporaryDirectory() as root:
            daily.write_day(root, DAY, rows)
            self.assertEqual(daily.read_day(root, DAY), sorted(rows, key=daily.row_key))
            (path, family, original), = daily.body_references(root, DAY)
            rows[3]["expected"] = "4"
            daily.write_day(root, DAY, rows)
            (new_path, new_family, refined), = daily.body_references(root, DAY)
            self.assertEqual((new_path, new_family), (path, family))
            self.assertNotEqual(refined, original)
            blocks = daily.decode_state(path, (pathlib.Path(root) / path).read_bytes())
            self.assertEqual(blocks.keys(), {family})
            self.assertEqual(blocks[family][0], refined)
            self.assertEqual(daily.read_day(root, DAY), sorted(rows, key=daily.row_key))
        rows[3]["expected"] = "0"
        with self.assertRaisesRegex(ValueError, "coverage denominator"):
            daily.validate_day(rows, DAY)


if __name__ == "__main__":
    unittest.main()
