from __future__ import annotations

import argparse
import json
from datetime import datetime

from .core import build_event, build_reminder, empty_queue, load_queue, save_queue, validate_queue, tombstone
from .simulator import simulate_file


def demo(path: str) -> None:
    q = empty_queue()
    q["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    q["calendar_events"] = [build_event("虚构：园艺课程", "2027-01-05 09:00", "2027-01-05 10:00",
                                         "离线样例", "Planner Calendar", item_id="ap-cal-demo01")]
    q["reminders"] = [build_reminder("虚构：带水壶", "2027-01-05 08:30", "离线样例",
                                     "Planner Reminders", item_id="ap-rem-demo01")]
    save_queue(path, q)


def main() -> int:
    parser = argparse.ArgumentParser(prog="ai-apple-planner")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate"); p.add_argument("file")
    p = sub.add_parser("simulate"); p.add_argument("file"); p.add_argument("--state", required=True)
    p = sub.add_parser("demo"); p.add_argument("--out", required=True)
    p = sub.add_parser("add-event"); p.add_argument("--queue", required=True); p.add_argument("--title", required=True); p.add_argument("--start", required=True); p.add_argument("--end"); p.add_argument("--notes", default=""); p.add_argument("--calendar", default="Planner Calendar"); p.add_argument("--source", default="ap"); p.add_argument("--id")
    p = sub.add_parser("add-reminder"); p.add_argument("--queue", required=True); p.add_argument("--title", required=True); p.add_argument("--due", required=True); p.add_argument("--notes", default=""); p.add_argument("--list", dest="list_name", default="Planner Reminders"); p.add_argument("--source", default="ap"); p.add_argument("--id")
    p = sub.add_parser("reschedule-event"); p.add_argument("--queue", required=True); p.add_argument("--id", required=True); p.add_argument("--start", required=True); p.add_argument("--end")
    p = sub.add_parser("reschedule-reminder"); p.add_argument("--queue", required=True); p.add_argument("--id", required=True); p.add_argument("--due", required=True)
    p = sub.add_parser("remove"); p.add_argument("--queue", required=True); p.add_argument("--kind", choices=("calendar", "reminder"), required=True); p.add_argument("--id", required=True)
    p = sub.add_parser("fetch-gist"); p.add_argument("--out", required=True)
    p = sub.add_parser("publish-gist"); p.add_argument("file")
    args = parser.parse_args()
    try:
        if args.cmd == "demo":
            demo(args.out); print(f"已生成虚构队列: {args.out}")
        elif args.cmd == "validate":
            validate_queue(load_queue(args.file)); print("队列有效 (schema v2)")
        elif args.cmd in ("add-event", "add-reminder"):
            q = load_queue(args.queue)
            if args.cmd == "add-event":
                item = build_event(args.title, args.start, args.end, args.notes, args.calendar, args.source, args.id)
                key = "calendar_events"; tomb_key = "deleted_calendar_events"
            else:
                item = build_reminder(args.title, args.due, args.notes, args.list_name, args.source, args.id)
                key = "reminders"; tomb_key = "deleted_reminders"
            q[key] = [x for x in q[key] if x["id"] != item["id"]] + [item]
            q[tomb_key] = [x for x in q[tomb_key] if x["id"] != item["id"]]
            save_queue(args.queue, q); print(f"已写入 {item['id']}")
        elif args.cmd in ("reschedule-event", "reschedule-reminder"):
            q = load_queue(args.queue)
            if args.cmd == "reschedule-event":
                key = "calendar_events"
                existing = next((x for x in q[key] if x["id"] == args.id), None)
                if existing is None:
                    parser.exit(2, "错误: 活动日历项目不存在；先 add-event 再改期\n")
                item = build_event(existing["title"], args.start, args.end, existing.get("notes", ""),
                                   existing["calendar"], existing["source"], existing["id"])
            else:
                key = "reminders"
                existing = next((x for x in q[key] if x["id"] == args.id), None)
                if existing is None:
                    parser.exit(2, "错误: 活动提醒项目不存在；先 add-reminder 再改期\n")
                item = build_reminder(existing["title"], args.due, existing.get("notes", ""),
                                      existing["list"], existing["source"], existing["id"])
            q[key] = [item if x["id"] == args.id else x for x in q[key]]
            save_queue(args.queue, q); print(f"已保留 ID 并更新版本: {item['id']} {item['ver_tag']}")
        elif args.cmd == "remove":
            q = load_queue(args.queue)
            active_key, tomb_key, target_key, kind_name = (("calendar_events", "deleted_calendar_events", "calendar", "calendar") if args.kind == "calendar" else ("reminders", "deleted_reminders", "list", "reminder"))
            item = next((x for x in q[active_key] if x["id"] == args.id), None)
            if item is None:
                parser.exit(2, "错误: 队列中找不到该项目 ID\n")
            q[active_key] = [x for x in q[active_key] if x["id"] != args.id]
            q[tomb_key] = [x for x in q[tomb_key] if x["id"] != args.id] + [tombstone(args.id, kind_name, item[target_key], item.get("source", "ap"))]
            save_queue(args.queue, q); print(f"已加入定向删除标记 {args.id}")
        elif args.cmd == "simulate":
            print(json.dumps(simulate_file(args.file, args.state), ensure_ascii=False))
        elif args.cmd == "fetch-gist":
            from .gist import fetch
            save_queue(args.out, fetch()); print(f"已下载并验证队列: {args.out}")
        elif args.cmd == "publish-gist":
            from .gist import publish
            publish(load_queue(args.file, migrate_empty_updated_at=False)); print("Gist 已更新")
        return 0
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        parser.exit(2, f"错误: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
