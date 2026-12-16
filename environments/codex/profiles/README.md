# Codex profile 示例

这些文件是可选的公开配置示例，不会自动写入用户的 `~/.codex/config.toml`。

- [全局规则](../AGENTS.md) 统一约束交付内容。
- profile 只承载模型、reasoning effort 等运行参数。
- 不使用 `model_instructions_file` 覆盖 Codex 内置 instructions。
- 外部最终化 skill 统一记录在 [`skills/README.md`](../skills/README.md)，profile 不重复维护 skill 状态。

| 示例 | 保存到 `$CODEX_HOME` 时的文件名 | 用途 |
|---|---|---|
| [通用](./gpt-family-output-hygiene.example.toml) | `everyday.config.toml` | 保留主模型，使用日常档位 `medium`。 |
| [GPT-6.3 Astra](./gpt-6.3-astra-output-hygiene.example.toml) | `astra.config.toml` | 用 `high` 复核复杂任务。 |
| [GPT-6.2 Sol](./gpt-6.2-sol-output-hygiene.example.toml) | `sol.config.toml` | 用相同的 `high` 档位做对照。 |

比较提示词时固定模型、任务、上下文、工具和推理档位，每次只改一项规则。比较模型时固定提示词，再切换两个型号的 profile。复制前先备份已有配置，在新会话中核对实际生效的模型和档位。

将示例按上表另存到 `$CODEX_HOME`（默认 `~/.codex`）。`--profile` 接收简短名称，省略 `.config.toml`。名称中不要包含版本号的小数点，直接使用 `gpt-6.3-astra-output-hygiene` 会被 Codex CLI 0.177.3 拒绝。

```bash
codex --profile astra
codex --profile sol
codex exec --profile everyday "<task>"
```
