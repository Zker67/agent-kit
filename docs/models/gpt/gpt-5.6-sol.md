# GPT-5.6 Sol

[历史档案](./history.md) · [当前选型](./README.md) · 同系列查看 [GPT-6.2 Sol](./gpt-6.2-sol.md)

| 项 | 记录 |
|---|---|
| model id / alias | `gpt-5.6-sol` / GPT-5.6 Sol |
| surface | Codex CLI / ChatGPT coding agent |
| verified_at | 2026-08-25 |
| status | `supported`; 项目行为仍待运行态评测 |
| confidence | 官方定位：高；本项目缺陷归因：中 |
| evidence | 官方 Codex 模型页、本机 `codex-cli 0.149.1`；尚无本型号 fixture 结果 |

## 特性与边界

该版本当时面向复杂编码、研究和高细节任务。2026-11-18 前本项目把它作为主要基准，随后切换到 [GPT-6.2 Sol](./gpt-6.2-sol.md)。当前配置见[系列档案](./README.md)。

用户工作流中重点观察两类风险：control-plane 到交付物的泄漏，以及已撤销状态的会话残留。它们需要在同一组 Markdown、前端和最终化 fixture 上重复确认，当前仍是 `observed / needs-verification`。

## 配置对策

- 继承 Codex 全局 guard；当前没有证据支持额外的 Sol 专用规则。

## 重新核对条件

模型 alias/snapshot、Codex 版本、reasoning effort、工具可用性或上下文策略变化时重测。
