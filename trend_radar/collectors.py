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
            stat = v.get("stat", {}) or {}
            heat = float(stat.get("view", 0) or stat.get("vv", 0) or v.get("score", 0) or 0)
            items.append(TrendItem(
                platform="bilibili",
                title=v.get("title", ""),
                rank=i + 1,
                heat=heat,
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



class YouTubeCollector(BaseCollector):
    platform = "youtube"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        # YouTube trending via RSS (no API key)
        url = "https://www.youtube.com/feeds/videos.xml?playlist_id=PLrAXtmErZgOeiKm4sgNOknGvNjby9efdf"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        import re as _re
        items = []
        for m in _re.finditer(r"<entry>.*?</entry>", r.text, _re.S):
            block = m.group(0)
            title_m = _re.search(r"<title>(.*?)</title>", block, _re.S)
            link_m = _re.search(r'<link rel="alternate" href="(.*?)"', block)
            title = title_m.group(1) if title_m else ""
            urlv = link_m.group(1) if link_m else ""
            items.append(TrendItem(platform="youtube", title=title, rank=len(items)+1,
                                  heat=float(len(items)+1), url=urlv, category="trending",
                                  captured_at=now_iso()))
            if len(items) >= top_n:
                break
        return items


class GitHubTrendingCollector(BaseCollector):
    platform = "github"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://github.com/trending"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        import re as _re
        items = []
        for m in _re.finditer(r'<h2 class="h3 lh-condensed">.*?</h2>', r.text, _re.S):
            block = m.group(0)
            link_m = _re.search(r'href="(/[^"]+)"', block)
            if not link_m:
                continue
            repo = link_m.group(1).strip("/")
            items.append(TrendItem(platform="github", title=repo, rank=len(items)+1,
                                  heat=float(top_n - len(items)), url=f"https://github.com/{repo}",
                                  category="trending", captured_at=now_iso()))
            if len(items) >= top_n:
                break
        return items


class WikipediaCollector(BaseCollector):
    platform = "wikipedia"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/2026/01/01"
        # use current-ish date fallback: try today
        from datetime import datetime, timezone, timedelta
        for delta in (2,3,5,7):
            dd = datetime.now(timezone.utc) - timedelta(days=delta)
            url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{dd.year}/{dd.month:02d}/{dd.day:02d}"
            try:
                r = self.session.get(url, timeout=self.timeout)
                if r.status_code == 200:
                    break
            except Exception:
                continue
        else:
            return []
        data = r.json()
        items = []
        for i, a in enumerate((data.get("items", [{}])[0].get("articles", []) if data.get("items") else [])[:top_n]):
            title = a.get("article", "").replace("_", " ")
            views = float(a.get("views", 0) or 0)
            items.append(TrendItem(platform="wikipedia", title=title, rank=i+1, heat=views,
                                  url=f"https://en.wikipedia.org/wiki/{a.get('article','')}",
                                  category="pageviews", captured_at=now_iso()))
        return items


class ToutiaoCollector(BaseCollector):
    platform = "toutiao"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        items = []
        for i, h in enumerate((data.get("data", []) or [])[:top_n]):
            items.append(TrendItem(platform="toutiao", title=h.get("Title", "") or h.get("title", ""),
                                  rank=i+1, heat=float(h.get("HotValue", 0) or h.get("hot_value", 0) or 0),
                                  url=h.get("Url", "") or "", category="", captured_at=now_iso()))
        return items


class KuaishouCollector(BaseCollector):
    platform = "kuaishou"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://www.kuaishou.com/?isHome=1"
        # fallback: public hot list endpoint
        url = "https://m.kuaishou.com/rest/n/feed/hot?count=30"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        items = []
        feeds = data.get("feeds", []) or data.get("data", {}).get("feeds", []) or []
        for i, f in enumerate(feeds[:top_n]):
            items.append(TrendItem(platform="kuaishou", title=f.get("caption", "") or f.get("title", ""),
                                  rank=i+1, heat=float(f.get("viewCount", 0) or f.get("likeCount", 0) or 0),
                                  url="", category="", captured_at=now_iso()))
        return items


class DoubanCollector(BaseCollector):
    platform = "douban"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://www.douban.com/group/explore"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        import re as _re
        items = []
        for m in _re.finditer(r'<a href="(https://www.douban.com/group/topic/[^"]+)"[^>]*>(.*?)</a>', r.text, _re.S):
            title = _re.sub(r"<.*?>", "", m.group(2)).strip()
            if not title:
                continue
            items.append(TrendItem(platform="douban", title=title, rank=len(items)+1,
                                  heat=float(top_n - len(items)), url=m.group(1), category="group",
                                  captured_at=now_iso()))
            if len(items) >= top_n:
                break
        return items






class LobstersCollector(BaseCollector):
    platform = "lobsters"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://lobste.rs/hottest.json"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        items = []
        for i, t in enumerate((data or [])[:top_n]):
            items.append(TrendItem(platform="lobsters", title=t.get("title", ""),
                                  rank=i+1, heat=float(t.get("score", 0) or 0),
                                  url=t.get("url", "") or f"https://lobste.rs/s/{t.get('short_id','')}",
                                  category=",".join(t.get("tags", []) or []),
                                  captured_at=now_iso()))
        return items


class ProductHuntCollector(BaseCollector):
    platform = "producthunt"

    def collect(self, top_n: int = 20) -> List[TrendItem]:
        url = "https://www.producthunt.com/feed"
        r = self.session.get(url, timeout=self.timeout)
        r.raise_for_status()
        import re as _re
        items = []
        for m in _re.finditer(r"<entry>.*?</entry>", r.text, _re.S):
            block = m.group(0)
            title_m = _re.search(r"<title[^>]*>(.*?)</title>", block, _re.S)
            link_m = _re.search(r'<link[^>]*href="([^"]+)"', block, _re.S)
            title = title_m.group(1).strip() if title_m else ""
            if not title:
                continue
            items.append(TrendItem(platform="producthunt", title=title, rank=len(items)+1,
                                  heat=float(top_n - len(items)), url=link_m.group(1).strip() if link_m else "",
                                  category="product", captured_at=now_iso()))
            if len(items) >= top_n:
                break
        return items



COLLECTORS = {
    "weibo": WeiboCollector,
    "bilibili": BilibiliCollector,
    "zhihu": ZhihuCollector,
    "douyin": DouyinCollector,
    "reddit": RedditCollector,
    "hackernews": HackerNewsCollector,
    "youtube": YouTubeCollector,
    "github": GitHubTrendingCollector,
    "wikipedia": WikipediaCollector,
    "toutiao": ToutiaoCollector,
    "kuaishou": KuaishouCollector,
    "douban": DoubanCollector,
    "lobsters": LobstersCollector,
    "producthunt": ProductHuntCollector,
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
