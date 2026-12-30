<div align="center">

# agent-kit

**AI Agent 知识库与实践工具集**

`9 类 coding environments` · `18 个 skills` · `可复制配置资产` · `内置项目文档骨架`

[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](#license)
[![Stack](https://img.shields.io/badge/stack-Markdown%20%2B%20Shell-000000?style=flat-square)](#开发栈)
[![Install](https://img.shields.io/badge/install-copy%20skills-orange?style=flat-square)](#启动)
[![Skills](https://img.shields.io/badge/skills-18-brightgreen?style=flat-square)](#skill-清单)
[![MCP](https://img.shields.io/badge/mcp-optional%20routes-yellow?style=flat-square)](#外部工具)
[![Status](https://img.shields.io/badge/status-source%20first-ff69b4?style=flat-square)](#启动)

[AI 知识库](./docs/README.md) · [Skill 清单](#skill-清单) · [核心能力](#核心能力) · [启动](#启动) · [使用流程](#使用流程) · [配置](#配置) · [外部工具](#外部工具) · [协同关系](#协同关系)

</div>

> AI 接手前先读 [AGENTS.md](./AGENTS.md)。本 README 是用户视角速览；协作规则、验证清单和目录约定见 AGENTS.md。

---

<p align="center">
  <img src="./assets/hero.webp" alt="neon blueprint panels connected by light beams, representing an agent skill kit copied into different coding assistants" width="80%">
</p>

> 查模型特点、Agent 差异和评测记录，从 [AI 知识总索引](./docs/README.md) 开始。配置开发环境或安装工作流，见[环境指南](./environments/README.md)和 [Skill 清单](#skill-清单)。

---

## 核心能力

| 能力 | 实现 |
|---|---|
| **AI 知识库** | [按任务查 GPT、Gemini 和 Claude](./docs/models/README.md)，或从[知识总索引](./docs/README.md)查宿主差异、子代理协作、评测和实践。 |
| **跨宿主 skill 分发** | [`skills/`](./skills/) 保存可公开分发的自研 skill；安装脚本按目录复制到目标宿主读取的位置。 |
| **任意目标目录安装** | [`scripts/install-skills.sh`](./scripts/install-skills.sh) 接收第一个路径参数；[`scripts/install-skills.ps1`](./scripts/install-skills.ps1) 接收 `-Target`。 |
| **按平台装配全局 instructions** | [`scripts/install-prompt.sh`](./scripts/install-prompt.sh) / [`scripts/install-prompt.ps1`](./scripts/install-prompt.ps1) 把 `environments/<host>/platform/` 中当前平台（macOS 或 Windows）的片段填入 `{{PLATFORM}}` 后安装，宿主只看到一套平台规则。 |
| **Codex 默认路径兼容** | 省略目标参数时，脚本优先使用 `$CODEX_HOME/skills`，再回落到用户目录下的 `.codex/skills`。 |
| **Coding environment 指南** | [`environments/`](./environments/) 按 Codex、Cline、Cursor、OpenCode、Pi、Claude Code、Gemini、Grok 和 Windsurf 分别说明全局 instructions、运行时配置、skills、工具和验证方式。 |
| **新项目初始化** | [`pro-newproj`](./skills/pro-newproj/) 自带完整的 `AGENTS.md`、`.agents/rules/`、`docs/`、`references/` 和 `plans/` 文档骨架。 |
| **开发与重构** | [工程实践](./docs/practices/README.md)说明如何划定改动范围。日常开发沿调用链解决当前需求，明确要求重构时用 [`pro-refactor`](./skills/pro-refactor/SKILL.md) 选择专项。 |
| **软件与网页技术选型** | [`pro-stack`](./skills/pro-stack/) 为桌面软件、移动应用、网站/Web 应用及其配套后端，直接依据随附偏好和需求提出建议。 |
| **外部工具前置说明** | [`environments/`](./environments/) 和部分 skill 会优先路由到 MCP、专业搜索 CLI、浏览器工具或 subagents；README 给出宿主侧准备清单。 |

---

## 启动

这是一个 source-first 资产包。环境指南由用户按宿主选择；全局 instructions 由 `install-prompt` 脚本按当前平台装配后安装，`install-skills` 脚本把 `skills/` 复制到目标 agent 能读取的目录。成功标准是宿主实际加载了目标 instructions、运行时配置和所需 skills。

### 安装对象

| 项 | 值 |
|---|---|
| 运行形态 | source-first 资产包 |
| 环境配置 | `environments/<host>/` 下的指南与可复制资产 |
| [Codex 可选自动化](./environments/codex/automations/README.md) | 每日对话标题整理，按需单独启用，默认关闭 |
| [Claude Code 可选自动化](./environments/claude-code/automations/README.md) | 每日 Claude 内容重命名，按需单独启用，默认关闭 |
| 脚本安装内容 | `skills/*` 下的全部 skill 目录 |
| 默认宿主 | Codex / ChatGPT coding agent |
| 安装脚本 | Bash / PowerShell |

### 本地安装

Git Bash / macOS / Linux：

```bash
./scripts/install-skills.sh "$HOME/.codex/skills"
```

PowerShell：

```powershell
.\scripts\install-skills.ps1 -Target "$HOME\.codex\skills"
```

安装到其他 agent 时，把目标参数替换为该宿主实际扫描的 skill 目录：

```bash
./scripts/install-skills.sh "<agent-skill-dir>"
```

```powershell
.\scripts\install-skills.ps1 -Target "<agent-skill-dir>"
```

升级时可以先预览变化，再带清理执行：

```bash
./scripts/install-skills.sh --dry-run --clean "<agent-skill-dir>"
./scripts/install-skills.sh --clean "<agent-skill-dir>"
```

```powershell
.\scripts\install-skills.ps1 -Target "<agent-skill-dir>" -DryRun -Clean
.\scripts\install-skills.ps1 -Target "<agent-skill-dir>" -Clean
```

每个 skill 在复制前会先删除目标同名目录，因此放在 `skills/<name>/` 内的本地改动会在重装时丢失；需要保留的内容请放在该目录之外。

### 从 pro-struct 迁移

新版名为 [`pro-refactor`](./skills/pro-refactor/SKILL.md)。先备份本地定制，核对上面的清理预览。脚本只能清理安装清单中有记录的旧目录。使用技能管理器时，将新版加入原预设并分发到原宿主，核对新入口与专项文件后再移除旧版。同步更新自定义提示词中的旧名。全局规则按[环境指南](./environments/README.md#修改默认配置和-skills)单独合并。

### pro-stack 的个人偏好

[`pro-stack`](./skills/pro-stack/SKILL.md) 保存通用选型流程，[`references/preferences.md`](./skills/pro-stack/references/preferences.md) 是随附作者个人技术偏好的入口，按路线索引逐级进入各路线文件，每个文件同时记录候选与官网、文档入口。选型流程与偏好独立维护；偏好不是所有项目的强制技术栈。

安装脚本会提示偏好来源，并提醒有自己偏好的使用者单独修改偏好文件。自定义属于 Skill 之外的维护工作；`pro-stack` 使用时直接读取偏好进行技术选型，不执行首次使用问卷或偏好配置流程。

重装会覆盖安装目录中的修改，自定义前请在目录之外保留副本。安装脚本只展示提醒，不交互改写偏好，批量安装仍可直接运行。

需要全局入口时，可按需把下面的提醒合并到宿主已有 instructions；安装 Skill 不会自动修改宿主配置：

> 开发桌面软件、移动应用、网站/Web 应用及其配套后端，需要技术选型或评估架构调整时，使用 `pro-stack`。编写或维护 Skill、独立 MCP、agent 配置、提示词、命令行脚本和工具链不触发。遵循项目已确认架构；日常开发不重复选型，执行范围以当前授权为准。

### 验证安装

Git Bash / macOS / Linux：

```bash
test -d "$HOME/.codex/skills/pro-summary"
test -f "$HOME/.codex/skills/pro-summary/SKILL.md"
```

PowerShell：

```powershell
Test-Path "$HOME\.codex\skills\pro-summary"
Test-Path "$HOME\.codex\skills\pro-summary\SKILL.md"
```

---

## 使用流程

| 步骤 | 做法 |
|---|---|
| **1. 选择 coding environment** | 进入对应的 [`environments/<host>/`](./environments/) 指南，确认规则入口、配置文件、skill 机制和宿主能力。 |
| **2. 安装 skills** | 支持 skill 目录的 agent 用安装脚本复制 `skills/*`；其他 agent 可以把对应 `SKILL.md` 作为规则或 workflow 参考。 |
| **3. 安装全局 instructions** | 只复制当前环境目录中的规则文件，并先备份宿主已有配置。模型、权限、MCP 和凭据按指南合并到宿主自己的配置文件。 |
| **4. 补齐外部工具** | 按宿主能力补齐 `context7`、`fast-context`、`smart-search`（专业搜索 CLI）、`modern-web-guidance`（前端/Web 外部 Skill）、`cua-driver`（桌面 GUI 驱动）、浏览器工具或 subagents，并让提示词中的工具名与本机配置一致。 |
| **5. 创建项目骨架** | 软件或网页应用需要选型时先用 [`pro-stack`](./skills/pro-stack/) 提出建议；调用 [`pro-newproj`](./skills/pro-newproj/) 从自身 `assets/base-project/` 复制文档结构，并默认保护已有文件。其他类型项目、技术栈已确定或只补文档时不进行该选型流程。 |
| **6. 项目内收口** | 进入具体项目后，以项目根 `AGENTS.md` 为 AI 入口，README 面向人类读者，`docs/` 和 `plans/` 分别承载长期文档和计划索引。 |

### Coding environment 入口

| 宿主 | 配置指南 | 全局 instructions |
|---|---|---|
| Codex / ChatGPT coding agent | [`environments/codex/README.md`](./environments/codex/README.md) | [`environments/codex/AGENTS.md`](./environments/codex/AGENTS.md) → `~/.codex/AGENTS.md` |
| Cline IDE / CLI | [`environments/cline/README.md`](./environments/cline/README.md) | [`environments/cline/000-global.md`](./environments/cline/000-global.md) → `~/Documents/Cline/Rules/000-global.md` |
| Cursor IDE Agent | [`environments/cursor/README.md`](./environments/cursor/README.md) | [`environments/cursor/user-rules.md`](./environments/cursor/user-rules.md) → Settings → Rules → User Rules |
| OpenCode | [`environments/opencode/README.md`](./environments/opencode/README.md) | [`environments/opencode/AGENTS.md`](./environments/opencode/AGENTS.md) → `~/.config/opencode/AGENTS.md` |
| Pi Coding Agent | [`environments/pi/README.md`](./environments/pi/README.md) | [`environments/pi/AGENTS.md`](./environments/pi/AGENTS.md) → `~/.pi/agent/AGENTS.md` |
| Claude Code | [`environments/claude-code/README.md`](./environments/claude-code/README.md) | [`environments/claude-code/CLAUDE.md`](./environments/claude-code/CLAUDE.md) → `~/.claude/CLAUDE.md` |
| Gemini / Antigravity 风格工具 | [`environments/gemini/README.md`](./environments/gemini/README.md) | [`environments/gemini/GEMINI.md`](./environments/gemini/GEMINI.md) → `~/.gemini/GEMINI.md` |
| Grok CLI | [`environments/grok/README.md`](./environments/grok/README.md) | [`environments/grok/AGENTS.md`](./environments/grok/AGENTS.md) → `~/.grok/AGENTS.md` |
| Windsurf | [`environments/windsurf/README.md`](./environments/windsurf/README.md) | [`environments/windsurf/global_rules.md`](./environments/windsurf/global_rules.md) → `~/.codeium/windsurf/memories/global_rules.md` |

---

## 配置

| 参数 / 变量 | 默认 | 说明 |
|---|---|---|
| Bash 第一个参数 | 目标 skill 目录 | 传入任意 agent 的 skill 目录，例如 `./scripts/install-skills.sh "<agent-skill-dir>"`。 |
| PowerShell `-Target` | 目标 skill 目录 | 传入任意 agent 的 skill 目录，例如 `.\scripts\install-skills.ps1 -Target "<agent-skill-dir>"`。 |
| `--dry-run` / `-DryRun` | 关闭 | 只打印将执行的复制与删除，不写盘；输出加 `[dry-run] ` 前缀。 |
| `--clean` / `-Clean` | 关闭 | 复制前依据目标目录中的 `.agent-kit-manifest`，只删除曾由本仓库安装、现已从 `skills/` 移除的目录，不会误删独立仓库安装的 `pro-*` skill（如 `pro-memory`、`pro-image-gen` 等）。 |
| `CODEX_HOME` | Codex 用户目录 | 省略目标参数时，脚本优先安装到 `$CODEX_HOME/skills`。 |
| 用户默认目录 | `.codex/skills` | 省略目标参数且 `CODEX_HOME` 为空时使用。 |
| `install-prompt` `<host>` | 必填 | 要安装全局 instructions 的宿主，例如 `bash scripts/install-prompt.sh claude-code`。 |
| `--platform` / `-Platform` | 自动识别 | `install-prompt` 脚本指定 `macos` 或 `windows`；`--print` / `-Print` 只输出装配结果，`--dry-run` / `-DryRun` 只预览备份与写入。 |
| `environments/` | 手动选择 | 按宿主阅读配置指南，用 `install-prompt` 脚本安装全局 instructions，并合并必要配置。 |

### 安装策略

| 场景 | 做法 |
|---|---|
| Source-first 使用 | 从 Git 仓库 clone 后运行脚本安装。 |
| 多宿主共用 | 为每个 agent 传入各自的 skill 目录。 |
| MCP / CLI 配置 | 在宿主自己的配置文件中填写 server、命令、env 和路径。 |
| 公开分发 | README、模板和 prompts 保持通用路径、通用命令和公开可读描述。 |

---

## 外部工具

> **安装提醒**：本仓库安装脚本只复制 `skills/` 下的自研 skill，**不会**自动安装下列外部 MCP、CLI 或第三方 Skill。无论是手动安装还是由 AI 代装，完成后都请逐项核对下列配套能力；AI 助手在帮用户安装本仓库 skill 时，也必须主动汇报未装项并询问是否继续补齐。

采用 [`environments/`](./environments/) 中的全局 instructions，或使用 `pro-research`、前端开发等依赖外部能力的场景时，下面这些外部能力会成为优先路线；按自己的宿主配置补齐 MCP/CLI/外部 Skill，或把规则里的工具名改成宿主实际提供的名字。

| 能力 | 源头仓库 | 何时需要 | 建议动作 |
|---|---|---|---|
| `pro-memory`（独立长期记忆工具） | [`Zker67/pro-memory`](https://github.com/Zker67/pro-memory) | 需要跨多个 coding agent 共享个人习惯与项目记忆（替代本仓已退役的手写 `.ai_memory/` 协议）时使用。 | 作为独立 `CLI + 极薄 Hook + Skill` 安装；支持本地优先、按需 `.pro-memory/` 跨机随行同步及旧 `.ai_memory/` 提炼迁移。 |
| `context7` MCP | [`upstash/context7`](https://github.com/upstash/context7) | 查询库、SDK、API、CLI 或云服务官方文档时优先使用。 | 在宿主 MCP 配置里注册 `@upstash/context7-mcp`；也可以配置官方文档搜索或专业文档 CLI 作为同类路线。 |
| `smart-search` CLI（专业搜索 CLI） | [`konbakuyomu/smartsearch`](https://github.com/konbakuyomu/smartsearch) | 联网搜索、资料核验、网页抓取或 `fetch`/`research` 类检索时使用。 | 安装并配置 `smart-search` CLI；如果本机使用其他搜索 CLI，同步修改宿主提示词中的路由名。 |
| `fast-context` MCP | [`SammySnake-d/fast-context-mcp`](https://github.com/SammySnake-d/fast-context-mcp)（Pi 对应 [`justhil/pi-fast-context`](https://github.com/justhil/pi-fast-context)） | 大仓库理解、跨文件定位、调用链梳理时优先使用。 | 注册 `fast-context-mcp` 或等价 semantic search MCP；精确字符串和文件名继续使用 `rg`、`rg --files`。 |
| `modern-web-guidance`（外部 Skill） | [`GoogleChrome/modern-web-guidance`](https://github.com/GoogleChrome/modern-web-guidance) | 做 HTML/CSS/浏览器端 JS、无障碍、Core Web Vitals 性能或 Chrome 扩展开发时使用。 | 不 vendored 进本仓库；需 Node.js 22+，按需通过技能管理器或 `npx modern-web-guidance@latest install --choose` 安装（可选设 `DISABLE_TELEMETRY=1` 关闭匿名遥测）。 |
| 浏览器 MCP / 浏览器工具 | 宿主内置或自选 | 需要打开网站、表单操作、截图或本地页面 smoke test 时使用。 | 在提供浏览器控制能力的宿主中启用；静态检查、接口检查和人工浏览器验证可以配合使用。 |
| `cua-driver` CLI + Skill（桌面 GUI 驱动） | [`trycua/cua`](https://github.com/trycua/cua)（文档：[cua.ai/docs/cua-driver](https://cua.ai/docs/cua-driver)） | 调试本地桌面应用、操作无 API / CLI 的桌面软件或排查桌面窗口状态时使用（配合 [`pro-computer`](./skills/pro-computer/README.md)）。 | 推荐按 [`skills/pro-computer/references/install.md`](./skills/pro-computer/references/install.md) 安装独立 CLI 与官方 Skill 包，清理安装器自动写入的 MCP，通过 `cua-driver call` 按需调用以节省 MCP 上下文。 |
| subagents / 并行代理 | 宿主内置 | 独立阅读、检索、审查任务可并行时使用。 | 在支持多代理的宿主中启用；单代理宿主按同一流程串行执行。 |

真实 server URL、env、token 和本机绝对路径放在个人宿主配置中；公开 README 保留通用工具名和配置方向。

---

## Skill 清单

| Skill | 用途 |
|---|---|
| [`pro-browser`](./skills/pro-browser/README.md) | agent 需要使用浏览器时触发并选路：默认使用 Ego 浏览器（支持多页/多任务并行只读与批处理），仅在用户明确要求时使用宿主内置浏览器；安装步骤单独说明。 |
| [`pro-computer`](./skills/pro-computer/README.md) | 仅在用户明确要求或明确授权 AI 使用电脑（操作本机桌面软件、窗口或 GUI 界面）时触发，AI 不得自行使用电脑（即使任务必须操作桌面也须先征得明确同意）；触发后先拦截适合 Shell / CLI / API、浏览器或手机路线的任务，确需桌面 GUI 时默认走 Cua Driver 纯 CLI + Skill 路线（`cua-driver call`，不挂常驻 MCP），优先后台操作并守住桌面安全边界；安装步骤单独说明。 |
| [`pro-deadline`](./skills/pro-deadline/README.md) | 任务截止时间与控时预算：提供分档耗时速查表、努力程度修正、时长与时刻双写模板、80% 止损协议及分层案例索引（含网页/软件与游戏开发迭代差异）。 |
| `pro-exp` | 沉淀经验并按性质分流：可重复的操作流程和已验证解法写成一份项目文档并登记索引，短的坑交给长期记忆，硬约束交给 `pro-rule`，跨项目方法只建议做成 skill；已有 `.exp/` 的仓库沿用原位置。 |
| `pro-explain` | 基于源码证据，按调用链、数据流或错误链面向初学者做只读解释。 |
| `pro-handoff` | 在项目根 `handoff/` 留下按角色分阶段的一次性交接件，让零上下文的下一个角色只看文件接着干。 |
| `pro-idea` | 基于项目现状给出可分阶段落地的改进建议；先读候选清单和已放弃的想法，不重复提，用户选中的记进 `docs/backlog.md`，明确否决的记进已放弃清单。 |
| [`pro-mobile`](./skills/pro-mobile/README.md) | agent 需要操作手机、模拟器或移动 App 时触发，按用途、手机平台和电脑系统选路：日常帮用户用手机（安卓或苹果）和开发调试 iOS 用 Pinky（唯一挂 MCP 的路线，确认与屏蔽由 Pinky 强制执行），开发调试 Android 用官方 Android CLI（本机安装，按 pro-mobile 的常用做法操作，官方 `android-cli` skill 按需查本机缓存的某一节），`adb` / `xcrun simctl` 兜底；没说安卓还是苹果时先问，用平台脚本探测并报出路线和设备，仅查文档、本机构建和 Compose 预览无需在线设备；USB 与无线调试的连接方法按需读取。 |
| `pro-newproj` | 新建项目或为刚创建的仓库补齐完整文档骨架。 |
| `pro-notify` | 用户主动启用的飞书 / Lark、钉钉、企业微信群机器人纯文本通知，飞书 / Lark 应用机器人往指定群发纯文本，以及 ntfy（官方或自建）Markdown 强提醒；CLI / Python 复用本机凭据，支持默认渠道、多渠道、事件去重和限流。 |
| `pro-pick` | 生成[离线选择页](./skills/pro-pick/SKILL.md)，先看代表项和 AI 建议，可只选几题或标问题。AI 根据反馈补全同类项，按授权继续做样板或接入。 |
| `pro-plans` | 在项目根 `plans/` 下创建、拆分和维护计划文档。 |
| [`pro-readme`](./skills/pro-readme/README.md) | 按读者任务组织 README，区分安装与日常使用，逐层核对文档索引。局部修改保留现有风格，家族模板按需选用。 |
| [`pro-refactor`](./skills/pro-refactor/SKILL.md) | 整理目录、拆分组件和[深度重构](./skills/pro-refactor/references/deep/README.md)。普通重构主动检查受影响路径的性能，深度优化按[七个方向](./skills/pro-refactor/references/performance.md)定位瓶颈，实测改前与交付版。 |
| `pro-research` | 外部调研与学习借鉴（开源仓库、官方文档、规范、社区经验与案例）；先查已有调研，再将对比或提炼结论、参考点与排除原因沉淀到 `references/`，以后接着用。 |
| `pro-rule` | 将稳定偏好整理为 `.agents/rules/`。 |
| [`pro-stack`](./skills/pro-stack/README.md) | 为桌面软件、移动应用、网站/Web 应用及其配套后端提供技术选型建议。 |
| [`pro-summary`](./skills/pro-summary/SKILL.md) | 说“层层索引”即可根据当前工作和项目实际变化同步相关文档、已有计划进度与各级索引。说“检查一下层层索引”只读核对。提供[链接与计数检查脚本](./skills/pro-summary/references/checks.md)。 |

---

## 开发栈

| 用途 | 技术 |
|---|---|
| **文档资产** | Markdown、AGENTS.md、SKILL.md |
| **安装脚本** | POSIX Shell、PowerShell |
| **通知发送** | `pro-notify` 使用 Python 3.10+ 标准库；系统凭据库模式额外使用 `keyring` |
| **新项目骨架** | `pro-newproj` 内置通用目录骨架、项目级规则和文档索引 |
| **外部能力** | `context7`、`fast-context`、`smart-search`、`modern-web-guidance`、`cua-driver`、浏览器工具、subagents |
| **质量检查** | [`scripts/verify.sh`](./scripts/verify.sh)、`find`、`grep`、`git diff --check` |
| **许可** | MIT |

发布前的全部检查收敛在一个脚本里，任何一项不通过即非 0 退出；CI 在 push 与 pull request 上执行同一脚本。

```bash
bash scripts/verify.sh
```

覆盖敏感扫描、skill 与 environment 数量对账、README Skill 清单对账、Markdown 相对链接、`SKILL.md` frontmatter、`evals.json` 结构、`git diff --check`，以及三个设备类 skill（`pro-browser`、`pro-computer`、`pro-mobile`）共同边界句的一致性。敏感扫描的预期噪声登记在 `scripts/verify-allowlist.txt`，文案变动后用 `bash scripts/verify.sh --update-allowlist` 重新生成并人工复核。

通知、选择页生成与文档检查的离线测试也在 CI 中运行，不使用真实凭据或发送消息。

```bash
python -B -m unittest discover -s skills/pro-notify/tests -v
python -B -m unittest discover -s skills/pro-pick/tests -v
python -B -m unittest discover -s skills/pro-summary/tests -v
```

---

## 目录结构

```text
agent-kit/
├─ README.md                      # 用户视角入口
├─ AGENTS.md                      # AI 协作规则
├─ LICENSE
├─ assets/
│  └─ hero.webp                   # README hero image
├─ skills/                       # 18 个可安装 skill，每个目录一个 SKILL.md
│  ├─ pro-browser/                # 浏览器选路，含内置浏览器与 Ego 的安装准备
│  ├─ pro-computer/               # 桌面 GUI 选路，含 Cua Driver 纯 CLI + Skill 安装准备与安全边界
│  ├─ pro-deadline/               # 任务截止时间速查表、努力程度校准与分层参考案例索引
│  ├─ pro-exp/                    # 经验分流与项目文档沉淀，含行为用例
│  ├─ pro-explain/
│  ├─ pro-handoff/                # 角色间一次性交接件，含 handoff / ticket 模板
│  ├─ pro-idea/                   # 改进建议与取舍记录，含候选清单与已放弃清单模板
│  ├─ pro-mobile/                 # 手机选路，含 Pinky、Android CLI、设备连接与 adb / simctl 命令
│  ├─ pro-newproj/                # 新项目文档骨架与安全创建脚本
│  ├─ pro-notify/                 # 主动通知、凭据引用与多渠道发送脚本
│  ├─ pro-pick/                   # 候选陈列 HTML 模板与 manifest / result 协议
│  ├─ pro-plans/
│  ├─ pro-readme/                 # README 生成 skill，含模板与检查清单
│  ├─ pro-refactor/               # 局部重构入口、深度重构分层索引和行为用例
│  ├─ pro-research/               # 外部调研学习与参考点登记，含调研记录模板
│  ├─ pro-rule/
│  ├─ pro-stack/                 # README 索引选型流程、技术偏好、官方文档入口与行为用例
│  └─ pro-summary/                # 项目现状、工作进展与层层索引同步
├─ environments/                 # 各 coding agent 的完整环境配置指南
│  ├─ README.md
│  ├─ codex/
│  │  ├─ README.md
│  │  ├─ AGENTS.md
│  │  ├─ platform/                # {{PLATFORM}} 的 macOS / Windows 片段
│  │  ├─ config.example.toml
│  │  ├─ agents/
│  │  ├─ automations/            # 默认关闭的可选定时任务
│  │  └─ skills/
│  ├─ cline/
│  │  ├─ README.md
│  │  ├─ 000-global.md
│  │  └─ platform/
│  ├─ cursor/
│  │  ├─ README.md
│  │  ├─ user-rules.md
│  │  ├─ mcp.example.json
│  │  └─ settings.example.json
│  ├─ opencode/
│  │  ├─ README.md
│  │  └─ AGENTS.md
│  ├─ pi/
│  │  ├─ README.md
│  │  ├─ AGENTS.md
│  │  ├─ platform/
│  │  ├─ settings.example.json
│  │  └─ models.example.json
│  ├─ claude-code/
│  │  ├─ README.md
│  │  ├─ CLAUDE.md
│  │  ├─ automations/            # 默认关闭的可选定时任务
│  │  ├─ platform/
│  │  └─ settings.example.json
│  ├─ gemini/
│  ├─ grok/
│  └─ windsurf/                 # 各 agent 目录均可包含自己的 skills/
├─ .github/
│  └─ workflows/
│     └─ verify.yml               # push / PR 上运行 scripts/verify.sh
├─ scripts/
│  ├─ install-skills.sh
│  ├─ install-skills.ps1
│  ├─ install-prompt.sh           # 按平台装配并安装全局 instructions
│  ├─ install-prompt.ps1
│  ├─ verify.sh                   # 发布前验证门禁
│  └─ verify-allowlist.txt        # 敏感扫描预期噪声清单
├─ references/                   # 外部调研记录与来源
└─ docs/
   ├─ README.md                  # AI 知识总索引
   ├─ models/                    # 模型系列与单型号档案
   ├─ agents/                    # Agent 与宿主配置入口
   ├─ mechanisms/                # 工作机制
   ├─ capabilities/              # 能力边界
   ├─ evaluations/               # 评测方案与实测记录
   └─ practices/                 # 最佳实践
```

---

## 文档导航

| 文档 | 说明 |
|---|---|
| [AGENTS.md](./AGENTS.md) | AI 协作约束、公开分发约定和发布前验证规则。 |
| [Coding Environments](./environments/README.md) | 不同 coding agent 的配置入口、资产分层和项目规则兼容方式。 |
| [Skill 分层](./environments/README.md) | 通用 skill 与各 agent 专用 skill 的配置入口。 |
| [AI 知识总索引](./docs/README.md) | 按问题进入模型、Agent、工作机制、能力边界、评测与最佳实践。 |
| [外部调研](./references/README.md) | 官方资料、社区反馈、查阅日期与采纳依据。 |
| [Changelog](./CHANGELOG.md) | 当前资产包变更记录。 |

---

## 协同关系

本仓按独立开源资产包分发，并与下列宿主或模板入口发生文件级协同关系。

| 关联入口 | 关系 |
|---|---|
| Codex / ChatGPT coding agent | `environments/codex/` 提供用户级 instructions、配置示例和子代理示例；skill 安装脚本仍以 Codex 默认目录为回落基线。 |
| Cline IDE / CLI | `environments/cline/` 提供全局规则、配置分层、skills、MCP、hooks、plugins 和 CLI 安全入口；项目通用规则继续使用根 `AGENTS.md`。 |
| Cursor IDE Agent | `environments/cursor/` 提供精简 User Rules、MCP 示例（`context7` + `fast-context`）和可选的 Claude / 外部 MCP 发现脱钩设置；skills 可安装到 `~/.cursor/skills/`。 |
| OpenCode | `environments/opencode/` 提供与内置系统提示词去重的全局 `AGENTS.md` 和配置分层说明；skills 可安装到 `~/.config/opencode/skills/`。 |
| Pi Coding Agent | `environments/pi/` 提供用户级 instructions、Responses API 模型示例、主/子代理努力程度和 package 组合；skills 可安装到 `~/.pi/agent/skills/`。 |
| Claude Code / Gemini / Grok / Windsurf | 通过各自的 `environments/<host>/` 提供完整配置指南；skill 加载能力由宿主自身机制决定。 |
| `skills/pro-newproj/` | 新项目从 skill 内置骨架继承 AI 入口、文档分层和计划索引，再按项目实际情况补充业务事实。 |

---

## License

[MIT](./LICENSE)
