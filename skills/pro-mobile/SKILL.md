---
name: pro-mobile
description: 📱 操作手机、模拟器或调试移动 App，含 Android CLI 构建、Compose 预览和文档查询。日常代办和 iOS 开发用 Pinky，Android 开发用 Android CLI。仅检查网页窄屏布局时不触发。
---

# Pro Mobile

教 AI 在需要手机时选对路线、连上设备、守住边界。文档分三层，按需往下读：本文件负责选路、探测和边界；选定路线后只读那条路线的用法文件；探测失败（没装、没接入、要升级）才读安装文档。

## 选路

先定三件事：**用途**（日常帮用户用手机，还是开发调试 App）、**手机平台**（安卓还是苹果）、**电脑系统**（Windows 还是 macOS，AI 从运行环境自行判断）。再查表：

| 用途 | 手机 | Windows 电脑 | macOS 电脑 |
|---|---|---|---|
| 日常帮用户用手机（查信息、看消息、发消息、下单等） | 安卓 / 苹果 | **Pinky** | **Pinky** |
| 开发调试 App | 安卓 | **Android CLI**，`adb` 兜底 | **Android CLI**，`adb` 兜底 |
| 开发调试 App | 苹果 | **Pinky** | **Pinky**，`xcrun simctl` 兜底 |

只看网页在窄屏下的布局不用本 skill，交给浏览器路线；只有真机特有的问题（触摸、键盘、系统浏览器差异）才转回来。

### 判断顺序

1. **定用途**：在用户自己的手机上替用户做事（看消息、查订单、发消息、下单）是日常使用；运行、测试、排查正在开发的 App 是开发调试。
2. **定平台**：用户说了就照办；项目只有一个平台（只有 `AndroidManifest.xml` / `build.gradle` 是安卓，只有 `*.xcodeproj` / `*.xcworkspace` 是苹果）就按项目定。其余情况（只说了“手机”、Flutter / React Native 等跨平台项目、日常使用没提机型）先问一句“安卓还是苹果”，不猜。
3. **按任务探测**。脚本位于本 skill 的安装目录，Windows PowerShell 用 [`& "<skill-dir>\scripts\probe.ps1" android`](./scripts/probe.ps1)，macOS 用 [`bash "<skill-dir>/scripts/probe.sh" android`](./scripts/probe.sh)。按下表替换最后的参数。

   | 场景 | 探测 | 通过后读 |
   |---|---|---|
   | Pinky | 会话已有 `phone_*` 时直接用它列设备。没有时用 `pinky` 查安装与设备，列出手机不代表 MCP 已接入 | [Pinky 用法](./references/pinky.md) |
   | Android 只查文档、构建、预览 Compose、分析项目或管理模拟器 | `android-local` 只查 CLI 和统计配置，不要求 adb 或在线设备 | [Android CLI 用法](./references/android-cli.md) |
   | Android CLI 操作设备 | `android` 另查 `adb devices -l` 和辅助程序。多台时按任务选定后用 `android "<序列号>"`，不默认选第一台 | [Android CLI 用法](./references/android-cli.md) |
   | adb / simctl | 直接用 `adb devices -l` 或 `xcrun simctl list devices booted` | [命令路线](./references/adb.md) |

4. **开局报路线**。动手前一行说明路线、目标和权限，例如“Android CLI · emulator-5554 · 模拟器”“Pinky · 真机 · 只读”或“Android CLI · 仅本机构建”。

### 按需处理探测结果、安装和升级

- `device=select` 时按下方「设备」选定目标。没有设备或目标不可用（含 `unauthorized`、`offline`）读 [连接设备](./references/connect.md)。`failed` 表示命令失败，核对该步报错，不能当作未安装。
- `metrics=use-flag` 或 CLI 提示配置解析失败时，后续命令带 `--no-metrics`。仅在要长期配置或 `helper=missing` 且要读界面时，按 [安装与准备](./references/install.md) 的「关闭数据收集」或「第一次在设备上使用」处理。探测本身不安装辅助程序。
- **Pinky 没装或没接入当前 agent**：按 [接入说明](./references/install.md#推荐接入) 讲清 pre-alpha 阶段、保护措施、当前平台限制、配置变动和关闭统计的方法。当前任务先降级：安卓走 Android CLI（没有就 adb）并照常遵守「边界」；苹果在 macOS 上只能用 `xcrun simctl` 操作模拟器（截图、装包、打开链接，不能点击），在 Windows 上做不了，如实告诉用户。
- **Android 工具缺失或版本问题**：推荐 [安装](./references/install.md#安装) 时说明默认统计和关闭方法；讨论 [升级](./references/install.md#升级) 时区分本机 CLI 和项目内已安装的官方 skill，并说明如何从回执区分已更新与已是最新版。没有 `android` 时，设备任务可先走 adb，本机构建或文档查询可用项目现有构建命令或官方文档。不自行安装或升级。
- **用户不想安装**，或只需一两条命令：走 [命令路线](./references/adb.md)。

### 路线之间的分工

- Android CLI 路线里，日志、崩溃缓冲区、`adb reverse` 映射开发服务器和录屏仍用 `adb`，Android CLI 没有对应命令。
- 开发调试安卓时，即使会话里有 `phone_*` 工具，也优先 Android CLI：它能按选择器操作、构建部署、管理模拟器，Pinky 不能。
- 同一台手机同一时间只用一条路线：Pinky 任务进行中，不再用 adb 或 Android CLI 操作这台手机；Pinky 拒绝或用户拒绝的事，不换别的工具去做。
- 会话里已经挂了其他手机 MCP 工具（如 mobile-mcp 的 `mobile_*`）时，不主动使用；用户点名要用时再按其工具说明操作，照常遵守「边界」。

## 设备

- USB 调试和无线调试是同一条真机路线：连好后都只是 `adb devices` 中的一个序列号，后续用法相同。连接、配对和掉线处理见 [连接设备](./references/connect.md)。
- 开始操作前先列设备。有多台时明确指定一台并在开局路线里写出；不默认使用第一台。
- 用户没有指定时，开发调试优先用模拟器；需要真机特有能力（相机、推送、性能、厂商系统差异）或用户指定时用真机。日常使用就是用户自己的真机。
- iOS 模拟器只能在 macOS 上使用（依赖 Xcode），由用户在 Pinky 的 Add phone › Virtual phone 里启动后，Pinky 才能操作它。
- 找不到设备时，引导用户连接本地设备或启动模拟器。云端设备（如 Android CLI 的 `android device remote` 远程真机）需要账号登录、可能计费，只在用户主动要求时使用。

## 边界

真机通常是用户的私人手机，上面有真实账号、消息和隐私数据。

- **只读操作**（列设备、看界面元素、截图、读日志与崩溃、列出 App）在任务范围内可以直接做。
- **开发操作**：在模拟器上安装、启动、停止正在开发的 App 可以直接做；在真机上安装正在开发的 App 视为任务范围内操作，安装来源不明的安装包需先确认。
- **需要先说明影响并取得同意**：卸载 App、清除 App 数据、删除模拟器、修改系统设置、修改定位或剪贴板、恢复出厂设置，以及任何波及其他 App 的操作。
- **对外写入**：在用户账号下发消息、发帖、下单、支付、改资料，需要用户对目标、动作和影响的明确授权；一般性的“帮我看看”不构成授权。
- **登录与身份**：登录、验证码、二次验证、指纹或面容验证交给用户在手机上完成，`android auth` 等工具登录也由用户完成；AI 不索要、不记录、不复述凭据。
- **隐私**：截图和元素树可能带有通知、聊天和个人信息。汇报只摘录与任务相关的部分；保存截图或录屏到项目目录前先确认，避免误提交到仓库。
- **视觉验收**：界面外观、动画和配色由用户在设备上验收。AI 可以检查非视觉项：是否崩溃、日志报错、元素是否存在、流程能否走通。
- 本 skill 不授予额外权限：安装软件、写入配置、联网和付费服务仍按宿主规则和用户授权执行。

## 汇报

说明使用的路线和设备（型号或序列号、真机或模拟器），做了哪些操作、哪些属于写入，以及用户需要在设备上亲自验证的内容。
