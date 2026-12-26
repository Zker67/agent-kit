# GPT-6.3 Astra

[返回 Codex / GPT 系列](./README.md)

| 项 | 记录 |
|---|---|
| 模型 ID | `gpt-6.3-astra` |
| 核对日期 | 2026-12-14 |
| 状态 | `supported`，Codex 和 Pi 的示例默认模型 |
| 依据 | [官方指南](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md)、[Codex 模型说明](https://learn.chatgpt.com/docs/models?surface=cli)、`codex-cli 0.177.3` 的 `codex debug models` 输出 |
| Codex 推理档位 | 目录默认 `low`，另列 `medium`、`high`、`xhigh`、`max`、`ultra` 和 `persistent` |
| Codex 上下文 | `context_window` 272,000，`max_context_window` 872,000 |

## 配置选择

- [Codex 示例](../../../environments/codex/config.example.toml) 用 `medium` 处理日常工作，计划模式用 `high`。快速初查可选 `low`，复杂排查按需提高。窗口和压缩策略沿用 Codex 默认值。
- [通用与执行角色](../../../environments/codex/agents/) 继承父任务。探索和审查示例显式选择不同档位。使用 `ultra` 或 `persistent` 前核对宿主支持、委派授权和用量。
- [Pi 示例](../../../environments/pi/models.example.json) 通过兼容 Responses 的服务接入，只映射常规推理档位。Codex 目录中的特殊模式和窗口上限不能直接套用到其他服务。
- [全局规则](../../../environments/codex/AGENTS.md) 保留授权边界、按证据判断、遇阻处理和必要界面偏好。切换模型时沿用内置指令。

## 验证边界

模型目录能确认可选项，具体账户权限、服务商支持和任务效果需分别核对。比较提示词时使用同一模型和档位，逐项调整规则。跨模型比较见[对照配置](../../../environments/codex/profiles/)，尚无重复任务的质量结论。
