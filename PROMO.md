# trend-radar 推广文案

## Hacker News (Show HN)

**Title:** Show HN: trend-radar – global hot-topic radar that surfaces rising trends by interaction growth rate

**Body:**

I built trend-radar because I was tired of "what's hot" lists that only show already-viral content. By the time something hits a hot list, it's too late to act.

trend-radar scans 14 platforms (HackerNews, GitHub, Reddit, Weibo, Bilibili, Zhihu, Douyin, Toutiao, Wikipedia, ProductHunt, Lobsters, etc.) and ranks topics by **interaction growth rate**, not absolute heat. A topic with 500 likes growing 100% in 24h ranks above one with 50,000 likes growing 2%.

Key design decisions:

- Rising-phase detection: growth_rate >= threshold (default 30%), not just "top N"
- Local JSON history store for growth calculation (no external DB needed)
- Pluggable collectors (BaseCollector interface, easy to add new platforms)
- Feishu / generic webhook push for automated alerts
- Zero heavy deps (just requests)

Install: `pip install rising-radar`
Run: `trend-radar scan --platforms hackernews,github --top 10`

Repo: https://github.com/ly13915709988/trend-radar

Would love feedback on: collector reliability, growth-rate threshold tuning, and which platforms to add next.

---

## Reddit r/programming / r/datascience

**Title:** I built a CLI that finds rising (not just hot) topics across 14 platforms by interaction growth rate

**Body:**

Most "trending" tools show you what's already viral. trend-radar instead tracks **growth rate** — a topic going from 100 to 1000 interactions in 24h ranks higher than one sitting at 50,000 with 2% growth.

Platforms: HN, GitHub, Reddit, Weibo, Bilibili, Zhihu, Douyin, Toutiao, Wikipedia, ProductHunt, Lobsters, Kuaishou, Douban.

Features:

- Pluggable collectors (BaseCollector interface)
- Local JSON history for growth calculation
- Feishu/generic webhook push
- Rising-phase detection with configurable threshold
- CLI + Python API

`pip install rising-radar` (or `git clone` + `pip install -e .`)

Repo: https://github.com/ly13915709988/trend-radar

---

## 稀土掘金 (juejin.cn)

**标题:** 开源一个全球热点雷达：按互动增长率识别上升期话题，覆盖 14 个平台

**正文:**

做自媒体运营时，我们总想追热点，但等热点上了热搜榜已经太晚了。我做了 trend-radar，核心思路是：**不看绝对热度，看增长率**。

- 扫描 14 个平台（微博、B站、知乎、抖音、头条、Reddit、HN、GitHub、ProductHunt 等）
- 按互动增长率排序，筛出处于上升期的话题
- 本地 JSON 历史存储，计算增长率
- 飞书 / 通用 webhook 推送
- 可插拔采集器，方便扩展新平台

安装：`pip install rising-radar`（或 `git clone` + `pip install -e .`）

使用：`trend-radar scan --platforms weibo,douyin --top 10`

GitHub: https://github.com/ly13915709988/trend-radar

欢迎 PR 添加新平台采集器！

---

## V2EX

**标题:** [开源] trend-radar：按互动增长率抓上升期热点，覆盖 14 个平台

**正文:**

做了个全球热点雷达，核心是「上升期检测」——按互动增长率而非绝对热度排序，帮你在热点爆发前介入。

- 14 个平台采集器（HN、GitHub、Reddit、微博、B站、知乎、抖音、头条、维基、ProductHunt、Lobsters 等）
- 本地 JSON 历史存储，计算增长率 + 加速度
- 飞书 / 通用 webhook 推送
- CLI + Python API

GitHub: https://github.com/ly13915709988/trend-radar

---

## Twitter/X

🔥 trend-radar: global hot-topic radar that surfaces RISING trends by interaction growth rate, not just what's already viral.

14 platforms · pluggable collectors · Feishu/webhook push · CLI + Python API

pip install rising-radar
github.com/ly13915709988/trend-radar

---

## 推广记录（已发布）

| 平台 | 链接 | 发布日期 | 状态 |
|---|---|---|---|
| 稀土掘金 | https://juejin.cn/post/7717488761009831946 | 2026-12-10 | 已发布 |
| Reddit r/LLMDevs | https://www.reddit.com/r/LLMDevs/comments/1yhduiy/i_built_a_cli_that_finds_rising_not_just_hot/ | 2026-12-10 | 已发布 |

### 待发布
- Hacker News (Show HN)
- V2EX
- Twitter/X
