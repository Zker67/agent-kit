# Android CLI 用法

开发调试 Android App 的首选路线。[SKILL.md](../SKILL.md) 的探测全部通过后读本文件；任何一项没通过，先按 [安装与准备](./install.md) 处理。

Android CLI（`android` 命令，[官方文档](https://developer.android.com/tools/agents/android-cli)）是 Google 面向 agent 提供的 Android 开发命令行工具。日常操作按本文件的做法来，点击和输入以本文件为准（官方 skill 只教 `adb shell input` 加坐标）；官方 `android-cli` skill 只在第 2 节列出的情况下按节查阅。基于 Windows 上的 1.1.17123800 核实（2026-12），`layout`、`screen capture` 在真机上实测过，其余命令核实了参数。

## 1. 常用做法

基本循环：先 `android layout` 读界面，再按选择器 `android input` 操作，每步后重新 `layout` 确认结果。界面没加载完就稍等再读，不盲点。

多台设备时，`layout`、`screen capture`、`run`、`install` 都加 `--device=<序列号>`；`input` 的 `--device` 写在子命令前，如 `android input --device=<序列号> tap 'text=登录'`。只有一台设备时会自动选择。

| 要做什么 | 怎么做 |
|---|---|
| 看当前界面 | `android layout`：默认只返回有文字或可交互的元素，`--full` 返回全部，`--flat` 输出平铺列表，`-o <file>` 写到文件。界面树里没有的内容（图片、WebView、游戏）再用 `android screen capture -o <file>` 截图看 |
| 点按钮 | `android input tap 'text=设置'`。选择器是逗号分隔的 `key=value`：`text`、`id`、`class`、`desc`，以及 `clickable`、`focused`、`enabled` 等布尔字段；字符串按不区分大小写的子串匹配，`/.../` 表示正则。匹配到多个时默认报错，收紧选择器（如加 `clickable=true`）或用 `--match=first`；元素稍后才出现时加 `--wait=<毫秒>` |
| 填输入框 | `android input text "<文本>" 'id=email'`：替换目标输入框的内容，`--submit` 顺带回车 |
| 滚动找元素 | `android input scroll '<容器选择器>' --dir=down --until='text=<目标>'`，滚到目标出现为止 |
| 滑动、返回、回桌面 | `android input swipe '<选择器>' --dir=left`；`android input key back`，还有 `home`、`recents`、`enter`、`tab`、`esc` 或 Android keycode |
| 界面树找不到元素 | `android screen capture --annotate -o shot.png` 给元素编号，看图确认编号，再 `adb shell input $(android screen resolve --screenshot shot.png --string "tap #3")` 点它 |
| 构建并运行 App | `android run`：在项目目录构建、部署并启动；已有 APK 用 `android run --apks=<路径>`，只装不启动用 `android install` |
| 看日志、崩溃 | Android CLI 没有对应命令，用 `adb logcat`，见 [命令路线](./adb.md) |
| 手机访问电脑上的开发服务器 | `adb reverse tcp:<port> tcp:<port>`，见 [命令路线](./adb.md) |
| 用模拟器 | `android emulator list` 看有哪些，`android emulator start <名称>` 启动（完全启动后才返回）。列表为空时要先 `android emulator create` 新建，这是写操作，先问用户；`remove` 删除模拟器同样先取得同意 |
| 查卡顿、掉帧、启动慢 | `android profiler systemtrace prepare` / `start` / `stop` 录制 Perfetto 系统跟踪，`android profiler heapdump capture` 抓堆转储；分析方法读官方 `android-profiler` skill（见第 2 节） |
| 在电脑上看着手机 | `android device hub` 打开投屏窗口 |

## 2. 按需查官方 skill

官方 skill 在本机缓存 `~/.android/cli/skills/devtools/android-cli/SKILL.md`（Windows 为 `%USERPROFILE%\.android\cli\skills\devtools\android-cli\SKILL.md`），共 700 多行，其中 400 多行是 `android help` 的完整输出。只在下表的情况下读对应的一节：先 `grep -n '^#' <路径>` 拿到各节标题的行号，再只读那一段。

| 需要 | 读哪一节 |
|---|---|
| 看懂 `layout` 返回的字段（`off-screen`、`hidden`、`disabled` 等） | `### UI Dump` |
| 用标注截图定位元素的细节 | `#### Annotated Screenshot` |
| 跑 Journeys（用自然语言写成的用户流程测试） | `## Running journey tests` 到 `## Doc searching` 之前 |
| 查官方 Android 文档 | `## Doc searching` |
| 某个命令的参数 | 不读那 400 多行，直接 `android <command> -h` |
| 点击、输入、安装 | 不读，以本文件为准 |

官方还有一批按主题划分的 skill，在同一缓存目录下：性能分析 `android-profiler`、ANR 排查 `anr-audit-and-fix`、AGP 9 升级 `agp-9-upgrade`、适配大屏 `adaptive` 等。任务正好对口时，用 `android skills find <关键词>` 查找，同样按节读需要的部分。缓存文件不存在时按 [安装与准备](./install.md) 的「官方 skill 缓存」处理。

## 3. 边界

- `android device remote` 预约 Google 数据中心的远程真机，需要 Google Cloud 项目和登录；`android auth` 登录 Google 服务；`android signals` 读取 Crashlytics 线上数据。这三项只在用户主动要求时使用，登录由用户完成。
- `android create` 生成项目、`android sdk install/remove` 改动 SDK、写 Journeys 文件，都是写入操作，执行前说明会改哪里。
- 截图和界面树的隐私规则与 [SKILL.md](../SKILL.md) 相同：截图和界面树默认放系统临时目录，用完删除；保存到项目目录前先确认。
