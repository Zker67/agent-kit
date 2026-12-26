# AGENTS.md

本仓库是可公开发布的 AI Agent 知识库与实践工具集。后续 AI 助手进入本仓库时，应先阅读本文件，再阅读 `README.md`。

## 作用域

- 本文件约束本仓库维护；`environments/` 内的宿主规则和 `skills/pro-newproj/assets/base-project/` 内的规则是分发资产，只有显式安装或用于新项目后才在对应目标生效。
- 本仓库 `README.md` 是可维护的用户入口，不是父工作区的自动台账。

## 协作规则

- 配置 Claude Code 环境时，按 [Claude Code 可选自动化](./environments/claude-code/automations/README.md) 介绍任务、时间与写入范围，核对已有任务后仅安装或更新用户选定的项。
- 配置 Codex 环境时，主动列出 [可选自动化](./environments/codex/automations/README.md) 的用途、时间和写入范围。仅对用户选定的任务执行安装或更新，先核对本机是否已有同类任务。

- 默认使用简体中文沟通；代码标识符、命令和工具名保持英文。
- 保持 diff 聚焦，不做无关重构或格式化。
- `skills/` 只放可公开分发的自研 skill，不放 vendored、external、lockfile 或管理器状态。
- skill 目录内，按需读取的参考文档放 `references/`，生成产物时要用的模板等文件放 `assets/`。
- 当 AI 助手受用户委托安装本仓库的 `skills/` 或配置宿主环境时，即使用户未主动提及，完成后也必须对照 `README.md` 的「外部工具」清单主动汇报未随本仓库安装的推荐外部能力与外部 Skill（`context7`、`fast-context`、`smart-search`、`modern-web-guidance` 等），附源头仓库并询问是否继续补齐，不得静默跳过。
- `environments/` 按 coding agent 宿主保存配置指南和公开资产；其中的全局 instructions 不与 `skills/pro-newproj/assets/base-project/.agents/rules/` 混用。
- 全局 instructions 中随操作系统变化的规则（shell、路径、包管理）只写在 `environments/<host>/platform/macos.md` 与 `windows.md`，本体在对应位置只留独占一行的 `{{PLATFORM}}`；不在本体中同时写多个平台的规则。
- `skills/pro-newproj/assets/base-project/` 是新项目文档骨架的唯一事实源，必须保持通用，不绑定任何个人机器、组织流程或特定部署平台。
- 修改文档后检查链接、数量和路径是否一致。

## 知识库维护

- **按需查阅。** 从 [AI 知识总索引](./docs/README.md) 进入分类、专题和具体条目，只读与问题有关的分支。查某个型号先看模型档案，查跨型号结论先看评测记录。
- **逐层登记。** `docs/` 每个目录以 `README.md` 为入口，列出直属子目录的索引和本层条目，注明范围与收录状态。子页提供返回上级索引的链接。根 README 保留总入口和分类概览，不复制完整目录。
- **沿用原始资料。** 型号特性归模型档案，宿主差异归 Agent 档案，原理归工作机制，适用条件和限制归能力边界，测试过程与结果归评测，可复用做法归实践。同一事实只维护一份，其他入口用相对链接引用。配置、Skill 和计划分别保留在 `environments/`、`skills/` 和 `plans/`。
- **缺资料只占位。** 对尚待用户提供的机制等专题，只保留标题、导航和“待补充”标记，可链接已有资料。收到资料或用户明确要求调研后再写正文。不要凭名称、配置示例或其他型号的表现推断结论。
- **标明证据和范围。** 区分官方说明、源码或配置、运行时核对、实测和个人观察。注明来源、适用型号或宿主版本、日期与复核条件，缺项标明未知。评测方案、单次结果和可复现结论分开记录。公开前去除凭据和个人数据。
- **同步检查。** 新增、移动、改名、删除或补全条目时，从直接父目录逐层核对到仓库首页，更新受影响的链接、摘要、数量和状态。检查旧引用、未登记文件和返回路径，确认可从首页逐层到达，再运行下方验证脚本。

## 验证

开源前至少运行：

```bash
git status --short
find . -maxdepth 4 -type f | sort
grep -RInE 'secret|token|password|api[_-]?key|sk-|AKIA|PRIVATE|C:\\|D:\\|IndieArk|github.com/indieark|192\.168|\.env|私有|内部|客户|公司|GHCR|PROJECTS.md|端口|奇数|偶数|20001|Steam_UI' .
```

若扫描命中安全说明类文本，需要逐条判断是否为真实敏感内容。

上述检查连同数量对账、链接、frontmatter 与平台装配校验已收敛为一个脚本，等价于运行：

```bash
bash scripts/verify.sh
```

`verify.sh` 只校验 `evals.json` 的结构，不运行用例。改动某个 skill 的行为后，按它的 `skills/<name>/evals/evals.json` 试跑一遍：让一个没看过 `expected_output` 的 agent 在临时目录里搭出用例场景，按 `prompt` 和仓库中的 `SKILL.md` 实际执行，再对照 `expected_output` 判断；与预期不符的先记录，分清是 skill 写得不清楚还是用例本身不合理，再决定改哪一边。

敏感扫描的预期噪声登记在 `scripts/verify-allowlist.txt`。文案变动导致条目失效时，用 `bash scripts/verify.sh --update-allowlist` 重新生成，并逐条人工确认新增项不含真实敏感内容后再提交。CI 在 push 与 pull request 上执行同一脚本。
