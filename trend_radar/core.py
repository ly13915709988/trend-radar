"""trend-radar 核心数据结构。"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class TrendItem:
    """单条热点。"""

    platform: str
    title: str
    rank: int = 0
    heat: float = 0.0
    url: str = ""
    category: str = ""
    captured_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RisingSignal:
    """上升期信号。"""

    platform: str
    title: str
    current_heat: float
    previous_heat: float
    growth_rate: float          # 0-1+ 增长率
    acceleration: float        # 二次差分
    is_rising: bool
    score: float               # 综合评分 0-1
    url: str = ""
    captured_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RadarConfig:
    """雷达配置。"""

    platforms: List[str] = field(default_factory=lambda: [
        "hackernews", "github", "douyin", "toutiao", "bilibili", "wikipedia",
    ])
    top_n: int = 20
    rising_threshold: float = 0.3       # 增长率阈值
    min_heat: float = 0.0
    history_window_hours: int = 24
    storage_path: str = ""
    push_webhook: str = ""
    push_type: str = "feishu"          # feishu | generic
    verbose: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
