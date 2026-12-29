from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

TAG_RE = re.compile(r"\s*\[gg-(?:id|ver):[^\]]+\]")
EMPTY = {
    "schema_version": 2, "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"), "calendar_events": [], "reminders": [],
    "deleted_calendar_events": [], "deleted_reminders": [],
}


def parse_dt(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("日期时间不能为空")
    try:
        result = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("日期时间须为 YYYY-MM-DD HH:MM 或 ISO 8601") from exc
    if result.tzinfo is not None:
        raise ValueError("请使用本地无时区时间，与快捷指令模板字段一致")
    return result.replace(second=0, microsecond=0)


def _clean_notes(value: str) -> str:
    return TAG_RE.sub("", value or "").strip()


def _id(kind: str, title: str, when: str, source: str, supplied: str | None) -> str:
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", source):
        raise ValueError("source 须以小写字母开头，且仅含小写字母、数字、下划线或连字符")
    if supplied:
        uid = supplied.strip()
        if not re.fullmatch(rf"{re.escape(source)}-{kind}-[A-Za-z0-9][A-Za-z0-9_-]{{0,127}}", uid):
            raise ValueError(f"ID 必须使用 {source}-{kind}- 前缀")
        return uid
    digest = hashlib.sha1(f"{kind}|{title.strip()}|{when}".encode()).hexdigest()[:6]
    return f"{source}-{kind}-{when[:10].replace('-', '')}-{digest}"


def _record(kind: str, title: str, when: str, end: str | None, notes: str,
            target: str, source: str, supplied_id: str | None) -> dict[str, Any]:
    title = title.strip()
    if not title:
        raise ValueError("标题不能为空")
    dt = parse_dt(when)
    when = dt.strftime("%Y-%m-%d %H:%M")
    if kind == "cal":
        end_dt = parse_dt(end) if end else dt + timedelta(minutes=60)
        if end_dt <= dt:
            raise ValueError("结束时间必须晚于开始时间")
        end = end_dt.strftime("%Y-%m-%d %H:%M")
        timing = end
        target_key = "calendar"
    else:
        end = None
        timing = ""
        target_key = "list"
    if not target.strip():
        raise ValueError("日历或提醒列表名称不能为空")
    uid = _id(kind, title, when, source, supplied_id)
    clean = _clean_notes(notes)
    parts = [kind, title, when, target.strip(), clean] if kind == "rem" else [kind, title, when, timing, target.strip(), clean]
    rev = hashlib.sha1("|".join(parts).encode()).hexdigest()[:6]
    id_tag, ver_tag = f"[gg-id:{uid}]", f"[gg-ver:{uid}:{rev}]"
    full_notes = f"{clean} {id_tag} {ver_tag}".strip()
    result = {"id": uid, "rev": rev, "id_tag": id_tag, "ver_tag": ver_tag,
              "title": title, "start" if kind == "cal" else "due": when,
              target_key: target.strip(), "notes": full_notes, "source": source.strip()}
    if kind == "cal":
        result["end"] = end
    return result


def build_event(title: str, start: str, end: str | None = None, notes: str = "",
                calendar: str = "Planner Calendar", source: str = "ap", item_id: str | None = None) -> dict:
    return _record("cal", title, start, end, notes, calendar, source, item_id)


def build_reminder(title: str, due: str, notes: str = "", list_name: str = "Planner Reminders",
                   source: str = "ap", item_id: str | None = None) -> dict:
    return _record("rem", title, due, None, notes, list_name, source, item_id)


def empty_queue() -> dict:
    queue = json.loads(json.dumps(EMPTY))
    queue["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    return queue


def validate_queue(data: Any) -> dict:
    if not isinstance(data, dict) or data.get("schema_version") != 2:
        raise ValueError("队列必须是 schema_version=2 的 JSON 对象")
    parse_dt(data.get("updated_at", ""))
    anchor = parse_dt(data["updated_at"])
    all_ids = set()
    for key in ("calendar_events", "reminders", "deleted_calendar_events", "deleted_reminders"):
        if not isinstance(data.get(key), list):
            raise ValueError(f"{key} 必须是数组")
        for item in data[key]:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
                raise ValueError(f"{key} 中存在缺少 ID 的项目")
            if item["id"] in all_ids:
                raise ValueError(f"队列中 ID 必须全局唯一，发现冲突: {item['id']}")
            all_ids.add(item["id"])
            if key.startswith("deleted_"):
                target_key = "calendar" if key == "deleted_calendar_events" else "list"
                kind = "cal" if target_key == "calendar" else "rem"
                source = item.get("source", "")
                if (not re.fullmatch(rf"[a-z][a-z0-9_-]{{0,31}}-{kind}-[A-Za-z0-9][A-Za-z0-9_-]{{0,127}}", item["id"])
                        or item.get("id_tag") != f"[gg-id:{item['id']}]" or not item.get("deleted_at")
                        or not item.get(target_key) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", source)
                        or not item["id"].startswith(source + f"-{kind}-")):
                    raise ValueError(f"{key} 墓碑缺少或不匹配 ID 标记、source、目标或删除时间")
                parse_dt(item["deleted_at"])
            else:
                required = ("title", "notes", "id_tag", "ver_tag", "rev", "source")
                if any(not item.get(k) for k in required):
                    raise ValueError(f"{key} 项目字段不完整")
                time_key = "start" if key == "calendar_events" else "due"
                parse_dt(item.get(time_key, ""))
                kind = "cal" if key == "calendar_events" else "rem"
                if not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", item["source"]):
                    raise ValueError("source ??????")
                if not re.fullmatch(rf"{re.escape(item['source'])}-{kind}-[A-Za-z0-9][A-Za-z0-9_-]{{0,127}}", item["id"]):
                    raise ValueError("ID ??? source ????????")
                if key == "calendar_events":
                    if abs((parse_dt(item["start"]) - anchor).days) > 366:
                        raise ValueError("?????????? updated_at ?? 366 ???")
                    if parse_dt(item.get("end", "")) <= parse_dt(item["start"]):
                        raise ValueError("日历结束时间必须晚于开始时间")
                if not item.get("calendar" if key == "calendar_events" else "list"):
                    raise ValueError("目标日历或列表不能为空")
                if key == "calendar_events":
                    expected = build_event(item["title"], item["start"], item["end"], item["notes"],
                                           item["calendar"], item["source"], item["id"])
                else:
                    expected = build_reminder(item["title"], item["due"], item["notes"],
                                              item["list"], item["source"], item["id"])
                for field in ("id_tag", "ver_tag", "rev", "notes"):
                    if item[field] != expected[field]:
                        raise ValueError(f"{key} 的 {field} 与记录数据不一致")
    return data


def load_queue(path: str | Path, *, migrate_empty_updated_at: bool = True) -> dict:
    p = Path(path)
    if not p.exists():
        return empty_queue()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if (migrate_empty_updated_at and isinstance(data, dict) and data.get("schema_version") == 2
                and data.get("updated_at") in (None, "")):
            data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        return validate_queue(data)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(f"无法读取有效 JSON: {p.name}") from exc


def save_queue(path: str | Path, data: dict) -> None:
    validate_queue(data)
    p = Path(path)
    if p.exists():
        try:
            old = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            old = None
        if isinstance(old, dict):
            before = {k: v for k, v in old.items() if k != "updated_at"}
            after = {k: v for k, v in data.items() if k != "updated_at"}
            if before == after and old.get("updated_at") not in (None, ""):
                return
    data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    validate_queue(data)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def tombstone(uid: str, kind: str, target: str, source: str = "ap") -> dict:
    compact_kind = "cal" if kind == "calendar" else "rem"
    if (not uid.strip() or kind not in {"calendar", "reminder"} or not target.strip()
            or not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", source)
            or not uid.strip().startswith(source + f"-{compact_kind}-")):
        raise ValueError("删除墓碑需要匹配 source、ID 类型前缀、目标名称")
    return {"id": uid.strip(), "id_tag": f"[gg-id:{uid.strip()}]",
            "calendar" if kind == "calendar" else "list": target.strip(),
            "deleted_at": datetime.now().strftime("%Y-%m-%d %H:%M"), "source": source}


def upsert(existing: list[dict], incoming: list[dict]) -> list[dict]:
    merged = {item["id"]: item for item in existing}
    for item in incoming:
        merged[item["id"]] = item
    return list(merged.values())
