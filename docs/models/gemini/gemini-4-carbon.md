# Gemini 4 Carbon

[返回 Gemini 系列与共同限制](./README.md) · [对照 Neon](./gemini-4-neon.md) · [社区反馈与使用技巧](#社区反馈与使用技巧)

## 官方说明

**适合需要长时间梳理依赖、权衡方案和复查证据的工作。** Google 将 Carbon 用于复杂工程和跨领域专业分析。若任务以频繁的小步修改为主，可同时评估 Neon 的响应时间。

| 项目 | Google Cloud · Gemini 平台 |
|---|---|
| 标准模型 ID | `gemini-4-carbon` |
| 推理档位 | `LOW`、`MEDIUM`（默认）、`HIGH`，无 Neon 的 `XHIGH` |
| 单段前台输出 | 流式最多 65,536 词元，非流式最多 32,768 词元，受剩余窗口限制 |
| 长输出 | Interactions API 和 GenerateContent 可分段续接。自管续传时需核对 `v1beta1` 支持 |

### 任务示例

给它一组跨服务接口、消费方清单和兼容性测试，让它标出变更影响、分阶段迁移顺序和每步的回退条件。验收时用真实调用点复查是否遗漏消费方。这是建议的试用任务，尚未在本库跑过。

[Antigravity](https://antigravity.google/docs/models/) 可直接选择 Carbon。使用 Orchestrator 时，官方列出 Carbon 可承担规划和复核，执行列表未列 Carbon。记录评测时要标明实际执行代码修改的型号。

2026-12-26 核对 [Google 模型规格](https://docs.cloud.google.com/gemini/platform/models/gemini/4-carbon)、[开发指南](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-carbon)和 [Neon 指南的选型说明](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-neon)。

## 社区反馈与使用技巧

2026-12-26 整理。下列体验来自社区，技巧和示例由本库提炼，尚未在本项目复现。[查看样本与筛选依据](../../../references/surveys/2026-12-26-model-community.md)

**工作风格 · 更愿意花时间复查复杂问题。** [V2EX 用户](https://origin.v2ex.com/t/1262049)提到它能在其他方案卡住后找到突破口，也有人觉得它的解释难读。[Gemini 编程讨论](https://www.reddit.com/r/GeminiAI/comments/1ycxe87/carbon_4_vs_neon_4_coding/)中有人让 Carbon 复查多轮修改、把实现交给其他模型，也有人认为日常用 Neon 更顺手。

**短板与易错点**

- **小任务也可能耗尽输出预算。** [Evalday 的正则题记录](https://www.evalday.com/tests/carbon-reasoning-budget-coding-test/)中，OpenRouter 的 Medium 档在 16,000 词元上限下没有交出可用代码。同一上限改用 Low，或保留 Medium 并提高上限，都通过了 13 项检查。每种设置仅一次，不能据此断定低档普遍更好。
- **说要调用工具，界面却没反应。** [Antigravity VS Code 扩展 1.14.0 的报告](https://discuss.ai.google.dev/t/bug-gemini-4-carbon-systematic-dropped-tool-calls-and-empty-chat-text-before-ask-question-in-plan-mode/217107)中，Carbon High 在长上下文里写完多段说明后，有几次没有发出提问调用。单独发起调用时成功。该现象限于报告中的扩展和会话。
- **分析深也会出错。** [CAD 对照](https://techdrawai.com/blog/gemini-cad)里它能直接写对螺纹，也曾把手柄弯向相反方向。几何朝向仍需检查。

**使用技巧**。先让它提交能区分几种解释的最小实验。遇到空回复先查停止原因和输出预算。需要工具确认时检查调用记录，必要时把说明和操作分成两轮。

> 先列出两种可能原因，每种给一个能否定它的检查。执行成本最低的那项，附结果和仍未排除的原因。先保持现有接口。
