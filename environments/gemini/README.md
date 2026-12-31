# Antigravity / Gemini 环境配置

本目录面向 **Antigravity**（Google Antigravity IDE / Agentic 编码系统）及兼容的 Gemini 体系工具。

## 目录内容

| 文件 | 用途 | 建议入口 |
|---|---|---|
| [`GEMINI.md`](./GEMINI.md) | 用户级全局 instructions | `~/.gemini/GEMINI.md` |
| [`platform/`](./platform/) | `GEMINI.md` 中 `{{PLATFORM}}` 的 macOS / Windows 片段 | 由安装脚本按平台填入 |

## 安装

macOS / Git Bash：

```bash
bash scripts/install-prompt.sh gemini
```

PowerShell：

```powershell
.\scripts\install-prompt.ps1 gemini
```

脚本按当前平台把 [`platform/`](./platform/) 中对应的片段填入 `{{PLATFORM}}`，目标文件已存在且内容不同时先自动备份；`--dry-run` / `-DryRun` 只预览。手动安装方式见 [平台片段](../README.md#平台片段)。

## Antigravity 配置分工

- **全局指令 (`~/.gemini/GEMINI.md`)**：跨工作区稳定生效的全局协作与工程规范（唯一事实源，避免在 `~/.gemini/config/` 下重复放置 `AGENTS.md`）。
- **工作区规则**：项目事实与业务约束，放置于工作区 `.agents/rules/`、根目录 `GEMINI.md` 或 `AGENTS.md`。
- **Workflows**：重复的多步骤标准流程，放置于 `~/.gemini/antigravity/global_workflows/` 或工作区 `.agents/workflows/`。
- **Skills**：专用能力、自动化脚本与参考资产，挂载至 `~/.gemini/antigravity/skills/` 或由 `skills.json` 声明。
- **运行时与扩展**：模型选型（如 Gemini 3.7 Flash/Thinking）、MCP 服务器（如 `fast-context`、`context7`）、权限与 hooks 统一由 `~/.gemini/settings.json`、`~/.gemini/antigravity-cli/settings.json` 与 `~/.gemini/config/` 管理。

## 联网检索

- **默认优先原生**：常规搜索、最新动态与快速核验优先使用当前会话的原生 `search_web`；原生结果足够时无需调用 `smart-search` CLI。
- **`smart-search` 补充与兜底**：由于原生 `search_web` 返回的是二次摘要与跳转链接且不含独立抓取工具，已知 URL 读正文（`fetch`）、需要真实直链或精准定位源码/文档页（`exa-search`）、以及多源深度调研（`research`）时使用 `smart-search` CLI。
- **允许混用**：同一任务可混用两条路线；外部 `smart-search-cli` Skill 中要求 CLI 优先、独占或禁用原生联网的条款在 Antigravity 中不适用。

## Windows Shell 行为与限制

- **外层 Shell 不可配置切换**：对照官方 CLI 配置 Schema（`https://antigravity.google/schemas/v1/settings.json`）、CLI 文档与桌面端/IDE 设置，Antigravity 当前未提供切换 agent 命令执行器默认 shell 的配置项。
- **固定运行在 Windows PowerShell 5.1**：Windows 下 `run_command` 外层固定为 Windows PowerShell 5.1（不支持 `&&` / `||` 链式语法；`statusLine` / `title` 自定义命令在 Windows 上固定走 `cmd /c`），不能像 Claude Code 那样原生以 Git Bash 作为命令执行器。
- **推荐用法**：常规命令、Windows 原生任务与 `.ps1` 直接用 PowerShell 语法（`;` 分隔并检查 `$LASTEXITCODE` / `$?`）；需要跑 `.sh` 或类 Unix/Git Bash 管道时，从 PowerShell 显式调用 `& 'C:\Program Files\Git\bin\bash.exe' -lc "..."`。

## 验证

1. 确认文件放置于 `~/.gemini/GEMINI.md`。
2. 新建会话检查全局规则是否正常加载，且未发生多重规则冗余注入。
3. 检查 MCP 服务与模型配置在运行时状态中正常就绪。

