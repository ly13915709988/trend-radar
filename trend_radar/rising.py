"""上升期检测：基于互动增长率的信号识别。"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .core import RisingSignal, TrendItem, now_iso


class HistoryStore:
    """本地 JSON 历史存储，用于计算增长率。"""

    def __init__(self, path: str = ""):
        self.path = Path(path) if path else Path.home() / ".trend_radar" / "history.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data: Dict[str, List[Dict[str, Any]]] = {}
        self._load()

    def _load(self):
        if self.path.exists():
            try:
                self._data = json.loads(self.path.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                self._data = {}

    def _save(self):
        self.path.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _key(self, platform: str, title: str) -> str:
        return f"{platform}::{title}"

    def record(self, items: List[TrendItem]):
        ts = now_iso()
        for it in items:
            k = self._key(it.platform, it.title)
            self._data.setdefault(k, [])
            self._data[k].append({"heat": it.heat, "rank": it.rank, "ts": ts})
            # 只保留最近 200 条
            self._data[k] = self._data[k][-200:]
        self._save()

    def history(self, platform: str, title: str) -> List[Dict[str, Any]]:
        return self._data.get(self._key(platform, title), [])


class RisingDetector:
    """基于互动增长率的上升期检测器。"""

    def __init__(self, rising_threshold: float = 0.3, min_points: int = 2):
        self.rising_threshold = rising_threshold
        self.min_points = min_points

    def detect(self, current: List[TrendItem], store: HistoryStore) -> List[RisingSignal]:
        signals: List[RisingSignal] = []
        for it in current:
            hist = store.history(it.platform, it.title)
            prev_heat = hist[-1]["heat"] if hist else 0.0
            growth = self._growth(it.heat, prev_heat)
            accel = self._acceleration(hist, it.heat)
            is_rising = growth >= self.rising_threshold
            score = self._score(growth, accel, it.heat, it.rank)
            signals.append(RisingSignal(
                platform=it.platform,
                title=it.title,
                current_heat=it.heat,
                previous_heat=prev_heat,
                growth_rate=round(growth, 4),
                acceleration=round(accel, 4),
                is_rising=is_rising,
                score=round(score, 4),
                url=it.url,
                captured_at=it.captured_at,
            ))
        signals.sort(key=lambda s: s.score, reverse=True)
        return signals

    @staticmethod
    def _growth(current: float, previous: float) -> float:
        if previous <= 0:
            return 1.0 if current > 0 else 0.0
        return (current - previous) / previous

    @staticmethod
    def _acceleration(hist: List[Dict[str, Any]], current: float) -> float:
        if len(hist) < 2:
            return 0.0
        heats = [h["heat"] for h in hist[-3:]] + [current]
        if len(heats) < 3:
            return 0.0
        d1 = heats[-1] - heats[-2]
        d2 = heats[-2] - heats[-3]
        return d1 - d2

    @staticmethod
    def _score(growth: float, accel: float, heat: float, rank: int) -> float:
        # 增长率 + 加速度 + 热度对数 + 排名奖励
        import math
        g = min(1.0, max(0.0, growth))
        a = min(1.0, max(0.0, accel / 1000.0)) if accel > 0 else 0.0
        h = min(1.0, math.log10(max(heat, 1) + 1) / 6.0)
        r = max(0.0, 1.0 - (rank - 1) / 50.0)
        return 0.4 * g + 0.2 * a + 0.2 * h + 0.2 * r
