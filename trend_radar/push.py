"""推送器：飞书/通用 webhook。"""

from __future__ import annotations

import json
from typing import Any, Dict, List

import requests

from .core import RisingSignal


def format_feishu_card(signals: List[RisingSignal], top_n: int = 10) -> Dict[str, Any]:
    rising = [s for s in signals if s.is_rising][:top_n]
    lines = []
    for s in rising:
        lines.append(
            f"**{s.platform}** · {s.title}\n"
            f"热度 {s.current_heat:.0f} · 增长 {s.growth_rate*100:+.1f}% · 评分 {s.score:.2f}\n"
            f"{s.url}"
        )
    content = "\n\n".join(lines) if lines else "暂无上升期热点"
    return {
        "msg_type": "interactive",
        "card": {
            "header": {"title": {"tag": "plain_text", "content": "🔥 趋势雷达 · 上升期热点"}, "template": "red"},
            "elements": [
                {"tag": "div", "text": {"tag": "lark_md", "content": content}},
                {"tag": "note", "elements": [{"tag": "plain_text", "content": f"共 {len(signals)} 条 · 上升 {len(rising)} 条"}]},
            ],
        },
    }


def push_feishu(webhook: str, signals: List[RisingSignal], top_n: int = 10) -> bool:
    if not webhook:
        return False
    payload = format_feishu_card(signals, top_n=top_n)
    r = requests.post(webhook, json=payload, timeout=15)
    return r.status_code == 200


def push_generic(webhook: str, signals: List[RisingSignal]) -> bool:
    if not webhook:
        return False
    payload = {"rising": [s.to_dict() for s in signals if s.is_rising]}
    r = requests.post(webhook, json=payload, timeout=15)
    return r.status_code in (200, 201, 202, 204)
