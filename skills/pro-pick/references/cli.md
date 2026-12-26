# 生成页面与校验反馈

使用 Python 3.10+ 标准库，无需安装依赖。以下命令在 Skill 目录运行，在其他目录使用脚本的完整路径。Windows 可将 `python3` 换成 `py -3`。

| 操作 | 命令 |
|---|---|
| 只读检查清单和媒体文件 | `python3 -B scripts/pick.py check "<本轮目录>/manifest.json"` |
| 检查通过后生成同目录的 `index.html` | `python3 -B scripts/pick.py build "<本轮目录>/manifest.json"` |
| 只读核对本轮反馈，输出分类计数 | `python3 -B scripts/pick.py check "<本轮目录>/manifest.json" "<反馈文件路径>/result.json"` |

脚本按 [协议](./protocol.md) 校验。退出码 0 表示通过，非 0 表示失败。出错时先核对提示中的字段、轮次和候选 ID，不编辑用户反馈来凑齐选择。

- **媒体**用相对 URL，路径从清单目录算起。`round-N/` 中可用 `../media/` 复用同一主题的文件。检查会核实路径和文件是否存在，不执行候选内容。HTML 预览只放可信的本地文件。
- **重建**只自动替换本脚本生成且未被改动的页面。若存在定制页面，优先另建下一轮。明确确认可以覆盖时给 `build` 加 `--force`。脚本不写清单、反馈或媒体。
- **部分反馈**允许只填整体、分组、单项或候选批注。缺少的项计入“跳过”，未达到 `min` 的选择仍保留为偏好参考。标为问题的选择只用于定位。校验通过不代表用户同意接入。
- **旧清单**未设置 `review` 且 `focus` 全为候选 ID 时忽略旧的候选高亮，沿用自动抽样。新清单在 `focus` 里填写项目（slot）ID。

离线回归命令为 `python3 -B -m unittest discover -s tests -p test_pick.py -v`。
