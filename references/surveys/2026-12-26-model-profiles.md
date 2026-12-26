# 模型档案的时效与选型

[返回外部调研](../README.md) · [官方来源与章节](../external-docs/README.md) · [项目参考](../external-repos/README.md)

2026-12-26。目标是让读者从当下的任务找到具体版本，同时可以复查旧配置。仓库原有 GPT 档案，缺少 Gemini 4 和 Claude 5.6 资料。原 GPT-6.3 Astra 档案已有官方链接，正文偏重本地参数。

## 查了哪里

按 GPT-6.3 Astra、Gemini Neon、Gemini Carbon、Claude 5.6 检索厂商官方域名，沿模型目录进入规格、迁移或提示指南，再用发布记录核对日期。对照用户提供的 model-ranking 源码快照，未运行应用或抓取线上榜单。

| 来源与版本 | 核对位置 | 对档案的作用与局限 | 阅读范围 |
|---|---|---|---|
| [OpenAI 模型指南](https://learn.chatgpt.com/docs/models?surface=cli)与[发布记录](https://help.openai.com/en/articles/9624314-model-release-notes) | 选型、上下文、11 月 17 日及 12 月 11 日、23 日条目 | 追踪同产品线版本，区分 API 上线和 ChatGPT 入口变更 | 精读相关章节 |
| [Google Cloud 模型目录](https://docs.cloud.google.com/gemini/platform/models/google-models)与 [Antigravity](https://antigravity.google/docs/models/) | Gemini 4 规格、开发指南、Orchestrator 表 | 区分平台参数和实际执行角色 | 精读相关章节 |
| [Claude 5.6 发布说明](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)与[模型目录](https://platform.claude.com/docs/en/models/overview) | 两个型号的规格、Calibrate effort | 同版分产品线，厂商的工具开销观察有特定环境 | 精读相关章节 |
| model-ranking 源码快照 | `src/lib/family.ts` 的 `buildTimeline`、`leaderboard.types.ts`、`changelog.server.ts` 的 `diff` | 将版本、任务指标、价格和变更拆开。第三方上架时间需另查首发记录 | 精读这三份源码 |
| model-ranking 详情与测试 | `src/routes/model.$slug.tsx`、`src/test/family.test.ts`、`roadmap.md` | 参考详情页分区和版本去重用例，测试样本不能证明当日排名 | 查阅相关片段 |
| model-ranking 截图 | `desk.png`、`dlg.png` | 搜索结果能同时展示三个 Astra 版本及各自的场景。软件工程榜仍展示 Claude 5.5，截图未给出基准采集日期 | 查看原图 |

## 采纳与排除

- [模型入口](../../docs/models/README.md)按任务展示候选。系列页记录具体型号与核对日，[历史档案](../../docs/models/gpt/history.md)保留旧版记录。仅在时间线出现的迁移节点不计作独立档案。
- 完整型号与推理档位分开登记。同一版本的不同推理档位和 `latest` 别名不另算型号。厂商发布日期、平台上架日和本机核对日不可互换。
- 未采纳固定的“大中小杯”强弱排序。产品线侧重的任务不同，发布较晚也不足以说明全面胜出。外部盲测、算法题、长任务表现和成本应保留各自指标。
- 记录外部成绩时分开标注榜单的数据截止日和本次查阅日期。页面刚刷新过，也可能缺少新版本的成绩。没有成绩的型号记为未收录，避免沿用旧版名次。
- 未将论坛转述、测试样本或榜单聚合值写作模型规格。模型页能直接回答的问题优先使用对应版本的官方说明。

## 复核条件

厂商发布新版本、调整可用入口或修改默认参数时，先核对型号与日期，再更新受影响的任务、系列和历史链接。项目实测按[评测入口](../../docs/evaluations/README.md)记录，保留环境和原始结果。
