# 安装与准备

本文件说明 `pro-computer` 默认路线（**Cua Driver 纯 CLI + Skill，不挂常驻 MCP**）的准备、验证与升级方法。安装、清理代理配置、开启系统权限与启用守护进程都属于 Skill 之外的工作：AI 只把步骤告诉用户，由用户执行，或在用户明确授权后代为执行。准备完成后回到原任务。

官方文档：<https://cua.ai/docs/cua-driver> · 源头仓库：<https://github.com/trycua/cua>

## 为什么推荐纯 CLI + Skill（不挂 MCP）

- 代理按需读取 Skill，通过终端执行 `cua-driver call <tool>`，不会常驻占用代理的 MCP 工具上下文。
- 跨支持终端的 coding agent（Claude Code、Codex、Cursor、Factory Droid、OpenCode、Pi、Antigravity 等）写法一致，不需要按宿主逐个维护 MCP 配置。
- 如果用户本身希望通过 MCP 使用 Cua Driver，保留安装器注册的 MCP 节点亦可，`pro-computer` 会直接兼容会话中已挂载的 MCP 工具。

---

## 第 1 步：安装 CLI 并挂载官方 Skill 包

### Windows（PowerShell）

在当前登录的桌面会话里打开 PowerShell，按顺序执行：

```powershell
# 1. 安装独立版 cua-driver CLI（会自动加入用户 PATH）
irm https://cua.ai/driver/install.ps1 | iex
```

重开一个新 PowerShell（已打开的终端不会自动获得新的 PATH），关闭默认匿名统计并挂载官方 Skill 包：

```powershell
# 2. 关闭默认开启的匿名统计（可选：再执行 cua-driver telemetry reset-id 清除本机安装 ID）
cua-driver telemetry disable

# 3. 拉取版本化 Skill 包并软链到本机已检测到的代理目录
cua-driver skills install

# 4. 检查 Skill 挂载状态
cua-driver skills status
```

若 `cua-driver skills status` 提示某个代理的 skills 目录不存在（例如 `~/.agents/skills`、`~/.claude/skills`、`~/.gemini/config/skills`），先创建对应目录再重跑 `cua-driver skills install`。

**推荐单入口精简（配合 `pro-computer` 使用时）**：装完官方 Skill 包后，建议再运行一次**不带 `--all`** 的卸载链接命令：

```powershell
# 只移除各代理目录的重复软链，保留本地官方 Skill 包副本（供按需查阅）
cua-driver skills uninstall
```

这样做有两个好处：① 代理列表里只留 `pro-computer` 一个干净入口，避免每次触发同时读两份 Skill 浪费上下文；② 防止官方 `cua-driver` skill 绕过 `pro-computer` 的“必须由用户明确允许才能使用电脑”约束自行触发。本地副本仍在 `cua-driver skills path`，遇到复杂平台细则仍可按需查阅。

### macOS / Linux

在当前桌面会话的终端中执行：

```bash
# 1. 安装独立版 cua-driver CLI
/bin/bash -c "$(curl -fsSL https://cua.ai/driver/install.sh)"
```

macOS 独立安装完成后，需要授予系统权限（macOS 26+ 也可以在 <https://cua.ai/download> 安装 Cua Spaces 来托管 Cua Driver）：

```bash
# 引导打开系统设置，依次开启「辅助功能」与「录屏」（macOS 26 弹出直接访问屏幕提示时一并选「允许」）
cua-driver permissions grant

# 核对两项权限均已开启
cua-driver permissions status
```

打开新终端后关闭默认匿名统计并挂载官方 Skill 包：

```bash
cua-driver telemetry disable
cua-driver skills install
cua-driver skills status
```

---

## 第 2 步：清理安装器自动写入的 MCP（推荐）

安装脚本通常会顺手执行一次 `cua-driver connect`，自动向本机已安装的 Claude Code、Codex、Cursor 或 Factory Droid 注册名为 `cua-driver` 的 MCP 服务。希望保持**纯 CLI + Skill、不挂 MCP** 时，手动移除该 MCP 项即可（只删 `cua-driver` 节点，不动其他配置）：

| 宿主 | 清理方式 |
|---|---|
| Claude Code | 运行 `claude mcp remove cua-driver` |
| Codex | 运行 `codex mcp remove cua-driver`，或从 `~/.codex/config.toml` 移除 `cua-driver` MCP 项 |
| Cursor | 从 `~/.cursor/mcp.json`（及项目 `.cursor/mcp.json` 若有）删除 `cua-driver` 节点 |
| Factory Droid | 从 `~/.factory/mcp.json` 删除 `cua-driver` 节点；同时从 `~/.factory/settings.json` 删除 `mcpAutonomyOverrides` 下的 `cua-driver` 节点 |
| 其他代理 | 检查对应宿主 MCP 配置文件，若存在 `cua-driver` 条目则删除 |

---

## 第 3 步：启动守护进程并验证桌面就绪

`cua-driver call` 通过本地守护进程与桌面通信。先检查守护进程状态：

```bash
cua-driver status
```

如果未运行，按使用习惯二选一：

- **设为后台常驻（推荐，不占用终端窗口）**：

```bash
cua-driver autostart enable
cua-driver autostart kick
cua-driver autostart status
```

- **临时在前台终端运行**：

```bash
cua-driver serve
# 需要停止时在另一终端执行：
cua-driver stop
```

守护进程启动后，依次运行 3 条命令完成就绪验证：

```bash
# 1. 环境诊断：完整阅读输出与全部 warning（退出码为 0 不代表桌面完全就绪）
cua-driver doctor

# 2. 确认 CLI 能正常列出工具
cua-driver list-tools

# 3. 真实读取当前桌面上的 GUI 应用列表
cua-driver call list_apps
```

`cua-driver doctor` 无阻塞报错，且 `cua-driver call list_apps` 返回当前桌面上的已知应用，即说明准备完成。重启一次你的 AI 代理，让新挂载的 Skill 生效。

---

## 沙箱与隔离桌面排查

在部分代理或终端沙箱（例如运行在独立桌面句柄下的子进程）中运行 `cua-driver` 时，常见以下现象：

- `cua-driver doctor` 输出 `interactive session` warning：例如 Windows 上 `thread_desktop` 不是 `Default`（而是类似 `exebox-...` 的隔离桌面句柄），且 `EnumWindows visible: 0 windows`。
- 屏幕检测报 `BitBlt failed: 句柄无效`；`cua-driver autostart enable` 因无法弹出 UAC 提权而失败；守护进程未运行时执行 `cua-driver call` 长时间挂起。

**根因**：Cua Driver 的开机自启注册（Windows 需一次 UAC 提权）和守护进程必须运行在用户的**真实交互桌面会话**（Windows `Default` 桌面 / macOS 图形登录会话 / Linux 桌面会话）中；在沙箱或隔离桌面子进程里启动的进程看不到真实桌面窗口，也无法接收 UAC 确认。

**处理步骤**：

1. **停手，不要在隔离会话硬跑**：不要在代理沙箱或隔离桌面子进程里强行执行 `cua-driver serve`，也不要在 `cua-driver status` 为未运行时反复重试 `cua-driver call`。
2. **在真实桌面终端启动守护进程**：由用户在自己的真实桌面打开新终端，执行：
   - 推荐后台常驻：`cua-driver autostart enable`（Windows 会弹一次 UAC，点允许；之后每次登录在真实 `Default` 桌面静默启动）→ `cua-driver autostart kick`。
   - 或临时测试：在真实桌面终端运行 `cua-driver serve`。
3. **在真实桌面终端复核就绪**：依次运行 `cua-driver status`、`cua-driver doctor`（确认 `EnumWindows` 可见正常桌面窗口）与 `cua-driver call list_apps`（确认返回真实应用列表）。
4. **回到代理会话调用**：守护进程在真实桌面常驻后，代理会话通过 `cua-driver call` 连接运行中的守护进程即可；若代理自身的命令沙箱阻止访问本地命名管道或 socket，按宿主权限规则放行该命令，或改在非隔离终端执行。

---

## 升级与日常维护

征得用户同意后，可用以下命令升级 CLI 与官方 Skill 包：

```bash
# 升级 cua-driver CLI
cua-driver update --apply

# 让常驻守护进程换用新版本：安装器不会重启已在运行的守护进程
cua-driver stop
cua-driver autostart kick
# 确认 binary 一行已是新版本，且无 warning
cua-driver doctor

# 刷新本地官方 Skill 包；若采用单入口方案，更新后顺手再跑一次 skills uninstall 清理重新建立的软链
cua-driver skills update
cua-driver skills uninstall

# 查看本地官方 Skill 包路径（便于未加载官方 skill 时按需阅读）
cua-driver skills path
```

升级后的守护进程重启说明：

- 这里的 `cua-driver stop` 属于升级维护，与 `SKILL.md` 中“任务结束不要 `stop` 共享守护进程”不冲突；重启后用 `cua-driver status` 确认 pid 已变化。
- 已启用自启时，**不要**照安装器结尾的提示执行 `cua-driver stop && cua-driver serve`，`serve` 会占住一个前台终端；用 `cua-driver autostart kick` 拉起计划任务即可，无需 UAC。
- Windows 自启的守护进程以管理员权限（RunLevel=Highest）运行，安装器无权结束它，可能提示 `STALE`。若 `cua-driver stop` 无效或 `status` 仍显示旧 pid，由用户在管理员 PowerShell 中执行（会弹一次 UAC）：`Stop-Process -Id <旧 pid> -Force; schtasks /Run /TN cua-driver-serve`。
- 匿名统计的关闭设置会保留，升级后不必重新执行 `cua-driver telemetry disable`。

若 `cua-driver update --apply` 再次自动写入了 MCP 配置（安装器每次都会重新执行 `cua-driver connect`），按第 2 步重新移除即可。

---

## 权限模式说明

Cua Driver 内置权限检查层，默认使用 `standard` 模式（允许观察与操作普通桌面应用，拒绝向 macOS 安全/隐私弹窗注入输入，且 Windows 上低权限进程无法操作提权窗口）。

- 需要将代理严格限定在指定应用与目录范围内时，可按官方文档配置 `bounded` 模式与 capability manifest：<https://cua.ai/docs/cua-driver/guides/permissions>。
- 不要在个人日常电脑上开启 `unrestricted` / `--dangerously-bypass-approvals`，该模式会关闭审批与安全弹窗保护，仅适用于可销毁的受控虚拟机。
