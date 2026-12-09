# Pinky 用法

日常帮用户用手机（安卓或苹果）和开发调试 iOS App 的路线。会话里有 `phone_*` 工具时读本文件；没有时改读 [安装与准备](./install.md) 的 Pinky 一节。

[Pinky](https://github.com/DIYgod/pinky)（DIYgod/pinky，Apache-2.0）是一个桌面程序，让 agent 操作用户的 iPhone 或 Android 手机，用户在电脑上看着。付款等危险步骤要用户在 Pinky 窗口里点允许；银行、钱包、密码管理器类 App 对 agent 不可见；验证码会被打码。这些规则由 Pinky 强制执行，agent 自己没法批准或绕过。它是 pro-mobile 唯一挂 MCP 的路线：Pinky 只提供 MCP 接口，官方 CLI `pinkyctl task run` 是把整个任务交给 Pinky 内置模型（花用户自己的 API Key），不是逐步操作。

Pinky 接入时会装上自己的 `SKILL.md`；工具参数以它和会话中的工具说明为准，授权边界以 pro-mobile 为准。本文件基于 Pinky v2026.1208.9 的文档核实（2026-12），未接设备实测；作者把项目标为 pre-alpha。

## 1. 基本循环

1. `phone_connect { task: "查一下上周的外卖订单" }`。`task` 是用户在 Pinky 里看到的任务名，写成用户看得懂的话。多台手机时传 `device`。只需要特定 App 时传 `apps: [...]`，Pinky 会拦住超出范围的跳转；只看不改时传 `read_only: true`。第一次连接时用户要批准这个 agent，返回 `approval_pending`。
2. 操作：`phone_launch`、`phone_tap`（按 ref）、`phone_type`、`phone_swipe`、`phone_key`。每次操作后会返回屏幕的变化，通常不用再调 `phone_observe`。读长列表用 `phone_read_list`，等加载用 `phone_wait_for`。已知的连续步骤用 `phone_batch` 合成一次调用（遇到第一个没完成的步骤就停；某步返回 `approval_pending` 时，从这一步起带上 `approval_id` 重发）。付款、发送、下单、删除、确认这类步骤不传 `settle_ms`。
3. `phone_release { outcome: "done", summary: "..." }` 结束任务。放弃时 `outcome` 写 `failed`，也要 release。

## 2. 结果状态

| 状态 | 处理 |
|---|---|
| `approval_pending` | 用户还在决定。用**完全相同**的参数加上 `approval_id` 再调一次；不换别的方式去做 |
| `approval_denied` | 用户拒绝或超时。读 `note`，不换方式重试，向用户汇报 |
| `blocked_by_policy` | 被规则拒绝。不用 adb、脚本或其他工具绕开；确实需要时用 `phone_request_approval` 问用户，或向用户说明 |
| `scope_denied` | 超出 agent 或任务的 App 范围。告诉用户，不扩大范围 |
| `uncertain` | 不确定有没有执行（例如点了发送后断线）。先 `phone_observe` 确认，绝不直接重做 |
| `stale` | 等待批准期间屏幕变了，这一步没有执行。重新观察再决定 |
| `device_locked` / `device_needs_setup` / `paused` / `user_took_over` | `phone_handoff { reason: "..." }` 请用户在手机上处理，等用户交还控制 |
| `stopped` | 用户按了停止。结束任务，不重新连接 |

## 3. 和「边界」的关系

Pinky 的确认是额外一层保护，不替代 pro-mobile 的授权规则：

- **对外写入照旧要授权**：发消息、发帖、下单、支付、改资料，先在对话里和用户确认目标、内容和动作，再去操作。Pinky 弹出确认时，告诉用户在 Pinky 窗口里点允许。用户设置了「始终允许」的步骤不会再弹窗，做完要告诉用户做了什么。
- **登录与验证码**：Pinky 不让 agent 输入密码和验证码，验证码也会打码。需要时用 `phone_handoff` 请用户自己输入，不索要、不复述。
- **银行、钱包类 App**：默认对 agent 隐藏。任务确实需要时，`phone_launch` 打开它，由用户决定是否允许本次任务使用。
- **安装、卸载、改设备开关**：`phone_app` 的 install / uninstall 无论 Safety 怎么设置都会请用户批准（用户可以选择本次任务内或以后同一 App 不再询问）；`phone_device` 改旋转、深色模式、定位在真机上也要用户批准，任务结束后 Pinky 会自动还原。在对话里仍按「边界」先说明影响。
- **截图和报告**：`phone_observe { save }` 和 `phone_release { export: true }` 写到 Pinky 在电脑上的数据目录。要复制进项目目录前先确认，避免把隐私提交进仓库。
- **不调用 `phone_task_run`**：它把任务交给 Pinky 内置的 agent，用用户在 Pinky 里配置的模型和 API Key，会产生费用。只在用户主动要求时使用。
- **问题反馈**：Pinky 的 `SKILL.md` 会让 agent 建议用户去报 issue。按它的要求去掉个人信息，并且只在用户同意后由用户提交或经用户确认后提交。
- **不换工具绕开 Pinky**：用 Pinky 时，同一台手机不再用 adb 或 Android CLI 操作；Pinky 拒绝或用户拒绝的事，不换别的工具去做。

## 4. 开发调试 iOS App

Pinky 不构建 App，构建交给 Xcode 或项目框架（`xcodebuild`、`flutter build ios`、`npx expo run:ios` 等）。Pinky 负责装到手机上、操作、看日志：

| 步骤 | 真机 iPhone | iOS 模拟器（仅 macOS） |
|---|---|---|
| 启动设备 | 连好后在 Pinky 里在线 | 由用户在 Pinky 的 Add phone › Virtual phone 里 Start，之后像手机一样出现；agent 没有启动模拟器的工具 |
| 装包 | `phone_app { action: "install", paths: [...] }`：开发签名的 `.ipa` 或 `.app` 目录，要先复制到这台手机在电脑上的文件夹（`phone_files` 返回的路径），路径相对这个文件夹；描述文件要包含这台 iPhone | Pinky 返回 `unsupported`，改用 `xcrun simctl install booted <App.app 路径>` |
| 操作 | 第 1 节的基本循环 | 同左 |
| 日志与崩溃 | `phone_logs { app, kind: "logs" \| "crashes" }`：只读这个 App 自己的日志；iPhone 不保留历史，第一次调用后才开始收集，先触发要看的操作再调一次；只收 `os_log` / `Logger` / `NSLog`，不收 `print` | `xcrun simctl spawn booted log stream --predicate 'process == "<App 名>"'`（`phone_logs` 对模拟器的支持文档没写明，以实际返回为准） |
| 旋转、深浅色、定位 | `phone_device`：手机上要装了 Pinky 的 iPhone App，否则返回 `unsupported`；真机上每次改动要用户批准，任务结束自动还原 | `phone_device`：一般不用批准，任务结束自动还原 |

开发签名的 App（Xcode 直接装上的调试版）读日志不用用户批准；装包和卸载每次都要用户批准，选「本次任务内允许」后，同一签名的同一 App 再装不再询问，适合“改代码、构建、装、测”循环。

Pinky 没接入时：macOS 上 `xcrun simctl` 只能截图、装包、启动、打开链接和看日志，不能点击和读元素树，见 [命令路线](./adb.md)；Windows 上无法操作 iPhone。
