# Changelog

## Unreleased

- [`pro-summary`](./skills/pro-summary/SKILL.md) 将“层层索引”作为项目文档同步指令，结合当前会话、工作区和近期提交更新相关说明，并与 `pro-plans` 同步已有计划进度。仅要求检查时保持只读。

- [`pro-refactor`](./skills/pro-refactor/SKILL.md) 将局部任务与[深度专项](./skills/pro-refactor/references/deep/README.md)分开。新增目标可达性、资源生命周期、并发与背压、压力与故障测试、界面回归和多轮优化的按需指南。保留原有 Skill 描述和全局开发规则。

- 将 `pro-struct` 升级为 [`pro-refactor`](./skills/pro-refactor/SKILL.md)，保留结构整理、组件化和安全归档，增加架构、技术债、性能与可靠性专项。见[迁移说明](./README.md#从-pro-struct-迁移)和[工程实践](./docs/practices/engineering/README.md)。

- 更新 `pro-stack` 中的 MyGo 信息至最新官方文档：官网与文档入口从 `mygo.egoist.dev` 迁至 `mygo.run`（补充移动端与浏览器 WebAssembly 入口）；更新平台覆盖说明（MyGo Web 页面与原生 UI 均已支持 iOS / Android 移动端，原生 UI 支持编译为 WebAssembly / WebGL 2 在浏览器运行，且原生 UI 窗口内可直接嵌入 Web 页面），同步更新客户端路线分工、确认项、`web-react.md` 与行为用例 12、14。

- 新增 [`pro-deadline`](./skills/pro-deadline/README.md)：为时间感知强的前沿编码模型（如 GPT-6.3 Astra、Claude Opus 5.5/5.6）提供任务截止时间与控时预算。本体内置基于 8,200+ 轮真实会话统计校准的 S0–S5 基准速查表、努力程度与慢动作修正因子、时长与具体时刻双写模板及 80% 止损收口规则；按需分层索引努力程度校准说明与四类参考案例（含网页/软件开发与游戏开发可玩切片迭代差异），并附 7 条行为用例。同步更新根 `README.md` 的 skill 数量、清单与目录结构。

- `pro-copy` 泛化并重命名为 `pro-research`：从“搜索 GitHub 开源仓库”升级为统一的外部调研与学习方法论，覆盖开源仓库、官方文档、标准规范、社区经验、技术文章与案例；支持选型对比与综合学习两种输出形态。新建调研记录统一落到 `references/surveys/YYYY-MM-DD-<主题>.md` 并登记到 `references/README.md` 的「调研记录」表（兼容老项目已有的 `references/external-repos/surveys/`）；精读过的仓库与文档/社区资料分别登记到 `external-repos/` 与 `external-docs/`，统一记录参考点与排除原因。同步更新 `pro-newproj` 的 `references/` 骨架、`pro-stack`、`pro-idea`、`README.md` 与 6 条行为用例。

- Claude Code 环境新增[每日 Claude 内容重命名](./environments/claude-code/automations/daily-session-titles/README.md)，可在 CodeG 中单独配置，默认关闭。

- Codex 环境新增[可选自动化清单](./environments/codex/automations/README.md)和每日对话标题整理模板，默认关闭。

- Codex 和 Pi 示例默认使用 GPT-6.3 Astra `medium`，保留 GPT-6.2 Sol 供对照。Codex 计划模式使用 `high`，补全四个可独立使用的子代理角色示例，并更新模型档案。
- 精简 Codex 全局规则，补充独立判断、遇阻处理和按风险验证，保留界面核心偏好。外部 Skill 按可选能力说明。

- 把六个 skill 试跑中记录的含糊点改成明确规定，并同步相关用例的预期：
  - `pro-rule`：规则按主题归并（一个主题一个文件），按用户原意写、不添加条件；写完确认 `AGENTS.md` 有指向 `.agents/rules/` 的入口，项目只有宿主专属规则文件时不改它、只提醒；用户要记的其实是解法时直接按 `pro-exp` 继续；与 `pro-memory` 的分工给出判断标准。
  - `pro-struct`：给出方案后直接分步执行，删除或偏离用户路线的步骤除外；确认不再使用的文件默认移到 `unuse/` 并保留相对路径，用户明确说删除且文件受版本控制时才删；与用户划定的范围冲突时只停冲突的那一项并给出几种办法；不自行 commit；输出要求中易被读成 git commit 的措辞改掉。
  - `pro-plans`：先沿用仓库已有的计划形式；没有约定时多阶段或一屏读不完的用目录，单阶段用单文件；实施报告执行后才创建、用户要求收口时才写；所有阶段完成时总状态同步，并写清验证依据；用户只说“先规划再做”时不落盘。
  - `pro-summary`：项目自己声明了信息归属时以它为准；入口文档可保留一行最短摘要并链接到权威位置；只要求核对时只报告不改文件；`handoff/` 是否出现在目录树沿用现状。
  - `pro-explain`：只读的环境探测可以做，并说明探测结果未必代表问题发生时的环境；说明边界与失败情形属于解释，评价和改法不主动给；同一条消息既要解释又要修改时先只读讲清再按普通修改任务继续；问题放在结尾。
  - `pro-readme`：仓库所属账号取自 `git remote`，没有时用 `<owner>` 占位并询问，不猜；无界面仓库在用户没要图时直接不配图；小仓库的核心能力按实际行数写；标语行末尾的短句为可选；没有环境变量时配置一节写实际的选项表或一句说明；导航避免重复链接核心能力；检查清单不再要求链接必须带 `./`；注明一致性核对应交给 `pro-summary`。
  - 上述 skill 中“改用另一个 skill”统一为直接按那个 skill 继续完成请求，它不可用时才只说明。改动涉及的 16 条用例定向复跑一次，全部符合预期。

- `pro-copy` 与 `pro-idea` 从“只在对话里出一张表”改为留痕并可接着用：
  - `pro-copy`：调研前先读 `references/external-repos/README.md`，已有结论直接复用，已标未采纳的不再推荐。调研后登记：每次调研一份 `references/external-repos/surveys/YYYY-MM-DD-<主题>.md`（问题、查了哪里、候选对比、推荐、排除的候选和原因、参考了什么、后续），读过代码的候选都进仓库索引表并写明状态，值得长期对照的仓库另建 `owner__repo/README.md`，索引新增「调研记录」表；记录查阅日期和 commit，采纳或放弃后回写状态。新增 `assets/survey-template.md`。用户只想在对话里看、或不在项目里时不落盘。
  - `pro-idea`：提建议前先读候选清单（默认 `docs/backlog.md`）、已放弃清单（默认 `docs/archive/dropped-ideas.md`）、已实现功能和进行中的计划；已实现、已排期、已放弃的不提，已在候选里的不当新建议。建议带编号请用户表态：选中的记进候选清单，明确否决的记进已放弃清单并写原因，没表态的不写；清单不存在时按需创建并登记到 `docs/README.md`。新增 `assets/backlog-template.md`、`assets/dropped-ideas-template.md`。
  - 配套：新项目模板的 `references/external-repos/README.md` 补上 `surveys/` 与「调研记录」表；`pro-plans` 在计划来自候选清单的条目时，把该条目移到「已排进计划」并链接。两个 skill 各新增 5 条行为用例。

- 补齐 skill 行为用例：为 `pro-plans`、`pro-summary`、`pro-readme`、`pro-explain`、`pro-rule`、`pro-struct` 新增 `evals/evals.json`，共 28 条，各覆盖正向、相邻 skill 分界和授权边界三类；`pro-copy`、`pro-idea` 待定后再补。每条用例由未看过预期结果的独立 agent 在临时目录中按 `SKILL.md` 实际执行一次，27 条按原预期通过，`pro-readme` 一条因预期偏严而修正了用例。试跑方式写入 `AGENTS.md` 验证段，结果和记录下来的 `SKILL.md` 含糊点见 `plans/2026-09-16-repo-hardening/09-implementation-report.md`；该计划状态由 `[partial]` 改为 `[done]`。

- 收敛 skill 之间的三类不一致：
  - 设备类 skill 的共同边界：`scripts/verify.sh` 新增检查，对外写入授权、凭据、隐私摘录和“不授予额外权限”四条核心句必须在 `pro-browser`、`pro-computer`、`pro-mobile` 的 `SKILL.md` 中原样出现，防止单独修改一份时漂移；三份正文的边界内容未改。
  - 目录命名：按需读取的参考文档放 `references/`，生成产物时用的模板放 `assets/`。`pro-readme` 的 `badge-conventions.md`、`commit-message.md`、`quality-checklist.md` 和 `pro-pick` 的 `protocol.md` 从 `assets/` 移到 `references/`，`SKILL.md` 中的路径同步；该约定写入 `AGENTS.md`。
  - `description` 开头的 emoji：`pro-notify`、`pro-plans`、`pro-stack` 补齐，其余文字未改。

- 瘦身一批 skill 的入口层，不改触发条件（各 `description` 未动）：
  - 正文里的触发列表与 `description` 重复，而正文只在触发后才加载，因此从 `pro-copy`、`pro-idea`、`pro-rule`、`pro-struct`、`pro-summary`、`pro-plans`、`pro-newproj`、`pro-readme` 中删除，改为一行用途说明；`pro-plans` 保留“只在对话中规划时不落盘”的退出条件。`pro-handoff`、`pro-pick` 属于显式触发，正文的触发 / 不触发说明承担加载后的拦截作用，保留不动。
  - `pro-browser`：Codeg 内置浏览器的 `browser_*` 工具细则移到新增的 `references/host-codeg.md`，`SKILL.md` 只留一行入口；Ego 与宿主内置浏览器两条路线各写一遍的预览与视觉验收规则合并为一个「本地预览与视觉验收」小节。
  - `pro-computer`：“须用户明确授权才能使用电脑”只在开头完整讲一次，原触发 / 不触发列表并入开头，选路表删去重复的一行，判断顺序第 0 步和边界各条改为指回或统一前提。
  - `pro-readme`：删除结尾的“Why this rigid structure”段（理由已在开头与 Hard rules 中），合并 Quick reference 里指向同一文件的两行；Hard rule 8 与 `assets/readme-template.md` 的协同关系说明改为只列真实存在的关联，没有兄弟仓库就写一行说明，不再要求凑 2–4 个。

- `pro-exp` 从“固定生成 `.exp/Human_*.md` 与 `.exp/Agent_*.md` 两份文档”改为经验分流：本项目会重复用到的操作流程、排查方法和已验证解法写成一份项目文档（默认 `docs/`，成篇的新建 `docs/<主题>.md`，一小段的并入现有文档小节）并登记索引，确认从 `AGENTS.md` 或 `README.md` 能逐层走到；一两句话的坑交给独立工具 `pro-memory`，项目约束交给 `pro-rule`，跨项目方法只建议做成 skill，一次性的实施过程交给已有计划的实施报告。默认不再新建 `.exp/`；仓库已有带实质内容的 `.exp/` 时沿用，同一主题只写一份，更新已有成对文档时两份一起改。文档改为人和 AI 读同一份，去掉“系统指令：最高优先级”抬头和整篇 `Must` / `Never` 句式，保留 3 到 8 条参考资料的整理规则；用户要求沉淀时才落盘。新增 7 个行为用例；`pro-rule`、`pro-summary`、`pro-handoff`、`pro-pick` 中指向 `.exp/` 的表述和根 README 同步。

- `pro-mobile` 改为按用途、手机平台和电脑系统选路：日常帮用户用手机（安卓或苹果）推荐 Pinky；开发调试 Android 用 Android CLI、`adb` 兜底；开发调试 iOS 在 Windows 和 macOS 上都用 Pinky，macOS 上 `xcrun simctl` 兜底。移除 mobile-mcp 路线，删除 `references/mcp-setup.md` 与 `references/mcp-usage.md`；会话已挂 `mobile_*` 工具时不主动使用。Pinky 明确为唯一挂 MCP 的例外（它只提供 MCP，官方 `pinkyctl task run` 会调用用户自己的模型付费）。`SKILL.md` 新增判断顺序：没说安卓还是苹果、项目也看不出来时先问；动手前一步探测（Pinky 的 `devices` 命令，或 `android -V && adb devices -l`）并用一行报出路线和设备。`references/android-cli.md` 基于 1.1.17123800 重新核实：`android-cli.md` 改为 pro-mobile 自己的常用做法（看界面、点按钮、填输入框、滚动找元素、标注截图定位、构建运行、模拟器、性能分析等），点击、输入、安装以它为准；官方 `android-cli` skill 不再整篇读，按「需要什么 → 读哪一节」查 CLI 在本机的缓存 `~/.android/cli/skills/devtools/android-cli/SKILL.md`（700 多行里 400 多行是 `android help` 输出，改用 `-h` 现查），项目级安装改为只在用户希望项目长期带着时才做；只在第一次遇到的事移到 `install.md`：`.androidrc` 关闭数据收集、第一次在设备上读界面会装辅助程序 `com.android.cli.interact.instrumentation`（真机上先告诉用户，一加真机实测）、官方 skill 缓存缺失；`SKILL.md` 的 Android CLI 探测改为一条命令同时查 CLI、设备、`.androidrc` 和设备上的辅助程序，全部通过只读用法文件，断在哪项读安装文档对应小节；补充 `android update` 自我更新不经过 winget、`launcher_version` 与 `version` 的区别、`.androidrc` 为官方支持的每行一个参数、`android profiler` 与 `android-profiler` 等官方专题 skill。`references/pinky.md` 基于 v2026.1208.9 核实：新增探测命令（Windows 实测 `Pinky.exe devices`）、iOS 17.4 到 26 需在 Mac 上装 Pinky 的 iPhone App、`phone_batch`，以及开发调试 iOS 的装包、日志和设备开关做法。文档按「选路 → 用法 → 安装」分三层：`SKILL.md` 的探测表直接写出各路线的探测命令、通过后读哪份用法文件、失败后读哪一节；新增 `references/install.md` 集中 Pinky 的安装接入与代价、Android CLI 的安装升级、数据收集、项目级安装官方 skill 和其他前置工具，`pinky.md`、`android-cli.md` 只保留用法，正常使用只读 `SKILL.md` 加一份用法文件。`adb.md`、`connect.md`、skill README 与根 README 同步；evals 增至 23 个。

- `pro-computer` 的 `references/install.md` 升级小节补上重启守护进程：`cua-driver update --apply` 不会重启正在运行的守护进程，升级后用 `cua-driver stop` + `cua-driver autostart kick` 换用新版本，再看 `cua-driver doctor` 的 `binary` 行确认（基于 0.73.1 → 0.73.7 实测，无需 UAC）；已启用自启时不要照安装器提示执行 `serve`；Windows 下以管理员权限运行的旧守护进程被安装器报 `STALE` 时，由用户在管理员 PowerShell 中结束旧进程并 `schtasks /Run /TN cua-driver-serve`；另说明升级维护时的 `stop` 与 `SKILL.md`“不 `stop` 共享守护进程”不冲突，匿名统计设置升级后保留，安装器每次升级都会重新执行 `connect` 写入 MCP。

- 退役 `skills/pro-memory`（原手工维护 `.ai_memory/` 的纯文档协议），改为在根 README 外部工具表指向独立开源仓库 `Zker67/pro-memory`（`CLI + 极薄 Hook + Skill`，支持本地优先、按需 `.pro-memory/` 跨机随行及遗留 `.ai_memory/` 提炼迁移）；同步清理 `pro-summary`、`pro-handoff`、`pro-plans`、`pro-rule` 中的 `.ai_memory/` 耦合，skill 数量从 18 调整为 17。同时改造 `scripts/install-skills.sh` / `.ps1` 的 `--clean` 为基于目标目录 `.agent-kit-manifest` 的精准清理，避免误删独立仓库安装的 `pro-*` skill。

- `pro-computer` 吸收 Google AI Studio × Cua 合作指南的 4 项实战优化：`SKILL.md` 列出 12 个日常高频桌面工具、补全成对裁剪参数（仅刷新 `element_token` 时传 `include_screenshot:false`、仅截屏时传 `include_accessibility_tree:false`）、明确后台填值优先使用无障碍 `set_value`，并提醒目标应用已开时避免重复 `launch_app` 且留意 `launch_app` / `invoke_menu` 可能抢前台焦点；`references/install.md` 补充 macOS 26 直接访问屏幕确认提示。

- 精简超长 skill `description` 并加验证门禁：将 `pro-mobile`、`pro-computer`、`pro-readme`、`pro-browser` 的 frontmatter `description` 精简至 250 字符以内，保留触发词、显式/隐式触发条件与排除边界，避免在列表注入时被截断；`scripts/verify.sh` 的 `check_frontmatter` 新增 `description <= 250` 字符校验。

- `pro-computer` 补充快捷高效约定与单入口精简建议：`SKILL.md` 新增一步 `call list_apps` 探测、窄读 `get_window_state`、`element_token` 操作、`run_steps(..., observe:{})` 合步、`run_script` 逻辑流、`since:"latest"` 增量复读、按需 `get_guide` / `describe` 查阅与 `end_session` 收尾（不 `stop` 共享守护进程）等高频约定，减少重复读大文档与多次 CLI 调用；`references/install.md` 推荐装完官方 Skill 包后用 `cua-driver skills uninstall`（不加 `--all`）移除重复代理软链并保留本地副本，避免双 Skill 占上下文或绕过显式触发约束；行为用例同步并增至 14 个。

- `pro-computer` 补充实装排障与隐私默认项：`references/install.md` 在安装步骤默认加入关闭匿名统计（`cua-driver telemetry disable`，可选 `reset-id`）、补充 Factory Droid `~/.factory/settings.json` 中 `mcpAutonomyOverrides.cua-driver` 的清理说明，并新增「沙箱与隔离桌面排查」一节（说明 Windows 隔离桌面句柄导致 `EnumWindows visible: 0 windows`、`BitBlt` 失败、UAC 提权失败或 `call` 挂起时的根因与真实桌面终端启动守护进程步骤）；`SKILL.md` 与行为用例同步（evals 增至 13 个）。

- `pro-computer` 收紧为显式触发：仅在用户明确要求或明确授权 AI 使用电脑（操作本机桌面软件、窗口或 GUI 界面）或点名 `pro-computer` / `cua-driver` 时触发，AI 不得自行使用电脑；即使任务客观上必须操作桌面 GUI 才能完成，未获用户明确同意前也不得自行触发或调用桌面驱动，须先说明情况并等待确认。补充触发/不触发说明、选路第 0 步授权核验与 2 个显式触发拦截用例（evals 增至 12 个），同步 skill README 与根 README。

- 新增 `pro-computer`：agent 需要操作本机桌面软件、窗口或 GUI 界面时触发并选路。先拦截适合 Shell / CLI / API、网页（`pro-browser`）或手机（`pro-mobile`）路线的任务；确需桌面 GUI 时默认走 Cua Driver 纯 CLI + Skill 路线（`cua-driver call`，不挂常驻 MCP），并兼容会话已挂载的 `cua-driver` MCP 工具。与官方 `cua-driver` skill 共存时以本 skill 界定选路与安全边界、以官方 skill 或 `cua-driver list-tools` / `describe` 提供调用参数；边界覆盖后台优先、对外写入授权、UAC / macOS 安全弹窗交由用户亲自处理、禁止开启 `unrestricted`、隐私截图落盘确认与用户视觉验收。附带跨平台安装准备指南（含 Windows PowerShell 独立安装、清理自动写入 MCP、守护进程常驻与 `status` / `doctor` / `call list_apps` 验证）与 10 个行为用例；根 README 的外部工具表、使用流程、开发栈、Skill 清单、目录结构以及 `install-skills.sh` / `.ps1` 的外部配套提醒同步，skill 数量从 17 更新为 18。

- `pro-browser` 调整选路与补充并行策略：需要浏览器时默认使用 Ego 浏览器（涵盖本地页面预览、外部公开交互页、需要登录或权限的页面与批量采集），宿主内置浏览器改为仅在用户明确要求时使用；补充 Ego 并行与批处理策略（多页只读在同一 TaskSpace 内适度并发、同源批量读取优先并发 `page.fetch()`、多 subagent 各自隔离 `TaskSpace`，对外写入与登录/验证码流程禁止并发）以及与官方 `ego-browser` skill 共存时的边界优先级；evals 增至 10 个，根 README 与 skill README 同步。

- Claude Code、Codex、Cline、Cursor、OpenCode、Gemini、Grok 的全局规则中，本地代码搜索写明工具名和调用法：不知道标识符时先用 `fast-context`（`project_path` 用仓库根目录、`exclude_paths` 排除依赖和构建目录、`query` 用英文），再用各宿主的文本检索（Grep / rg / grep）搜它返回的标识符补全调用链；已知字符串、路径或文件名直接用文本检索。工具名按宿主写：Claude Code 为 `mcp__fast-context__fast_context_search`，Codex 为 `mcp__fast_context__fast_context_search`，其余写 `fast-context` MCP 的 `fast_context_search`。Pi 使用独立的 `pi-fast-context` 包，原规则已写明工具名与项目根目录，未改。
- 模型档案补齐 Codex 的 GPT-6 系列：新增 `gpt-6-astra`、`gpt-6.1-sol`、`gpt-6.1-terra`、`gpt-6-luna`、`gpt-6-sol` 五份记录，依据官方 Codex 模型页与本机 `codex-cli 0.169.0` 模型目录写明官方定位、可用入口、推理档位和上下文窗口，状态均为 `supported`、项目行为待评测；GPT-6.1 Sol 的上下文窗口官方页面（500,000）与本机目录（272,000）不一致，两者并记待运行态回读。GPT-5.5（2026-10-14）与 GPT-5.4（2026-08-31）的状态改为已从 ChatGPT 登录入口退役，并写明官方替代型号。档案索引与 `docs/models/README.md` 同步。
- 主要评测基准与示例配置换成 `gpt-6.2-sol`：新增 `gpt-6.2-sol.md`（依据官方 API 模型页：1,050,000 上下文、最大输出 128,000、拒绝 `none` 推理档位；本机 `codex-cli 0.169.0` 模型目录尚未列出，Codex 入口待更新 CLI 后回读），GPT-5.6 Sol 改记为 2026-11-18 前的基准，GPT-6 系列档案的对照基准同步。Codex 的 `config.example.toml`、`agents/default.example.toml` 改用 `gpt-6.2-sol`，benchmark profile 改名为 `profiles/gpt-6.2-sol-output-hygiene.example.toml`；Pi 的 `settings.example.json`、`models.example.json` 同步，`thinkingLevelMap` 的 `off` 改为 `null`，`contextWindow` 保持 272000（长上下文计费门槛）。
- Codex 全局 `AGENTS.md` 参考 OpenAI GPT-6.2 prompting best practices 补充 GPT 系列输出 guard：最终回复自成一体，不带推理、工具调用和子代理指令中的简写；结束回合前核对请求各部分已完成并验证，授权范围内的下一步直接完成，常规假设在交付中说明；优先复用已有代码并保留调用方依赖的行为；代码以可读为准，不压行、不为简短牺牲命名，抽象只在降低理解成本时引入；新增测试仅在用户或项目要求、或现有测试无法覆盖具体回归时添加；网页和界面配图优先真实图片，删除装饰性编号、填充徽章、重复标题和复述界面的说明文字。指南中自动建 worktree、解冲突、开 draft PR 的做法与 Git 写操作授权冲突，未采纳。Codex README 与模型档案索引同步。模型示例配置未改：本机 `codex-cli 0.169.0` 模型目录尚无 GPT-6.2 型号。
- `pro-mobile` 收录 [Pinky](https://github.com/DIYgod/pinky)：替用户在其私人真机上办事（查信息、发消息、下单等，非开发）时，会话已有 `phone_*` 工具就优先用 Pinky，付款等确认步骤、银行类 App 屏蔽和验证码打码由 Pinky 的 gateway 强制执行；没有时可推荐安装，并说明 pre-alpha、Connect 会写用户级 MCP 配置和 skill、默认匿名统计（`DO_NOT_TRACK=1` 关闭）等代价，安装与接入由用户在 Pinky 里完成。Windows / Linux 上操作 iPhone 真机改为走 Pinky。开发调试路线不变，只有 `phone_*` 工具时也可用它的装包、日志和设备开关。新增 `references/pinky.md`（基于 v2026.1114.2 文档核实：接入方式、结果状态处理、与授权边界的关系，`approval_pending` 原样带 `approval_id` 重试、不换工具绕开拒绝、不主动调用计费的 `phone_task_run`）；evals 增至 20 个。
- `pro-notify` 新增 `feishu-app` 渠道：用飞书 / Lark 企业自建应用的机器人往它所在的群发纯文本。`configure --provider feishu-app` 用 `--app-id`、`--chat-id` 和可选的 `--domain lark` 指定应用与群，App Secret 只通过 `--app-secret-env` 传入变量名，默认存入系统凭据库。每次发送先换取 `tenant_access_token`（只在内存中使用），再调用发消息接口，以 `code` 为 0 且有 `message_id` 判定成功；换取 token 失败时消息未发出，记为 `failed`。新增渠道文档 `references/channel-feishu-app.md`、离线测试 10 个和行为用例 1 个。
- `pro-readme` 修正四处前后不一：独立仓库的提交信息第 5 条改为“协同关系保留标题和一句说明”，与硬规则 8 一致；提交信息草案只在本次新增或替换 hero 图时写 `+ hero asset` 和第 2 条，没有图时正文为 4 条，真实截图也按 hero 描述；协同关系的兄弟仓库数量统一为 2–4 个；11 节骨架注明第 2 节在没有 AI 协作文档时省略、第 3 节的 hero 可选。
- `pro-stack` 的 MyGo 条目不再写版本阶段：去掉“仍处于 0.x”，改为版本、API 与成熟度在选型时按 Releases 确认；明确偏好的确认项与行为用例 1 同步。
- `pro-mobile` 的 Android 路线改为优先使用 Google 官方 Android CLI（`android` 命令）：本机没有时建议安装（Windows 用 `winget install -e --id Google.AndroidCLI`），用 `--no-metrics` 或 `~/.androidrc` 关闭默认的数据收集；使用时用 `android skills add android-cli --project=. --agent=<宿主>` 把官方 skill 装到项目级，不运行会全局安装的 `android init`。mobile-mcp 只在需要操作 iOS 时推荐，`adb` / `xcrun simctl` 命令改为降级路线，日志、`adb reverse` 和录屏仍用 adb。新增 `references/android-cli.md`（基于 1.1.16717390 核实：命令速查、宿主与项目级 skill 目录对照、远程真机与 Crashlytics 等边界），删除模拟器加入需同意的操作；evals 增至 16 个。
- `pro-readme` 文案改为大白话：新增“大白话”和“处处加链接”两条硬规则；标题下那句改成一两句直说“以前的麻烦、现在怎么解决”，去掉「把…这件事——…——做到…」口号句式；模板和检查清单加入大白话对照表、口号与营销词自查、仓库内文件链接和锚点检查、朗读测试。
- `pro-readme` 的 hero 图改为可选：先问用户，优先用产品真实截图，只有用户明确要求才生成封面；没有图片时删掉图片区块。不是服务的仓库（库、CLI、Skill、文档）把启动一节改成安装 / 更新 / 本地修改，第 3 个徽章改为安装方式，不虚构端口。
- 新增 `pro-stack`：为桌面软件、移动应用、网站/Web 应用及其配套后端提供技术选型建议；流程与作者技术偏好分开维护，已确认架构与日常开发不重复选型。
- Bash / PowerShell skill 安装脚本提示随附偏好的来源；自定义由使用者在选型流程之外维护。README 与 `pro-newproj` 同步入口和职责边界，skill 数量更新为 15。
- `pro-stack` 的 README 串联选型流程、技术偏好与行为用例；references 和 evals 分别提供下级索引。
- 验证脚本显式界定 evals 工具变量名，避免 macOS Bash 将相邻中文括号解析为变量名的一部分。
- `pro-stack` 的触发条件按交付物限定，排除 Skill、独立 MCP、agent 配置、提示词、命令行脚本和工具链维护；行为用例覆盖这些排除场景和应用接入 MCP 的边界。
- 适配 smart-search CLI 0.1.29：`search` 改为单渠道单轮检索，不再做多源综合，所有宿主全局规则的升级路线由 `smart-search search` 改为 `smart-search research "<query>" --format json`；`fetch` 优先、`exa-search` 默认首选的顺序与升级条件不变。
- Pi 的升级命令去掉已失效的 `--validation balanced --extra-sources 1`；Codex README 的联网路线同步改为 `research`。
- 升级命令显式加 `--budget standard`：`research` 默认 `deep` 走 `strict` 校验，未配置 Jev 时无法判定证据充分，结果固定以退出码 4（`evidence_error`）失败；`standard` 走 `balanced` 校验，可正常返回。配置 Jev 后可再评估是否去掉。
- `pro-stack` 技术偏好补充 Web React 界面配套：shadcn/ui 指定 Nova 风格，新增 Lucide、Motion、react-resizable-panels、dnd-kit，并为 Zustand 补充偏好理由；均按功能需要引入。新增 `references/docs.md` 官方入口索引，记录各项候选的官网与文档入口，从仓库 README、pro-stack README、偏好文件和核验步骤逐层链接，领域名与偏好表一致。GPUI Kit 明确为 longbridge/gpui-kit 并补录入口。
- `pro-stack` 技术偏好按 Web 与 React、客户端、后端、数据分组：新增 Flutter + Dart（桌面与移动端共同交付）、Astro（内容网站）和 IndexedDB（浏览器本地结构化数据），新增“客户端路线分工”按复用目标比较 Flutter、Tauri / Electron、Expo 与 GPUI；GPUI 限定桌面为主要平台，Tauri 补充移动端支持，构建工具、网页框架、桌面容器、后端与服务端数据的领域名称和条件随之调整，`docs.md` 同步入口。选型流程补充交付平台、关键能力与复用资产问题，并加入独立 API 拆分和多语言客户端评估 OpenAPI 的条件规则。行为用例增至 14 个。
- `pro-stack` 技术偏好新增“Flutter 路线”：UI 底座以 Forui 优先试用，Material 3 与 shadcn_flutter 作为备选；按需补充 skeletonizer、motor、smooth_sheets、fl_chart、flutter_markdown_plus、reactive_forms、material_new_shapes、data_table_2 / two_dimensional_scrollables，桌面能力使用内置 Shortcuts / Actions / Focus 与 file_selector、hotkey_manager、super_drag_and_drop、window_manager（注明其正迁移到 nativeapi），组件目录用 Widgetbook；平台插件按需引入时放在独立 package。
- `pro-stack` 技术偏好改为逐级索引：`references/preferences.md` 只保留使用原则与路线索引，候选按路线拆到 `web-react.md`、`client.md`、`backend.md`、`data.md`，Flutter 组件作为客户端子路线放在 `client-flutter.md`，由 `client.md` 索引；每个路线文件同时记录候选与官方入口，`docs.md` 拆入各文件后移除。选型流程改为先读入口、再按涉及的路线读取对应文件；README 与安装脚本提示同步更新。
- `pro-stack` 客户端路线移除 Tauri 与 GPUI + GPUI Kit，改用 MyGo（egoist/mygo）：Web 技术桌面客户端比较 MyGo 与 Electron，高性能原生桌面改为 MyGo 原生 UI，并注明 MyGo 仍为 0.x、不支持移动端；同步路线分工、明确偏好、官方入口、Web 与 React 路线说明和行为用例 1、12、14。
- `pro-stack` 的 MyGo 条目注明指 egoist/mygo、不等同于同名项目，平台范围改为“官方只面向 macOS、Windows、Linux 桌面”；官方入口按 Web 页面窗口与原生 UI 拆成两行，补充文档总览、Releases、前端调用 Go 与打包分发入口。
- 新增 `pro-browser`：agent 需要使用浏览器时触发并选路，开发中的本地预览优先使用宿主应用内置的浏览器（含 Codeg 内置浏览器的标签页共享与操作授权），需要登录账号或有访问权限的浏览与线上排查使用 Ego 浏览器（ego lite，按 `ego-browser skill` 输出操作）；Ego 的只读操作可直接执行，对外写入、登录与清理浏览器状态须经用户授权或由用户完成。安装与启用属于 Skill 之外的准备工作，见 `references/install.md`；附带 evals。skill 数量从 15 更新为 16。
- `install-prompt.ps1` 装配结果统一为 LF：Windows 默认 `core.autocrlf=true` 的检出会让平台片段带上 CRLF，此前 PowerShell 版原样保留，与 Bash 版结果不一致，导致验证脚本的平台装配检查失败；通过 PowerShell 安装的全局 instructions 换行随之改为 LF。
- 新增 `pro-mobile`：agent 需要操作手机、模拟器或移动 App 时触发并选路。会话已有 `mobile_*` 工具时直接使用 mobile-mcp；未配置时推荐在当前手机项目做项目级安装，mobile-mcp 与其配套的 `mobile-automation` skill 取仓库最新版本且两者同版本，关闭匿名数据上报，不做全局安装；用户不想装时走 `adb` / `xcrun simctl` 命令路线。USB 调试与无线调试按同一条真机路线处理，连接方法见 `references/connect.md`。references 记录已核实的 Claude Code、Codex、Cursor、Gemini CLI、OpenCode 项目级 MCP 配置与 skill 目录、工具速查和常用命令；边界覆盖多设备选择、真机破坏性操作、对外写入、云端计费设备与隐私；附带 evals。skill 数量从 16 更新为 17。

## 0.16.1 - 2026-10-04

- 所有宿主的全局规则统一写入联网检索顺序：已知 URL 先用 `smart-search fetch "<url>" --format json`，其他联网检索先用 `smart-search exa-search "<query>" --num-results 5 --format json`，只有在证据不足、来源冲突、需要综合多个来源或用户明确要求完整研究时，才升级到 `smart-search search "<query>" --format json`。
- Codex、Claude Code、Gemini、Cline、Windsurf 补齐该规则；Grok 改为先用 `smart-search`，CLI 不可用时再用内置联网工具；Pi 的升级条件与上述规则对齐。

## 0.16.0 - 2026-10-02

- `pro-notify` 新增 `ntfy` 渠道：同时支持官方 `https://ntfy.sh` 和自建服务器。`configure --provider ntfy` 用 `--server`（不填即官方）、`--topic` 指定地址和主题，用 `--token-env` 传入可选的永久 access token；token 默认存入系统凭据库，也可以用 `--store env` 只保存变量名。
- ntfy 只有一种消息：JSON 发布到服务器根路径，固定 Markdown 渲染、最高优先级 `5`（urgent），不带标题、标签、按钮；token 放在 `Authorization: Bearer` 请求头；返回的消息对象与目标主题一致才记为成功。限流与去重按“服务器 + 主题”识别目标。服务器只接受 HTTPS，主题和 token 按 ntfy 规则校验。
- `configure` 的 `--webhook-env` 改为仅 Webhook 类渠道必填；无凭据的渠道输出 `store: none`，不需要系统凭据库。补充对应的离线测试、evals 与配置说明。
- `pro-notify` 新增默认渠道：第一个配置的渠道自动成为默认，`configure --default` 或 `default --name` 可切换；`send` 不带 `--channel` 只发默认渠道，没有默认时报 `no_default_channel`。`list` 输出增加 `format`（`text` / `markdown`）与 `default`。
- `pro-notify` 文档按需分层：`SKILL.md` 只保留授权边界和“`list` → 按格式写 → 发默认渠道”的快捷发送路径；CLI 用法、凭据、限流去重、错误码移入配置指南 `references/configuration.md`；渠道指南 `references/channels.md` 索引 `channel-ntfy.md`、`channel-feishu.md`、`channel-dingtalk.md`、`channel-wecom.md`，各自说明去哪里创建 / 订阅、怎么拿凭据、配置参数、格式与专属错误。ntfy 文档推荐主题 `agent`。

## 0.15.1 - 2026-09-28

- Cline 全局规则按 Codex 基线的结构与密度重写：补充作用域与优先级、计划落盘条件、消息发送与重要数据删除授权、阻断时先推进已授权部分、视觉效果由用户验收；删除 `fast-context` 调参与联网命令模板等展开说明，只保留 auto-approve、`browser_action`、`skills` 等 Cline 专属差异。README 中 CLI 版本更新为 3.0.65。

## 0.15.0 - 2026-09-27

- 全局 instructions 改为按平台装配：Codex、Cline、Pi、Claude Code、Gemini、Grok 的本体只留一行 `{{PLATFORM}}`，Windows 规则原样移入 `environments/<host>/platform/windows.md`，新增对应的 `platform/macos.md`；装进宿主的文件只包含当前平台的一套规则。
- 新增 `scripts/install-prompt.sh` 与 `scripts/install-prompt.ps1`：按当前系统自动识别平台（可用 `--platform` / `-Platform` 指定），装配后写入宿主位置，目标已存在且内容不同时先备份；支持 `--print` / `-Print` 与 `--dry-run` / `-DryRun`。Cursor、OpenCode、Windsurf 没有平台差异，原样安装。
- `scripts/verify.sh` 新增平台装配检查：占位唯一、两个片段齐全、装配结果不残留占位且不混入另一平台的规则；有 `pwsh` 时对账两个安装脚本的输出。各宿主 README 的安装步骤改为调用 `install-prompt` 脚本。
- skills 与脚本适配 macOS / Windows 双版本：`pro-newproj` 新增与 `new-project.ps1` 行为一致的 `new-project.sh`（`--name`、`--target-root`、`--merge`，兼容 macOS 自带 bash 3.2），`new-project.ps1` 模板路径改用正斜杠以便在 macOS / Linux 的 `pwsh` 下运行；`pro-notify` 命令示例改用 `python3` 并注明 Windows 换成 `py -3`，补充 macOS 自带 Python 可能低于 3.10 的提醒和 bash 标准输入示例；`pro-readme` 模板的端口覆盖与请求示例补充 bash 写法。
- `scripts/verify.sh` 新增 `pro-newproj` 双版本脚本检查（新建结果与模板一致、非空目录默认拒绝，有 `pwsh` 时同时检查 `.ps1`）；CI 改为在 Ubuntu 与 macOS 上各跑一遍。

## 0.14.0 - 2026-09-21

- 新增 `pro-notify`：仅由用户明确触发，支持飞书 / Lark、钉钉、企业微信群机器人纯文本通知；可立即发送，或显式启用本次任务完成、失败、需要处理三类事件通知，不默认安装 hooks。
- 附带 Python CLI、本机系统凭据库 / 环境变量引用配置、可选签名、多渠道结果、24 小时事件去重和每机器人滚动 60 秒 20 次请求限流；凭据与状态不存入 skill 安装目录。
- 附带离线测试、行为 evals 与配置说明；skill 数量从 13 更新为 14。

## 0.13.0 - 2026-09-20

- 新增 `pro-pick`：图片、音乐、视频、布局、文案等需要人拍板的接入点，AI 只记接入点、取候选、陈列成离线单文件交互 HTML；人在页面上浏览、播放、勾选、批注并导出 `result.json`，AI 再按 JSON 正式接入或补候选迭代。判断权在人，AI 意见只出现在单独的“AI 建议”字段；仅在用户明确要求时触发。
- `pro-pick` 附带 `gallery-template.html`、`protocol.md` 与 evals；产物写入项目根 `pick/`，不建索引。
- skill 数量从 12 更新为 13。

## 0.12.0 - 2026-09-20

- 新增 `pro-handoff`：一个 agent 做完或做到一半停下时，在项目根 `handoff/` 留下按角色分阶段的一次性交接件（spec / tickets / progress），让零上下文的下一个角色只看文件接着干。交接的是工件不是对话；`handoff/` 不建索引，不替代 `plans/`、`.ai_memory/` 或 `.exp/`。
- `pro-handoff` 附带 `handoff-template.md`、`ticket-template.md` 与 evals；同时在 `pro-plans`、`pro-memory`、`pro-summary` 中补充与交接件的边界说明。
- skill 数量从 11 更新为 12。

## 0.11.0 - 2026-09-16

- 新增 `scripts/verify.sh` 发布前验证门禁：敏感扫描、skill 与 environment 数量对账、README Skill 清单对账、Markdown 相对链接、`SKILL.md` frontmatter、`evals.json` 结构和 `git diff --check`，任一不通过即非 0 退出。
- 敏感扫描的预期噪声登记在 `scripts/verify-allowlist.txt`，按「路径:行内容」比对以避免行号漂移；`--update-allowlist` 复用脚本内同一份规则重新生成清单。
- 新增 `.github/workflows/verify.yml`，在 push 与 pull request 上执行同一脚本，不安装额外依赖。
- 安装脚本支持 `--dry-run` / `-DryRun` 预览和 `--clean` / `-Clean` 清理：清理只删除目标目录中已从本仓库移除的 `pro-` 前缀 skill，不触碰用户放置的其他 skill；每个 skill 复制前先删除目标同名目录，避免已删除的文件残留。
- 移除 `environments/grok/AGENTS.md` 中指向 `image-gen-pro` 的失效图片生成路由，与其余八类环境保持一致。

## 0.10.2 - 2026-09-16

- 项目级 AI 规则目录从 `.agent/` 统一改名为 `.agents/`：`pro-newproj` 模板目录及其 README、AGENTS、docs 说明同步更新；`pro-rule`、`pro-memory`、`pro-summary` 的规则写入位置改为 `.agents/rules/`。

## 0.10.1 - 2026-09-05

- Claude Code 全局 `CLAUDE.md` 对齐 Codex / Cursor 的作用域与授权边界模型：只读类请求不自动修复，计划不自动实施，Skill 不额外授权，Git 写操作须明确授权；移除“完成模块即提交”的自动提交规则。
- 补充 Claude Code 2.1.x 的 ToolSearch / deferred MCP 说明与 README 约定覆盖宿主默认的说明。
- Claude Code README 改为确定的 `~/.claude/skills/` 安装路径，补充 `~/.claude/rules/`、`settings.local.json`、`~/.claude.json` MCP 入口和工具路由前置条件。
- `settings.example.json` 从空骨架改为去敏的中性字段集合，不含权限白名单与 hooks。
- 环境索引补全 Claude Code 配置入口；顶层 README 目录树列出全部 11 个 skill。

## 0.10.0 - 2026-08-25

- 移除 `pro-test`，测试与修复继续遵循各宿主的通用编码代理流程。
- 同步更新 skill 数量、安装验证示例和失效引用。

## 0.9.0 - 2026-08-12

- 新增 `pro-newproj`，用于新建项目或为刚创建的仓库补齐 `AGENTS.md`、`.agent/rules/`、`docs/`、`references/` 和 `plans/` 完整文档骨架。
- 将原 `templates/base-project/` 迁入 `skills/pro-newproj/assets/base-project/`，作为唯一事实源，避免根模板与 skill 双重维护。
- 将原 `scripts/new-project.ps1` 收入 `pro-newproj`，默认拒绝非空目录；显式 `-Merge` 时只补缺失文件，不覆盖已有内容。

## 0.8.0 - 2026-08-12

- 移除职责属于宿主全局规则或工具路由的 `pro-must`、`use-chinese` 和 `use-internet` skills，并同步清理引用与数量。
- 精修 `pro-explain` 的解释方法，补充对象分类、最小证据、调用链 / 数据流 / 报错链、初学者表达、证据强度和输出自检。

## 0.7.0 - 2026-08-10

- 新增 OpenCode 环境：提供与 1.18 内置系统提示词去重的精简全局 `AGENTS.md`，并说明自动发现、配置分层、skills、MCP、凭据和重启验证方式。
- OpenCode 全局规则参考 Codex 基线，只补充简体中文、授权边界、成功标准、根因导向、`fast-context` / Context7 / `smart-search` 路由、前端真实浏览器验证边界和安全要求。
- 将 coding environment 数量更新为九类，并同步 README、环境索引、目录树和发布检查清单。

## 0.6.0 - 2026-08-07

- 新增 Cursor IDE Agent 环境：提供与内置 harness 去重的精简 `user-rules.md`、`mcp.example.json`（仅 `context7` + `fast-context`）和可选的 Claude / 外部 MCP 发现脱钩 `settings.example.json`。
- User Rules 只保留中文偏好、授权边界与 `fast-context` / `context7` / `smart-search` 路由，不重复 Cursor 默认工具循环与验证说教。
- 明确 Cursor 全局入口为 Settings → User Rules，不把 `~/.cursor/rules` 当作全局规则目录；skills 安装到 `~/.cursor/skills/`。
- 将 coding environment 数量更新为八类，并同步 README、环境索引和发布检查清单。

## 0.5.0 - 2026-08-03

- 新增 Cline IDE / CLI 环境，提供与内置系统提示词去重但明确保留 skill、MCP 和搜索工具路由的 `000-global.md`，以及配置分层、skills 安装、CLI 权限和运行时验证说明。
- 将 coding environment 数量更新为七类，并同步 README、环境索引和发布检查清单。
- 删除只承担旧路径说明的 `system-prompts/`、一次性迁移文档和重复的兼容性说明。
- 精简基础项目模板，移除默认预创建的 `.ai_memory/`、`.exp/`、`.ui/` 和个人笔记模板；这些能力继续由对应 skill 按需创建。
- 删除依赖旧记忆占位目录的模板规则，并同步项目模板中的目录树、单一信息源和计划边界。

## 0.4.2 - 2026-07-30

- 精简 Codex 用户级 `AGENTS.md`，合并重复的授权、代码质量、结构性修复、验证和安全规则。
- 增加通俗表达、Markdown 与按需 Mermaid 规则，并明确简单任务不套用冗长模板。
- 保留并具体写明 fast-context、Context7、smart-search、Codex Browser 和 Chrome 的工具路由，减少运行时选择成本。
- 保留“当前目录优先作为项目根目录”，移除全局后端单元测试 60 秒硬超时，让具体项目定义测试时限。

## 0.4.1 - 2026-07-22

- 为 Pi 环境补充结构化用户提问、紧凑工具显示、Markdown 预览导出和分段上下文占用条四个推荐 package。
- 更新 `settings.example.json` 和安装清单，并补充 `/reload` 后的命令、工具与 widget 验证方式。
- 在 Pi 全局 instructions 中明确 `ask_user_question` 和 `preview_export` 的使用边界，并记录 Markdown 预览所需的 Pandoc 与 Chromium 依赖。

## 0.4.0 - 2026-07-22

- 新增 Pi Coding Agent 环境，提供用户级 `AGENTS.md`、`settings.json` 和 `models.json` 公开示例。
- 记录主代理 `xhigh`、默认子代理 `medium`、仅关闭 `minimal`、OpenAI Responses、图片输入和 reasoning 的配置思路。
- 增加 `pi-subagents`、动态上下文裁剪、目标模式、FFF 和 fast-context 的 package 组合与运行时验证方法。
- 明确只全局安装 Pi CLI，不全局安装 `ai-sdk`；provider 凭据和真实服务地址继续留在个人环境配置中。
- 同步 README、环境索引、兼容性说明、发布检查清单和迁移文档中的环境数量与路径。

## 0.3.1 - 2026-07-18

- 调整 Codex / ChatGPT coding agent 的联网检索路由，默认先用 `smart-search exa-search "<query>" --num-results 5 --format json` 做轻量来源发现，证据不足或需要多源综合时再升级到完整搜索。
- 明确技术文档优先 Context7、已知 URL 优先 `smart-search fetch`，并说明完整搜索只部分并行，避免重复调用已经覆盖的路线。

## 0.3.0 - 2026-07-14

- 将 `system-prompts/` 升级为按宿主分层的 `environments/`，覆盖 Codex、Claude Code、Gemini、Grok CLI 和 Windsurf。
- 每个环境新增中文配置指南，把全局 instructions、运行时配置、skills、工具、项目规则和验证方式分开说明。
- 将五份规则资产迁移为宿主实际入口文件名，并为 Codex 增加 `config.toml` / subagent 示例、为 Claude Code 增加安全 settings 骨架。
- 保留 `system-prompts/README.md` 作为旧路径迁移入口，不再在旧目录维护规则正文。
- 同步 README、AGENTS、兼容性说明、发布检查清单和迁移文档中的路径、数量与职责边界。

## 0.2.0 - 2026-07-11

- 新增 `system-prompts/README.md`，集中说明五类宿主提示词的特点、确切用户级入口和选用方式。
- 将 Codex 提示词资产从 `system-prompts/AGENTS.md` 重命名为 `system-prompts/CHATGPT.md`，实际安装入口保持 `~/.codex/AGENTS.md`。
- 迁入 Grok CLI 的 `GROK.md`，并补齐 Claude Code、Gemini、Grok、Windsurf 的确切用户级安装路径。
- 按 GPT-5.6 官方实践精简 ChatGPT / Codex 提示词中的重复规则，补充目标与验证导向、授权边界、按需规划和稀疏进度更新。
- 为 ChatGPT / Codex 板块补充官方参考来源、设计思路、主代理与子代理推荐配置及日常任务输入模板。
- 收紧 `pro-explain` 为纯只读解释 skill，不再添加注释或修改代码文件。
- 将 `pro-test` 明确为挂机式测试修复闭环，持续执行测试、根因定位、最小修复和回归验证，直到全绿或遇到真实阻断。

## 0.1.0 - 2026-07-08

- 初始开源整理：加入 14 个自研 skills。
- 加入 Codex、Claude、Gemini、Windsurf 宿主级 prompts。
- 加入通用基础项目模板。
- 加入 skill 安装脚本和模板创建脚本。
- 更新 Codex、Claude、Gemini prompts 到本机较新的用户级标准，并移除本机路径耦合。
- 补齐 README 的 skill 安装、system prompts 使用、外部工具路由说明，并移除图片/视频生成路由。
- 拆分 `pro-memory`，让项目记忆从 `pro-summary` 中独立出来。
- 迁入 `pro-readme`，让 README 生成与 `pro-summary` 的一致性审查解耦。
- 新增 `pro-plans`，将根目录 `plans/` 计划写作、拆分和索引维护独立出来。
- 将宿主级 system prompts 中固定的 `plans/` 工作流移出，计划维护统一交给 `pro-plans` 或项目模板。
- 扩展基础项目模板：新增 `docs/` 当前项目文档层和 `references/` 外部参考层，明确 README、AGENTS、plans、记忆与外部资料的单一信息源分工。
- 改造仓库 README 为 `pro-readme` 家族结构，补充任意 agent 目标目录安装、`context7` / `fast-context` 等外部工具前置说明，将 hero 图移动为根级 `assets/hero.webp`，并调整为更适合公开访客阅读的正向说明口径。
