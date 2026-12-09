"""trend-radar: 全球热点雷达。"""

from .core import TrendItem, RisingSignal, RadarConfig, now_iso
from .collectors import collect_all, get_collector, COLLECTORS
from .rising import RisingDetector, HistoryStore

__version__ = "0.1.0"

__all__ = [
    "TrendItem",
    "RisingSignal",
    "RadarConfig",
    "collect_all",
    "get_collector",
    "COLLECTORS",
    "RisingDetector",
    "HistoryStore",
    "now_iso",
]
