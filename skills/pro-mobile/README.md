# pro-mobile

agent 需要操作手机、模拟器或移动 App 时触发，按用途、手机平台和电脑系统选路：

| 用途 | 手机 | Windows 电脑 | macOS 电脑 |
|---|---|---|---|
| 日常帮用户用手机（查信息、看消息、发消息、下单等） | 安卓 / 苹果 | Pinky | Pinky |
| 开发调试 App | 安卓 | Android CLI，`adb` 兜底 | Android CLI，`adb` 兜底 |
| 开发调试 App | 苹果 | Pinky | Pinky，`xcrun simctl` 兜底 |

- 没说是安卓还是苹果、项目里也看不出来时，先问用户，不猜。
- 按 [选路与探测](./SKILL.md) 只检查本次要用的能力。Android CLI 查文档、构建或预览无需连接手机；操作设备时列出目标，多台时明确指定序列号。动手前一行报出路线和目标。
- [Pinky](https://github.com/DIYgod/pinky) 是唯一挂 MCP 的路线：它只提供 MCP，付款确认、银行类 App 屏蔽和验证码打码由它强制执行。安装和接入由用户在 Pinky 里完成。
- Android CLI 是 Google 官方工具，本机安装；日常操作按 pro-mobile 自己的常用做法，官方 `android-cli` skill 只按需查 CLI 在本机缓存里的某一节，不整篇读、不往项目里写文件。
- `adb` 负责 Android CLI 没有的日志、崩溃缓冲区、`adb reverse` 和录屏，也是用户不想安装时的兜底；`xcrun simctl` 在 macOS 上兜底 iOS 模拟器（不能点击）。

USB 调试和无线调试是同一条真机路线，连接方法按需读取。

参考文档中的安装路径、命令和参数都已核实（Android CLI 1.1.17123800、Pinky v2026.1208.9，2026-12），agent 照做即可，不必重新探索。Android CLI 的设备命令只核实了参数，Pinky 只核实了文档和 Windows 上的 `devices` 命令，都未接设备实测；Pinky 的作者把项目标为 pre-alpha。

## 内容索引

文档分三层，正常使用只读前两层：

| 层 | 入口 | 什么时候读 | 内容 |
|---|---|---|---|
| 1 | [SKILL.md](./SKILL.md) | 每次 | 选路表与判断顺序、各路线的探测命令和该读哪份文件、设备选择、使用边界。 |
| — | [Windows PowerShell](./scripts/probe.ps1) / [macOS Bash](./scripts/probe.sh) | 按路线运行 | `android-local` 仅查本机，`android [序列号]` 加查设备和辅助程序，`pinky` 仅列设备。 |
| 2 | [Pinky 用法](./references/pinky.md) | 选了 Pinky 且会话有 `phone_*` 工具 | 基本循环、结果状态处理、和授权边界的关系、开发调试 iOS App。 |
| 2 | [Android CLI 用法](./references/android-cli.md) | 选了 Android CLI 且探测通过 | 常用做法、按需查官方 skill 的哪一节、边界。只写每次都用得上的内容。 |
| 2 | [命令路线](./references/adb.md) | 兜底，或要用日志、`adb reverse`、录屏 | `adb` 与 `xcrun simctl` 常用命令。 |
| 3 | [安装与准备](./references/install.md) | 探测失败：没装、没接入、要升级、第一次在设备上用 | Pinky 安装接入与代价，Android CLI 安装、升级、关闭数据收集、第一次在设备上使用（会装的辅助程序）、官方 skill 缓存、项目级安装官方 skill，其他前置工具。 |
| 3 | [连接设备](./references/connect.md) | 工具在、设备不在 | USB 调试、无线调试（配对与重连）、Android 模拟器、iOS。 |
| — | [行为用例](./evals/evals.json) | 维护时 | 选路、设备、授权边界的行为用例。 |

## 使用

- “帮我看看手机上最近一笔外卖订单送到哪了。”（会话已有 `phone_*` 工具）→ 用 Pinky，只看不改时以只读方式连接。
- “帮我在手机上看看今天的日程。”（没说是什么手机）→ 先问安卓还是苹果。
- “在模拟器上跑一下登录流程，看看会不会崩。”（Android 项目）→ 用 Android CLI，按常用做法操作；本机没装 CLI 时建议安装。
- “在 iPhone 上测一下新的设置页。”（macOS，iOS 项目）→ 用 Pinky：Xcode 构建，`phone_app` 装到真机，`phone_logs` 看日志；Pinky 没接入时推荐接入，模拟器先用 `simctl` 截图、装包。
- “我什么都不想装，帮我截个图看看现在手机上是什么界面。” → 命令路线。
- “无线调试连不上了。” → 按连接设备排查并重连。
