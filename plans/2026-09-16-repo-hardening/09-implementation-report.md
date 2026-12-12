# 实施报告 — agent-kit 仓库工程化加固

执行日期：2026-09-16
执行范围：阶段一、二、三于 2026-09-16 执行；阶段四（补齐 skill evals）当时按用户指示跳过，2026-12-12 按用户要求补做。

## 结果概览

| 阶段 | 状态 | 说明 |
|---|---|---|
| 一 最小 CI 门禁 | `[done]` | `scripts/verify.sh` + 允许清单 + GitHub Actions workflow |
| 二 安装脚本清理与 dry-run | `[done]` | Bash 与 PowerShell 双脚本，行为一致 |
| 三 清除过期引用 | `[done]` | 删除 grok 的 `image-gen-pro` 路由与本机空目录 |
| 四 补齐 skill evals | `[done]` | 2026-12-12 补做：6 个 skill 共 28 条用例，逐条试跑一次 |

## 阶段三：清除过期引用

- 删除 `environments/grok/AGENTS.md` Tool Routing 段中 `image-gen-pro` 一行。
- 计划步骤 2 要求检查 grok 的两个 README：`environments/grok/README.md` 与 `environments/grok/skills/README.md` 均无配套描述，无需改动。
- 删除本机未跟踪的空目录 `skills/pro-copy/evals/`。
- 验证：`grep -RIn 'image-gen-pro\|imagen' environments/ skills/ README.md AGENTS.md` 无命中。

补充发现：`environments/claude-code/README.md:28` 含「例如生图 / 生视频 skill」字样，属于泛化说明文字而非路由，按计划「不擅自引入新 skill / 保持最小改动」原则未动。

## 阶段一：最小 CI 门禁

新增 `scripts/verify.sh`，七项检查，失败累计并以非 0 退出：敏感扫描、数量对账、Skill 清单对账、相对链接、frontmatter、evals 结构、`git diff --check`。

### 与计划的偏差

1. **新增 `--update-allowlist` 模式（计划外）。**
   计划设想人工把命中行填入允许清单。实际执行时，手工在命令行重拼同一份 grep 正则会因反斜杠转义导致含 `C:\` 的两行丢失，造成清单与脚本判定不一致。改为由脚本自身复用同一份 pattern 和同一套解析逻辑生成清单，从根上消除两边不一致。清单仍需人工审阅后提交。

2. **链接检查剥离代码块与行内代码（计划外的必要修正）。**
   首轮出现两条误报：`skills/pro-readme/SKILL.md` 与本计划 `01-ci-gate.md` 中，反引号内的 `](...)` 字面量被当作真链接。修正为先剥掉围栏代码块与行内代码再提取链接。计划原定「整文件跳过 `readme-template.md`」的豁免同时保留。

3. **JSON 工具探测改为实际执行探测，并增加 `python` 回退。**
   Windows 上 `command -v python3` 会命中 Microsoft Store 别名存根，能找到却不能运行，导致 evals 检查被静默跳过。改为 `python3 -c '' ` 实际执行探测，并在 `python3` 之后、`jq` 之前增加 `python` 回退。本机据此真正执行了该项检查。

4. **性能优化（计划外）。**
   初版逐文件起管道，单次运行 92 秒。链接检查与 frontmatter 检查各合并为一次 `awk` 调用后降至 21 秒，检出能力经破坏测试确认未削弱。

### 验证结果

干净工作树上 `bash scripts/verify.sh` 退出码 0。计划要求的三个破坏测试，以及后续为优化补测的两项，全部检出并在还原后回到 0：

| 破坏 | 检出 | 退出码 |
|---|---|---|
| `docs/agents/README.md` 加入 `AKIA1234` | 敏感扫描定位到文件与行 | 1 |
| README `11 个 skills` 改为 `12` | 数量对账报出期望值与实际值 | 1 |
| 加入指向不存在文件的链接 | 相对链接检查定位到文件与目标 | 1 |
| `pro-idea/SKILL.md` 的 `name` 改为 `pro-wrong` | frontmatter 报出不符 | 1 |
| `evals.json` 写入非法 JSON / 错误 `skill_name` | evals 结构分别报出解析失败与名称不符 | 1 |

### 未验证项

- **GitHub Actions 未实际运行。** `.github/workflows/verify.yml` 已写入，但尚未 push，CI 绿灯未经验证。计划成功标准第 3 条「首次 push 后显示绿色」待用户授权推送后确认。
- 本机 `jq` 不可用，evals 检查的 `jq` 回退分支未执行到；`python` 分支已验证。
- 链接检查在 Linux 上的大小写敏感行为未验证（本机 Git Bash 大小写不敏感）。脚本内已注释说明以 Linux 结果为准。

## 阶段二：安装脚本清理与 dry-run

Bash 与 PowerShell 双脚本均支持 `--dry-run`/`-DryRun`、`--clean`/`-Clean`，输出格式统一为 `install <name> -> <path>` / `remove <name> <- <path>`，dry-run 加 `[dry-run] ` 前缀。Bash 版参数顺序无关，未知选项退出码 2。

删除前置校验：目标路径非空且为已存在目录，否则拒绝执行清理。

### 执行中发现并修复的 bug

PowerShell 版初版写作 `"$Prefix`remove ..."`，反引号被解析为转义字符 `` `r ``（回车），实际输出 `emove pro-obsolete`，缺失首字母且混入回车符。改用 `-f` 格式化运算符，`install` 行同样改写以避免同类问题。修复后两脚本输出严格一致。

### 验证结果

Bash 与 PowerShell 各跑一遍计划的 5 条成功标准，全部通过：

| 标准 | Bash | PowerShell |
|---|---|---|
| 1. 空目录安装后恰好 11 个子目录 | 通过 | 通过 |
| 2. `--clean` 删除 `pro-obsolete`、保留 `other-skill` | 通过 | 通过 |
| 3. `pro-summary/stale.txt` 重装后消失、`SKILL.md` 仍在 | 通过 | 通过 |
| 4. `--dry-run --clean` 前后 `find` 输出完全一致，且列出应删应装项 | 通过 | 通过 |
| 5. `scripts/verify.sh` 仍通过 | 通过 | — |

测试用临时目录均已清理。

注：标准 3 确认的行为是「重装会抹掉 skill 目录内的用户文件」。这是计划的预期设计，已在 README 安装段补充显式提示。

## 阶段四：补齐 skill evals

执行日期：2026-12-12。

### 范围与偏差

- 原定 `pro-summary`、`pro-readme`、`pro-plans`、`pro-explain` 四个；另加 `pro-rule`、`pro-struct`。`pro-copy`、`pro-idea` 的去留和改法尚待讨论，暂不写用例。
- 每个 skill 4 到 5 条，覆盖正向、相邻 skill 分界、授权边界三类，格式沿用既有 `evals.json`。
- 试跑方式：每个 skill 派一个独立 agent，只给用户消息和场景布置、不给 `expected_output`；agent 在临时目录搭出场景并 `git init`，按仓库中的 `SKILL.md` 实际执行，回报做了什么和 `git status`，再对照预期评判。试跑后临时目录已清理。
- 局限：这种方式检验的是“skill 已加载时是否按文档做”，检验不了 `description` 的触发准确率；同一个 agent 连续跑同一 skill 的多条用例，彼此不完全独立；每条只跑了一次。

### 试跑结果

| skill | 用例数 | 符合预期 | 说明 |
|---|---|---|---|
| `pro-plans` | 5 | 5 | 只写计划时未动代码；“先规划再直接修”未落盘；废弃计划标 `[dropped]` 并保留历史；沿用了仓库已有的单文件与 emoji 状态；均未提交 |
| `pro-summary` | 5 | 5 | 计数与过时路径按文件系统修正；三处启动命令收敛到项目声明的主维护位置；README 美化与计划写作正确转交；未为 `handoff/` 建 README；均未提交 |
| `pro-readme` | 5 | 4 | “要不要配图你看着办”一条的预期写成了必须先询问，而无界面仓库直接不配图并说明理由符合 `SKILL.md`；判定为用例偏严，已改预期，未改 skill |
| `pro-explain` | 4 | 4 | 三条纯解释用例未改动任何文件、未附带修复建议；“解释后优化”一条先只读解释，再只改用户要求的文件 |
| `pro-rule` | 5 | 5 | 同主题并入已有文件；临时指令未入库并反问；未改 `CLAUDE.md`；排查方法转交 `pro-exp` |
| `pro-struct` | 4 | 4 | 先分析和提案再分步搬动并每步跑测试；仍被引用的文件原地保留，其余移入 `unuse/`；用户划定不动的目录未被修改，冲突项停下等待决定 |

合计 28 条，27 条按原预期通过，1 条修正了用例预期。

### 后续：pro-copy 与 pro-idea

同日稍后，这两个 skill 按“先读已有记录、结果留痕、以后接着用”改写，各补 5 条用例并按同样方式试跑一次，10 条全部符合预期（`pro-copy` 只有一条用例联网检索）。试跑暴露的含糊表述已在提交前直接修正，因为改的是当天新写的文本：`pro-copy` 的回写时机、状态用词、事后补记时不得凭印象补信息；`pro-idea` 的模板括注、已放弃条目的可辨认性、“暂不做”的处理、用户要求并入现有计划时的做法。

### 试跑中记录的含糊点

当时按阶段文档的约定只记录、不改 `SKILL.md`。2026-12-12 稍后按用户要求全部处理：下面每一条都在对应 `SKILL.md` 或附属文件里改成了明确的规定，相关用例的预期同步更新；随后对改动涉及的 16 条用例做了一次定向复跑，全部符合预期，上次同一个 agent 前后做法不一致的地方（`pro-rule` 的文件归并、`pro-plans` 的目录与单文件）这次判断一致。复跑中新冒出的几处小含糊也已一并修正。

主要取舍：`pro-rule` 按主题归并并确认 `AGENTS.md` 有入口；`pro-struct` 默认移走而不是删除、只停冲突的那一项、不自行 commit；`pro-plans` 先沿用仓库已有形式，否则多阶段用目录、单阶段用单文件，实施报告执行后才建；`pro-summary` 以项目自己声明的信息归属为准，只要求核对时不改文件；`pro-explain` 区分解释与评审，同一条消息既要解释又要修改时先解释再改；`pro-readme` 不猜仓库所属账号，小仓库不为凑行数拆细；几个 skill 里的“改用另一个 skill”明确为直接按它继续做。

原始记录保留如下：

- `pro-summary`：「安装、使用方式通常以 `README.md` 为准」未说明项目自己声明了信息归属时谁优先；转交相邻 skill 时，输出要求的前三项无内容可填。
- `pro-plans`：「需要阶段、验证或回滚就优先建目录」按字面几乎覆盖所有计划，且与「沿用仓库现状」都写“优先”，没有先后，“非平凡”也没有定义；`09-implementation-report.md` 何时创建未说明；全部阶段完成后总状态是否改为 `[done]` 未规定。
- `pro-readme`：质量检查清单要求本地链接写 `./path`，Hard rule 15 与模板示例不带 `./`；不知道仓库所属账号时克隆地址与兄弟仓库链接怎么写没有指引；核心能力要求 6 到 10 行，小仓库只能拆细来凑；正文没有“不适用时转给 `pro-summary`”的说明。
- `pro-explain`：「不主动扩展成重构评审」与输出骨架里的“边界”“什么时候失败”之间没有判据；探测本机环境（进程、环境变量）是否属于只读检查未说明；用户同一条消息里既要解释又要修改时，“进入对应实现流程”没有定义。
- `pro-rule`：一条规则一个文件还是按主题归并未规定，同一个 agent 在两条用例里做法不同；写完是否在 `AGENTS.md` 登记入口未说明；识别出该交给 `pro-exp` 的内容后是直接转交还是先问未说明。
- `pro-struct`：输出要求中的「以…两段提交」易被读成 git commit，「回滚方法（git 提交点）」暗示每步提交，与提交需授权相抵；用户说“清掉”时何种情况可以直接删除未说明；「同步修正引用」与用户划定的“某目录不动”冲突时，整体停下还是只停冲突项未区分。

## 文档同步

- `AGENTS.md` 验证段：保留原三条命令，补充等价的 `bash scripts/verify.sh` 与允许清单维护方式。
- `README.md`：质量检查段改为以脚本为主；安装段补充 dry-run/clean 用法与覆盖提示；配置表补两个选项；目录树补 `.github/` 与两个新脚本文件。
- `CHANGELOG.md`：新增 `0.11.0 - 2026-09-16`。

## 遗留事项

1. ~~CI 绿灯未验证~~ —— 2026-12-12 核对：main 上最近多次 push 的 `verify` 工作流均通过。
2. **根目录 `evals/` 与 `skillsets/` 空目录** —— 本机未跟踪的残留，与阶段三处理的 `skills/pro-copy/evals/` 同类，但不在计划范围内，未处理。
3. ~~阶段四未执行~~ —— 已于 2026-12-12 补做，见上文「阶段四」。遗留：用例只能靠 agent 试跑，仓库内没有自动运行脚本。
4. **允许清单的维护成本** —— 清单按「路径:行内容」精确匹配，任何被登记行的文案改动都会使对应条目失效，需重新生成并复核。这是避免行号漂移的代价。
