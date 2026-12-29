from __future__ import annotations

import json
from pathlib import Path

from .core import validate_queue

OWNED_RE = __import__("re").compile(r"\[gg-id:([^\]]+)\]")


def apply(queue: dict, state: dict) -> tuple[dict, dict]:
    """Apply v2 queue to an isolated JSON model; preserve all unowned rows."""
    validate_queue(queue)
    state = json.loads(json.dumps(state))
    state.setdefault("calendar", [])
    state.setdefault("reminders", [])
    state_ids = {}
    version_re = __import__("re").compile(r"\[gg-ver:([^:\]]+):([^\]]+)\]")
    for store_key in ("calendar", "reminders"):
        for row in state[store_key]:
            notes = row.get("notes", "")
            ids, versions = OWNED_RE.findall(notes), version_re.findall(notes)
            if not ids and not versions:
                continue
            if len(ids) != 1 or len(versions) != 1 or versions[0][0] != ids[0]:
                raise ValueError("模拟状态中同步标记缺失或含糊，停止写入")
            if ids[0] in state_ids:
                raise ValueError("模拟状态中同步 ID 重复或跨类别冲突，停止写入")
            state_ids[ids[0]] = store_key
    counts = {"created": 0, "updated": 0, "deleted": 0, "unchanged": 0}
    # Preflight every same-version row before any mutation so a malformed or
    # manually changed simulator state cannot produce a partial successful run.
    for key, store_key, target_key, time_fields in (
            ("calendar_events", "calendar", "calendar", ("start", "end")),
            ("reminders", "reminders", "list", ("due",))):
        for item in queue[key]:
            owned = next((r for r in state[store_key]
                          if item["id"] in OWNED_RE.findall(r.get("notes", ""))), None)
            if owned is not None and owned.get("ver_tag") == item["ver_tag"]:
                fields = ("title", target_key, "notes", *time_fields)
                if any(owned.get(field) != item.get(field) for field in fields):
                    raise ValueError("模拟状态中 ID 与版本相同但记录字段不一致，可能已手工修改；停止同步")
    for key, store_key in (("calendar_events", "calendar"), ("reminders", "reminders")):
        rows = state[store_key]
        for item in queue[key]:
            owned = next((r for r in rows if item["id"] in OWNED_RE.findall(r.get("notes", ""))), None)
            if owned is None:
                rows.append(dict(item))
                counts["created"] += 1
            elif owned.get("ver_tag") == item["ver_tag"]:
                counts["unchanged"] += 1
            else:
                idx = rows.index(owned)
                rows[idx] = dict(item)
                counts["updated"] += 1
    for key, store_key, target in (("deleted_calendar_events", "calendar", "calendar"),
                                   ("deleted_reminders", "reminders", "list")):
        tomb_ids = {t["id"]: t for t in queue[key]}
        before = len(state[store_key])
        state[store_key] = [r for r in state[store_key]
            if not any(uid in OWNED_RE.findall(r.get("notes", "")) and
                       r.get(target) == tomb.get(target) for uid, tomb in tomb_ids.items())]
        counts["deleted"] += before - len(state[store_key])
    state["planner_counts"] = counts
    return state, counts


def simulate_file(queue_path: str, state_path: str) -> dict:
    queue = json.loads(Path(queue_path).read_text(encoding="utf-8"))
    path = Path(state_path)
    state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"calendar": [], "reminders": []}
    result, counts = apply(queue, state)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return counts
