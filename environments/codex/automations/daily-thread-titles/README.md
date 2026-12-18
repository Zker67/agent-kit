# 每日对话标题整理

将最近 48 小时更新过的 Codex 顶层对话整理成 `MMDD｜类型｜主题`，例如 `1218｜修复｜登录后窗口未关闭`。日期取对话创建时的上海日期。已有规范标题原样保留，依据不足时跳过。

任务覆盖所有项目、无项目对话和归档对话。脚本通过本机 Codex app-server 读取对话，必要时只读本地会话文件。执行任务的模型会看到候选对话摘录，必要时也会看到完整用户消息和最终回答。启用前请确认这些内容适合交给所选模型处理。

## 在本机配置

1. 准备 Python 3.10+（仅标准库）和支持 app-server 的 Codex。查看[选装参数](./automation.example.toml)，检查已有任务是否也会批量改名。按[清单](../README.md)处理重复任务和更新。示例文件供配置时参考，不能直接导入为本机任务。
2. 把[脚本](./scripts/daily_thread_titles.py)复制到用户可控的固定目录。建议使用 `$CODEX_HOME/agent-kit/automations/daily-thread-titles/`，未设置 `CODEX_HOME` 时以 `~/.codex` 为根目录。使用实际 Python 和脚本路径运行 `python "脚本路径" --help`，确认包含 scan、context 和 apply。
3. 在 Codex 中配置本地定时任务。名称和建议时间见示例，模型按本机选择，工作目录使用用户主目录。将[提示词](./prompt.md)中的 `{{PYTHON}}`、`{{SCRIPT}}` 分别替换为解释器和脚本的绝对路径，保留引号。示例命令使用 PowerShell，其他 shell 去掉命令开头的 `&`。
4. 用户选择启用后，核对任务名称、时间、状态、提示词和实际路径。只安装脚本时无需创建定时任务。停用时暂停对应任务即可。

## 验证与数据

在本目录执行 `python -B -m unittest discover -s tests` 可用模拟对话检查筛选、改名和核验。测试不会连接真实账户。

如需在真实对话上预览，在 Codex 会话中按提示词执行，最后一步只运行带 `--dry-run` 的 apply。预览会读取真实对话、生成文件并列出目标标题，不会发出改名请求。缺少当前会话 ID 时停止，确认运行环境能提供 `CODEX_THREAD_ID` 或 `CODEX_SESSION_ID`。

每次运行在 `$CODEX_HOME/agent-kit/runs/daily-thread-titles/` 下创建独立目录。盘点文件可能包含对话全文、原名和本机路径，请按需在本机清理，避免同步或提交。盘点失败时先排查本机 Codex 版本和访问权限。修复后重新盘点，避免复用旧决策。
