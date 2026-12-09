"""CLI 入口。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .core import RadarConfig
from .collectors import collect_all
from .rising import RisingDetector, HistoryStore
from .push import push_feishu, push_generic


def _add_args(p):
    p.add_argument("-p", "--platforms", default=None, help="平台列表，逗号分隔")
    p.add_argument("--top", type=int, default=20, help="每平台取前N")
    p.add_argument("--threshold", type=float, default=0.3, help="上升期增长率阈值")
    p.add_argument("--hours", type=int, default=24, help="历史窗口小时")
    p.add_argument("--storage", default=None, help="历史存储路径")
    p.add_argument("--webhook", default=None, help="推送 webhook")
    p.add_argument("--push-type", default="feishu", choices=["feishu", "generic"])
    p.add_argument("--json", action="store_true", help="JSON 输出")
    p.add_argument("-o", "--output", default=None, help="输出文件")
    p.add_argument("--show", type=int, default=20, help="显示条数")
    p.add_argument("-v", "--verbose", action="store_true", help="详细日志")


def _build_config(args) -> RadarConfig:
    platforms = [x.strip() for x in (args.platforms or "").split(",") if x.strip()]
    return RadarConfig(
        platforms=platforms or RadarConfig().platforms,
        top_n=args.top,
        rising_threshold=args.threshold,
        history_window_hours=args.hours,
        storage_path=args.storage or "",
        push_webhook=args.webhook or "",
        push_type=args.push_type or "feishu",
        verbose=args.verbose,
    )


def cmd_scan(args) -> int:
    cfg = _build_config(args)
    data = collect_all(cfg.platforms, top_n=cfg.top_n)
    all_items = []
    for p, items in data.items():
        all_items.extend(items)
        if cfg.verbose:
            print(f"[{p}] {len(items)} items", file=sys.stderr)

    store = HistoryStore(path=cfg.storage_path or None)
    detector = RisingDetector(rising_threshold=cfg.rising_threshold)
    signals = detector.detect(all_items, store)
    store.record(all_items)

    rising = [s for s in signals if s.is_rising]
    print(f"scanned {len(all_items)} items across {len(data)} platforms; rising={len(rising)}")

    if args.json:
        payload = {"signals": [s.to_dict() for s in signals], "rising": [s.to_dict() for s in rising]}
        rendered = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.output:
            Path(args.output).write_text(rendered, encoding="utf-8")
            print(f"result -> {args.output}")
        else:
            print(rendered)
    else:
        print("=" * 70)
        for s in signals[: (args.show or 20)]:
            flag = "🔥" if s.is_rising else "  "
            print(f"{flag} [{s.platform}] {s.title}")
            print(f"     heat={s.current_heat:.0f} growth={s.growth_rate*100:+.1f}% score={s.score:.3f}")
        print("=" * 70)

    if cfg.push_webhook:
        if cfg.push_type == "feishu":
            ok = push_feishu(cfg.push_webhook, signals, top_n=cfg.top_n)
        else:
            ok = push_generic(cfg.push_webhook, signals)
        print(f"push: {'ok' if ok else 'failed'}", file=sys.stderr)

    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="trend-radar", description="全球热点雷达：按互动增长率识别上升期热点")
    sub = parser.add_subparsers(dest="command")
    p = sub.add_parser("scan", help="扫描热点")
    _add_args(p)
    p.set_defaults(func=cmd_scan)

    _add_args(parser)
    parser.set_defaults(func=cmd_scan)

    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        args.func = cmd_scan
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
