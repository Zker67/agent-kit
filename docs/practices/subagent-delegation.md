# 同一个保存故障的三种子代理分工

[返回最佳实践](./README.md) · [子代理与多代理专题](../mechanisms/subagents/README.md) · [宿主差异](../agents/subagents.md)

2026-12-26 根据[厂商指南和工程案例](../../references/surveys/2026-12-26-subagent-orchestration.md)改写。下面是供试用的提示，尚未经本库同题验证。要比较效果，见[评测方案](../evaluations/subagent-orchestration.md#如何验证哪款更会指挥)。

## 先看任务如何拆

| 当前难点 | 建议的起点 | 主代理要亲自判断什么 |
|---|---|---|
| 故障跨多个模块，根因不明 | Astra 在 Codex 并行派人复现、追调用链 | 两路证据能否解释同一个失败，什么时候允许动代码 |
| 已有可运行版本，担心作者漏看问题 | Opus 在 Claude Code 派没参与实现的代理独立验收 | 哪些问题能复现，修复有没有改善实际结果 |
| 需要一个模型做计划，另一个执行 | Neon 在 Antigravity 用 Orchestrator | 何时改计划，接口与原假设是否相符 |
| 多个独立模块可以同时做 | Neon 在 Antigravity 用 Swarm，给验证者另选模型 | 文件归属是否冲突，合并后的行为是否满足需求 |

## 同一个案例的三种派法

以下都以“设置页显示保存成功，重启后偶尔恢复旧值”为例。每条可以单独使用，代理的读写权限仍受实际宿主和用户授权约束。

### GPT-6.3 Astra

[Codex 子代理指南](https://learn.chatgpt.com/docs/agent-configuration/subagents)建议从父模型和档位起步，按难度调整。[本库角色示例](../agents/subagents.md#codex)把简单查找留给工具，追踪调用链和配置覆盖时用 medium，复杂根因交由主代理核实。依据见[推理档位的取舍](../../references/surveys/2026-12-26-subagent-orchestration.md#astra-探索档位)。

> 使用两个子代理并行排查，都先不改代码。A 只在隔离环境用测试数据复现，记录操作、保存响应和重启后读值。B 只读追踪从界面到持久化再到启动读取的路径，标出文件、符号和可能覆盖新值的位置。各自交证据、反例和未知项。等两份报告到齐，核对它们能否解释同一次失败，再由一名执行者修复根因，按覆盖缺口补测保存和重启后的行为。最后你复跑原用例，报告实际结果。

如果 A 无法复现，而 B 只有推测，下一步补采能区分假设的读写记录。保留原验收条件，允许改变排查方法。[Astra 提示指南](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices)也建议固定任务和推理设置，逐条验证提示改动。

### Claude Opus 5.6

[Opus 5.6 实战指南](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)在 Use subagents for review 中用新代理看渲染结果，原作者改最差的一处，再盲比新旧版本。下例将这一做法迁移到软件验收。日常先试 medium，能快速核查的独立工作可试 low。按[子代理能看到的内容](../agents/subagents.md#claude-code)补齐必要约束。

> 你先复现、修复并写好对应测试。然后请一名未参与实现的新子代理，只拿原需求、变更差异、运行步骤和验收条件，独立检查重启、连续保存及写入失败三个场景。不要先告诉它你判断的根因。每个问题要给触发步骤、期望值和实际值。把明确限制及出处与推测风险分开。你复核成立项，修复后重跑相关场景。一轮后仍无法验证的项目单列。

[5.6 提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)记录了容易误把其他代理的警告当硬规则而停工的行为。主代理应核对原始规则、工具结果和授权。厂商放宽请示的示例也会削弱部分指令遵守，不宜全局照搬。非编码调研出现过度阅读时，可先缩小每次读取范围，缺证据再展开。

以上示例只需要一名独立审查员。若要带领大型代理团队或连续数天无人值守，Anthropic 在[实战指南的型号对比章节](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)仍优先推荐 Fable 5.2。

### Gemini 4 Neon

先查 [Antigravity 的三个入口](../agents/subagents.md#antigravity)。

**串行修复**。在 Orchestrator 中选 Neon 规划，先让它定义保存成功的必要条件、失败处理和验收步骤。执行者落地并回传实际读写结果。若发现保存接口只确认入队、尚未落盘，立即交回 Neon 决定如何修订计划。

**并行排查**。在选择 Neon 的会话中使用以下提示。

> /swarm 排查设置保存后重启丢失。一个成员只查保存和持久化，一个只查启动加载与默认值覆盖。每人提交可复现证据和未证实假设，暂不改文件。你核对接口约定后只指定一人修复。另选一个可用的不同模型做验证者，报告实际型号，检查差异、是否弱化测试，独立复跑保存和重启。若没有异模型可选，说明限制，保留独立验证。

若另有能接通三家的宿主，可以试 Neon 写验收条件、Astra 修复、Opus 独立复核。先固定需求和允许改动的范围，验收者直接看原始证据。尚未验证三者在同一账号可用，也没有同题证据证明这个组合最优。
