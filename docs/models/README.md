# 模型档案

[返回 AI 知识总索引](../README.md) · [评测与对比](../evaluations/README.md)

## 按任务查型号

2026-12-26 核对各厂商指南。下表按任务列出已收录的候选，列序不代表排名。本库跨厂商同题实测待补充。

| 任务 | [OpenAI · GPT](./gpt/README.md) | [Google · Gemini](./gemini/README.md) | [Anthropic · Claude](./claude/README.md) |
|---|---|---|---|
| 追踪跨服务故障、大规模改造、反复验证 | [GPT-6.3 Astra](./gpt/gpt-6.3-astra.md) | [Gemini 4 Carbon](./gemini/gemini-4-carbon.md) | [Claude Opus 5.6](./claude/claude-opus-5-6.md) |
| 日常改代码、修明确的缺陷、频繁调用工具 | [GPT-6.2 Sol](./gpt/gpt-6.2-sol.md) | [Gemini 4 Neon](./gemini/gemini-4-neon.md) | [Claude Sonnet 5.6](./claude/claude-sonnet-5-6.md) |
| 结合视觉材料工作 | [GPT-6.3 Astra · 按设计稿实现界面](./gpt/gpt-6.3-astra.md) | [Gemini 4 Neon · 联读录屏与文档](./gemini/gemini-4-neon.md) | [Claude Opus 5.6 · 读密集图表、处理空间关系](./claude/claude-opus-5-6.md) |

需要多模型协作时，先看[子代理与多代理专题](../mechanisms/subagents/README.md)，再查[闭卷幻觉率和指挥能力的区别](../evaluations/subagent-orchestration.md)。

## 社区使用反馈

2026-12-26 整理了以下五个型号的使用体验。每页把官方说明与社区案例分开，并附上可改写的任务示例。单次报告用于提示排查方向，无法据此估计错误发生率。[调研方法与样本](../../references/surveys/2026-12-26-model-community.md)

| 型号 | 遇到这些情况时查阅 |
|---|---|
| [GPT-6.3 Astra](./gpt/gpt-6.3-astra.md#社区反馈与使用技巧) | 反复修补、范围外改动、测试通过但重启后失败 |
| [Gemini 4 Neon](./gemini/gemini-4-neon.md#社区反馈与使用技巧) | 快速迭代、漏测实际交互、缺少执行反馈 |
| [Gemini 4 Carbon](./gemini/gemini-4-carbon.md#社区反馈与使用技巧) | 复杂复查、回答被截断、工具调用未发生 |
| [Claude Opus 5.6](./claude/claude-opus-5-6.md#社区反馈与使用技巧) | 主动补细节、反复确认、长任务偏离原始材料 |
| [Claude Sonnet 5.6](./claude/claude-sonnet-5-6.md#社区反馈与使用技巧) | 关联配置遗漏、外部操作边界、开放任务用量 |

## 按系列查档案

| 系列 | 查阅范围 |
|---|---|
| [GPT 与 Codex](./gpt/README.md) | 4 个现行选型，另存 [8 个历史档案](./gpt/history.md)。可对照 API 规格与 Codex 窗口。 |
| [Gemini](./gemini/README.md) | 2 个型号，比较推理档位、长输出与 Antigravity 分工。 |
| [Claude](./claude/README.md) | 2 个 5.6 型号，比较任务范围、成本与长任务注意事项。 |

## 如何判断时效

先看系列页的核对日期和官方来源。型号换代后重新核对选型表，把旧版定位留在历史档案，核对相关链接。历史归档只说明本库的收录用途，服务可用性另查厂商。

官方规格、社区观察、[宿主配置](../../environments/README.md)和[项目实测](../evaluations/README.md)分别记录。模型档案不会自动加载为提示词。旧档案里的状态按当时的证据解读。

- `observed`：在指定任务、surface 和日期观察到的行为。
- `supported`：宿主或官方资料明确支持的能力或配置入口。
- `active`：当前会话已经发现并加载，必须有运行态回读证据。
