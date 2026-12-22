# pro-pick 协议

一对文件：`manifest.json` 由 AI 写，`result.json` 由人给。`index.html` 由 `gallery-template.html` 生成，把 `manifest.json` 原样嵌进 `<script id="manifest" type="application/json">` 中。

## manifest.json

```json
{
  "id": "2026-01-01-short-topic",
  "topic": "一句话说明这次陈列的是什么",
  "round": 1,
  "preset": "gallery",
  "slots": []
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 目录名，同一主题多轮共用，用作页面本地存储的键 |
| `topic` | 是 | 页面标题 |
| `round` | 是 | 轮次，从 1 开始；`round-N/` 目录内的 manifest 写 N |
| `preset` | 否 | 整页默认场景预设；省略时由页面按各 slot 的候选类型自动推断 |
| `slots` | 是 | 接入点数组 |

## 场景预设（`preset`）

可在 `manifest` 顶层指定全局预设，也可在单个 `slot` 上覆盖。AI 只需按当前场景挑选最贴合的一个预设名：

| 预设 | 适用场景 | 布局与交互特点 |
|---|---|---|
| `gallery` | 图片、海报、图标、Logo、截图 | 大画幅图片卡片；支持透明棋盘格 / 浅底 / 深底、完整 / 铺满切换、灯箱 1:1 缩放、并排对比与卷帘拖拽对比 |
| `screen` | 网页布局、组件方案、设计稿、HTML 片段 | 宽画幅 1–2 列布局；内置桌面 / 平板 / 手机视口切换、展开高度与全屏预览 |
| `compare` | 修图/改版前后、两版代码或文案对比 | 图片在卡片内直接内嵌**可拖拽卷帘对比**；文本/代码自动渲染**逐行增删 Diff 高亮** |
| `editorial` | 文案、标题、命名、Prompt、代码与配置方案 | 阅读优先卡片排版；支持客观属性标签 `facts`、字数统计、代码语言标签与一键复制 |
| `media` | 背景音乐、音效、配音、视频、动效录屏 | 自绘音频播放器（动态律动条、倍速、循环、播放自动互斥）与视频静音循环快览 |
| `palette` | 配色方案、品牌色、主题色 | 交互式大色板条（点击色块复制色值）+ 主色/背景对比度实时样本 |
| `batch` | 多图/多图标/多素材里批量挑选一批 | 高密度方格布局；默认启用多选模式（`mode: "multi"`），支持一键全选/取消 |
| `approve` | 单候选改完求点头、逐项验收放行 | 全宽大画幅展示，隐藏多余序号，突出「通过 / 打回重做」与批注 |

## slot

```json
{
  "id": "S01",
  "group": "视觉资产",
  "preset": "gallery",
  "name": "首页 Hero 配图",
  "scene": "首屏右侧主视觉，亮暗主题都会展示",
  "constraints": "16:10 横图，无文字水印",
  "mode": "single",
  "candidates": [
    { "id": "S01-a", "type": "image", "src": "media/S01-a.png", "label": "极简建筑光影", "source": "生成工具产出", "license": "unknown" },
    { "id": "S01-b", "type": "image", "src": "media/S01-b.png", "label": "抽象磨砂玻璃几何", "source": "生成工具产出", "license": "unknown" }
  ],
  "suggestion": "a 在浅色背景下边缘更清晰，b 在深色背景下层次更好"
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | slot 唯一标识，`result.json` 用它回指 |
| `name` | 是 | 接入点名字 |
| `scene` | 是 | 用在哪、用户在什么情境下看到或听到 |
| `group` | 否 | 分组名；接入点较多时用于侧栏与内容区分组归类 |
| `preset` | 否 | 覆盖顶层 `preset`；省略时自动推断 |
| `mode` | 否 | `single`（默认，单选）或 `multi`（多选）；`preset: "batch"` 时默认为 `multi` |
| `min` / `max` | 否 | 仅 `multi` 模式生效，提示最少/最多可选数量（页面拦截超出 `max` 的选择） |
| `constraints` | 否 | 硬约束：尺寸、时长、格式等 |
| `candidates` | 是 | 至少 1 个；单选且只有 1 个时人的操作退化为通过或打回 |
| `suggestion` | 否 | AI 建议，页面上单独标为“AI 建议”；事实字段里不放评判 |

## candidate

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 候选唯一标识，建议 `<slot-id>-<字母>` |
| `type` | 是 | `image` / `video` / `audio` / `html` / `text` / `code` / `palette` |
| `src` | 视类型 | 相对路径；`image` / `video` / `audio` / `html` 必填 |
| `content` | 视类型 | `text` / `code` 类型的正文 |
| `lang` | 否 | `code` 类型的语言标签（如 `ts`、`json`、`css`） |
| `colors` | 视类型 | `palette` 类型的色值数组（如 `["#1d1d1f", "#0071e3", "#f5f5f7"]`，默认首色为主色、末色为底色渲染对比样本） |
| `sample` | 否 | `palette` 类型的可读性预览示例文字 |
| `facts` | 否 | 客观事实键值对（如 `{"体积": "12 KB", "依赖": "零依赖"}`），用于方案/文案/技术比选，不放主观评判 |
| `label` | 是 | 描述该候选本身，不与其他候选比较 |
| `source` | 是 | 来源：项目资产路径、生成工具、素材库名、当前实现截图 |
| `license` | 是 | 许可；不确定写 `unknown` |

候选不排序、不标推荐。

## result.json

由页面导出，人也可以手写，亦可在页面侧栏导入恢复进度：

```json
{
  "id": "2026-01-01-short-topic",
  "round": 1,
  "decisions": [
    { "id": "S01", "chosen": "S01-a", "more": false, "note": "" },
    { "id": "S02", "chosen": ["S02-a", "S02-c"], "more": false, "note": "这两张放进轮播" },
    { "id": "S03", "chosen": null, "more": true, "note": "都太亮，要暗一点的" },
    { "id": "S04", "chosen": null, "more": false, "note": "" }
  ]
}
```

| 字段 | 取值 |
|---|---|
| `chosen` | 单选模式为候选 `id` 或 `null`；多选模式为候选 `id` 数组（空数组 `[]` 表示未选） |
| `more` | `true` 表示都不要、再找（单候选时即“打回”） |
| `note` | 人的批注，AI 下一轮据此补充候选或调整接入 |

`chosen` 为空（`null` 或 `[]`）且 `more` 为 `false` 表示人未处理，AI 不接入也不补候选，下一轮继续陈列。

## 轮次

- 第 1 轮在 `pick/<id>/`，之后每轮新建 `pick/<id>/round-N/`，结构相同。
- 下一轮的 manifest 只包含上一轮 `more` 或未处理的 slot，`id` 沿用，候选重新取材。
- 一轮 `result.json` 中没有 `more` 且没有未处理即结束。

## 生成 index.html

把 `gallery-template.html` 复制为 `index.html`，将其中 `<script id="manifest" type="application/json">` 标签的内容替换为 `manifest.json` 全文。若 manifest 中出现 `</script>` 字面文本，替换为 `<\/script>`。不引入外部脚本或样式，保证 `file://` 直接打开可用。
