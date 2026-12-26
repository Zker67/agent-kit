# GPT-6 Astra

[历史档案](./history.md) · [当前选型](./README.md) · 同系列查看 [GPT-6.3 Astra](./gpt-6.3-astra.md)

| 项 | 记录 |
|---|---|
| model id / alias | `gpt-6-astra` / GPT-6 Astra（官方页面简称 Astra） |
| surface | Codex CLI / Codex IDE extension / ChatGPT desktop app / ChatGPT web；支持 API |
| verified_at | 2026-11-18 |
| status | `supported`; 项目行为待评测 |
| confidence | 官方定位：高；本项目缺陷归因：待验证 |
| evidence | 官方 Codex 模型页、本机 `codex-cli 0.169.0` 模型目录；尚无本型号 fixture 结果 |
| 推理档位 | 目录默认 `low`；支持 `low`、`medium`、`high`、`xhigh`、`max`、`ultra`。官方建议从 Light 开始，配置中 Light 对应 `low` |
| 上下文窗口 | 目录 `context_window` 272,000，`max_context_window` 872,000 |

## 特性与边界

2026-11-18 的记录侧重跨代码、应用和研究的复杂端到端工作。官方说明它更擅长提出聚焦的问题，并在吸收用户指导的同时保持原始目标和约束。

## 配置对策

- 先继承 Codex 全局 guard；没有重复证据时不增加型号专用规则。

## 重新核对条件

模型 alias/snapshot、Codex 版本、reasoning effort、工具可用性、上下文策略变化时，与[当前基准](./README.md)使用同一组任务重测。
