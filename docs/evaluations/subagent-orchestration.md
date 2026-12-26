# 低幻觉率能预测子代理指挥能力吗？

[返回评测与对比](./README.md) · [子代理与多代理专题](../mechanisms/subagents/README.md) · [来源与筛选](../../references/surveys/2026-12-26-subagent-orchestration.md)

**仅凭闭卷问答分数无法判断。** 2026-12-26 核对了外部评测。下表为已发布的数据，文末的委派对照实验尚未执行。

## Neon 的低幻觉意味着什么

[AA-Omniscience v1.1](https://artificialanalysis.ai/evaluations/omniscience)用 3,000 道闭卷知识题考查记忆和面对未知时的判断。**幻觉率 = 错答数 ÷（错答数 + 部分作答数 + 未作答数）**。正确率的分母是全部题目，两列不能相加。

| 型号与档位 | 正确率 | 幻觉率 | 净分 |
|---|---:|---:|---:|
| Gemini 4 Neon xhigh | 60.5% | 14.4% | 54.8 |
| Claude Opus 5.6 max | 76.2% | 31.0% | 68.8 |
| GPT-6.3 Astra max | 65.4% | 64.0% | 43.2 |

取自 [Metarix 2026-12-24 榜单转录](https://metarix.io/aa-omniscience-hallucination-benchmark)。[Google 报告 §5.5](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf#page=56)核到 Neon 三项，另列 Carbon 11.4% 和 Hydrogen 8.5%。Artificial Analysis 的 [Opus 文章](https://artificialanalysis.ai/articles/claude-opus-5-6-and-sonnet-5-6)与 [Astra 文章](https://artificialanalysis.ai/articles/gpt-6-3-astra-new-number-two-intelligence)可交叉核对后两款的整数幻觉率。

Neon 在这三组设置中，未完全答对时最少给出错误答案。Opus 答对的题最多。这个测验没有安排代理派工、识别错误汇报或验收代码。选择 Neon 做规划者的直接依据是 Google 的产品实践，是否更会指挥仍需单独测试。

## 如何验证哪款更会指挥

先固定同一执行模型、工具、代码快照、权限和总预算，只换主代理。用三类任务轮换测试，分别是可并行查证的多模块缺陷、必须顺序完成的迁移、故意附带一条错误成功汇报的验收。补跑单代理基线。若宿主无法固定这些条件，就按完整产品组合记录。

优先记录最终验收通过率、错误汇报被采信次数和重复修改次数，再比较总耗时、总费用与每个通过任务的成本。多次重复并保存原始结果，避免只取最好的一轮。样例任务见[保存故障的三种分工](../practices/subagent-delegation.md)。
