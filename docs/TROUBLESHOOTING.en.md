# Troubleshooting & Boundaries

[简体中文](TROUBLESHOOTING.md) · [Back to English Homepage](../README.en.md) · [CLI Guide](CLI_GUIDE.en.md)

This guide covers iPhone shortcut setup details, permissions, deletion prompts, partial-write recovery, and the current verification scope.

---

## 1. The Four Shortcut Import Prompts

When importing `AI Apple Planner Sync.shortcut`, keep the shortcut name as `AI Apple Planner Sync` (cancel if prompted to overwrite an older copy) and enter the 4 values in exact order:

1. **Gist raw direct URL**: must be an HTTPS URL **without a commit hash**:
   ```text
   https://gist.githubusercontent.com/<YOUR_USERNAME>/<YOUR_GIST_ID>/raw/ai-apple-planner.json
   ```
   > Clicking the Raw button in GitHub's web UI usually copies a URL containing a 40-character commit hash (`/raw/<hash>/ai-apple-planner.json`). Remove that hash segment so iPhone always fetches the latest revision.
2. **Dedicated Calendar name**: e.g. `Planner Calendar`. Create it in Apple Calendar beforehand and ensure the name is **unique and synced**.
3. **Dedicated Reminders list name**: e.g. `Planner Reminders`. Create it in Apple Reminders beforehand and ensure the name is **unique and synced**.
4. **`source` identifier**: defaults to `ap` (matching the CLI's `--source ap`). Most users can keep `ap` and tap Next.

---

## 2. Permissions and Container Isolation

- **Full Read access**: On the first run, iOS prompts for Calendar and Reminders access. The shortcut requires **Full Access** to query `[gg-id:...]` tags for deduplication and post-write verification. If you accidentally chose Add-Only or Denied, update it under **Settings → Privacy & Security**.
- **Strict container isolation**: The shortcut operates solely inside the dedicated Calendar and Reminders list you configured, validating `source`, container name, and full ID tags. If a source or prefix mismatch is reported, stop and inspect your queue rather than widening match rules.
- **Duplicate container names**: If two calendars or reminder lists share the exact same name on your device, lookup can become ambiguous. Rename duplicates before syncing.

---

## 3. Confirmation Prompts and Deletion Behavior

- **Pre-flight add confirmation**: When new items are detected, the shortcut shows a confirmation prompt summarizing missing items, targets, and expected additions. Review it before proceeding.
- **Reschedule & time-drift repair**: If an item matches the current version tag but its saved device time differs from the queued time, the shortcut prompts item-by-item (defaulting to Cancel) with category, container, ID, current time, and planned time. Confirming repairs only the time while preserving title and notes.
- **Deletion confirmation caveats**:
  - Deletions are driven by tombstones in the queue and only target items matched twice inside your dedicated container.
  - The shortcut's custom prompt **does not list item titles or counts to be deleted**, and iOS native delete prompts may vary depending on permission settings.
  - Always restrict the shortcut to dedicated containers and carefully review the native iOS prompt before confirming deletion.

---

## 4. Date Format and the ±366-Day Window

- **Local naive timestamps**: The queue uses `YYYY-MM-DD HH:MM` without timezone offsets. Python guarantees exact local string round-trip validation, but cannot guarantee how an iOS device parses dates if regional or timezone settings are misconfigured. If dates look shifted on iPhone, pause syncing and verify device timezone settings.
- **±366-day event window**: Both local validation and the shortcut restrict active calendar event `start` times to within **±366 days** of `updated_at`. Events outside this window are rejected.

---

## 5. Network Drops, Partial Writes, and Recovery

- **No cross-app transactional rollback**: Native Apple Shortcuts actions do not provide atomic rollback across records or apps. A network drop, revoked permission, or failed post-write check can leave a partial write on your device.
- **Recommended recovery**:
  1. **Stop retrying automatically**—do not blindly re-run the shortcut.
  2. Open your dedicated Calendar and Reminders list on iPhone and inspect which items were saved, missed, or show unexpected times.
  3. Items that retain intact `[gg-id:...]` tags and remain uniquely identifiable can be safely re-synced with the same queue (already-synced items are skipped).
  4. If an item is missing, duplicated, or its tag was edited manually, clean it up by hand before running again.

---

## 6. Security Boundaries and Verification Scope

- **Secret Gist visibility**: Secret Gists are hidden from public search, but **anyone who has the URL can read them**. Never place private personal data, credentials, or confidential information in your queue. Keep `AI_APPLE_PLANNER_GIST_ID` and GitHub credentials in environment variables or `gh` CLI—never commit them to config files.
- **Platform & iOS version scope**: Currently **iPhone-only** (Apple Calendar & Reminders); **Android support is not yet developed**. Real-device verification was performed on **iOS 27.2**; other recent iOS versions with Apple Shortcuts have not been individually verified, so please test with fresh dedicated test lists first.
- **Current verification scope**:
  - The isolated test build has been verified on real **iOS 27.2** iPhone hardware for adding, rerun deduplication, cross-day rescheduling, and targeted deletion.
  - The public generic signed build (`mac/AI Apple Planner Sync.shortcut`) has completed offline regression and Mac native component verification, and **has not yet undergone a separate full end-to-end iPhone run**.
  - For SHA-256 digests and detailed validation records, see [mac/AI-Apple-Planner-RC5-Validation.md](../mac/AI-Apple-Planner-RC5-Validation.md).
