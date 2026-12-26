# 生成页面与校验反馈

使用 Python 3.10+ 标准库，无需安装依赖。以下命令在 Skill 目录运行，在其他目录使用脚本的完整路径。Windows 可将 `python3` 换成 `py -3`。

| 操作 | 命令 |
|---|---|
| 只读检查清单和媒体文件 | `python3 -B scripts/pick.py check "<本轮目录>/manifest.json"` |
| 检查通过后生成同目录的 `index.html` | `python3 -B scripts/pick.py build "<本轮目录>/manifest.json"` |
| 从同一轮反馈接着评 | `python3 -B scripts/pick.py build "<本轮目录>/manifest.json" --feedback "<反馈文件路径>/result.json"` |
| 只读核对本轮反馈，输出分类计数 | `python3 -B scripts/pick.py check "<本轮目录>/manifest.json" "<反馈文件路径>/result.json"` |

脚本按 [协议](./protocol.md) 校验。退出码 0 表示通过，非 0 表示失败。出错时先核对提示中的字段、轮次和候选 ID，不编辑用户反馈来凑齐选择。

- **媒体**用相对 URL，路径从清单目录算起。`round-N/` 中可用 `../media/` 复用同一主题的文件。检查会核实路径和文件是否存在，不执行候选内容。HTML 预览只放可信的本地文件。
- **波形**由本机的 FFmpeg 从本地音轨提取，生成时嵌入含关键事件或分轨的评审页。盲测、超过 30 分钟、缺少 FFmpeg 或解码失败时保留普通时间轴。只读检查不解码。
- **重建**只自动替换本脚本生成且未被改动的页面。若存在定制页面，优先另建下一轮。明确确认可以覆盖时给 `build` 加 `--force`。脚本不写清单、反馈或媒体。
- **恢复同轮**时，`--feedback` 校验主题、轮次和各题反馈后，将结果作为 `initialFeedback` 嵌入生成页。文件会包含原评价和标记，仅交给预期接收人。保留旧定制页时，另建副本，保持轮号与媒体相对位置。跨轮只通过 `previous` 引用历史。
- **画面评审**中，只有 `answer` 也算选择，只有画面标记、优先级或“再看”也算反馈。每题只统计一次，问题和打回优先。单纯浏览不计入反馈。
- **部分反馈**允许只填整体、分组、单项或候选批注。缺少的项计入“跳过”，未达到 `min` 的选择仍保留为偏好参考。标为问题的选择只用于定位。校验通过不代表用户同意接入。
- **旧清单**未设置 `review` 且 `focus` 全为候选 ID 时，构建时转成 `candidateFocus`。新清单用 `focus` 选题，用 `candidateFocus` 筛候选。旧版 `batch` 的 `intent` 明示“选出需要修正的…”等用语时可推断 `flag`，显式 `action` 优先。
- **配对录像**按一道题统计。核对两个片段起点、帧率、原片帧范围和音轨时序；脚本只验证文件和字段，仍需实测同步播放、定位和导入。

离线回归命令为 `python3 -B -m unittest discover -s tests -p test_pick.py -v`。
