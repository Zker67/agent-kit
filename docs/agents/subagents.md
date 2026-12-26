# Codex、Claude Code 与 Antigravity 的子代理差异

[返回 Agent 档案](./README.md) · [子代理与多代理专题](../mechanisms/subagents/README.md) · [分工示例](../practices/subagent-delegation.md)

2026-12-26 核对官方文档和仓库配置。实际会话是否派工、用了哪个模型，要查看该次运行的子任务或成员记录。

## Codex

[本地 Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) 可由用户明确要求并行委派，也可以由适用的 AGENTS.md 或 Skill 指定。未另配模型和推理档位时，两者随父任务。写在角色说明里的只读要求仍依赖代理遵守，工具权限需要单独核对。

[本库全局规则](../../environments/codex/AGENTS.md#子代理与并行协作)允许在原任务范围内主动委派。[角色示例](../../environments/codex/agents/README.md)中 default 留给主代理按任务选档，explorer 和 worker 固定使用 Astra medium，reviewer 固定使用 Astra high。具体会话以实际加载的角色和档位为准。

## Claude Code

[普通子代理](https://code.claude.com/docs/en/sub-agents)没有父会话历史，内置 Explore 和 Plan 启动时还会跳过 CLAUDE.md。独立审查可以只交原需求、验收标准和实际产物。依赖先前讨论的调查可用 fork，追问已有发现可恢复原子代理继续查。

## Antigravity

先分清三个入口。可选模型随账号、地区、应用版本和管理设置变化。

| Antigravity 入口 | 何时用 | 关键限制 |
|---|---|---|
| [Orchestrator](https://antigravity.google/docs/models/#orchestrator) | 单个会话交接。Neon 默认只读探索、规划和复核，Helium 默认执行，不可用时回落 Hydrogen | 文档也列出 Sonnet 5.5 可执行。两端都选 Neon 时，同档直接运行，不同档会交接，例如 High 规划、Low 执行。接口意外、设计未决或验证失败两次会交回规划者 |
| [Swarm](https://antigravity.google/docs/swarm/) | 预览功能。当前会话协调多个独立成员，通常每 2–4 名执行者配一名验证者 | 默认同模型、共享工作区。跨模型需明确要求且选择器可用。在成员表核对实际型号。并发写入时按文件分工或用隔离工作副本 |
| [自定义子代理](https://antigravity.google/docs/subagents/) | 后台独立调查，完成后回报发起者 | 无父会话历史。定义文件的 model 仅列 inherit、flash、pro，不能从该字段推断任意厂商型号可用 |
