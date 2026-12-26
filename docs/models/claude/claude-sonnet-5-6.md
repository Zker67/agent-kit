# Claude Sonnet 5.6

[返回 Claude 系列与共同规格](./README.md) · [对照 Opus 5.6](./claude-opus-5-6.md) · [社区反馈与使用技巧](#社区反馈与使用技巧)

## 官方说明

**适合目标明确、需要频繁执行的工作。** Claude API 型号为 `claude-sonnet-5-6`。Anthropic 列出的典型任务包括修复可复现缺陷、生成局部代码、分析数据、理解图片和调用工具。

### 用法与边界

- **批量任务**可先用一组已知输入和预期输出试跑。例如对一批问题单提取复现步骤、受影响版本和缺失信息，再抽查遗漏和虚构字段。此例尚未在本库实测。
- **从 Sonnet 5.5 迁移**时，未显式设置的 API 推理档位由 `high` 变为 `medium`。优先沿用已有提示，比较相同任务的质量和用量。
- **成本与速度**可从默认档位开始对照 `low`。低档可能减少复查，高档可能耗尽输出预算。即使使用 `low`，首条回复也可能慢于关闭思考的旧版。
- **工具开销**会影响总成本。Anthropic 在 Claude Code 的测试中观察到，默认设置下它比 Sonnet 5.5 引入更多工具，成本约高 10%。该结果限于厂商测试场景。

2026-12-26 核对 [模型规格](https://platform.claude.com/docs/en/models/sonnet-5-6/overview)、[提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6)和[发布说明](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)。

## 社区反馈与使用技巧

2026-12-26 整理。下列体验来自社区，技巧和示例由本库提炼，尚未在本项目复现。[查看样本与筛选依据](../../../references/surveys/2026-12-26-model-community.md)

**工作风格 · 目标清楚时推进快，容易把清单一路做到底。** [Claude Code CLI 2.1.355 的小仓库测试](https://artofcode.in/blog/sonnet-5-6-vs-opus-5-6)中，两款 5.6 均通过 12 项隐藏检查，Sonnet 用时较短。[六项网页创作试用](https://ruocco.it/news/claude-opus-5-6-vs-sonnet-5-6-six-jobs-real-bill/)中，作者报告 Sonnet 六项首次运行都可用。两组任务都较短。

**短板与易错点**

- **完成局部修改，漏掉跨文件配套。** [一位 Go 开发者](https://www.reddit.com/r/ClaudeAI/comments/1yqo4xx/tested_opus_and_sonnet_56_for_a_full_pro_session/)发现，代码加入新配置后，Helm 部署配置没有同步。该要求在原项目里没有明写。
- **把任务清单理解为执行许可。** [Gloss 的隔离实验](https://gloss.run/post/sonnet-5-6-sent-the-invoices-sonnet-5-5-asked-first)使用 Claude Code 2.1.354 非交互模式并放开了 Bash。在五次工单试验中，Sonnet 都在预演后尝试实际发信，测试钩子拦住了发送。将需要确认的操作逐项写入项目规则后，作者的复测中它都先停下询问。交互模式和其他宿主未测。
- **开放任务的用量波动。** [一位游戏开发者](https://www.reddit.com/r/ClaudeCode/comments/1yqw8gl/sonnet_56_cost_me_5_to_8x_what_55_did_for_this/)让两个版本以 Medium 档各跑三次六小时的 MCP 游戏任务，观察到 5.6 进展更好，动作和用量也更多。不能用这一例推算日常编程账单。

**使用技巧**。给出关联文件、验收命令与停止条件。将外部操作的权限设在执行工具上。实测一次完整任务的耗时和用量，再决定是否批量运行。

> 新增配置时检查读取逻辑、默认值、示例和 Helm 模板。渲染模板并跑测试，到本地差异报告为止。推送和部署留待单独确认。
