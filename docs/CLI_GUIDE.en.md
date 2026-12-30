# CLI Guide

[简体中文](CLI_GUIDE.md) · [Back to English Homepage](../README.en.md) · [Troubleshooting & Boundaries](TROUBLESHOOTING.en.md)

The `AI Apple Planner` CLI runs on the **Python 3.10+ standard library** with zero third-party dependencies. Run all commands from the repository root via `python -m planner.cli <subcommand>`. Every command requires an explicit queue path and never scans or mutates unrelated JSON files.

---

## 1. Managing Events and Reminders

### Add a Calendar Event (`add-event`)

```bash
python -m planner.cli add-event \
  --queue planner-queue.json \
  --title "Weekly Sync" \
  --start "2027-01-15 14:00" \
  --end "2027-01-15 15:00" \
  --notes "Bring review slides" \
  --calendar "Planner Calendar"
```

| Flag | Required | Default | Description |
| --- | :---: | --- | --- |
| `--queue` | Yes | — | Local queue JSON path (created if missing) |
| `--title` | Yes | — | Event title (non-empty) |
| `--start` | Yes | — | Start time in local naive format `YYYY-MM-DD HH:MM` |
| `--end` | No | `start + 60 min` | End time; must be later than `--start` |
| `--notes` | No | `""` | Note body (`[gg-id:...]` and `[gg-ver:...]` tags are appended automatically) |
| `--calendar` | No | `Planner Calendar` | Dedicated Apple Calendar name |
| `--source` | No | `ap` | Source prefix matching `[a-z][a-z0-9_-]{0,31}` |
| `--id` | No | Auto-generated | Optional manual ID; must start with `<source>-cal-` |

### Add a Reminder (`add-reminder`)

```bash
python -m planner.cli add-reminder \
  --queue planner-queue.json \
  --title "Review agenda" \
  --due "2027-01-15 13:30" \
  --notes "Check projector" \
  --list "Planner Reminders"
```

| Flag | Required | Default | Description |
| --- | :---: | --- | --- |
| `--queue` | Yes | — | Local queue JSON path |
| `--title` | Yes | — | Reminder title (non-empty) |
| `--due` | Yes | — | Due time in local naive format `YYYY-MM-DD HH:MM` |
| `--notes` | No | `""` | Note body |
| `--list` | No | `Planner Reminders` | Dedicated Apple Reminders list name |
| `--source` | No | `ap` | Source prefix |
| `--id` | No | Auto-generated | Optional manual ID; must start with `<source>-rem-` |

### Reschedule (`reschedule-event` / `reschedule-reminder`)

Rescheduling **preserves the original ID** and recomputes `rev` and `ver_tag` so the iPhone shortcut updates in place instead of creating duplicates:

```bash
# Reschedule event (--end is optional; defaults to +60 min)
python -m planner.cli reschedule-event \
  --queue planner-queue.json \
  --id ap-cal-demo01 \
  --start "2027-01-16 14:00" \
  --end "2027-01-16 15:00"

# Reschedule reminder
python -m planner.cli reschedule-reminder \
  --queue planner-queue.json \
  --id ap-rem-demo01 \
  --due "2027-01-16 13:30"
```

### Targeted Delete (`remove`)

Moves an active item out of the active array and writes a tombstone carrying `source`, target container name, and `id_tag`:

```bash
# --kind must be calendar or reminder
python -m planner.cli remove --queue planner-queue.json --kind calendar --id ap-cal-demo01
python -m planner.cli remove --queue planner-queue.json --kind reminder --id ap-rem-demo01
```

> **Note**: Local `updated_at` is refreshed only when queue content actually changes; identical writes do not fabricate a new timestamp.

---

## 2. Gist Transport Commands (Explicit Network I/O)

Only `fetch-gist` and `publish-gist` perform network requests. Offline workflows never invoke them.

### Environment Variables

| Variable | Required | Description |
| --- | :---: | --- |
| `AI_APPLE_PLANNER_GIST_ID` | Yes | Target Secret Gist ID |
| `GH_TOKEN` / `GITHUB_TOKEN` | No | GitHub token; falls back to `gh auth token` when unset |
| `AI_APPLE_PLANNER_API_BASE` | No | Custom API base URL (defaults to `https://api.github.com`) |

### Fetch and Publish

```bash
# Download ai-apple-planner.json from your Secret Gist, validate, and save locally
python -m planner.cli fetch-gist --out ai-apple-planner.json

# Strictly validate the local queue and PATCH ai-apple-planner.json on your Secret Gist
python -m planner.cli publish-gist ai-apple-planner.json
```

> **Strict validation on publish**: Normal local reads (`load_queue`) migrate an empty `updated_at` to the current local time, whereas `publish-gist` validates the raw JSON strictly and rejects an empty `updated_at`.

---

## 3. Offline Simulation and Unit Tests

### Demo, Validate, and Simulate

`demo` writes synthetic sample items; `validate` verifies schema v2 rules; `simulate` replays sync against a local JSON state file with zero network or Apple app access:

```powershell
# Windows PowerShell (on macOS/Linux, use /tmp/... paths)
$fixture = Join-Path $env:TEMP 'ai-apple-planner-fixture.json'
$state   = Join-Path $env:TEMP 'ai-apple-planner-device-state.json'

python -m planner.cli demo --out $fixture
python -m planner.cli validate $fixture
python -m planner.cli simulate $fixture --state $state
python -m planner.cli simulate $fixture --state $state
```

### Dual-Encoding Unit Tests

Run the test suite under both the default locale encoding and explicit UTF-8 mode:

```powershell
python -m unittest discover -s tests -v
python -X utf8 -m unittest discover -s tests -v
```

Tests cover adds, idempotent reruns, cross-day rescheduling, both tombstone deletions, protection of unrelated items, malformed inputs, and Gist transport retries.

---

## 4. Schema v2 Summary

See [examples/protocol-v2.example.json](../examples/protocol-v2.example.json) for a complete sample. Top-level fields:

| Field | Type | Description |
| --- | --- | --- |
| `schema_version` | `int` | Fixed at `2` |
| `updated_at` | `string` | Local naive timestamp `YYYY-MM-DD HH:MM`, anchor for the ±366-day window |
| `calendar_events` | `array` | Active events (`id`, `rev`, `id_tag`, `ver_tag`, `title`, `start`, `end`, `calendar`, `notes`, `source`) |
| `reminders` | `array` | Active reminders (`id`, `rev`, `id_tag`, `ver_tag`, `title`, `due`, `list`, `notes`, `source`) |
| `deleted_calendar_events` | `array` | Calendar tombstones (`id`, `id_tag`, `calendar`, `deleted_at`, `source`) |
| `deleted_reminders` | `array` | Reminder tombstones (`id`, `id_tag`, `list`, `deleted_at`, `source`) |

**Key invariants**:
- Every `id` must be globally unique across all four arrays;
- IDs must match `<source>-cal-` or `<source>-rem-`;
- Active calendar event `start` must lie within **±366 days** of `updated_at`, with `end > start`;
- `notes` automatically carries `[gg-id:<id>] [gg-ver:<id>:<rev>]` for exact matching on iPhone.
