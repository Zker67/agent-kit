# GPT

[返回模型档案](../README.md) · [历史档案](./history.md) · [评测与对比](../../evaluations/README.md)

## 按任务选择

2026-12-26 根据 [OpenAI 模型选择指南](https://learn.chatgpt.com/docs/models?surface=cli)核对。Astra、Sol、Terra、Luna 是不同产品线，各自更新版本。查具体能力时请认准完整型号。

| 任务 | 型号 | 可以交给它的工作 |
|---|---|---|
| 复杂工程与研究 | [GPT-6.3 Astra](./gpt-6.3-astra.md) | 跨服务定位问题、实现修复并验证，或对照设计稿还原界面 |
| 日常编码与写作 | [GPT-6.2 Sol](./gpt-6.2-sol.md) | 修改局部代码、起草报告、把多份笔记整理成计划 |
| 视觉理解与应用操作 | [GPT-6.1 Terra](./gpt-6.1-terra.md) | 解读截图和图表，在支持的应用中处理信息 |
| 大批量重复任务 | [GPT-6 Luna](./gpt-6-luna.md) | 按明确标准提取、分类、摘要或转换格式 |

[GPT-6.3 Astra 社区反馈](./gpt-6.3-astra.md#社区反馈与使用技巧)涵盖长任务、改动范围和实际验收。

## Astra 版本沿革

| 版本 | 时间依据 | 如何查阅 |
|---|---|---|
| [GPT-6.3 Astra](./gpt-6.3-astra.md) | 2026-12-11 进入 OpenAI API | 新增持续推理、原生音频理解和视频分析工具 |
| [GPT-6.2 Astra](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#migrating-from-gpt-62-astra) | 2026-11-17 进入 OpenAI API | 仅列迁移节点，切换到 6.3 时检查 Pro 和 Ultrafast 设置 |
| [GPT-6 Astra](./gpt-6-astra.md) | 2026-11-18 留有本机目录记录，发布日期未核对 | 旧配置复查 |

前两项日期来自 [OpenAI 发布记录](https://help.openai.com/en/articles/9624314-model-release-notes)。其他产品线的早期型号见[历史档案](./history.md)。

## 仓库配置与验证

[Codex](../../../environments/codex/config.example.toml) 和 [Pi](../../../environments/pi/settings.example.json) 的示例选用 GPT-6.3 Astra。[对照配置](../../../environments/codex/profiles/)用同一推理档位比较 Astra 和 Sol。先确认会话实际加载的型号与工具，再检查相同任务的最终文件和回复，关注遗漏约束、混入过程说明和重新引入已否决方案等问题。
