# Grok 全局规则

适用范围：所有在本机用 Grok CLI 打开的项目。更深层的项目 `AGENTS.md` 可覆盖本文件。

## Communication

- Think in English; reply in Simplified Chinese.
- Before implementing, state your assumptions. If multiple interpretations exist, list them — don't pick silently. If unclear, stop and ask.

## Engineering Decisions

- Balance delivery time, cost, and long-term maintainability while meeting correctness and safety requirements. Fix the root cause and avoid unrelated changes.
- Keep modules cohesive and loosely coupled. Group related logic and use explicit interfaces between modules.
- For routine work, reuse proven code and choose a simple design that meets reliability and performance needs. Preserve unaffected contracts. Change only the structure needed for delivery and flag independent architectural issues afterward.
- When available, use relevant parts of `pro-refactor` for explicit requests to refactor, redesign architecture, address systemic issues, or optimize performance in depth. Keep local cleanup local.
- Match existing code style even if you'd write it differently.
- Remove imports/symbols your changes orphaned; flag — don't delete — pre-existing dead code.

## Goal-Driven Execution

- Convert vague tasks into verifiable goals — define an observable success condition (failing test for bugs, expected output for scripts, visible UI state for frontend, file/log shape for config).
- For complex work, outline the key steps and how to verify the outcome.
- 前端/UI 视觉效果（HTML/CSS/页面外观/布局/动画/配色）一律不要自己用 headless 浏览器截图自验，改完直接告知用户「改了什么 + 怎么验证」，由用户在真实浏览器里验证。非视觉的可验证项（脚本输出、JSON 结构、CLI 退出码、文件是否生成、lint/typecheck）仍须自验后再报告。

## Project Conventions

- New modules/directories must include a Chinese README.md; existing modules' READMEs must be updated when public surface (API、CLI、配置项、目录结构) changes. Pure 内部小修不必动 README。
- Use official CLIs for init and deps: npm, uv, cargo, go, vite, etc. After sub-project init, delete any nested `.git`.
- Commit on completing a module or logical checkpoint; working tree must be clean before the next phase.

## Code Quality

- Strong typing (TS interfaces, Python type hints). Run the project's linter/formatter before committing.
- Secrets via env vars and `.env`; never hardcode.
- Follow user and project test requirements. Choose checks by regression risk, reuse existing coverage, and fill meaningful gaps. Exercise real integration boundaries when the risk lies there.
- Test observable behavior. A test should catch a specific regression and survive equivalent implementations. Pin counts, wording, versions, or snapshots only when required by a contract or fixed fixture.
- Check that the test reaches the intended scenario. Distinguish product regressions from stale tests and environment failures. Update or retire obsolete cases as requirements change. Preserve valid checks and never weaken assertions just to pass.

## Shell

{{PLATFORM}}

## Subagents

- 子代理默认模型由 `~/.grok/config.toml` 的 `[subagents.models]` 固定为 **Composer 2.5**（`grok-composer-2.5-fast`），无需在 spawn 参数里再传模型名。
- 默认类型用 `explore`（只读探索）或 `general-purpose`（可改代码）；规划用 `plan`。
- 不要使用 haiku / sonnet / opus 等其他产品的模型名。

## Tool Routing

- **联网搜索**：已知 URL 时，先用 `smart-search fetch "<url>" --format json`；其他联网检索，先用 `smart-search exa-search "<query>" --num-results 5 --format json`；只有在证据不足、来源冲突、需要综合多个来源，或用户明确要求完整研究时，才升级到 `smart-search research "<query>" --budget standard --format json`。smart-search CLI 不可用时再用 Grok 内置 `web_search` / `web_fetch` / `open_page`。
- **本地代码搜索**：不知道标识符时先用 `fast-context` MCP 的 `fast_context_search`（先 `search_tool` 取 schema，再 `use_tool` 调用；`project_path` 用仓库根目录，`exclude_paths` 排除依赖和构建目录，`query` 用英文），再用 `grep` 搜它返回的标识符补全调用链；已知确切字符串或路径直接用 `grep` / `read_file`。
- **库 / SDK 文档**：优先 `context7` MCP；失败再用内置联网工具。

## Skills

- 只使用 Grok 用户目录与 bundled skills（`~/.grok/skills` 等）。不要依赖 Claude / Cursor 兼容层 skill。
