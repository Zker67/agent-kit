# Codex 子代理示例

按需将单个示例复制到 `~/.codex/agents/<role>.toml` 或项目的 `.codex/agents/<role>.toml`，去掉文件名中的 `.example`。同名自定义角色会覆盖内置角色，已有配置请先备份再合并。

| 角色 | 用途 | 模型和推理档位 |
|---|---|---|
| [default](./default.example.toml) | 通用委派 | 继承 |
| [worker](./worker.example.toml) | 实施并验证指定改动 | 继承 |
| [explorer](./explorer.example.toml) | 只读定位代码和收集证据 | GPT-6.3 Astra `low` |
| [reviewer](./reviewer.example.toml) | 可选的只读审查 | GPT-6.3 Astra `high` |

每个角色必填 `name`、`description`、`developer_instructions`。未指定模型与推理档位时，优先使用委派时的设置，其次为主配置的 `[agents]` 默认值，最后继承父任务。角色文件显式指定的值优先级最高。要让探索和审查也跟随父任务，移除这两个示例中的 `model` 和 `model_reasoning_effort`。

只读要求由角色指令表达，实际权限沿用父会话。详见 [Codex 子代理配置](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agent-file-schema)。

公开示例不包含个人 provider、token、私有工具地址或项目专属指令。
