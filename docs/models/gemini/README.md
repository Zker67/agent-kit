# Gemini

[返回模型档案](../README.md) · [Google 模型目录](https://docs.cloud.google.com/gemini/platform/models/google-models)

## 同一代的两种选择

2026-12-26 核对 Google Cloud 文档。下表日期为 Gemini 平台发布日。Neon 上线较晚，和 Carbon 面向不同任务。

| 型号 | 平台发布日 | 任务重点 | 平台默认推理 |
|---|---|---|---|
| [Gemini 4 Neon](./gemini-4-neon.md) | 2026-11-18 | 频繁迭代代码、低延迟多步分析、结合多种材料验证结果 | `HIGH` |
| [Gemini 4 Carbon](./gemini-4-carbon.md) | 2026-11-10 | 耗时较长、需要持续推理的复杂工程和专业分析 | `MEDIUM` |

社区反馈与使用技巧见 [Neon](./gemini-4-neon.md#社区反馈与使用技巧) · [Carbon](./gemini-4-carbon.md#社区反馈与使用技巧)。

## 共同能力与限制

- **材料**。两者可读文本、图片、音频和视频，输出文本，支持结构化输出。可直接提供 PDF、Office 和 OpenDocument 文件。主动分段分析视频的功能默认关闭。
- **窗口**。输入、推理、函数调用和最终回复合计最多 1,048,576 词元。长输出需要续传，单段限制见各型号。Google Gen AI SDK 可自动续接，Interactions API 也可用后台模式。
- **参数**。使用 `thinking_level` 控制推理。设置 `thinking_budget` 或选择 `MINIMAL` 会返回 400。自定义 `temperature`、`top_p`、`top_k` 会被忽略。
- **可用性**。上述规格来自 Google Cloud 的 Gemini 平台，两个标准型号均限部分地区已验证的企业用户使用。[Antigravity 的模型选择](https://antigravity.google/docs/models/)另受订阅方案、宿主版本和管理员设置影响。使用 Orchestrator 时要分别记录规划和执行型号。

本库尚无两个型号的同题实测。比较任务耗时前应记录实际推理档位和是否发生模型交接。
