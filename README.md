# trend-radar

[English](README.md) | [中文](README.zh.md)

> **Global hot-topic radar: capture rising trends across platforms by interaction growth rate.**
> Scans Weibo / Bilibili / Zhihu / Douyin / Reddit / HackerNews (extensible) and ranks topics by interaction growth rate to surface those in the rising phase.

## Features

- Multi-platform collectors (pluggable)
- Rising-phase detection based on interaction growth rate (not absolute heat)
- Local JSON history store for growth calculation
- Feishu / generic webhook push
- CLI + Python API

## Quickstart

```bash
pip install rising-radar
trend-radar scan --platforms hackernews,reddit --top 10
trend-radar scan --platforms weibo,douyin --json -o result.json
```

## Rising detection

A topic is "rising" when its interaction growth rate exceeds threshold (default 30%). Score combines growth + acceleration + heat + rank.

## Push

```bash
trend-radar scan --webhook https://open.feishu.cn/... --push-type feishu
```

## License

MIT
