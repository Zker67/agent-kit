# 评测与对比

[返回 AI 知识总索引](../README.md)

## 模型对比

| 材料 | 可查内容 | 状态 |
|---|---|---|
| [Codex / GPT 系列档案](../models/codex-gpt-family/README.md) | 型号参数、核对日期与评测边界 | 各型号分别记录 |
| [Codex / GPT 评测方案](../../plans/2026-08-25-codex-gpt-family-hardening/03-codex-gpt-eval.md) | 任务样本、比较指标与验收条件 | 方案，跨型号重复评测结果待补充 |
| [Codex 对照配置](../../environments/codex/profiles/README.md) | 模型与推理档位的配置示例 | 测试准备材料 |

## Skill 行为验证

[2026-12-12 试跑报告](../../plans/2026-09-16-repo-hardening/09-implementation-report.md#阶段四补齐-skill-evals)记录了当时 6 个 Skill 的 28 条用例、结果和偏差。每条只跑了一次，覆盖 Skill 加载后的行为，未验证自动触发准确率。

当前用例的执行方式见[仓库验证规则](../../AGENTS.md#验证)。
