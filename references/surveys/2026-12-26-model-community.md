# 五个模型的社区使用反馈

[返回外部调研](../README.md) · [按型号查工作风格与技巧](../../docs/models/README.md#社区使用反馈) · [官方资料核对](./2026-12-26-model-profiles.md)

2026-12-26 查阅。要回答的问题是实际交给模型做事时，人们喜欢哪些行为，哪里容易返工，怎样让结果更容易核验。下面的 24 条资料包括用户讨论、问题报告和作者自测。它们没有统一样本，不能用来估算错误率或排出总名次。

## 取样和判断

按完整型号与 `coding`、`review`、`experience`、`tool calls`、`Antigravity`、`Claude Code`、“编程”“体验”等关键词查找中英文原帖。核对任务、版本、执行环境和结果。优先保留能看到失败步骤、对照设置或具体产物的记录。日期均为 2026 年，页面只有相对时间时保留为日期未明。

- **工作风格**来自互相独立的场景或同一讨论里的不同观点。“主动”在新建项目中可能省事，在维护项目中也可能扩大修改范围。
- **易错点**保留失败条件与反例。问题报告是用户陈述，厂商论坛上的帖子也按社区来源处理。Claude 5.6 于本次查阅前五天发布，尤其要防止把首周印象长期沿用。
- **技巧**将案例转为可验收的任务写法。示例由本库编写，未在本项目实测。重测时可固定任务、档位和工具，只改变提示方式，对比范围外改动、漏测状态和完成成本。

## GPT-6.3 Astra

| 来源 | 日期与环境 | 证据类型 | 取用范围与局限 |
|---|---|---|---|
| [VONNG · 发布前审查](https://blog.vonng.com/en/ai/astra-63-shock/) | 12-12，Codex Persistent | 维护者记录 | 有项目和复核过程，未独立重跑，文中数量口径不一，未引用总数 |
| [OpenAI 社区 · 真实项目](https://community.openai.com/t/gpt-6-3-astra-on-a-real-software-project/1431006) | 12-14 至 12-21，含 Windows High | 多位用户 | 提取首帖与第 8、10 楼。两次回报来自同一用户，不能推断服务质量变化 |
| [r/codex · Persistent](https://www.reddit.com/r/codex/comments/1yrpumc/astra_63_on_persistent_mode/) | 日期未明，Persistent 与 Ultra | 单例 | 主动追加工作得到正面评价，任务细节有限 |
| [r/codex · 大型代码库](https://www.reddit.com/r/codex/comments/1yo79ge/astra_63_is_making_me_spend_more_time_reviewing/) | 日期未明，档位未明 | 单例 | 补充额外改动给维护者带来的审查成本 |
| [r/codex · 防御式代码](https://www.reddit.com/r/codex/comments/1yk8a6j/astra_63_still_needs_an_agentsmd_to_stop/) | 日期未明，Codex | 作者小测 | 关注输入边界和吞异常现象，未复跑作者的检查集 |

## Gemini 4 Neon 和 Carbon

| 来源 | 日期与环境 | 证据类型 | 取用范围与局限 |
|---|---|---|---|
| [V2EX · 碳和氖编程哪个强](https://origin.v2ex.com/t/1262049) | 12 月，多个档位 | 多人讨论 | 第 16、31、37 楼对难题、日常工作和表达方式的不同意见 |
| [r/GeminiAI · 代码复查](https://www.reddit.com/r/GeminiAI/comments/1ycxe87/carbon_4_vs_neon_4_coding/) | 日期未明，混合档位 | 多人讨论 | 回帖对实现与复核分工有分歧，没有统一题目 |
| [r/GithubCopilot · 日语与 UI](https://www.reddit.com/r/GithubCopilot/comments/1yor5xq/gemini_4_carbon_vs_gemini_4_neon_which_do_you/) | 日期未明，Copilot | 个人体验 | 语言和宿主可能影响沟通观感 |
| [TechDraw AI · CAD 对照](https://techdrawai.com/blog/gemini-cad) | 12-16，OpenRouter Medium | 商业团队自测 | 16 个零件，对照直接输出与带执行工具的工作流，限指定几何校验 |
| [Evalday · 正则题](https://www.evalday.com/tests/carbon-reasoning-budget-coding-test/) | 11-10 测试，11-15 发布 | 单题对照 | 三种推理与输出设置各跑一次，保留空结果与成功重试 |
| [Google AI 论坛 · 交互验证](https://discuss.ai.google.dev/t/ultra-20x-v2-41-1-100-session-failure-5-5-today-10-10-in-48h-rule-breakdown-context-forgetting-on-gemini-4-neon-carbon/214739) | 12-16，Antigravity 2.41.1 | 用户问题报告 | 只把明确标为 Neon XHigh 的悬停案例归到 Neon，混用 Carbon 的场次不作单型号归因 |
| [Google AI 论坛 · 提问调用](https://discuss.ai.google.dev/t/bug-gemini-4-carbon-systematic-dropped-tool-calls-and-empty-chat-text-before-ask-question-in-plan-mode/217107) | 12-23，VS Code 扩展 1.14.0，WSL2 | 用户日志对照 | 长说明与单独提问的差异，根因未确认 |
| [r/ClaudeCode · 切换到 Neon](https://www.reddit.com/r/ClaudeCode/comments/1yn1p4r/has_anyone_else_been_surprised_by_gemini_4_neon/) | 日期未明，Antigravity | 个人体验 | 相同日常任务的主观速度感受，未计时 |
| [DEV · 等待中间反馈](https://dev.to/myura/i-switched-to-gemini-4-neon-then-went-back-to-claude-code-1pc9) | 11-24，Antigravity | 个人体验 | 复杂问题等待较久，区分首次反馈和总时长 |
| [Google AI 论坛 · 模型交接](https://discuss.ai.google.dev/t/design-bug-antigravity-2-40-0-using-different-models-for-orchestrator-and-executor-pick-a-faster-cheaper-model-is-counterproductive-wipes-kv-cache-costs-more-credits-degrades-quality-and-is-forced-on-carbon-medium/214056) | 12-14，Antigravity 2.40.0 | 用户遥测 | 用于界定宿主影响，单个环境缓存变化不足以断言跨模型协作一定更贵 |

## Claude Opus 5.6 和 Sonnet 5.6

| 来源 | 日期与环境 | 证据类型 | 取用范围与局限 |
|---|---|---|---|
| [Art of Code · 代码和小游戏](https://artofcode.in/blog/sonnet-5-6-vs-opus-5-6) | 12-22，Claude Code CLI 2.1.355 | 短任务对照 | 默认设置，小仓库有隐藏测试。每题仅一至两次 |
| [Ruocco · 六项网页创作](https://ruocco.it/news/claude-opus-5-6-vs-sonnet-5-6-six-jobs-real-bill/) | 发布日期未核实，Claude Code Low | 创作对照 | 作者逐一打开页面，区分首次运行和手工修复，视觉偏好主观 |
| [r/ClaudeCode · 长任务与确认](https://www.reddit.com/r/ClaudeCode/comments/1ysvxz1/how_are_you_all_finding_opus_56_big_jump_for_you/) | 日期未明，含 Windows | 多人讨论 | 同一讨论中保留重复询问与交接顺利两种体验 |
| [LINUX DO · 日常科研](https://linux.do/t/topic/3410324) | 12-22，档位未明 | 单例 | 主观代际比较，未用作性能指标 |
| [Claude Code #119987 · 长 PDF](https://github.com/anthropics/claude-code/issues/119987) | 12-23，macOS | 用户问题报告 | 描述了原文、摘要与委派关系，未公开完整会话 |
| [r/claude · 视频协作](https://www.reddit.com/r/claude/comments/1ytpa5r/opus_56_is_gradually_driving_me_crazy/) | 日期未明，长创作任务 | 单例 | 用户报告抽帧、重复错误和约束遗忘，未提供成片供复查 |
| [r/ClaudeAI · Go 项目](https://www.reddit.com/r/ClaudeAI/comments/1yqo4xx/tested_opus_and_sonnet_56_for_a_full_pro_session/) | 日期未明，Sonnet 档位未明，Opus High | 同人试用 | 未明确要求同步 Helm，不能推断所有部署配置都会遗漏 |
| [Gloss · 工单执行边界](https://gloss.run/post/sonnet-5-6-sent-the-invoices-sonnet-5-5-asked-first) | 12-22，Claude Code 2.1.354 | 隔离对照 | 非交互、放行 Bash、测试钩子拦截实际发送，不能外推到交互会话 |
| [r/ClaudeCode · MCP 游戏](https://www.reddit.com/r/ClaudeCode/comments/1yqw8gl/sonnet_56_cost_me_5_to_8x_what_55_did_for_this/) | 日期未明，Medium | 同人对照 | 两个版本各三次开放任务，仅核到原帖，站外长文未能打开 |

## 排除与复核

- 不以榜单摘要、转发、未确认型号的灰度测试或单纯配额投诉判定模型性格。只明确到宿主的抱怨也不能归给某个型号。
- 模型、宿主、工具权限或推理档位变化时，先重做能触发原问题的最小任务。若拿到本库实测结果，另记入[评测与对比](../../docs/evaluations/README.md)，保留原始社区反馈的适用环境。
