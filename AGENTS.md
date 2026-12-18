# AGENTS.md

本仓库是开源可发布的编码代理资产包。后续 AI 助手进入本仓库时，应先阅读本文件，再阅读 `README.md`。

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
