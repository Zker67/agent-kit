# Codex 环境配置

本目录提供 Codex / ChatGPT coding agent 的公开配置基线。`AGENTS.md` 负责长期协作规则；模型、推理强度、权限、工具和子代理由 Codex 配置文件负责。

## 目录内容

| 文件 | 用途 | 安装位置 |
|---|---|---|
| [`AGENTS.md`](./AGENTS.md) | 用户级全局协作规则 | `~/.codex/AGENTS.md` |
| [`platform/`](./platform/) | `AGENTS.md` 中 `{{PLATFORM}}` 的 macOS / Windows 片段 | 由安装脚本按平台填入 |
| [`config.example.toml`](./config.example.toml) | 主任务与计划模式的推理配置 | 参考后合并到 `~/.codex/config.toml` |
| [`agents/default.example.toml`](./agents/default.example.toml) | 通用子代理示例，其他角色见 [agents](./agents/) | 参考后写入 `~/.codex/agents/<role>.toml` |
| [`profiles/`](./profiles/) | 可选的模型和推理配置 | 参考后按 Codex profile 机制合并 |
| [`automations/`](./automations/) | 可选定时任务，默认关闭 | 按清单逐项配置到本机 Codex |

配置环境时，先向用户展示[自动化清单](./automations/README.md)，说明执行时间及会修改的内容。仅安装用户选定的任务。全局规则和 Skill 安装脚本均不会创建或更新自动化。

## 安装全局 instructions

macOS / Git Bash：

```bash
bash scripts/install-prompt.sh codex
```

PowerShell：

```powershell
.\scripts\install-prompt.ps1 codex
```

脚本按当前平台把 [`platform/`](./platform/) 中对应的片段填入 `{{PLATFORM}}`，目标文件已存在且内容不同时先自动备份；`--dry-run` / `-DryRun` 只预览。手动安装方式见 [平台片段](../README.md#平台片段)。

## 配置分工

- `AGENTS.md`：协作偏好、授权、独立判断、任务完成、风险验证、界面取舍和工具路由。
- `config.toml`：主模型、推理强度、权限、sandbox、MCP 和宿主功能。
- `agents/*.toml`：子代理角色、模型和推理强度。
- `profiles/*.toml`：可选模型和推理参数，交付规则统一放在 `AGENTS.md`。
- 项目根 `AGENTS.md`：项目技术栈、测试命令、目录边界和部署约束。
- `skills/`：重复工作流、脚本、模板和专门能力。

## 模型与推理档位

[主配置示例](./config.example.toml) 使用 [GPT-6.3 Astra](../../docs/models/gpt/gpt-6.3-astra.md)，日常任务用 `medium`，计划模式用 `high`。简单查找直接用工具，复杂排查可用 `high`。上下文窗口和自动压缩沿用宿主配置。

[全局规则](./AGENTS.md#子代理与并行协作)允许在原任务范围内主动委派，无需单独询问。[子代理示例](./agents/README.md)中 default 由主代理按任务选择推理强度，explorer 和 worker 固定使用 Astra `medium`，reviewer 固定使用 Astra `high`。安装前核对模型选择器或 `codex debug models`，按需使用 [GPT-6.2 Sol 对照配置](./profiles/gpt-6.2-sol-output-hygiene.example.toml)。

## Skills 与工具

从仓库根目录安装 skills：

```bash
./scripts/install-skills.sh "$HOME/.codex/skills"
```

```powershell
.\scripts\install-skills.ps1 -Target "$HOME\.codex\skills"
```

Codex 专用 skill 配置参考见 [`skills/README.md`](./skills/README.md)；模型特性记录见 [`../../docs/models/`](../../docs/models/)。

按需在 Codex 中配置以下能力：

- 文档检索使用 Context7。
- 语义代码搜索使用 `mcp__fast_context__fast_context_search`。
- 联网检索优先使用当前会话的原生工具，按需用 [Smart Search](https://github.com/konbakuyomu/smartsearch) 补充或兜底。
- 本地网页验证与登录后查看按 [pro-browser](../../skills/pro-browser/SKILL.md) 选路，默认用 Ego。用户明确指定时才用 Codex 内置 Browser 或通过 Chrome 扩展连接的浏览器。
- 独立 TOML 定义的 subagent 角色。

公开配置不包含 server URL、token、个人 provider 或本机路径。把这些内容留在自己的 `config.toml`、环境变量或密钥管理方案中。

### 联网检索

按当前会话实际提供的能力选择工具。原生搜索和网页读取可以分别使用，已知 URL 直接打开，长文档可用页内查找定位原文。原生结果足够时，无需加载 `smart-search-cli` 或运行 `doctor`。

| 场景 | 做法 |
|---|---|
| 原生搜索不可用、缺少一手来源或需要交叉核验 | 用 `exa-search` 补充来源，再打开原文核对。 |
| 无法打开指定 URL、正文缺失或版本存疑 | 用 `fetch` 补读，对照目标段落、日期或版本。请求成功仍可能拿到过期或不完整的内容。 |
| 深度调研或多源综合 | 可用 `research` 补充，核查关键原文并说明仍未解决的分歧。 |

[Codex 全局规则](./AGENTS.md#工具与-skill) 明确允许混用原生工具和 CLI。即使外部 Skill 要求 `doctor` 成功后只用 CLI，也继续按 Codex 规则选路。无需修改其他宿主共用的 Skill。若两条路线都无法取得所需证据，说明未核实的部分。

## 验证

PowerShell：

```powershell
Test-Path "$HOME\.codex\AGENTS.md"
Test-Path "$HOME\.codex\skills\pro-summary\SKILL.md"
```

还应在 Codex 中检查实际模型、权限、MCP 和子代理是否被当前会话加载；不要只凭文件存在判断运行时已经生效。

安装后新开 Codex 会话，检查工具调用记录。查一份公开文档时应先用可用的原生工具。再指定一个原生无法读取的 URL，确认能用 `fetch` 补读，且同一任务仍可用原生工具核验其他来源。

## 任务输入建议

复杂任务尽量包含：

```text
目标：要修复、实现或确认什么。
上下文：相关路径、文件、截图、报错或复现步骤。
约束：不能改变的 API、行为、安全边界或阶段限制。
验证：完成后要运行什么，或者什么现象代表成功。
```

简单任务直接描述目标即可；跨模块、高风险或多阶段任务再使用计划能力。

## 官方参考

- [Prompting Codex](https://learn.chatgpt.com/docs/prompting#prompting-codex)
- [GPT-6.3 Astra 提示词指南](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices)
- [Codex 模型与推理档位](https://learn.chatgpt.com/docs/models?surface=cli)
- [Codex Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agent-file-schema)
