import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    import os
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    result = subprocess.run([sys.executable, "-X", "utf8", "-m", "planner.cli", *map(str, args)],
                            cwd=ROOT, text=True, encoding="utf-8", errors="replace",
                            capture_output=True, env=env)
    if result.returncode:
        raise AssertionError(f"CLI failed: {result.stderr}")
    return result.stdout.strip()


class PublicCliWorkflowTests(unittest.TestCase):
    def test_publish_cli_rejects_empty_legacy_timestamp_before_network(self):
        with tempfile.TemporaryDirectory() as td:
            queue = Path(td) / "legacy.json"
            queue.write_text(json.dumps({"schema_version": 2, "updated_at": "",
                                         "calendar_events": [], "reminders": [],
                                         "deleted_calendar_events": [], "deleted_reminders": []}),
                             encoding="utf-8")
            result = subprocess.run([sys.executable, "-X", "utf8", "-m", "planner.cli",
                                     "publish-gist", str(queue)], cwd=ROOT, text=True,
                                    encoding="utf-8", errors="replace", capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("日期时间不能为空", result.stderr)

    def test_demo_output_is_accepted_by_rc4_window_and_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            queue = Path(td) / "demo.json"
            state = Path(td) / "state.json"
            run_cli("demo", "--out", queue)
            run_cli("validate", queue)
            self.assertIn('"created": 2', run_cli("simulate", queue, "--state", state))
            self.assertIn('"unchanged": 2', run_cli("simulate", queue, "--state", state))

    def test_first_user_public_commands_complete_full_offline_lifecycle(self):
        with tempfile.TemporaryDirectory() as td:
            queue = Path(td) / "queue.json"
            state_path = Path(td) / "simulated-device.json"
            event_out = run_cli("add-event", "--queue", queue, "--title", "Fiction garden class",
                                "--start", "2027-01-05 09:00", "--end", "2027-01-05 10:00")
            reminder_out = run_cli("add-reminder", "--queue", queue, "--title", "Fiction bring bottle",
                                   "--due", "2027-01-05 08:30")
            q = json.loads(queue.read_text(encoding="utf-8"))
            event = q["calendar_events"][0]
            reminder = q["reminders"][0]
            self.assertIn(event["id"], event_out)
            self.assertIn(reminder["id"], reminder_out)
            old_revs = (event["rev"], reminder["rev"])
            saved_updated_at = q["updated_at"]
            run_cli("add-event", "--queue", queue, "--title", "Fiction garden class",
                    "--start", "2027-01-05 09:00", "--end", "2027-01-05 10:00",
                    "--calendar", "Planner Calendar", "--id", event["id"])
            self.assertEqual(json.loads(queue.read_text(encoding="utf-8"))["updated_at"], saved_updated_at)

            unrelated_event = {"title": "Unrelated schedule", "calendar": "Home",
                               "start": "2027-01-04 08:00", "end": "2027-01-04 09:00", "notes": "no planner id"}
            unrelated_reminder = {"title": "Unrelated task", "list": "Home",
                                  "due": "2027-01-04 07:00", "notes": "no planner id"}
            state_path.write_text(json.dumps({"calendar": [unrelated_event], "reminders": [unrelated_reminder]}),
                                  encoding="utf-8")
            self.assertIn('"created": 2', run_cli("simulate", queue, "--state", state_path))
            self.assertIn('"unchanged": 2', run_cli("simulate", queue, "--state", state_path))

            run_cli("reschedule-event", "--queue", queue, "--id", event["id"],
                    "--start", "2027-01-06 09:00", "--end", "2027-01-06 10:00")
            run_cli("reschedule-reminder", "--queue", queue, "--id", reminder["id"],
                    "--due", "2027-01-06 08:30")
            moved = json.loads(queue.read_text(encoding="utf-8"))
            moved_event, moved_reminder = moved["calendar_events"][0], moved["reminders"][0]
            self.assertEqual((moved_event["id"], moved_reminder["id"]), (event["id"], reminder["id"]))
            self.assertNotEqual((moved_event["rev"], moved_reminder["rev"]), old_revs)
            self.assertIn('"updated": 2', run_cli("simulate", queue, "--state", state_path))

            run_cli("remove", "--queue", queue, "--kind", "calendar", "--id", event["id"])
            run_cli("remove", "--queue", queue, "--kind", "reminder", "--id", reminder["id"])
            deleted = json.loads(queue.read_text(encoding="utf-8"))
            self.assertEqual((len(deleted["calendar_events"]), len(deleted["reminders"])), (0, 0))
            for tomb in deleted["deleted_calendar_events"] + deleted["deleted_reminders"]:
                self.assertTrue(tomb["id_tag"].startswith("[gg-id:"))
                self.assertTrue(tomb["deleted_at"])
            self.assertIn('"deleted": 2', run_cli("simulate", queue, "--state", state_path))
            final = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(final["calendar"], [unrelated_event])
            self.assertEqual(final["reminders"], [unrelated_reminder])


if __name__ == "__main__":
    unittest.main()
