# 离线核对链接和数量

[check_docs.py](../scripts/check_docs.py) 只读，使用 Python 3.10+ 标准库。命令从项目根运行，或用 `--root` 指定项目根。将 `<skill-dir>` 替换为 pro-summary 的实际目录，Windows 可把 `python3` 换成 `py -3`。

## 局部链接

只传需要检查的 Markdown 文件。路径相对项目根，链接按所在文档的目录解析。一次可以传多份文档。

```bash
python3 -B "<skill-dir>/scripts/check_docs.py" README.md docs/README.md
```

检查常见的单行 Markdown 内联链接、图片和引用定义，支持目录、URL 转义、带空格的尖括号路径和一层括号。跳过代码示例、HTML 注释、网络地址、绝对路径及项目外目标。带查询或锚点的本地链接只验证文件。纯锚点、HTML 标签、跨行链接、深层嵌套等复杂语法请另查。脚本不递归读取被链接文档。

## 定向计数

先确认项目对这项数量的定义。只在能用一个文件匹配式表达清单时使用 `--count`。例如每个 Skill 目录中都有一个 SKILL.md，README 中写着“18 个 skills”。

```bash
python3 -B "<skill-dir>/scripts/check_docs.py" --count README.md "{n} 个 skills" "skills/*/SKILL.md"
```

- 三个参数依次是文档路径、含单个 `{n}` 的原文片段、相对项目根的文件匹配式。用引号保护匹配式。片段按字面匹配，数字为连续十进制整数，需唯一命中，可包含行内代码中的文字。数量来源是本地文件，含未跟踪文件。生成清单、排除项或去重规则复杂时，以项目自己的清单和脚本为准。
- 可重复传 `--count`，也可在其前面加要查链接的文档。仅传计数时不会顺带查链接。结果给出文档行号、声明数量和实际文件数。若出现意外的零值，先核对匹配式与项目结构。
- 退出码 `0` 表示指定检查通过，`1` 表示断链或数量不符，`2` 表示输入、读取或计数定位有问题。检查失败不代表已获修复授权。

维护脚本时从 Skill 根执行 `python3 -B -m unittest discover -s tests`。
