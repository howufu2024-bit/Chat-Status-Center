#!/usr/bin/env python3
"""Render the chat context status card from live usage numbers.

Original implementation for the user's own chat-status-center system.
"""
import argparse
import pathlib

LEVELS = [
    (78, "超載", "#c62828", "先停新工作，保存任務、結論與下一步，再換副聊天或壓縮。"),
    (65, "警戒", "#e07b00", "不再開新重工作，做完手邊這件就保存狀態、準備交接。"),
    (50, "留意", "#b58900", "新主題開副聊天，重要狀態先保存。"),
    (0, "正常", "#1b8a3c", "照常聊天工作。"),
]
THRESHOLDS = [50, 65, 78]
CIRCUMFERENCE = 390  # 2*pi*62 rounded, matches the SVG ring


def classify(percent: float):
    for floor, label, color, advice in LEVELS:
        if percent >= floor:
            return label, color, advice
    raise AssertionError


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--used", type=int, required=True)
    ap.add_argument("--limit", type=int, required=True)
    ap.add_argument("--trigger", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    percent = round(args.used / args.limit * 100, 1) if args.limit else 0.0
    label, color, advice = classify(percent)
    remaining = max(args.limit - args.used, 0)
    to_trigger = max(args.trigger - args.used, 0)
    next_threshold = next((t for t in THRESHOLDS if percent < t), None)
    to_next = f"{next_threshold - percent:.1f}" if next_threshold else "已達最高級"
    arc = round(CIRCUMFERENCE * min(percent, 100) / 100, 1)
    trigger_deg = round(args.trigger / args.limit * 360, 1) if args.limit else 0

    template = (pathlib.Path(__file__).parent.parent / "assets" / "status-card.html.tmpl").read_text(encoding="utf-8")
    html = (
        template.replace("{{PERCENT}}", f"{percent:.0f}" if percent == int(percent) else f"{percent:.1f}")
        .replace("{{LEVEL_LABEL}}", label)
        .replace("{{LEVEL_COLOR}}", color)
        .replace("{{USED}}", f"{args.used:,}")
        .replace("{{LIMIT}}", f"{args.limit:,}")
        .replace("{{REMAINING}}", f"{remaining:,}")
        .replace("{{TO_TRIGGER}}", f"{to_trigger:,}")
        .replace("{{TO_NEXT}}", to_next)
        .replace("{{ARC}}", str(arc))
        .replace("{{TRIGGER_DEG}}", str(trigger_deg))
        .replace("{{ADVICE}}", advice)
    )
    if "{{" in html:
        raise SystemExit("unfilled placeholder remains")
    pathlib.Path(args.out).write_text(html, encoding="utf-8")
    print(f"percent={percent} level={label}")


if __name__ == "__main__":
    main()
