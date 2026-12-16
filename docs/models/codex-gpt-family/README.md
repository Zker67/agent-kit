# Codex / GPT 系列模型档案

当前示例使用 [GPT-6.3 Astra](./gpt-6.3-astra.md)，保留 [GPT-6.2 Sol](./gpt-6.2-sol.md) 作对照。2026-12-14 使用 `codex-cli 0.177.3` 的 `codex debug models` 核对了这两个型号。其他型号保留各档案标注日期的记录。

## 当前配置

| 型号 | Codex 目录默认档位 | 默认上下文 | 仓库用途 |
|---|---|---|---|
| GPT-6.3 Astra | `low` | 272,000 | Codex 和 Pi 日常任务 `medium`，Codex 计划模式 `high` |
| GPT-6.2 Sol | `low` | 500,000 | 可选模型，和 Astra 同用 `high` 做对照 |

[全局规则](../../../environments/codex/AGENTS.md) 管理协作、授权、验证和交付偏好。[子代理](../../../environments/codex/agents/)、[对照配置](../../../environments/codex/profiles/) 和[可选外部 Skill](../../../environments/codex/skills/) 分别维护。模型目录与服务商实际可用范围可能不同。

## 其他型号的历史记录

| 型号 | 当时的官方定位 | 当时的记录边界 |
|---|---|---|
| GPT-6 Astra | 能力最强，适合跨代码、应用和研究的复杂端到端工作。 | 官方推荐型号；需要独立评测。 |
| GPT-6.1 Sol | 接近 Astra 的性能、成本更低，适合重复、长时间运行的代码、应用和文档工作。 | 当时的官方推荐型号与官方配置示例默认；上下文窗口官方与目录说法不一致，待运行态回读。 |
| GPT-6.1 Terra | 快速高效，擅长清晰写作、视觉理解和 computer use。 | 官方推荐型号；需 Codex CLI 0.159.0 或更高版本。 |
| GPT-6 Luna | 最高效，适合聚焦、大批量、结果标准清楚的任务。 | 官方推荐型号；推理最高到 `max`，不支持 `ultra`。 |
| GPT-6 Sol | 本机目录描述为上一代主力型号。 | 不在官方推荐列表；是 `gpt-5.4` 退役后的官方替代。 |
| GPT-5.6 Sol | 复杂编码、研究和高细节任务的旗舰型号。 | 2026-11-18 前的主要基准；本机目录已标为更老一代，升级目标为 `gpt-6-sol`。 |
| GPT-5.6 Terra | 日常工作与编码的均衡型号，面向较高吞吐和成本平衡。 | 需要独立评测，不用 Sol 的结果代替。 |
| GPT-5.6 Luna | 更快、更经济，适合可重复任务。 | 需要独立评测，不用 Terra 或 Sol 的结果代替。 |
| GPT-5.5 | GPT-5.6 系列之前的高能力型号。 | 2026-10-14 从 Codex 的 ChatGPT 登录入口退役；API 与 API key 登录的 Codex 不受影响。只记录实测差异，不回填推断。 |
| GPT-5.4 | 面向专业工作、编码、推理和工具使用的前代型号。 | 2026-08-31 已从 Codex 的 ChatGPT 登录入口退役；API 与 API key 登录的 Codex 不受影响。 |

历史定位参考 [Codex 模型文档](https://learn.chatgpt.com/docs/models?surface=cli)。

## 评测边界

比较相同任务的最终文件和回复，检查是否混入过程说明、重新引入被否决的方案，或遗漏必要的安全、兼容和迁移信息。配置加载和任务质量分别验证。只有重复评测确认某个型号存在稳定差异时，才增加该型号专用的行为规则。

## 相关档案

- [`gpt-6.3-astra.md`](./gpt-6.3-astra.md)
- [`gpt-6.2-sol.md`](./gpt-6.2-sol.md)
- [`gpt-6-astra.md`](./gpt-6-astra.md)
- [`gpt-6.1-sol.md`](./gpt-6.1-sol.md)
- [`gpt-6.1-terra.md`](./gpt-6.1-terra.md)
- [`gpt-6-luna.md`](./gpt-6-luna.md)
- [`gpt-6-sol.md`](./gpt-6-sol.md)
- [`gpt-5.6-sol.md`](./gpt-5.6-sol.md)
- [`gpt-5.6-terra.md`](./gpt-5.6-terra.md)
- [`gpt-5.6-luna.md`](./gpt-5.6-luna.md)
- [`gpt-5.5.md`](./gpt-5.5.md)
- [`gpt-5.4.md`](./gpt-5.4.md)
