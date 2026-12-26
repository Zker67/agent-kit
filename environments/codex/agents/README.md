# Codex 子代理示例

按需将单个示例复制到 `~/.codex/agents/<role>.toml` 或项目的 `.codex/agents/<role>.toml`，去掉文件名中的 `.example`。同名自定义角色会覆盖内置角色，已有配置请先备份再合并。

| 角色 | 用途 | 模型和推理档位 |
|---|---|---|
| [default](./default.example.toml) | 通用任务、复杂调查或需要灵活调档的工作 | 主代理按任务选档，未指定时按宿主配置回落 |
| [worker](./worker.example.toml) | 实施并验证范围明确的改动 | GPT-6.3 Astra `medium` |
| [explorer](./explorer.example.toml) | 只读追踪调用链、配置覆盖与测试 | GPT-6.3 Astra `medium` |
| [reviewer](./reviewer.example.toml) | 独立只读审查，核对原始需求、产物和回归风险 | GPT-6.3 Astra `high` |

每个角色必填 `name`、`description`、`developer_instructions`。未指定模型与推理档位时，优先使用委派时的设置，其次为主配置的 `[agents]` 默认值，最后继承父任务。角色文件显式指定的值优先级最高。要让某个固定档位的角色跟随父任务，移除该角色的 `model` 和 `model_reasoning_effort`。

[全局协作规则](../AGENTS.md#子代理与并行协作)允许主代理在原任务范围内自主委派。多个角色可以并行取证，改同一处代码时由一人负责。需要独立验收时，给审查者原始需求、实际产物和验收条件。参见[分工示例](../../../docs/practices/subagent-delegation.md#gpt-63-astra)。

只读要求由角色指令表达，实际权限沿用父会话。详见 [Codex 子代理配置](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agent-file-schema)。

公开示例不包含个人 provider、token、私有工具地址或项目专属指令。
