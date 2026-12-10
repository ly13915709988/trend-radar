# trend-radar

[English](README.md) | [中文](README.zh.md)

> **全球热点雷达：按互动增长率识别处于上升期的热点话题。**
> 扫描微博 / B站 / 知乎 / 抖音 / Reddit / HackerNews（可扩展），按互动增长率排序，筛出处于上升期的话题。

## 特性

- 多平台采集器（可插拔）
- 基于互动增长率的上升期检测（而非绝对热度）
- 本地 JSON 历史存储用于增长率计算
- 飞书 / 通用 webhook 推送
- CLI + Python API

## 快速开始

```bash
pip install rising-radar
trend-radar scan --platforms hackernews,reddit --top 10
trend-radar scan --platforms weibo,douyin --json -o result.json
```

## 上升期检测

话题互动增长率超过阈值（默认 30%）即判定为上升期。综合评分 = 增长率 + 加速度 + 热度 + 排名。

## 推送

```bash
trend-radar scan --webhook https://open.feishu.cn/... --push-type feishu
```

## 许可证

MIT
