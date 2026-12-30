<div align="center">

<img src="assets/hero-banner-en.svg" alt="AI Apple Planner: Share your goals with AI, plan your full day or week, and auto-sync to iPhone Calendar and Reminders" width="100%" />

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

> **Share your goals, routine, and constraints with your AI—let it plan your full day or week and auto-sync straight to Apple Calendar and Reminders on your iPhone.**  
> **You don't need to know GitHub Gist or Python**—it's free, open source, never asks for your Apple ID password, and your AI assistant can handle the computer setup for you. Built for the author's own iPhone setup; **currently iPhone-only (tested on iOS 27.2; other recent iOS versions have not been individually verified), with Android support not yet developed**.

---

## What Does It Do?

- **Let AI plan your full day or week—not just jot down single notes**: Chat through your goals, routine, and constraints, let AI build a full schedule and reminders, and sync them straight to your iPhone.
- **Calendar & Reminders updated together**: Add full-week plans, reschedule on the fly, or delete canceled items across Apple's built-in apps.
- **Timed auto-sync with no duplicates**: Run it on a schedule via Apple Shortcuts; items already added are automatically skipped.
- **No Apple password, dedicated lists only**: Never asks for your Apple ID password and only writes to the dedicated lists you create—your everyday lists stay untouched.

---

## How It Works

<p align="center">
  <img src="assets/architecture-en.svg" alt="How AI Apple Planner Works in Three Simple Steps" width="100%" />
</p>

**You don't need to understand Gist or Python**—think of a GitHub Gist as a **free private cloud note that only you can edit**: once you and your AI plan your day or week, your AI writes the schedule to that note, and Apple's built-in Shortcuts app automatically syncs it into your Calendar and Reminders.

---

## How to Use It

### Daily Use (Just 2 Steps)

1. **Chat through your goals and constraints with your AI**, e.g. *"Plan my full week of deep work, workouts, and evening reminders around my routine, then sync it."*
2. **Let your iPhone auto-sync on a schedule (recommended)**: Set up a timed automation for "AI Apple Planner Sync" in Apple **Shortcuts → Automation** so plans land hands-free—or tap the shortcut anytime for an instant refresh.

### First-Time Setup (One-Time, ~3 Minutes)

#### Step 1 | Let Your AI Set Up Your Computer (Recommended—No Python or Gist Knowledge Needed)

Works with **Orca**, Claude Code, Codex, Cursor, or any AI tool that can operate on your computer (if you haven't explored multi-agent workspaces yet, check out Orca; the project itself isn't tied to any platform). Paste this short prompt into your AI assistant:

```text
Please read docs/CLI_GUIDE.en.md in this repo and walk me through the one-time setup:
1. Check my setup and create my private cloud note (Secret Gist);
2. Add one test calendar event and one test reminder, then sync them;
3. Give me the final link to paste into my iPhone Shortcut and help me verify it works.
From now on, whenever I share my goals and ask you to plan my full day or week and sync it, follow that guide.
```

> Comfortable with the terminal and prefer manual setup? Jump straight to the [Full Install & Command Guide](docs/CLI_GUIDE.en.md).

#### Step 2 | Import the Shortcut on Your iPhone (1 Minute)

1. On your iPhone, create one dedicated Calendar (e.g. `Planner Calendar`) and one dedicated Reminders list (e.g. `Planner Reminders`).
2. Open the [latest release page](https://github.com/JonJChen/AI-Apple-Planner/releases/latest) on your iPhone, tap `AI-Apple-Planner-Sync.shortcut` to import it, and fill in the 4 boxes in order:
   - Box 1: Paste the private cloud note link from Step 1
   - Box 2: Your dedicated Calendar name (e.g. `Planner Calendar`)
   - Box 3: Your dedicated Reminders list name (e.g. `Planner Reminders`)
   - Box 4: Keep the default `ap` and tap Next
3. Tap to run the shortcut and check Calendar and Reminders for your test items—then enable a daily schedule in **Shortcuts → Automation**!

---

## Good to Know

- **Platform scope**: Currently iPhone-only (Apple Calendar & Reminders), tested on **iOS 27.2** (other recent iOS versions with Apple Shortcuts have not been individually verified); Android support is not yet developed.
- **Keep secrets out of your cloud note**: A Secret Gist isn't searchable, but anyone who has the link can view it—only put ordinary schedules there, never passwords or private data.
- **Dedicated lists only**: The shortcut only touches the dedicated Calendar and Reminders list you set up, and asks for confirmation before deleting anything.
- **Honest verification status**: Core add, duplicate-skip, reschedule, and delete flows have been verified on real **iOS 27.2** iPhone hardware using the isolated test build; the public generic shortcut has passed offline and Mac native checks—we recommend trying it first with fresh dedicated test lists.

---

## Technical Docs

| Topic | Documentation | What's Inside |
| --- | --- | --- |
| **Manual Setup & Commands** | [docs/CLI_GUIDE.en.md](docs/CLI_GUIDE.en.md) · [docs/CLI_GUIDE.md](docs/CLI_GUIDE.md) | Step-by-step manual install, all command flags, and detailed AI instructions |
| **FAQ & Safety Boundaries** | [docs/TROUBLESHOOTING.en.md](docs/TROUBLESHOOTING.en.md) · [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Import details, iOS permissions, delete prompts, recovery, and full boundaries |
| **Chinese Home & References** | [README.md](README.md) · [mac/AI-Apple-Planner-RC5-Validation.md](mac/AI-Apple-Planner-RC5-Validation.md) · [shortcuts/shortcut-template.json](shortcuts/shortcut-template.json) · [examples/protocol-v2.example.json](examples/protocol-v2.example.json) | Chinese homepage, shortcut verification log, and technical references |

Released under the [MIT License](LICENSE) (Copyright (c) 2026 AI Apple Planner contributors).
