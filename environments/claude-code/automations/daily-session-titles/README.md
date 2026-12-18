# 每日 Claude 内容重命名

由 CodeG 每天上海时间 07:00 启动 Claude Code，将本地会话标题整理成 `1218｜修复｜登录后窗口未关闭`。日期取首个时间戳的上海日期，缺失时取文件修改日期。保留已有规范标题，其他标题（包括手动命名）可能被替换。

## 选装

1. 按[清单](../README.md)检查已有任务。旧版提示词可能调用 `session-retitle-scan.py` 和 `session-retitle-apply.py`，更新时将提示词和脚本一起替换，避免重复调度。
2. 准备 Python 3.10+，把[脚本](./scripts/session_titles.py)复制到固定位置，例如 `~/.claude/scripts/session_titles.py`。脚本只依赖标准库。
3. 在 CodeG 中参考[选装参数](./automation.example.toml)配置本地自动化，执行代理选 Claude Code。示例仅供对照。将[提示词](./prompt.md)中的 `{{PYTHON}}` 和 `{{SCRIPT}}` 替换为解释器和脚本的绝对路径，保留引号。命令使用 PowerShell，Bash 下去掉开头的 `&`。
4. 预演时删除提示词最后一条命令末尾的 `--apply`。核对候选、决策和统计后，恢复该参数。按用户选择启用，停用时暂停原任务。

## 数据和验证

脚本读取 `~/.claude/projects/<项目>/*.jsonl`，设置了 `CLAUDE_CONFIG_DIR` 时使用该配置根目录。跳过最近 15 分钟有写入的文件，并按可用的会话 ID 环境变量排除自身。运行期间请避免同时编辑目标会话。

每次扫描在配置根目录的 `agent-kit/runs/daily-session-titles/` 下创建独立目录。候选包含对话摘录，执行模型会看到这些内容。决策和写入前的标题清单 `backup.json` 仅供本机使用，请勿提交。备份记录拟修改项，发生中断时可能只有部分写入成功。重新扫描后再处理剩余项。

脚本直接向本地 JSONL 追加 `custom-title` 记录，依赖 Claude Code 的文件格式。预演仍会生成运行文件。在本目录运行 `python -B -m unittest discover -s tests` 可运行[模拟会话测试](./tests/test_titles.py)。
