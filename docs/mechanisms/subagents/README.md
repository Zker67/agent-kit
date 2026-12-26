# 子代理与多代理

[返回工作机制](../README.md)

**一个模型把计划交给另一个模型执行，和主代理把工作分给多个子代理，是两种不同的协作方式。** 判断一次任务怎样运行，先看谁保留上下文、谁能同时动手、谁对最终结果负责。

## 按问题查阅

| 想解决的问题 | 去哪里看 | 证据范围 |
|---|---|---|
| Codex、Claude Code 和 Antigravity 怎么分派，能否跨模型？ | [宿主差异](../../agents/subagents.md) | 官方文档与配置示例 |
| 该让谁复现、谁修、谁验收？ | [GPT-6.3 Astra](../../practices/subagent-delegation.md#gpt-63-astra) · [Claude Opus 5.6](../../practices/subagent-delegation.md#claude-opus-56) · [Gemini 4 Neon](../../practices/subagent-delegation.md#gemini-4-neon) | 根据厂商案例改写，本库待验证 |
| Neon 幻觉率较低，能说明它更会带队吗？ | [三款闭卷成绩和委派实验设计](../../evaluations/subagent-orchestration.md) | 外部评测已发布，委派对照未执行 |
| 哪些榜单和案例可以借鉴？ | [来源与取舍](../../../references/surveys/2026-12-26-subagent-orchestration.md) | 2026-12-26 查阅 |

## 一次任务如何流转

| 协作方式 | 工作如何进行 | 适用场景 |
|---|---|---|
| 模型交接 | 规划者交出下一步，执行者完成后交回结果或阻塞原因。一个会话里可以先后用多个模型 | 实现需要依次通过几个检查点 |
| 独立委派 | 主代理把目标和材料交给一个子代理，子代理在自己的上下文工作，最后回传结论 | 处理大量日志，或让未参与实现的人独立验收 |
| 并行协作 | 协调者划分可同时进行的工作，成员各自取证或实现，再由协调者和验证者检查整体结果 | 多模块排查、互不冲突的改动 |

**何时值得拆？** 如果两个人拿到同一份需求就可以分别开工，最后各交一份能单独检查的结果，适合并行。如果每一步都要依赖上一步的判断，或多人反复写同一份状态，通常由一个代理连续做完更简单。[Google Research 的 180 组配置实验](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/)展示了这种差异，未测试上述三款新型号。

**怎样避免信息丢失？** 子代理可以把大量日志留在自己的上下文，只回报结论、原始证据位置和未确认项。主代理应能回到原件验证关键判断。上下文彼此独立时，文件仍可能共享，写入前要明确每人负责的文件。[Anthropic 的生产复盘](https://www.anthropic.com/research/multi-agent-research-system)解释了如何在派工时写清目标、来源、边界和回传格式。

配置入口见 [Codex 子代理角色示例](../../../environments/codex/agents/README.md) · [Pi 配置指南](../../../environments/pi/README.md#模型与努力程度)。
