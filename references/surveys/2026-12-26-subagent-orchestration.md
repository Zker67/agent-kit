# GPT-6.3 Astra、Claude Opus 5.6 与 Gemini 4 Neon 如何分派子代理

[返回外部调研](../README.md) · [来源索引](../external-docs/README.md) · [型号档案](../../docs/models/README.md)

2026-12-26 查阅。以下分工为待评估建议。复用[型号与入口核对](./2026-12-26-model-profiles.md)和[社区观察](./2026-12-26-model-community.md)，补查厂商的委派示例、独立评测和失败案例。未运行三款模型的对照实验。

## 结论与去向

独立排查和交叉验收适合交给不同代理。强顺序依赖的工作先按单代理或分阶段交接处理。闭卷知识评测只能说明特定答题行为，三款模型的指挥能力排名仍缺对照。

| 查阅目的 | 维护位置 |
|---|---|
| 理解委派、交接与并行的区别 | [子代理与多代理专题](../../docs/mechanisms/subagents/README.md) |
| 确认能否选模型、继承哪些上下文 | [三种宿主的差异](../../docs/agents/subagents.md) |
| 直接使用同一案例的派工提示 | [并行排查、独立验收和跨模型交接](../../docs/practices/subagent-delegation.md) |
| 复核 AA-Omniscience 数据和对照设计 | [幻觉率与指挥能力](../../docs/evaluations/subagent-orchestration.md) |

## 查阅与取舍

检索词包括 `"GPT-6.3 Astra" subagents orchestration`、`"Opus 5.6" subagents delegation parallel orchestrator`、`"Gemini 4 Neon" multi-agent orchestration planner`、`"Gemini 4 Neon" hallucination rate AA Omniscience`。主要来源按[文档索引](../external-docs/README.md)分组，以下为精读章节与取舍。

| 来源与版本 | 参考位置与结论 | 使用范围 |
|---|---|---|
| OpenAI 6.3 指南及 Codex 文档 | Triggering、Choosing models and reasoning、Examples、Task completion | 借鉴明确派工与等待条件。Codex 的并发限制要在当前宿主核对 |
| Anthropic 5.6 指南与 Claude Code | Calibrate effort、Reduce unnecessary check-ins、What loads at startup、Use subagents for review | 借鉴新上下文验收与限制核对。[工程团队复盘](https://claude.dev/blog/rethinking-claude-code-best-practices/)还建议复审只看变化、限制轮数 |
| [Anthropic Research](https://www.anthropic.com/research/multi-agent-research-system)，2025-06-13 | Teach the orchestrator how to delegate，说明目标、边界、工具、来源和回传格式 | 借鉴任务描述。早期 Opus 4 配 Sonnet 4 的表现不能预测 5.6 |
| Google Antigravity，2026-12-26 查阅 | Orchestrator、Worker models and workspaces、Cross-model coding and verification | [11 月发布文](https://antigravity.google/blog/gemini-4-neon-in-google-antigravity/)演示 Neon 配 Hydrogen，当前默认值以产品文档为准。[12 月团队案例](https://cloud.google.com/blog/topics/developers-practitioners/run-swarm-and-orchestrator-in-antigravity-as-a-team)中省 24% 额度、快 19% 是 Carbon 配 Hydrogen，排除对 Neon 的外推 |
| [LLM Bench 委派榜](https://llmbench.app/best/orquestar/)，2026-12-24 | [方法说明](https://llmbench.app/methodology.html)承认编排类缺公开基准，分数依赖自测与通用能力估算 | 未采纳为三款指挥能力排名 |

## Astra 探索档位

2026-12-26 补查 GPT-6.3 Astra 各推理档位。[Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-3-astra) 的 Intelligence Index 当日页面列出 low 39、medium 54、high 58。[Folkbench 分项整理](https://folkbench.com/en/blog/gpt-6-3-astra-reasoning-effort-benchmarks)中 FrontierCode-AA 2.0 从 low 的 23.3% 升至 medium 的 44.8%。综合分和完整编码任务都不能直接预测只读探索的成功率。

[OpenAI 部署指南](https://developers.openai.com/api/docs/guides/deployment-checklist)区分了提取信息和代码推理，后者建议 medium 或 high。本库的 explorer 需要判断分支和配置覆盖，采用 medium。只匹配路径或符号时直接使用检索工具。本库尚无两档探索任务的同题结果。

## 后续

厂商改变子代理上下文、默认执行者或可选模型时重查宿主档案。独立评测换版时按版本保留样本、档位和统计口径。实际组合待评估。
