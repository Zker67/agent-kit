---
name: pro-mobile
description: 📱 手机使用。agent 需要操作手机、模拟器或移动 App 时触发（无论用户是否提到手机）：运行调试 App、点击输入、截图、读界面、看日志崩溃、替用户在真机上查信息或发消息等。按用途与平台选路（日常用手机和 iOS 用 Pinky，Android 开发用 Android CLI，adb / simctl 兜底）并守住安全边界。仅做网页响应式预览时不触发。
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
3. **探测一步**，同时确认工具可用和设备在线：

   | 路线 | 探测 | 通过后读 | 失败时读 |
   |---|---|---|---|
   | Pinky | 会话里有 `phone_*` 工具即通过；没有时运行 `devices` 命令看是否装了、手机是否在线：Windows `"$LOCALAPPDATA/Programs/Pinky/Pinky.exe" devices`，macOS `pinkyctl devices` 或 `/Applications/Pinky.app/Contents/MacOS/Pinky devices`（不要用 `pinky`，会撞上 coreutils 的同名命令） | [Pinky 用法](./references/pinky.md) | [安装与准备](./references/install.md) 的 Pinky 一节 |
   | Android CLI | 一条命令查四项：`android -V && adb devices -l && grep -x -- --no-metrics ~/.androidrc && adb shell pm path com.android.cli.interact.instrumentation`（多台设备时 `adb -s <序列号> shell ...`） | [Android CLI 用法](./references/android-cli.md) | 按断在哪一项读 [安装与准备](./references/install.md) 的对应小节：`android` 不存在 →「安装」；`.androidrc` 没有 `--no-metrics` →「关闭数据收集」；最后一步没有输出（设备上没有辅助程序）→「第一次在设备上使用」；最后一步报 `no devices` 或 `unauthorized` 是设备没连好，读 [连接设备](./references/connect.md) |
   | adb / simctl | `adb devices -l`；iOS 模拟器 `xcrun simctl list devices booted` | [命令路线](./references/adb.md) | [安装与准备](./references/install.md) 的「其他前置工具」 |

   探测全部通过就只读用法文件，不读安装文档；安装文档里的事处理完一次，下次探测就会通过。工具在、设备不在（列表为空、`unauthorized`、`offline`、无线调试掉线）时读 [连接设备](./references/connect.md)。
4. **开局报路线**：动手前先用一行告诉用户选了什么，例如“路线：Android CLI · 一加 13（723c470e）· 真机”或“路线：Pinky · iPhone 15 · 真机 · 只读”。
5. 按所选路线的用法文件操作。

### 探测失败时

- **Pinky 没装或没接入当前 agent**：按安装文档推荐接入并讲清代价，接入后要新开会话。当前任务先降级：安卓走 Android CLI（没有就 adb）并照常遵守「边界」；苹果在 macOS 上只能用 `xcrun simctl` 操作模拟器（截图、装包、打开链接，不能点击），在 Windows 上做不了，如实告诉用户。
- **本机没有 `android`**：按安装文档建议安装，由用户执行或在用户同意后执行。安装完成前当前任务先走 adb。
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
- **视觉验收**：界面外观、动画和配色由用户在设备上验收。AI 可以检查非视觉项：是否崩溃、日志报错、元素是否存在、流程能否走通；不以自己的截图判断代替用户验收，除非用户明确要求。
- 本 skill 不授予额外权限：安装软件、写入配置、联网和付费服务仍按宿主规则和用户授权执行。

## 汇报

说明使用的路线和设备（型号或序列号、真机或模拟器），做了哪些操作、哪些属于写入，以及用户需要在设备上亲自验证的内容。
