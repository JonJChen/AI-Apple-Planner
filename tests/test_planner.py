import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from planner.core import build_event, build_reminder, empty_queue, tombstone, validate_queue
from planner.simulator import apply


class PlannerTests(unittest.TestCase):
    def test_cross_year_local_minute_values_round_trip_without_timezone_shift(self):
        from planner.core import load_queue
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "queue.json"
            q = {"schema_version": 2, "updated_at": "2026-12-29 20:27",
                 "calendar_events": [build_event("Fiction cross year", "2027-01-05 14:00",
                                                  "2027-01-05 15:00", item_id="ap-cal-crossyear")],
                 "reminders": [build_reminder("Fiction cross year reminder", "2027-01-05 13:30",
                                               item_id="ap-rem-crossyear")],
                 "deleted_calendar_events": [], "deleted_reminders": []}
            path.write_text(json.dumps(q), encoding="utf-8")
            loaded = load_queue(path)
            self.assertEqual(loaded["updated_at"], "2026-12-29 20:27")
            self.assertEqual(loaded["calendar_events"][0]["start"], "2027-01-05 14:00")
            self.assertEqual(loaded["calendar_events"][0]["end"], "2027-01-05 15:00")
            self.assertEqual(loaded["reminders"][0]["due"], "2027-01-05 13:30")
            self.assertEqual(datetime.fromisoformat(loaded["updated_at"]).tzinfo, None)

    def test_empty_legacy_timestamp_migrates_locally_but_strict_path_rejects(self):
        from planner.core import load_queue, validate_queue
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "legacy.json"
            q = empty_queue(); q["updated_at"] = ""
            path.write_text(json.dumps(q), encoding="utf-8")
            migrated = load_queue(path)
            self.assertTrue(migrated["updated_at"])
            with self.assertRaises(ValueError):
                load_queue(path, migrate_empty_updated_at=False)

    def test_source_scopes_active_ids_and_tombstones_without_weakening_default(self):
        from planner.core import tombstone
        with self.assertRaisesRegex(ValueError, "ID 必须使用 ap-cal-"):
            build_event("Fiction", "2027-01-05 09:00", item_id="lab-cal-outside")
        custom = build_event("Fiction", "2027-01-05 09:00", source="lab", item_id="lab-cal-owned")
        q = empty_queue(); q["calendar_events"] = [custom]
        validate_queue(q)
        with self.assertRaises(ValueError):
            tombstone("lab-cal-owned", "calendar", "Lab", source="ap")
        q["calendar_events"] = []
        q["deleted_calendar_events"] = [tombstone("lab-cal-owned", "calendar", "Lab", source="lab")]
        validate_queue(q)
        q["deleted_calendar_events"][0]["source"] = "ap"
        with self.assertRaises(ValueError):
            validate_queue(q)

    def test_packaged_protocol_sample_loads_validates_and_simulates_twice(self):
        from planner.core import load_queue
        from planner.simulator import apply
        sample = Path(__file__).resolve().parents[1] / "examples" / "protocol-v2.example.json"
        q = load_queue(sample)
        self.assertEqual(len(q["calendar_events"]), 1)
        self.assertEqual(len(q["reminders"]), 1)
        self.assertEqual(len(q["deleted_calendar_events"]), 1)
        self.assertEqual(len(q["deleted_reminders"]), 0)
        state, first = apply(q, {"calendar": [], "reminders": []})
        state, second = apply(q, state)
        self.assertEqual(first["created"], 2)
        self.assertEqual(second["unchanged"], 2)

    def test_simulator_rejects_ambiguous_or_cross_category_owned_state(self):
        from planner.simulator import apply
        q = empty_queue()
        q["calendar_events"] = [build_event("x", "2027-01-05 10:00", item_id="ap-cal-owned")]
        row = dict(q["calendar_events"][0])
        reminder_row = dict(row)
        with self.assertRaisesRegex(ValueError, "重复或跨类别冲突"):
            apply(q, {"calendar": [row], "reminders": [reminder_row]})
        row["notes"] = "[gg-id:owned]"
        with self.assertRaisesRegex(ValueError, "标记缺失或含糊"):
            apply(q, {"calendar": [row], "reminders": []})

    def test_end_to_end_calendar_reminder_idempotency_reschedule_delete_and_isolation(self):
        unrelated_cal = {"title": "Personal unrelated", "calendar": "Home", "start": "2027-01-04 08:00",
                         "end": "2027-01-04 09:00", "notes": "no planner marker"}
        unrelated_rem = {"title": "Personal reminder", "list": "Home", "due": "2027-01-04 07:00",
                         "notes": "no planner marker"}
        state = {"calendar": [unrelated_cal], "reminders": [unrelated_rem]}
        q = empty_queue()
        event = build_event("Fiction garden class", "2027-01-05 09:00", "2027-01-05 10:00",
                            calendar="Planner Calendar", item_id="ap-cal-fixed")
        reminder = build_reminder("Fiction bring bottle", "2027-01-05 08:30",
                                  list_name="Planner Reminders", item_id="ap-rem-fixed")
        q["calendar_events"] = [event]; q["reminders"] = [reminder]
        validate_queue(q)
        state, c = apply(q, state)
        self.assertEqual(c["created"], 2)
        self.assertEqual(len(state["calendar"]), 2); self.assertEqual(len(state["reminders"]), 2)
        state, c = apply(q, state)
        self.assertEqual(c["unchanged"], 2)
        moved = build_event("Fiction garden class", "2027-01-06 09:00", "2027-01-06 10:00",
                            calendar="Planner Calendar", item_id=event["id"])
        q["calendar_events"] = [moved]
        state, c = apply(q, state)
        self.assertEqual(c["updated"], 1)
        self.assertEqual(len([r for r in state["calendar"] if r.get("id") == moved["id"]]), 1)
        self.assertEqual(next(r for r in state["calendar"] if r.get("id") == moved["id"])["start"], "2027-01-06 09:00")
        q["calendar_events"] = []
        q["deleted_calendar_events"] = [tombstone(moved["id"], "calendar", "Planner Calendar")]
        q["reminders"] = []
        q["deleted_reminders"] = [tombstone(reminder["id"], "reminder", "Planner Reminders")]
        state, c = apply(q, state)
        self.assertEqual(c["deleted"], 2)
        self.assertEqual(state["calendar"], [unrelated_cal])
        self.assertEqual(state["reminders"], [unrelated_rem])

    def test_same_version_wrong_calendar_time_with_plus_26_hours_fails_before_any_write(self):
        q = empty_queue()
        q["updated_at"] = "2031-06-10 09:00"
        event = build_event("Fiction shifted lecture", "2031-06-11 10:00", "2031-06-11 11:00",
                            item_id="ap-cal-shiftcase")
        reminder = build_reminder("Fiction shifted reminder", "2031-06-11 09:30",
                                  item_id="ap-rem-shiftcase")
        q["calendar_events"] = [event]; q["reminders"] = [reminder]
        state, first = apply(q, {"calendar": [], "reminders": []})
        self.assertEqual(first["created"], 2)
        row = next(r for r in state["calendar"] if r["id"] == event["id"])
        row["end"] = "2031-06-12 13:00"  # expected 11:00 + 26 hours
        before = json.loads(json.dumps(state))
        with self.assertRaisesRegex(ValueError, "可能已手工修改"):
            apply(q, state)
        self.assertEqual(state, before)

    def test_same_version_wrong_reminder_due_or_missing_time_fails_before_calendar_update(self):
        q = empty_queue()
        q["updated_at"] = "2031-06-10 09:00"
        event = build_event("Fiction stable event", "2031-06-11 10:00", "2031-06-11 11:00",
                            item_id="ap-cal-stable")
        reminder = build_reminder("Fiction changed reminder", "2031-06-11 09:30",
                                  item_id="ap-rem-duecase")
        q["calendar_events"] = [event]; q["reminders"] = [reminder]
        state, _ = apply(q, {"calendar": [], "reminders": []})
        changed_event = build_event("Fiction stable event", "2031-06-12 10:00", "2031-06-12 11:00",
                                    item_id=event["id"])
        q["calendar_events"] = [changed_event]
        state["reminders"][0]["due"] = "2031-06-12 11:30"
        before = json.loads(json.dumps(state))
        with self.assertRaisesRegex(ValueError, "可能已手工修改"):
            apply(q, state)
        self.assertEqual(state, before)
        state["reminders"][0].pop("due")
        with self.assertRaisesRegex(ValueError, "可能已手工修改"):
            apply(q, state)

    def test_empty_bad_and_duplicate_input_are_rejected(self):
        q = empty_queue(); validate_queue(q)
        with self.assertRaises(ValueError):
            build_event("", "2027-01-05 10:00")
        with self.assertRaises(ValueError):
            build_reminder("x", "not a date")
        with self.assertRaises(ValueError):
            build_event("x", "2027-01-05 10:00", "2027-01-05 09:00")
        q["reminders"] = [build_reminder("x", "2027-01-05 10:00", item_id="ap-rem-same"),
                          build_reminder("y", "2027-01-05 11:00", item_id="ap-rem-same")]
        with self.assertRaises(ValueError):
            validate_queue(q)

    def test_active_and_delete_marker_for_same_id_is_rejected(self):
        q = empty_queue()
        event = build_event("x", "2027-01-05 10:00", item_id="ap-cal-same")
        q["calendar_events"] = [event]
        q["deleted_calendar_events"] = [tombstone("ap-cal-same", "calendar", "Planner Calendar")]
        with self.assertRaises(ValueError):
            validate_queue(q)

    def test_notes_markers_and_version_must_match_record_fields(self):
        q = empty_queue()
        item = build_event("x", "2027-01-05 10:00", item_id="ap-cal-owned")
        q["calendar_events"] = [item]
        item["notes"] = "no ownership marker"
        with self.assertRaisesRegex(ValueError, "与记录数据不一致"):
            validate_queue(q)
        item = build_event("x", "2027-01-05 10:00", item_id="ap-cal-owned")
        item["start"] = "2027-01-06 10:00"
        item["end"] = "2027-01-06 11:00"
        q["calendar_events"] = [item]
        with self.assertRaisesRegex(ValueError, "ver_tag 与记录数据不一致"):
            validate_queue(q)

    def test_ids_are_unique_across_categories_and_tombstones(self):
        q = empty_queue()
        q["calendar_events"] = [build_event("event", "2027-01-05 10:00", item_id="ap-cal-shared")]
        reminder = build_reminder("reminder", "2027-01-05 10:00", item_id="ap-rem-shared")
        reminder["id"] = "ap-cal-shared"
        q["reminders"] = [reminder]
        with self.assertRaisesRegex(ValueError, "全局唯一"):
            validate_queue(q)

    def test_json_roundtrip_and_corrupt_file(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "q.json"
            path.write_text(json.dumps(empty_queue()), encoding="utf-8")
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["schema_version"], 2)
            path.write_text("{bad", encoding="utf-8")
            from planner.core import load_queue
            with self.assertRaises(ValueError):
                load_queue(path)


if __name__ == "__main__":
    unittest.main()
