# 安装与准备

仅在 [探测](../SKILL.md) 未通过、用户询问安装或版本问题、需要配置或升级时读对应小节。

安装软件、写入用户目录或 agent 配置都属于 skill 之外的准备工作：AI 说明步骤、影响和验证方法，由用户执行，或在用户明确同意后执行。工具官方 skill 里“找不到就直接安装”之类的说法不跟随。

## Pinky

本节基于 Pinky v2026.1208.9 的 README 与 `docs/mcp.md` 核实（2026-12）；Windows 上的 `Pinky.exe devices` 实测可用。

### 探测结果

没有 `phone_*` 时运行 [探测脚本](../SKILL.md) 的 `pinky` 模式。需要单独排查命令时，Windows PowerShell 用 `& "$env:LOCALAPPDATA\Programs\Pinky\Pinky.exe" devices`；macOS 用 `pinkyctl devices` 或 `/Applications/Pinky.app/Contents/MacOS/Pinky devices`。只列设备，不启动 MCP。

| 结果 | 含义 | 处理 |
|---|---|---|
| `devices` 命令不存在 | 没装 | 按「推荐接入」说明安装和使用影响 |
| 能列出手机，会话里没有 `phone_*` 工具 | 装了，没给当前 agent 接入 | 请用户在 Pinky 里 Connect，然后新开会话 |
| 手机显示 Offline | 手机没连上 | 请用户插线或在 Pinky 的手机页面按提示处理 |

### 安装与接入

1. 从 [Releases](https://github.com/DIYgod/pinky/releases/latest) 安装：macOS 用 dmg 或 `brew install --cask diygod/tap/pinky`；Windows 用 `pinky-setup-<版本>-amd64.exe`，不需要管理员权限，安装包还没签名，SmartScreen 会拦，要点「更多信息 › 仍要运行」。
2. 在 Pinky 里 **Add phone** 连上手机：
   - Android：打开 USB 调试，Pinky 自带 adb，并会提示在手机上装它的配套 App（读屏更快、能输入任意语言）。
   - iPhone：信任电脑、打开开发者模式；Windows 要先装 Apple Devices（或 iTunes）。能做什么看 iOS 版本：
     - iOS 27 及以上：手机上不用装东西。
     - iOS 17.4 到 26：要在装有 Xcode 的 Mac 上给手机装一次 Pinky 的 iPhone App（Pinky 里点 Install Pinky on the iPhone，或 `pinkyctl helper install`）。免费 Apple ID 签名 7 天过期要重装，付费开发者账号一年。不装只能看屏和打开 App，不能点击输入。
     - iOS 16 到 17.3：要先用 Xcode 配好 WebDriverAgent。
   - iOS 模拟器（仅 macOS）：Add phone › Virtual phone 里 Start。
3. 在 Pinky 的 **Settings › Agents** 点对应 agent 的 **Connect**，然后新开会话，才会出现 `phone_*` 工具。

手动接入时，MCP 命令是 `pinkyctl mcp`；Windows 上用程序本身的路径 `%LOCALAPPDATA%\Programs\Pinky\Pinky.exe mcp`。不要写成 `pinky mcp`：`pinky` 和 GNU coreutils 的同名命令冲突。没有手机想先试用，可以用 `pinkyctl mcp --fake`（两台演示手机）。

### 推荐接入

推荐安装或 Connect 时简述以下影响，设备限制只说与当前组合相关的部分。由用户在 Pinky 里完成接入，之后新开会话。

- **保护措施**：Pinky 强制执行付款确认、银行类 App 屏蔽和验证码打码。改用 Android CLI 或 adb 时缺少这些保护，仍要遵守授权和隐私边界。
- **开发阶段**：推荐接入时说明 Pinky 仍是 pre-alpha。Windows / Linux 连 iPhone、iOS 26 及以下的真机，作者还没全部实测。遇到这些组合，明确说明验证范围和上文对应的安装前提。
- **会写用户级配置**：Connect 用 `claude mcp add --scope user`、`codex mcp add` 等把 MCP 加进 agent 的用户级配置（改之前会备份原文件），并把 Pinky 的 `SKILL.md` 放进用户级 skill 目录（Claude Code 是 `~/.claude/skills/pinky/`，多数其他 agent 是 `~/.agents/skills/pinky/`），Pinky 升级时会自动更新这份指南。MCP 命令写的是本机程序路径，绑定用户本人的手机，不适合放进项目仓库。所以接入交给用户在 Pinky 里点 Connect，AI 不替用户改 agent 配置。
- **默认上报匿名统计和崩溃报告**：可以在 Settings › Privacy 关闭，或设置 `DO_NOT_TRACK=1`。Pinky 说明不会上报屏幕、输入的文字、App 名和 PIN。
- **默认自动更新**。
- **没有 Xcode 的电脑连 iPhone**：Pinky 可以从第三方镜像（doronz88/DeveloperDiskImage）下载开发者磁盘镜像，只在用户点 Download 时才下载，并校验文件。

## Android CLI

本节基于 Windows 上的 Android CLI 1.1.17123800 核实（2026-12）。Android CLI 装在用户本机，和 `adb` 一样属于开发环境工具，不做项目级安装。

### 安装

| 系统 | 安装 |
|---|---|
| Windows | `winget install -e --id Google.AndroidCLI` |
| macOS Apple 芯片 | `curl -fsSL https://dl.google.com/android/cli/latest/darwin_arm64/install.sh \| bash` |
| macOS Intel | `curl -fsSL https://dl.google.com/android/cli/latest/darwin_x86_64/install.sh \| bash` |
| Linux x86-64 | `curl -fsSL https://dl.google.com/android/cli/latest/linux_x86_64/install.sh \| bash` |

官方也提供 Homebrew 和 apt-get 安装，见 [下载页](https://developer.android.com/tools/agents)。

- winget 安装后会修改 PATH，需要新开终端才能直接用 `android`；当前终端可用完整路径 `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Google.AndroidCLI_*\android.exe`。
- 首次运行会解压内置组件并显示 SDK 许可协议。推荐安装时说明默认收集使用统计，单次用 `--no-metrics` 关闭，长期设置见「关闭数据收集」。
- 不运行 `android init`：它会把官方 skill 装进所有检测到的 agent 的用户级目录，属于全局安装。

### 升级

升级建议要区分两处：本机 CLI 用 `android update`，项目若安装过官方 skill，还应按「项目级安装官方 skill」同步更新。只读本机缓存的项目无需改动。仅询问版本或是否需要升级时，给出建议，不执行更新。

- 安装包（winget、Homebrew 等装的）只是一个启动器，真正的 CLI 由它解压和自我更新。`android update` 检查并下载最新版，输出 `Successfully updated from version A to version B`，已是最新时输出 `Already up-to-date`。
- 自我更新不经过包管理器，所以 `winget list` 记的版本号可能落后。查版本以 `android -V` 为准；`android info` 里的 `launcher_version` 是启动器版本，`version` 才是 CLI 版本。
- 升级后第一次运行会重新解压内置组件，属于正常现象。

### 关闭数据收集

探测里 `.androidrc` 没有 `--no-metrics` 时读这里。Android CLI 默认上报命令、子命令和参数名（不含参数值）。长期关闭用官方支持的 `~/.androidrc`（Windows 为 `%USERPROFILE%\.androidrc`）：每行写一个参数，每次调用都会自动带上，写一行 `--no-metrics` 即可。文件在用户目录，写入前先取得同意。

用户不同意写入时，本次会话的每条 `android` 命令都自己加 `--no-metrics`（如 `android --no-metrics layout`）。文件里有一行写错时 CLI 只给警告 `failed to parse .androidrc`，整个文件可能不生效，按没写处理。

### 第一次在设备上使用

探测里设备上还没有辅助程序 `com.android.cli.interact.instrumentation` 时读这里。第一次在一台设备上读界面（`android layout`）时，CLI 会往设备装这个辅助程序，输出 `Installing layout instrumentation server...`，作用是让 CLI 能读取界面树；CLI 升级后会再更新一次。在用户的真机上，开始前先告诉用户会装这个程序和它的作用，再继续；模拟器上直接继续。

### 官方 skill 缓存

用法文件指向的官方 skill 缓存 `~/.android/cli/skills/devtools/android-cli/SKILL.md` 不存在时读这里：运行 `android skills list`，它会下载全部官方 skill 再列出；路径对不上时用 `find ~/.android/cli/skills -path '*android-cli*' -name SKILL.md` 查找。缓存位置是在 Windows 上实测得到的，官方文档没有写。仍然没有，再考虑下面的项目级安装。

### 前置条件

- 操作真机和模拟器仍需 Android SDK Platform Tools（`adb`），并把它加入 PATH。
- `android info` 显示 CLI 使用的 SDK 路径。路径不存在、而用户已有 SDK 时，用 `--sdk=<path>` 指定，或写入 `.androidrc`；`android sdk` 会安装或改动 SDK 组件，执行前先说明。

### 项目级安装官方 skill

平时按需查本机缓存的官方 skill（见 [Android CLI 用法](./android-cli.md) 第 2 节），不往项目里写。只在缓存读不到，或用户希望项目长期带着这个 skill（例如协作者也要用）时才装进项目。写入的是项目文件，先告诉用户会新增哪个目录，用户同意后再写：

```bash
android skills add android-cli --project=. --agent=claude-code,codex
```

- 一定要带 `--agent`。不带时会装给所有检测到的 agent；也不要用 `--all`，它会装上全部官方 skill。

| 宿主 | `--agent` | 写入目录（已核实） |
|---|---|---|
| Claude Code | `claude-code` | `.claude/skills/android-cli/` |
| Codex | `codex` | `.agents/skills/android-cli/` |
| Cursor | `cursor` | `.agents/skills/android-cli/` |
| Gemini CLI | `gemini` | `.agents/skills/android-cli/` |

其他宿主用 `android skills add -h` 和报错信息中列出的 agent 名称，写入后核对实际目录。新写入的 skill 可能要新会话才会被宿主自动加载；当前会话直接读取刚写入的 `SKILL.md` 即可。

查看和更新：

```bash
android skills list --project=. --agent=claude-code,codex
android skills update android-cli --project=. --agent=claude-code,codex
```

## 其他前置工具

| 工具 | 用途 | 准备 |
|---|---|---|
| `adb`（Android SDK Platform Tools） | Android 列设备、日志、`adb reverse`、录屏，兜底路线 | 安装 Platform Tools 并加入 PATH，新开终端后 `adb version` 验证 |
| Xcode | 构建 iOS App、iOS 模拟器、`xcrun simctl` | 仅 macOS，从 App Store 安装后打开一次完成组件安装 |
