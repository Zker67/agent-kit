# GPT-6.3 Astra

[返回 GPT 选型与版本沿革](./README.md) · [社区反馈与使用技巧](#社区反馈与使用技巧)

## 官方说明

**适合需要连续验证的复杂工作。** 例如从多个服务追踪一个故障、修复后跑回归，或按设计稿实现页面并对照截图调整细节。OpenAI 也将它用于研究分析，例如拿原始数据检查报告的假设。

模型 ID 为 `gpt-6.3-astra`。2026-12-26 核对 [OpenAI 模型页](https://developers.openai.com/api/docs/models/gpt-6.3-astra)、[使用与迁移指南](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md)和 [Codex 选型说明](https://learn.chatgpt.com/docs/models?surface=cli)。项目同题评测待补充。

### 6.3 带来的变化

- **持续推理**适合需要尝试多条路线的工作。Responses API 可跨多次工具调用持续推进单个目标，官方给出的上限为 24 小时。使用时省略固定推理档位。
- **音频可以直接输入**，可分析语调变化和背景声。检查录屏则通过视频理解工具分段查看，能针对疑点调整取帧频率。模型输出为文本。
- **迁移时检查旧参数**。API 支持 Fast，移除旧请求中的 Pro 模式和 Ultrafast 服务档位。固定推理可选 `low`、`medium`、`high`、`xhigh`、`max`。

## 同一型号在不同入口的限制

| 入口 | 上下文与推理 | 依据 |
|---|---|---|
| OpenAI API | 总窗口 1,050,000 词元，最大输入 922,000，最大输出 128,000。输入超过 272,000 时整次请求按长上下文计费 | 官方模型页 |
| Codex | 默认窗口 272,000 词元，可配置至 872,000。Ultra 用子代理并行处理，Persistent 用于多阶段持续工作 | 官方选型说明 |
| 本机旧目录 | 默认 `low`，还列出 `medium`、`high`、`xhigh`、`max`、`ultra`、`persistent` | 2026-12-14，`codex-cli 0.177.3` 的 `codex debug models` |
| 仓库示例 | [Codex](../../../environments/codex/config.example.toml) 日常 `medium`、计划 `high`，窗口沿用宿主默认值。[Pi](../../../environments/pi/models.example.json) 只声明文本和图片输入，映射常规档位 | 本库配置，服务商实际支持范围需单独确认 |

## 怎样交代任务

给出要交付的文件、必须保留的约束和能判断成败的检查。允许在检查失败后更换实现方法，替换交付目标前先确认。按[官方提示指南](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices)，先用现有提示跑同一批任务，再逐条删减泛化的格式和风格要求，保留项目依赖的输出约定。

多模块排查可参考[两个子代理并行取证、一人修复](../../practices/subagent-delegation.md#gpt-63-astra)。角色档位见 [Codex 委派设置](../../agents/subagents.md#codex)，实际委派遵循[宿主规则](../../../environments/codex/AGENTS.md)与授权。

## 社区反馈与使用技巧

2026-12-26 整理。下列体验来自社区，技巧和示例由本库提炼，尚未在本项目复现。[查看样本与筛选依据](../../../references/surveys/2026-12-26-model-community.md)

**工作风格 · 愿意追查细节，也容易顺手扩大改动。** [Pigsty 维护者](https://blog.vonng.com/en/ai/astra-63-shock/)用 Codex 在发布前找到了前几轮漏掉的边界问题。[一名 Persistent 用户](https://www.reddit.com/r/codex/comments/1yrpumc/astra_63_on_persistent_mode/)喜欢它主动补完相邻步骤，[另一名大型项目用户](https://www.reddit.com/r/codex/comments/1yo79ge/astra_63_is_making_me_spend_more_time_reviewing/)却发现它为迁就实现改动既有约定，审查负担反而增加。

**短板与易错点**

- **反复修补同一个假设。** [OpenAI 开发者社区的软件项目记录](https://community.openai.com/t/gpt-6-3-astra-on-a-real-software-project/1431006)中，审核逻辑经历五轮修改，校验和断言越来越多，原始故障仍在。发帖人后来调整架构才解决。
- **测试通过与实际使用有落差。** 同帖另一位 Windows 开发者用 Astra High 得到测试全绿的报告，打开菜单却没有选项，另一次重启后播放也失败了。[一位 Codex 用户](https://www.reddit.com/r/codex/comments/1yk8a6j/astra_63_still_needs_an_agentsmd_to_stop/)还遇到吞掉异常的空捕获和多余的兼容代码。

**使用技巧**。维护旧项目时先给一条真实失败路径，说明哪些输入已经验证、哪些接口要保持兼容。连续修复未奏效时，先让它找能推翻当前判断的证据。验收要写到用户能观察的状态。

> 先复现菜单为空。只修这条链路，其他发现单列。打开菜单、选中一项、重启后检查选择是否保留。分别列出真正操作过的步骤、模拟测试和未验证项。
