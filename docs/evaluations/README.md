# 评测与对比

[返回 AI 知识总索引](../README.md)

## 模型对比

[按任务查型号](../models/README.md)可查看厂商定位和试用建议。本库跨厂商同题实测待补充。记录结果时注明完整型号、日期、宿主、推理档位、工具与样本。若规划与执行使用不同模型，分别列出。耗时、单次任务成本和验收通过率分列，保留原始证据。

| 材料 | 可查内容 | 状态 |
|---|---|---|
| [幻觉率与子代理指挥能力](./subagent-orchestration.md) | Neon、Opus 5.6 与 Astra 6.3 的闭卷表现，如何单独评估委派效果 | AA-Omniscience v1.1 外部成绩，委派对照尚未执行 |
| [GPT 系列档案](../models/gpt/README.md) | 型号参数、核对日期与评测边界 | 各型号分别记录 |
| [Codex / GPT 评测方案](../../plans/2026-08-25-codex-gpt-family-hardening/03-codex-gpt-eval.md) | 任务样本、比较指标与验收条件 | 方案，跨型号重复评测结果待补充 |
| [Codex 对照配置](../../environments/codex/profiles/README.md) | 模型与推理档位的配置示例 | 测试准备材料 |

## Skill 行为验证

[重构试跑](./pro-refactor.md)记录了日常修复、局部整理、深度治理、按需阅读与阶段授权。2026-12-27 的[性能检查与实测对照](./pro-refactor.md#性能检查与实测对照)补充了普通重构的请求次数、深度优化的耗时与资源代价，以及缺少基线时的判断。

[2026-12-12 试跑报告](../../plans/2026-09-16-repo-hardening/09-implementation-report.md#阶段四补齐-skill-evals)记录了当时 6 个 Skill 的 28 条用例、结果和偏差。每条只跑了一次，覆盖 Skill 加载后的行为，未验证自动触发准确率。

当前用例的执行方式见[仓库验证规则](../../AGENTS.md#验证)。
