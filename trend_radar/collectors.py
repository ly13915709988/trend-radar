"""各平台热点采集器（抽象基类 + 具体实现）。"""

from __future__ import annotations

import json
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List

import requests

from .core import TrendItem, now_iso


class BaseCollector(ABC):
    """平台采集器基类。"""

    platform: str = "unknown"

    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        })

    @abstractmethod
    def collect(self, top_n: int = 20) -> List[TrendItem]:
        ...

    def _safe(self, fn):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            return []


class WeiboCollector(BaseCollector):
    platform = "weibo"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://weibo.com/ajax/side/hotSearch"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        items = []
        for i, h in enumerate((data.get("data", {}).get("realtime", []) or [])[:top_n]):
            title = h.get("word", "") or h.get("note", "")
            heat = float(h.get("num", 0) or 0)
            items.append(TrendItem(
                platform="weibo",
                title=title,
                rank=i + 1,
                heat=heat,
                url=f"https://s.weibo.com/weibo?q={title}",
                category=h.get("category", "") or "",
                captured_at=now_iso(),
            ))
        return items


class BilibiliCollector(BaseCollector):
    platform = "bilibili"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://api.bilibili.com/x/web-interface/ranking/v2?rid=0&type=all"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        items = []
        for i, v in enumerate((data.get("data", {}).get("list", []) or [])[:top_n]):
            items.append(TrendItem(
                platform="bilibili",
                title=v.get("title", ""),
                rank=i + 1,
                heat=float(v.get("score", 0) or 0),
                url=v.get("bvid", "") and f"https://www.bilibili.com/video/{v['bvid']}",
                category=v.get("tname", "") or "",
                captured_at=now_iso(),
            ))
        return items


class ZhihuCollector(BaseCollector):
    platform = "zhihu"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        items = []
        for i, h in enumerate((data.get("data", []) or [])[:top_n]):
            t = h.get("target", {}) or {}
            items.append(TrendItem(
                platform="zhihu",
                title=t.get("title", ""),
                rank=i + 1,
                heat=float(h.get("detail_text", "").replace("万热度", "0000").replace("热度", "") or 0) if False else float(i + 1),
                url=t.get("url", "") or "",
                category="",
                captured_at=now_iso(),
            ))
        return items


class DouyinCollector(BaseCollector):
    platform = "douyin"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        # 抖音热榜需要签名，这里用公开镜像/备用
        url = "https://www.iesdouyin.com/web/api/v2/hotsearch/billboard/word/"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        items = []
        for i, w in enumerate((data.get("word_list", []) or [])[:top_n]):
            items.append(TrendItem(
                platform="douyin",
                title=w.get("word", ""),
                rank=i + 1,
                heat=float(w.get("hot_value", 0) or 0),
                url="",
                category="",
                captured_at=now_iso(),
            ))
        return items


class RedditCollector(BaseCollector):
    platform = "reddit"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://www.reddit.com/r/all/hot.json?limit=50"
        r = self.session.get(url, timeout=self.timeout, headers={"User-Agent": "trend-radar/0.1"})
        r.raise_for_status()
        data = r.json()
        items = []
        for i, c in enumerate((data.get("data", {}).get("children", []) or [])[:top_n]):
            d = c.get("data", {})
            items.append(TrendItem(
                platform="reddit",
                title=d.get("title", ""),
                rank=i + 1,
                heat=float(d.get("score", 0) or 0),
                url=f"https://reddit.com{d.get('permalink','')}",
                category=d.get("subreddit", "") or "",
                captured_at=now_iso(),
            ))
        return items


class HackerNewsCollector(BaseCollector):
    platform = "hackernews"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        ids = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=self.timeout).json()
        items = []
        for i, sid in enumerate(ids[:top_n]):
            try:
                it = requests.get(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json", timeout=self.timeout).json()
            except Exception:
                continue
            items.append(TrendItem(
                platform="hackernews",
                title=it.get("title", ""),
                rank=i + 1,
                heat=float(it.get("score", 0) or 0),
                url=it.get("url", "") or f"https://news.ycombinator.com/item?id={sid}",
                category="",
                captured_at=now_iso(),
            ))
        return items


COLLECTORS = {
    "weibo": WeiboCollector,
    "bilibili": BilibiliCollector,
    "zhihu": ZhihuCollector,
    "douyin": DouyinCollector,
    "reddit": RedditCollector,
    "hackernews": HackerNewsCollector,
}


def get_collector(name: str) -> BaseCollector:
    cls = COLLECTORS.get(name.lower())
    if cls is None:
        raise ValueError(f"unknown platform: {name}")
    return cls()


def collect_all(platforms: List[str], top_n: int = 20) -> Dict[str, List[TrendItem]]:
    out: Dict[str, List[TrendItem]] = {}
    for p in platforms:
        try:
            out[p] = get_collector(p).collect(top_n)
        except Exception as exc:  # noqa: BLE001
            out[p] = []
    return out
