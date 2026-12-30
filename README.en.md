<div align="center">

<img src="assets/hero-banner-en.svg" alt="AI Apple Planner Hero Banner: Sync local AI agents and CLI schedules to Apple Calendar and Reminders" width="100%" />

<p>
  <a href="README.md">简体中文</a> / <strong>English</strong>
  &nbsp;·&nbsp;
  <a href="#5-minute-quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="#how-it-works">How It Works</a>
  &nbsp;·&nbsp;
  <a href="#let-ai-schedule-for-you">AI Scheduling</a>
  &nbsp;·&nbsp;
  <a href="#safety-and-boundaries">Safety &amp; Boundaries</a>
  &nbsp;·&nbsp;
  <a href="#documentation-index-and-license">Docs &amp; License</a>
</p>

<p>
  <code>MIT License</code> · <code>v0.1.1</code> · <code>Python 3.10+ Stdlib</code> · <code>Apple Shortcuts</code> · <code>Orca Ready</code>
</p>

</div>

# AI Apple Planner

> **Sync local AI agents or CLI schedules to Apple Calendar and Reminders—safely and idempotently.**  
> No Apple ID password required, no paid relay service, and zero third-party Python dependencies. Everything stays isolated inside your dedicated calendar and reminders list with ID-based deduplication, safe rescheduling, and targeted deletion.

---

## Why This Design?

| Common Pain Points | How AI Apple Planner Solves It |
| --- | --- |
| **Manual entry is tedious**: copying plans from an AI chat into your phone by hand breaks flow. | **Local CLI queue**: your AI agent or terminal writes structured items; iPhone pulls them in one tap or on a schedule. |
| **Third-party tools want Apple credentials or subscriptions**: most bridges ask for app-specific passwords or cloud accounts. | **Private GitHub Gist relay**: credentials stay in your own `gh` / `GH_TOKEN` environment—free and under your control. |
| **`.ics` feeds are read-only and skip Reminders**: calendar subscriptions lag, cannot manage Reminders, and make targeted cleanup hard. | **Calendar + Reminders together**: native Apple Shortcuts writes to both dedicated containers with add, reschedule, and delete support. |
| **Re-running sync creates duplicates**: naive scripts pile up duplicate events or leave stale entries behind after rescheduling. | **ID & version tags**: every item carries `[gg-id]` and `[gg-ver]`; reruns skip unchanged items and reschedules preserve the original ID. |

---

## How It Works

<p align="center">
  <img src="assets/architecture-en.svg" alt="AI Apple Planner Three-Step Workflow Architecture" width="100%" />
</p>

<details>
<summary>View plain-text architecture summary (for terminals and accessibility)</summary>

```text
[1] You & Your AI Agent (or Local CLI)
      python -m planner.cli add-event / add-reminder / reschedule-* / remove
      `--> Writes a local JSON queue with unique IDs, version tags, and tombstones (offline by default)
              |
              v  python -m planner.cli publish-gist <queue.json>
[2] Your Private GitHub Gist (ai-apple-planner.json · schema v2)
      `--> Serves a stable HTTPS raw URL without a commit hash
              |
              v  iPhone Shortcuts (1-tap or scheduled Automation)
[3] Apple Calendar & Reminders (Dedicated Containers Only)
      |--> Planner Calendar  (ID deduplication, safe cross-day reschedule, post-write verification)
      `--> Planner Reminders (due reminders & targeted tombstone delete; never touches everyday lists)
```

</details>

---

## 5-Minute Quick Start

Prerequisites: **Python 3.10+** (zero `pip install` needed), an **iPhone**, and an authenticated [GitHub CLI (`gh`)](https://cli.github.com/) (or a `GH_TOKEN` environment variable).

### Step 1 | Create One Secret Gist (One-Time)

Generate a valid starter queue locally and publish it as a Secret Gist via `gh`:

```powershell
# 1. Create a valid starter queue (works on PowerShell, macOS, and Linux)
python -m planner.cli demo --out ai-apple-planner.json

# 2. Create a Secret Gist (omitting --public keeps it secret)
gh gist create ai-apple-planner.json -d "AI Apple Planner queue"
```

Copy the `<GIST_ID>` from the end of the returned Gist URL, then:
1. Export `AI_APPLE_PLANNER_GIST_ID` in your shell:
   ```powershell
   # Windows PowerShell (current session)
   $env:AI_APPLE_PLANNER_GIST_ID = "<YOUR_GIST_ID>"

   # macOS / Linux (current session)
   export AI_APPLE_PLANNER_GIST_ID="<YOUR_GIST_ID>"
   ```
2. Build the stable raw URL **without a commit hash** (always points to the latest revision for Step 2):
   ```text
   https://gist.githubusercontent.com/<YOUR_GITHUB_USERNAME>/<YOUR_GIST_ID>/raw/ai-apple-planner.json
   ```

### Step 2 | Import the iPhone Shortcut (One-Time, 1 Minute)

On your iPhone, create one dedicated Calendar (e.g. `Planner Calendar`) and one dedicated Reminders list (e.g. `Planner Reminders`) with unique names.

Download `AI-Apple-Planner-Sync.shortcut` from the [v0.1.1 Release](https://github.com/JonJChen/AI-Apple-Planner/releases/latest) (or open [mac/AI Apple Planner Sync.shortcut](mac/AI%20Apple%20Planner%20Sync.shortcut) from this repo), tap to import it on iPhone, and answer the 4 import prompts in order:

| # | Import Prompt | Value to Enter | Tip |
| :---: | --- | --- | --- |
| 1 | Gist raw direct URL | The HTTPS raw URL from Step 1 | **Must not include a commit hash** |
| 2 | Dedicated Calendar name | e.g. `Planner Calendar` | Must match your iPhone Calendar name uniquely |
| 3 | Dedicated Reminders list | e.g. `Planner Reminders` | Must match your iPhone Reminders list uniquely |
| 4 | `source` identifier | `ap` | **Keep the default `ap` and tap Next** |

> **Pro Tip**: After verifying your first run, open iPhone **Shortcuts → Automation** and add a time-of-day trigger to run `AI Apple Planner Sync` automatically in the background.

### Step 3 | Write and Sync Your First Test Items

Add a calendar event and a reminder, then push to your Secret Gist (**no need to pass `--id`**—unique IDs are generated automatically):

```powershell
python -m planner.cli add-event --queue ai-apple-planner.json --title "Weekly Sync" --start "2027-01-15 14:00" --end "2027-01-15 15:00"
python -m planner.cli add-reminder --queue ai-apple-planner.json --title "Review agenda" --due "2027-01-15 13:30"
python -m planner.cli publish-gist ai-apple-planner.json
```

Run `AI Apple Planner Sync` on your iPhone. Both items will appear in your dedicated containers, and running the shortcut again will skip them without creating duplicates.

<details>
<summary>Want to try locally offline without touching GitHub or iPhone first? (Expand)</summary>

All local CLI commands and the device simulator run completely offline and only touch paths you explicitly pass:

```powershell
# Windows PowerShell
$fixture = Join-Path $env:TEMP 'ai-apple-planner-fixture.json'
$state   = Join-Path $env:TEMP 'ai-apple-planner-device-state.json'
python -m planner.cli demo --out $fixture
python -m planner.cli validate $fixture
python -m planner.cli simulate $fixture --state $state
python -m planner.cli simulate $fixture --state $state   # Second run skips all unchanged items
```

See the [CLI Guide](docs/CLI_GUIDE.en.md) for rescheduling, deletion, and Gist fetch commands.

</details>

---

## Let AI Schedule for You

In daily use, you never have to type long commands manually. AI Apple Planner pairs naturally with **Orca**, Claude Code, Codex, or any AI assistant that can run local terminal commands. If you are new to multi-agent workspaces, Orca is worth a look—yet the CLI itself stays completely platform-agnostic.

Give your AI assistant the copy-ready prompt snippet below (adjusting the queue filename as needed), then just speak naturally:

```text
You can manage my Apple Calendar and Reminders using the local AI Apple Planner CLI.
Queue file: ai-apple-planner.json (AI_APPLE_PLANNER_GIST_ID is already configured).
All timestamps must use local naive format YYYY-MM-DD HH:MM (e.g. 2027-01-15 14:00).

Commands:
- Add event (auto-generates ID; --end defaults to +60 min if omitted):
  python -m planner.cli add-event --queue ai-apple-planner.json --title "<title>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM" [--notes "<notes>"]
- Add reminder (auto-generates ID):
  python -m planner.cli add-reminder --queue ai-apple-planner.json --title "<title>" --due "YYYY-MM-DD HH:MM" [--notes "<notes>"]
- Reschedule event (preserves original ID):
  python -m planner.cli reschedule-event --queue ai-apple-planner.json --id "<ID>" --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM"
- Reschedule reminder (preserves original ID):
  python -m planner.cli reschedule-reminder --queue ai-apple-planner.json --id "<ID>" --due "YYYY-MM-DD HH:MM"
- Targeted delete (writes tombstone; kind is calendar or reminder):
  python -m planner.cli remove --queue ai-apple-planner.json --kind calendar --id "<ID>"
- Publish to Secret Gist (run only after queue edits are confirmed):
  python -m planner.cli publish-gist ai-apple-planner.json
```

---

## Safety and Boundaries

- **Secret Gist is not access control**: Secret Gists are unlisted from public search, but **anyone holding the URL can read them**. Never store sensitive personal or confidential data in your sync queue.
- **Strict container isolation**: The shortcut matches items strictly by full `[gg-id:...]` tags inside your dedicated Calendar and Reminders list, leaving all other everyday lists untouched.
- **Deletion confirmation & ±366-day window**: Deletions use tombstones and rely on system confirmation—always review the native prompt before confirming. Calendar event lookup and validation cover **±366 days** around `updated_at`.
- **Post-write checks & no cross-app rollback**: The shortcut re-queries saved items after writing; if network drops or a partial write occurs, native Apple actions have no transactional rollback—inspect device state before rerunning (see [Troubleshooting & Boundaries](docs/TROUBLESHOOTING.en.md)).
- **Honest verification scope**: The isolated test build has been verified on real iPhone hardware for adding, rerun deduplication, cross-day rescheduling, and targeted deletion. The public generic signed build (`AI Apple Planner Sync.shortcut`) has completed offline regression and Mac native component verification, and **has not yet undergone a separate full end-to-end iPhone run**.

---

## Documentation Index and License

| Category | Entry Points | Summary |
| --- | --- | --- |
| **CLI Reference** | [docs/CLI_GUIDE.en.md](docs/CLI_GUIDE.en.md) · [docs/CLI_GUIDE.md](docs/CLI_GUIDE.md) | All subcommands, Gist environment variables, offline simulation, and v2 schema |
| **Troubleshooting** | [docs/TROUBLESHOOTING.en.md](docs/TROUBLESHOOTING.en.md) · [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Import prompts, permissions, delete confirmation, recovery, and verification scope |
| **Chinese Homepage** | [README.md](README.md) | 简体中文主页 |
| **Audit & Technical Reference** | [mac/AI-Apple-Planner-RC5-Validation.md](mac/AI-Apple-Planner-RC5-Validation.md) · [mac/AI-Apple-Planner-RC5-Source.zip](mac/AI-Apple-Planner-RC5-Source.zip) · [shortcuts/shortcut-template.json](shortcuts/shortcut-template.json) · [examples/protocol-v2.example.json](examples/protocol-v2.example.json) | Signed shortcut SHA-256 verification log, source archive, template manifest, and v2 sample |

Released under the [MIT License](LICENSE) (Copyright (c) 2026 AI Apple Planner contributors).
