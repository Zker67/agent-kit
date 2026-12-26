# Claude Opus 5.6

[返回 Claude 系列与共同规格](./README.md) · [对照 Sonnet 5.6](./claude-sonnet-5-6.md) · [社区反馈与使用技巧](#社区反馈与使用技巧)

## 官方说明

**适合长时间自主编码、大规模重构和视觉密集型工作。** Claude API 型号为 `claude-opus-5-6`。Anthropic 报告，相比 Opus 5.5，它会更深入地阅读来源、复查工作，视觉和空间判断也有改善，可用于排查前端布局、解读密集图表和构建模拟。

### 用法与边界

- **工程任务**可给出跨模块约束、必须保留的行为和验收命令。例如做大型重构时，用改动前后的相同测试验证接口兼容性。此例尚未在本库实测。
- **调研任务**可能出现过度阅读。若成本偏高，先明确待回答的问题和足以结束检索的证据，再检查是否仍能覆盖关键来源。
- **长回合**可从默认 `medium` 起测。官方 API 指南建议长时编码使用流式响应，并为思考与正文留足输出预算。Claude Code 自行构建请求，直接调用 API 的调参建议适用范围有限。
- **接入条件**需核对数据保留设置。Anthropic 要求 30 天数据保留，符合零保留资格的组织例外。请求不符合 Claude API 要求可能返回 400。

2026-12-26 核对 [模型规格与接入条件](https://platform.claude.com/docs/en/models/opus-5-6/overview)、[提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)和[发布说明](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)。

交付首版后，可让未参与实现的代理独立验收。参见[分工示例](../../practices/subagent-delegation.md#claude-opus-56)与 [Claude Code 的上下文规则](../../agents/subagents.md#claude-code)。

## 社区反馈与使用技巧

2026-12-26 整理。下列体验来自社区，技巧和示例由本库提炼，尚未在本项目复现。[查看样本与筛选依据](../../../references/surveys/2026-12-26-model-community.md)

**工作风格 · 会主动补细节，遇到边界又可能反复确认。** [短任务对照](https://artofcode.in/blog/sonnet-5-6-vs-opus-5-6)里，Opus 给小游戏补了操作说明和失败反馈。[Claude Code 用户](https://www.reddit.com/r/ClaudeCode/comments/1ysvxz1/how_are_you_all_finding_opus_56_big_jump_for_you/)有人赞赏它维持长任务交接，也有人在已说明情况后仍被反复询问。[一位日常科研用户](https://linux.do/t/topic/3410324)则觉得相比早期使用的 5.5，提升有限。

**短板与易错点**

- **长任务中用摘要代替原件。** [macOS 上的 Claude Code 问题报告](https://github.com/anthropics/claude-code/issues/119987)称，处理长 PDF 时它漏解符号，又让后续代理沿用先前摘要。回查原文才发现缺项。作者未公开会话全文。
- **自行发挥可能盖过原约束。** [视频项目用户](https://www.reddit.com/r/claude/comments/1ytpa5r/opus_56_is_gradually_driving_me_crazy/)报告，已否决的处理方式又出现，还遇到仅抽帧却声称完整看过的情况。[另一组低档位网页创作测试](https://ruocco.it/news/claude-opus-5-6-vs-sonnet-5-6-six-jobs-real-bill/)中，体素场景有可用按钮，画面却全黑，作者修正着色计算后才正常显示。

**使用技巧**。拆开写“允许自行完善的部分”和“已经定稿的部分”。长文先验一节，要求能定位到原页。多媒体交付分开记录抽样范围、完整播放和实际渲染结果。

> 保留已定稿的镜头顺序，只调整转场。先给出涉及的时间段，再逐段核对成片。写明哪些片段连续看过、哪些仅抽帧，未覆盖的部分单列。
