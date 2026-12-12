---
name: pro-computer
description: 🖥️ 电脑桌面使用 / pro-computer / 使用电脑 / 操作电脑桌面软件。仅在用户明确要求或明确授权 AI 使用电脑，或点名 pro-computer / cua-driver 时触发，AI 不得自行触发或动手操作桌面（即使任务必须操作 GUI，也须先请用户明确授权）。触发后先拦截可走 Shell/CLI/API、pro-browser、pro-mobile 的任务，确需桌面 GUI 时默认走 Cua Driver CLI + Skill 路线，只说明安装步骤，不自行安装。
---

# Pro Computer

**只由用户主动触发，AI 不得自行决定使用电脑。** 触发条件只有一种：用户明确要求或明确授权 AI 使用电脑 / 操作桌面软件（如“你直接操作我电脑打开……”“你可以用电脑去点一下这个桌面软件”“帮我在电脑桌面上操作……”），或用户点名 `pro-computer` / `cua-driver`。

用户只提出目标、排查或测试请求（如“帮我修下这个 Electron 应用保存没生效”“把这个软件的数据导出成 CSV”）不算授权，即使任务客观上必须操作桌面 GUI 才能完成：先用代码、Shell、CLI、API 或测试排查；确认必须操作桌面才能继续时，停下来说明要操作哪个桌面应用和动作，等用户明确同意后再执行。单次授权只作用于当前明确说明的任务，不自动延续到后续无关任务。

本 skill 在触发后教 AI 先拦截不该走界面的任务，再走对路线、优先后台操作并守住桌面安全边界；具体命令语法与元素定位技巧交给官方 `cua-driver` skill 或 CLI 自省，不在此重复维护。

## 选路

| 场景 | 路线 | 理由 |
|---|---|---|
| 用户明确要求或授权 AI 使用电脑：调试本机桌面应用（Electron、Tauri、WPF、WinUI、AppKit、SwiftUI 等）、操作无 API / CLI 的桌面软件、排查桌面窗口与界面状态 | **Cua Driver（纯 CLI + Skill，默认）** | 通过 `cua-driver call` 按需驱动桌面，不常驻占用代理 MCP 上下文，跨 Windows / macOS / Linux，且支持窗口级后台操作、不抢用户键鼠。 |
| 同上，且当前会话已显式挂载 `cua-driver` MCP 工具 | **直接使用会话已有的 `cua-driver` MCP 工具** | 尊重用户既有配置，照常遵守本 skill 的后台优先与安全边界；无需为此改动 MCP 配置。 |
| 读写文件、跑命令、调 HTTP API、改配置、查进程或日志 | 不用本 skill | 直接走 Shell / CLI / API / 文件工具；绝不绕路点击桌面界面。 |
| 打开网页、本地前端预览、表单测试、网页抓取或登录态 Web 操作 | 不用本 skill | 交给 `pro-browser`（或公开资料走搜索 CLI）；只有桌面应用内嵌 WebView / Electron 桌面行为或跨桌面窗口协作时才走本路线。 |
| 操作手机真机、模拟器或移动 App | 不用本 skill | 交给 `pro-mobile`。 |

判断顺序：

0. **先确认授权**。按开头的触发条件核对；没有明确授权就停在这一步，不启动桌面控制。
1. **再判断是否真的需要桌面 GUI**。即使用户允许使用电脑，凡是能通过 Shell、CLI、API 或直接读写文件完成的工作，仍一律不走桌面 GUI；纯网页任务交给 `pro-browser`，手机任务交给 `pro-mobile`。
2. **确认桌面路线可用**。若当前会话已有 `cua-driver` MCP 工具，可直接按本 skill 的安全边界使用；否则默认走 `cua-driver` CLI 路线。
3. **一步探测就绪与目标**。走 CLI 路线时直接执行 `cua-driver call list_apps`，一步同时确认守护进程在线并获取目标应用 PID；仅在命令不存在、返回空或报错时，再运行 `cua-driver status` / `cua-driver doctor` 排查，避免每次开局重复四连自检。
4. **未安装或未就绪时停下引导**。找不到 `cua-driver` 命令、守护进程未就绪、处于代理沙箱 / 隔离桌面会话无法看到真实桌面、缺少 macOS 辅助功能 / 录屏权限，或 `cua-driver doctor` 报告桌面不可达时，按 [安装与准备](./references/install.md) 告诉用户如何准备（并提醒安装后默认关闭匿名统计 `cua-driver telemetry disable`）；**不自行下载安装、不静默改写代理 MCP 配置、也不强行换用其他未授权的模拟键鼠脚本**。

## Cua Driver（CLI + Skill 模式）

- **与官方 `cua-driver` skill 的分工（按需查阅，不重读大文档）**：
  - 本 skill 收录高频稳定的快捷调用约定，常规桌面任务直接按下方约定执行即可，不必每次重读官方几十 KB 的参考文档或反复跑 `list-tools`。
  - 遇到拖拽、菜单、批处理、权限等特定主题时，优先按需调用 `cua-driver call get_guide '{"topic":"<topic>"}'`（可选 `overview`、`batching`、`drag`、`menus`、`permissions`）只拉取对应小节；查询未知工具参数用 `cua-driver describe <tool>`；确需查阅平台细则时，再用 `cua-driver skills path` 定位本地副本按需读取对应章节。
  - 若环境中同时挂载了官方 `cua-driver` skill：**显式触发要求、选路、前置拦截、后台优先与安全边界以本 skill 为准**；具体调用语法与平台技巧以官方 skill 为准。
- **快捷高效约定（省上下文、减调用次数）**：
  - **聚焦核心工具集**：日常桌面操作优先围绕核心工具展开（`list_apps`、`list_windows`、`get_window_state`、`click`、`set_value`、`type_text`、`press_key`、`hotkey`、`scroll`、`verify_state`、`run_steps`、`run_script`），不必每次先跑 `list-tools` 遍历全部 50+ 工具。
  - **按需裁剪树与图**：优先用 `get_window_state({pid, window_id, query:"..."})`（可配合 `max_elements` / `max_depth`）窄读窗口树，找不到再放宽；只需刷新 `element_token` 而不看画面时传 `include_screenshot:false`；只需截屏且保留旧 token 有效时传 `include_accessibility_tree:false`。
  - **按 `element_token` 与 `set_value` 优先**：始终使用快照返回的 `<snapshot_id>:N` token，不用裸序号或盲猜坐标；后台输入框填值优先用无障碍 `set_value`（比逐字击键更稳且不依赖焦点），仅在无障碍树缺失的画布或自绘区域才回落到像素坐标。
  - **用 `run_steps` 合并动作与观察**：将已知的连续步骤（填多个输入框 + 点击 + 观察变化）合并进一次 `run_steps({steps:[...], observe:{}})` 调用（首错即停且只返差异，后面不再单独补读）；需要循环、条件分支或重试时改用一次 `run_script`。
  - **增量复读**：再次读取同一窗口时传 `since:"latest"` 只拿变化行，避免反复拉取整棵树。
  - **检查点核验**：在关键状态变化后和收尾前用 `verify_state` 或一次窄读确认结果，不每点一下就全量核验；不跨步或跨会话复用失效 token。
  - **只关会话不关常驻服务**：任务结束调用 `end_session` 清理本次会话，**不要**对共享常驻守护进程运行 `cua-driver stop`。
- **调用方式与后台优先**：
  - 纯 CLI 路线通过 `cua-driver call <tool> '<json>'`（无参数工具直接 `cua-driver call <tool>`）经由运行中的守护进程调用，避免常驻占用代理 MCP 上下文。
  - 若 `cua-driver call list_apps` 报错、返回空或长时间无响应，先查 `cua-driver status` 与 `cua-driver doctor`（注意：退出码为 0 不代表桌面完全就绪，需阅读全部 warning）。若报告处于隔离桌面句柄（例如 Windows 上 `thread_desktop` 不是 `Default` 且 `EnumWindows visible: 0 windows`）或无法弹出 UAC 注册自启，**不要**在代理沙箱或隔离桌面子进程中强行启动 `cua-driver serve` 或反复重试 `cua-driver call`；按 [安装与准备](./references/install.md) 引导用户在真实桌面会话的终端中启动守护进程后再继续。
  - 优先使用窗口级后台操作，保持用户当前工作窗口、鼠标和键盘焦点不被抢占。目标应用已打开时直接用 `list_apps` / `list_windows` 定位，不重复调用 `launch_app`；注意 `launch_app` 与 `invoke_menu` 在部分平台上可能把窗口拉到前台。部分应用、桌面级输入或特定 Linux 合成器只支持前台交互；确需激活窗口或切到前台操作时，执行前先告知用户会短暂影响其前台焦点。

## 边界

本机桌面通常带有用户的真实登录态、聊天软件、终端、本地文件和系统权限。以下边界都以用户已明确允许使用电脑为前提：

- **只读操作**（列出应用与窗口、读取窗口状态与元素树、查看应用输出、截图排查问题）：在任务范围内可直接做。
- **开发操作**：启动、观察或交互正在开发的本地桌面应用可在任务范围内直接做；关闭或终止**非本次运行启动**的应用进程前，须先说明影响并取得用户同意。
- **对外写入与高风险动作**：即使用户允许使用电脑，在桌面应用中发送消息或邮件、提交表单、下单支付、删除数据、修改系统设置或清理应用数据，仍需要用户对目标、动作和影响的明确授权；一般性的“用电脑帮我看看 / 排查一下”不构成写入授权。
- **登录、凭据与系统安全弹窗**：登录、验证码、二次验证、密码管理器、Windows UAC / 管理员提权窗口（低权限进程无法向提权窗口注入输入）以及 macOS 安全与隐私确认弹窗（`security_prompt_protected`），一律交给用户在屏幕上亲自完成；AI 不索要、不记录、不复述凭据。
- **权限模式硬约束**：保持在默认 `standard`（或用户显式配置的 `bounded`）权限模式下工作；**禁止**为省事或绕过系统保护而建议或开启 `unrestricted` / `--dangerously-bypass-approvals`。
- **隐私与文件落盘**：桌面截图和元素树可能包含通知、聊天记录与其他窗口的隐私内容。汇报只摘录与任务相关的部分；保存截图或录屏到项目目录前须先征得用户确认，避免误提交到仓库。
- **视觉验收**：应用的外观、布局、动画和配色由用户在桌面应用中亲自验收。AI 只负责核验非视觉项（应用能否启动、控件是否存在、交互流程是否走通、状态是否正确变化），不以自己的截图判断代替用户验收，除非用户明确要求。
- 本 skill 不授予额外权限：安装软件、修改代理配置、开启系统权限、配置守护进程开机自启或修改权限策略，均属于 skill 之外的准备工作，由用户执行或在用户明确授权后执行。

## 汇报

说明使用的路线（`cua-driver` CLI 或会话已有 MCP）、操作了哪些桌面应用和窗口、执行了哪些只读检查与写入动作、是否切换过前台焦点、是否有残留打开的窗口，以及用户需要在应用界面上亲自验证的内容。
