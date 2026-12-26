# 文档与社区资料

[返回外部调研](../README.md) · [模型档案调研](../surveys/2026-12-26-model-profiles.md)

## 子代理与跨模型协作

2026-12-26 精读相关章节。[调研记录](../surveys/2026-12-26-subagent-orchestration.md) · [子代理与多代理专题](../../docs/mechanisms/subagents/README.md)。

| 来源 | 范围与日期 | 参考点 | 状态 |
|---|---|---|---|
| OpenAI [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [提示指南](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md) | Codex、GPT-6.3 Astra | 触发、推理档位、复现后再修复 | 借鉴思路 |
| [OpenAI 部署指南](https://developers.openai.com/api/docs/guides/deployment-checklist) · [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-3-astra) · [Folkbench](https://folkbench.com/en/blog/gpt-6-3-astra-reasoning-effort-benchmarks) | GPT-6.3 Astra，2026-12-26 查阅 | [代码探索与简单查找的档位取舍](../surveys/2026-12-26-subagent-orchestration.md#astra-探索档位) | 已采纳配置建议 |
| Anthropic [实战](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/) · [提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) | Opus 5.6，2026-12-21 | 独立检查成品、核对代理警告 | 借鉴思路 |
| Claude Code [子代理](https://code.claude.com/docs/en/sub-agents) · [团队复盘](https://claude.dev/blog/rethinking-claude-code-best-practices/) | 2026-12 查阅 | 启动上下文、评审范围和轮次 | 借鉴思路 |
| Antigravity [模型选择](https://antigravity.google/docs/models/) · [Swarm](https://antigravity.google/docs/swarm/) · [自定义子代理](https://antigravity.google/docs/subagents/) | 2026-12 查阅，Swarm 预览版 | 规划交接、模型选择和并行写入 | 借鉴思路 |
| Google [Neon 发布文](https://antigravity.google/blog/gemini-4-neon-in-google-antigravity/) · [团队案例](https://cloud.google.com/blog/topics/developers-practitioners/run-swarm-and-orchestrator-in-antigravity-as-a-team) | 2026-11-18、12-16 | 核对演示与性能数字对应的组合 | 借鉴思路 |
| [Anthropic Research](https://www.anthropic.com/research/multi-agent-research-system) · [Google Research](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) | 2025-06-13、2026-01-28 | 任务边界、并行收益与串行代价 | 借鉴思路 |
| [AA 口径](https://artificialanalysis.ai/evaluations/omniscience) · [Metarix 转录](https://metarix.io/aa-omniscience-hallucination-benchmark) | AA-Omniscience v1.1，2026-12-24 快照 | 闭卷正确率、幻觉率与净分 | 借鉴思路 |
| [Google §5.5](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf#page=56) · AA [Opus](https://artificialanalysis.ai/articles/claude-opus-5-6-and-sonnet-5-6) · [Astra](https://artificialanalysis.ai/articles/gpt-6-3-astra-new-number-two-intelligence) | 2026-11、12-21、12-11 | 交叉核对三款的幻觉率 | 借鉴思路 |
| LLM Bench [委派榜](https://llmbench.app/best/orquestar/) · [方法](https://llmbench.app/methodology.html) | 2026-12-24 | 分数包含通用能力估算，无法隔离主代理贡献 | 未采纳为排名 |

## 社区一手资料

以下索引指向 2026-12-26 的逐条来源表，含日期、环境、取用范围和局限。采纳为社区观察，项目实测待补充。

| 型号 | 来源表 | 用途 |
|---|---|---|
| GPT-6.3 Astra | [5 条](../surveys/2026-12-26-model-community.md#gpt-63-astra) | 持续工作、改动边界与重启验收 |
| Gemini 4 Neon 和 Carbon | [10 条](../surveys/2026-12-26-model-community.md#gemini-4-neon-和-carbon) | 实现与复核、交互验证、输出预算和宿主影响 |
| Claude Opus 5.6 和 Sonnet 5.6 | [9 条](../surveys/2026-12-26-model-community.md#claude-opus-56-和-sonnet-56) | 短任务对照、创作细节、来源核验和执行边界 |

## 官方文档索引

以下章节于 2026-12-26 核对，供更新型号档案时复查。

| 来源与章节 | 适用版本或日期 | 用途 | 状态 |
|---|---|---|---|
| OpenAI [模型选择](https://learn.chatgpt.com/docs/models?surface=cli) · [发布记录](https://help.openai.com/en/articles/9624314-model-release-notes) | 2026-11-17 至 12-23 的相关变更 | 任务选择、Codex 窗口、API 发布与部分入口退役 | 已采纳 |
| OpenAI [Astra 规格](https://developers.openai.com/api/docs/models/gpt-6.3-astra) · [迁移与提示](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md) · [Sol 规格](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | GPT-6.3 Astra、GPT-6.2 Sol | 核对推理选项、输入类型和 API 规格 | 已采纳 |
| Google Cloud [模型目录](https://docs.cloud.google.com/gemini/platform/models/google-models) · [Neon](https://docs.cloud.google.com/gemini/platform/models/gemini/4-neon) · [Carbon](https://docs.cloud.google.com/gemini/platform/models/gemini/4-carbon) | 两个规格页更新于 2026-12-25 | 标准型号、发布时间、档位和平台限制 | 已采纳 |
| Google Cloud 开发指南 [Neon](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-neon) · [Carbon](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-carbon) | Gemini 4 | Key capabilities 中的长输出、文件和工具能力 | 已采纳 |
| Google [Antigravity · Choose a model](https://antigravity.google/docs/models/) | 2026-12-26 查阅 | Orchestrator 的规划与执行角色 | 已采纳 |
| Anthropic [发布说明](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) · [模型目录](https://platform.claude.com/docs/en/models/overview) | 2026-12-21 发布 | 两款 5.6 的侧重点和发布范围 | 已采纳 |
| Claude [Opus 规格](https://platform.claude.com/docs/en/models/opus-5-6/overview) · [提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) | Opus 5.6 | 长回合、研究范围和接入要求 | 已采纳 |
| Claude [Sonnet 规格](https://platform.claude.com/docs/en/models/sonnet-5-6/overview) · [提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6) | Sonnet 5.6 | 默认推理变化、空响应和任务成本 | 已采纳 |
