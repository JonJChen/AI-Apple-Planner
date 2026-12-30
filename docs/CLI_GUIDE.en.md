# Full Install & CLI Guide

[简体中文](CLI_GUIDE.md) · [Back to English Homepage](../README.en.md) · [Troubleshooting & Boundaries](TROUBLESHOOTING.en.md)

The `AI Apple Planner` CLI runs on the **Python 3.10+ standard library** with zero third-party dependencies (no `pip install` needed). Run all commands from the repository root via `python -m planner.cli <subcommand>`. Every command requires an explicit queue path and never scans or mutates unrelated JSON files.

---

## 0. Complete First-Time Setup (Manual or AI-Assisted)

Prerequisites: **Python 3.10+** and an authenticated [GitHub CLI (`gh`)](https://cli.github.com/) (or a `GH_TOKEN` / `GITHUB_TOKEN` environment variable).

### Step 1: Generate a Starter Queue & Create a Secret Gist

```powershell
# 1. Create a valid starter queue locally (works on PowerShell, macOS, and Linux)
python -m planner.cli demo --out ai-apple-planner.json

# 2. Create a Secret Gist (omitting --public keeps it secret)
gh gist create ai-apple-planner.json -d "AI Apple Planner queue"
```

Copy the `<GIST_ID>` from the end of the returned Gist URL.

### Step 2: Set `AI_APPLE_PLANNER_GIST_ID`

```powershell
# Windows PowerShell (current session; use [Environment]::SetEnvironmentVariable to persist)
$env:AI_APPLE_PLANNER_GIST_ID = "<YOUR_GIST_ID>"

# macOS / Linux (current session; add to ~/.zshrc or ~/.bashrc to persist)
export AI_APPLE_PLANNER_GIST_ID="<YOUR_GIST_ID>"
```

### Step 3: Build the Stable Raw URL Without a Commit Hash (For iPhone Shortcut)

```text
https://gist.githubusercontent.com/<YOUR_GITHUB_USERNAME>/<YOUR_GIST_ID>/raw/ai-apple-planner.json
```

> **Important**: Never include a 40-character `/raw/<commit-hash>/` segment, or the iPhone shortcut will stay pinned to an old revision forever.

### Step 4: Write & Publish Your First Test Items

```powershell
python -m planner.cli add-event --queue ai-apple-planner.json --title "Weekly Sync" --start "2027-01-15 14:00" --end "2027-01-15 15:00"
python -m planner.cli add-reminder --queue ai-apple-planner.json --title "Review agenda" --due "2027-01-15 13:30"
python -m planner.cli publish-gist ai-apple-planner.json
```

Then give the user the stable raw URL above so they can paste it into the iPhone shortcut along with their dedicated Calendar name, dedicated Reminders list name, and default `ap`.

---

## 1. Detailed CLI Instructions for AI Assistants

When you (the AI assistant) manage Apple Calendar and Reminders on the user's behalf, follow these exact conventions:

- **Queue file**: Use the user's local `ai-apple-planner.json` (with `AI_APPLE_PLANNER_GIST_ID` pointing to their Secret Gist).
- **Timestamp format**: Every `--start`, `--end`, and `--due` value must be local naive `YYYY-MM-DD HH:MM` (e.g. `2027-01-15 14:00`).
- **Custom container names**: If the user chose custom Apple Calendar or Reminders list names, always pass `--calendar "<name>"` or `--list "<name>"` (defaults are `Planner Calendar` and `Planner Reminders`).
- **ID handling**: Omit `--id` when adding items (IDs are auto-generated). For rescheduling or deleting, inspect the queue JSON first to get the exact `id`.
- **Publishing**: Only run `publish-gist` after queue edits are complete and verified.

```powershell
# Add event (--end defaults to +60 min if omitted)
python -m planner.cli add-event --queue ai-apple-planner.json --title "<title>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM" [--notes "<notes>"] [--calendar "<calendar name>"]

# Add reminder
python -m planner.cli add-reminder --queue ai-apple-planner.json --title "<title>" --due "YYYY-MM-DD HH:MM" [--notes "<notes>"] [--list "<list name>"]

# Reschedule event (preserves original ID)
python -m planner.cli reschedule-event --queue ai-apple-planner.json --id "<ID>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM"

# Reschedule reminder (preserves original ID)
python -m planner.cli reschedule-reminder --queue ai-apple-planner.json --id "<ID>" --due "YYYY-MM-DD HH:MM"

# Targeted delete (writes tombstone; --kind is calendar or reminder)
python -m planner.cli remove --queue ai-apple-planner.json --kind calendar --id "<ID>"
python -m planner.cli remove --queue ai-apple-planner.json --kind reminder --id "<ID>"

# Publish to Secret Gist
python -m planner.cli publish-gist ai-apple-planner.json
```

---

## 2. Subcommand Reference

### Add a Calendar Event (`add-event`)

```bash
python -m planner.cli add-event --queue planner-queue.json --title "Weekly Sync" --start "2027-01-15 14:00" --end "2027-01-15 15:00" --notes "Bring review slides" --calendar "Planner Calendar"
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
python -m planner.cli add-reminder --queue planner-queue.json --title "Review agenda" --due "2027-01-15 13:30" --notes "Check projector" --list "Planner Reminders"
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
python -m planner.cli reschedule-event --queue planner-queue.json --id ap-cal-demo01 --start "2027-01-16 14:00" --end "2027-01-16 15:00"

# Reschedule reminder
python -m planner.cli reschedule-reminder --queue planner-queue.json --id ap-rem-demo01 --due "2027-01-16 13:30"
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

## 3. Gist Transport Commands (Explicit Network I/O)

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

## 4. Offline Simulation and Unit Tests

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

## 5. Schema v2 Summary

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
