# GPT-6.2 Sol

[返回 GPT 选型](./README.md)

2026-12-26 复核 [API 模型页](https://developers.openai.com/api/docs/models/gpt-6.2-sol)和[官方任务定位](https://learn.chatgpt.com/docs/models?surface=cli)。下表保留原始核对日期，本机目录参数未重测。

| 项 | 记录 |
|---|---|
| model id / alias | `gpt-6.2-sol` / GPT-6.2 Sol |
| surface | Codex CLI、OpenAI API |
| verified_at | 2026-12-14（Codex 目录），2026-11-18（API 规格） |
| status | `supported`，保留作对照和可选模型 |
| evidence | [API 模型页](https://developers.openai.com/api/docs/models/gpt-6.2-sol)、`codex-cli 0.177.3` 的 `codex debug models` 输出 |
| 推理档位 | Codex 默认 `low`，另列 `medium`、`high`、`xhigh`、`max`、`ultra`。API 拒绝 `none` |
| Codex 上下文 | `context_window` 500,000，`max_context_window` 872,000 |
| API 上下文 | 1,050,000 context window，最大输入 922,000，最大输出 128,000；输入超过 272K 时整次请求按长上下文费率计费 |
| 知识截止 | 2026-06-01 |

## 适用场景

适合日常编码、工具调用和文档处理。可在 [Codex 对照配置](../../../environments/codex/profiles/gpt-6.2-sol-output-hygiene.example.toml) 中使用 `high`，与 [GPT-6.3 Astra](./gpt-6.3-astra.md) 在相同任务和档位下比较。切换 [Pi](../../../environments/pi/README.md) 主模型时，单独核对子代理模型。

模型版本、推理档位、工具或上下文策略变化时重新核对。当前没有跨型号的重复任务评测结论。
