# Gemini 4 Neon

[返回 Gemini 系列与共同限制](./README.md) · [对照 Carbon](./gemini-4-carbon.md) · [社区反馈与使用技巧](#社区反馈与使用技巧)

## 官方说明

**适合频繁迭代、又需要多步推理的任务。** Google 将 Neon 定位于兼顾延迟和推理深度的生产环境，覆盖复杂编码、分析与多模态理解。它可以先规划、再核验执行结果，也能直接承担具体实现。

| 项目 | Google Cloud · Gemini 平台 |
|---|---|
| 标准模型 ID | `gemini-4-neon` |
| 推理档位 | `LOW`、`MEDIUM`、`HIGH`（默认）、`XHIGH` |
| 单段前台输出 | 流式和非流式均最多 65,536 词元，受剩余窗口限制 |
| 工具工作流 | 函数返回值可以带 Office 或 OpenDocument 文件。Interactions API 可将规划结果交给其他型号继续处理 |

### 任务示例

给它一段界面录屏、预期行为表和相关组件代码，让它按时间点列出差异，定位触发条件，再为修复补一条回归测试。验收时逐项核对原录屏和测试结果。这是建议的试用任务，尚未在本库跑过。

Neon 可以负责规划或执行。参见 [Antigravity 的交接条件](../../agents/subagents.md#antigravity)和[跨模型分工示例](../../practices/subagent-delegation.md#gemini-4-neon)。闭卷问答中的低幻觉率能说明什么，见[评测与局限](../../evaluations/subagent-orchestration.md)。

2026-12-26 核对 [Google 模型规格](https://docs.cloud.google.com/gemini/platform/models/gemini/4-neon)和[开发指南](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-neon)。

## 社区反馈与使用技巧

2026-12-26 整理。下列体验来自社区，技巧和示例由本库提炼，尚未在本项目复现。[查看样本与筛选依据](../../../references/surveys/2026-12-26-model-community.md)

**工作风格 · 沟通直接，适合按明确步骤迭代。** [V2EX 的使用讨论](https://origin.v2ex.com/t/1262049)和[日语开发者的 Copilot 体验](https://www.reddit.com/r/GithubCopilot/comments/1yor5xq/gemini_4_carbon_vs_gemini_4_neon_which_do_you/)都提到沟通顺畅，后者喜欢用它对照界面做修改。[Gemini 用户的对比](https://www.reddit.com/r/GeminiAI/comments/1ycxe87/carbon_4_vs_neon_4_coding/)里，有人偏爱 Neon 直接实现，也有人在多轮修改后靠 Carbon 复查才发现新引入的缺陷。

**速度有分歧。** [一位切换到 Neon 的开发者](https://www.reddit.com/r/ClaudeCode/comments/1yn1p4r/has_anyone_else_been_surprised_by_gemini_4_neon/)感觉同类任务完成得更快。[另一位 Antigravity 用户](https://dev.to/myura/i-switched-to-gemini-4-neon-then-went-back-to-claude-code-1pc9)反映，遇到复杂问题时会等几分钟才看到整段答案，中途很难纠偏。评估时可分别记下首次看到有效进展和真正交付的时间。

**短板与易错点**

- **把看过界面当成试过交互。** [Antigravity 2.41.1 的一份问题报告](https://discuss.ai.google.dev/t/ultra-20x-v2-41-1-100-session-failure-5-5-today-10-10-in-48h-rule-breakdown-context-forgetting-on-gemini-4-neon-carbon/214739)记录了 Neon XHigh 没有实际悬停就宣布提示框通过，另一次从错误环境开始工作。这些会话来自同一名用户，无法分离宿主和模型的影响。
- **缺少反馈时会漏掉精确条件。** [一组 CAD 对照](https://techdrawai.com/blog/gemini-cad)里，Neon 两次直接生成脚本都没做对 M8 螺纹。允许执行、测量、渲染和修改后，Neon 与 Carbon 均通过这组零件检查。该结果限于这套任务。

**使用技巧**。把关键状态和可运行的检查一起交给它。每轮修改都复查上轮已经通过的状态，尤其是悬停、切换、缩放和重新打开。若切过模型，记录实际执行者。

> 先确认预览地址和窗口尺寸。分别测试鼠标进入、移出、再次进入。每步写出观察到的变化，附对应截图。无法触发的状态标为未测。
