<div align="center">

<img src="assets/hero-banner-en.svg" alt="AI Apple Planner: Tell your AI your plans and sync to Apple Calendar and Reminders" width="100%" />

<p>
  <a href="README.md">简体中文</a> / <strong>English</strong>
  &nbsp;·&nbsp;
  <a href="#what-does-it-do">What It Does</a>
  &nbsp;·&nbsp;
  <a href="#how-to-use-it">How to Use It</a>
  &nbsp;·&nbsp;
  <a href="#good-to-know">Good to Know</a>
  &nbsp;·&nbsp;
  <a href="#technical-docs">Technical Docs</a>
</p>

</div>

# AI Apple Planner

> **Tell your AI your plans in plain English, and sync them straight to Apple Calendar and Reminders on your iPhone.**  
> **You don't need to know GitHub Gist or Python**—it's free, open source, never asks for your Apple ID password, and your AI assistant can handle the computer setup for you.

---

## What Does It Do?

- **Stop copying plans by hand**: Finish chatting with your AI and send your schedule straight to your iPhone.
- **Calendar & Reminders together**: Add, reschedule, or delete both events and reminders in Apple's built-in apps.
- **No duplicates, ever**: Running sync again automatically skips items you already added.
- **Safe and isolated**: Never asks for your Apple ID password and only writes to the dedicated lists you create—your everyday lists stay untouched.

---

## How It Works

<p align="center">
  <img src="assets/architecture-en.svg" alt="How AI Apple Planner Works in Three Simple Steps" width="100%" />
</p>

**You don't need to understand Gist or Python**—think of a GitHub Gist as a **free private cloud note that only you can edit**: your AI writes your plans to that note, and Apple's built-in Shortcuts app copies them into your Calendar and Reminders.

---

## How to Use It

### Daily Use (Just 2 Steps)

1. **Talk to your AI naturally**, e.g. *"Add a weekly sync to my calendar tomorrow at 2 PM, remind me 30 minutes before, and sync it."*
2. **Tap "AI Apple Planner Sync" on your iPhone** (or set a daily timer in Apple **Shortcuts → Automation** so it runs hands-free).

### First-Time Setup (One-Time, ~3 Minutes)

#### Step 1 | Let Your AI Set Up Your Computer (Recommended—No Python or Gist Knowledge Needed)

Works with **Orca**, Claude Code, Codex, Cursor, or any AI tool that can operate on your computer (if you haven't explored multi-agent workspaces yet, check out Orca; the project itself isn't tied to any platform). Paste this short prompt into your AI assistant:

```text
Please read docs/CLI_GUIDE.en.md in this repo and walk me through the one-time setup:
1. Check my setup and create my private cloud note (Secret Gist);
2. Add one test calendar event and one test reminder, then sync them;
3. Give me the final link to paste into my iPhone Shortcut and help me verify it works.
From now on, whenever I ask in plain language to add, move, or delete plans, follow that guide.
```

> Comfortable with the terminal and prefer manual setup? Jump straight to the [Full Install & Command Guide](docs/CLI_GUIDE.en.md).

#### Step 2 | Import the Shortcut on Your iPhone (1 Minute)

1. On your iPhone, create one dedicated Calendar (e.g. `Planner Calendar`) and one dedicated Reminders list (e.g. `Planner Reminders`).
2. Open the [latest release page](https://github.com/JonJChen/AI-Apple-Planner/releases/latest) on your iPhone, tap `AI-Apple-Planner-Sync.shortcut` to import it, and fill in the 4 boxes in order:
   - Box 1: Paste the private cloud note link from Step 1
   - Box 2: Your dedicated Calendar name (e.g. `Planner Calendar`)
   - Box 3: Your dedicated Reminders list name (e.g. `Planner Reminders`)
   - Box 4: Keep the default `ap` and tap Next
3. Tap to run the shortcut, then check Calendar and Reminders to see your first test items appear!

---

## Good to Know

- **Keep secrets out of your cloud note**: A Secret Gist isn't searchable, but anyone who has the link can view it—only put ordinary schedules there, never passwords or private data.
- **Dedicated lists only**: The shortcut only touches the dedicated Calendar and Reminders list you set up, and asks for confirmation before deleting anything.
- **Honest verification status**: Core add, duplicate-skip, reschedule, and delete flows have been verified on real iPhone hardware using the isolated test build; the public generic shortcut has passed offline and Mac native checks—we recommend trying it first with fresh dedicated test lists.

---

## Technical Docs

| Topic | Documentation | What's Inside |
| --- | --- | --- |
| **Manual Setup & Commands** | [docs/CLI_GUIDE.en.md](docs/CLI_GUIDE.en.md) · [docs/CLI_GUIDE.md](docs/CLI_GUIDE.md) | Step-by-step manual install, all command flags, and detailed AI instructions |
| **FAQ & Safety Boundaries** | [docs/TROUBLESHOOTING.en.md](docs/TROUBLESHOOTING.en.md) · [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Import details, iOS permissions, delete prompts, recovery, and full boundaries |
| **Chinese Home & References** | [README.md](README.md) · [mac/AI-Apple-Planner-RC5-Validation.md](mac/AI-Apple-Planner-RC5-Validation.md) · [shortcuts/shortcut-template.json](shortcuts/shortcut-template.json) · [examples/protocol-v2.example.json](examples/protocol-v2.example.json) | Chinese homepage, shortcut verification log, and technical references |

Released under the [MIT License](LICENSE) (Copyright (c) 2026 AI Apple Planner contributors).
