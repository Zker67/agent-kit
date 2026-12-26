# GPT-5.5

[历史档案](./history.md) · [当前选型](./README.md)

| 项 | 记录 |
|---|---|
| model id / alias | `gpt-5.5` / GPT-5.5 |
| surface | Codex CLI / ChatGPT coding agent |
| verified_at | 2026-08-25；入口状态 2026-11-18 |
| status | `supported`; 2026-10-14 已从 Codex 的 ChatGPT 登录入口退役，API 与 API key 登录的 Codex 不受影响；项目行为待评测 |
| confidence | 官方定位：高；本项目缺陷归因：待验证 |
| evidence | 官方 Codex 模型页；尚无本型号 fixture 结果 |

## 特性与边界

官方定位是 GPT-5.6 之前的前沿型号，适合作为迁移前后对照。项目只记录具体 fixture 的差异，不从型号名称推断输出卫生或前端能力。

## 配置对策

- 先继承 Codex 全局 guard；没有重复证据时不增加型号专用规则。

## 重新核对条件

模型 alias/snapshot、Codex 版本、reasoning effort、工具可用性或上下文策略变化时，与[当前基准](./README.md)使用同一组任务重测。
