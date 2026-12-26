# pro-pick 协议

一对文件：`manifest.json` 由 AI 写，`result.json` 由人给。`index.html` 由 `gallery-template.html` 生成，把 `manifest.json` 安全嵌进 `<script id="manifest" type="application/json">` 中。

## manifest.json

```json
{
  "id": "2026-01-01-short-topic",
  "topic": "一句话说明这次陈列的是什么",
  "round": 1,
  "review": "sample",
  "slots": [{
    "id": "cover", "name": "封面用哪版？", "scene": "首页首屏", "preset": "editorial",
    "suggestion": "选 A。标题短，在手机上也能排成一行。",
    "candidates": [
      {"id":"short","type":"text","label":"山海之间","content":"山海之间","source":"本轮草案","license":"project"},
      {"id":"long","type":"text","label":"从山脚出发，一直走到海边","content":"从山脚出发，一直走到海边","source":"本轮草案","license":"project"}
    ]
  }]
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 目录名，同一主题多轮共用，用作页面本地存储的键 |
| `topic` | 是 | 页面标题 |
| `round` | 是 | 轮次，从 1 开始；`round-N/` 目录内的 manifest 写 N |
| `preset` | 否 | 整页默认场景预设；省略时由页面按各 slot 的候选类型自动推断 |
| `slots` | 是 | 非空题目数组，按希望阅读的顺序排列 |
| `review` | 否 | `sample` 默认逐题看代表项，`all` 打开全量列表，切回做题时逐题看全部 |
| `focus` | 否 | 本轮有代表性的 slot ID 数组。优先于 slot 的 `featured`。都没有时，6 项以内全部展示，较多时自动跨组抽样 |
| `understanding` | 否 | 根据上轮反馈归纳的共同点和适用范围，明确标为 AI 的理解 |
| `action` | 否 | `pick` 默认选喜欢的，`flag` 点中即标问题。slot 可覆盖 |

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
| `suggestion` | 否 | 选择题默认给短建议和依据，按显示顺序引用 A/B/C。盲选时省略 |
| `question` | 否 | 具体的选择题，标题已经问清时省略 |
| `change` | 否 | 和上一轮相比改在哪里，便于验证 |
| `featured` | 否 | 布尔值。未提供 `focus` 时优先展示 |
| `action` | 否 | 覆盖本轮的 `pick` 或 `flag` |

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

按来源或中性顺序展示。建议单列，不在选项标签里暗示优劣。图集中单帧可用 `media/sheet.png#xywh=0,64,64,64`，依次为横坐标、纵坐标、宽、高，均为原始像素。普通图直接填图片路径。

## result.json

只交回有反馈的内容，兼容旧版带全部空项的文件。下面展示多题结果结构，实际 ID 必须来自对应轮次。

```json
{
  "id": "example-review",
  "round": 2,
  "overall": "其他界面也保留简短提示。",
  "groupNotes": [{"group":"提示","note":"只在第一次出现时解释"}],
  "decisions": [
    {"id":"title","chosen":"short","more":false,"note":""},
    {"id":"voice","chosen":["a","b"],"more":false,"note":"用第一个的语速"},
    {"id":"faces","chosen":[],"more":false,"note":"","candidateNotes":[{"id":"left","issue":true,"note":"眼睛太靠右"}]},
    {"id":"layout","chosen":null,"more":false,"note":"先解释已有的隐藏按钮能做什么"},
    {"id":"logo","chosen":null,"more":true,"note":"换一个方向"}
  ]
}
```

- 顶层 `id` 和 `round` 必须与本轮相同。`decisions` 是数组，可为空。`overall` 和 `groupNotes` 可省略。恢复时先校验全部内容，再整体替换，误导入可撤销。
- `chosen` 单选为 ID 或 `null`，多选为 ID 数组。不得超出 `max`，低于 `min` 保留作部分反馈。`issue: true` 表示整项问题，若带 `chosen` 只用来定位问题。
- `candidateNotes` 可选。每个候选最多一条，允许仅 `note` 或仅 `issue: true`。同一候选不能既标问题又选用。`action: "flag"` 下直接点击会写入候选问题。
- `more: true` 表示打回重做，不能同时选用或标整项问题。只写 `note` 也有效。未列出或全空没有表态，不能当成通过、否决或打回。
- 新一轮在 `pick/<id>/round-N/`。旧轮结果只用作理解依据，不能导入本轮。保留明确决定，在新清单中用 `understanding` 与 `change` 说明推断和变化。只将少数值得确认的项放进 `focus`。

## 操作与生成

默认做题模式每次显示一道代表题。单选和“都不要”自动前进，最后一题预览反馈，不自动交回。多选、打标和写评价时留在原题。列表模式一次展示全部，选择后原地保留。两种模式下每题的评价框都默认展开，可留空。候选批注在候选右侧展开。切换模式不丢选择或评价。数字键选择，J/K 切换，N 补充意见。复制反馈可直接粘贴回对话，预览与下载提供明细和文件。

优先走[生成脚本](./cli.md)。手工生成时复制 `assets/gallery-template.html`，只替换 `<script id="manifest" type="application/json">` 中的内容。将 JSON 序列化结果每个 `<` 转为字面量 `\u003c`，避免内嵌内容提前闭合脚本。相对路径媒体连同页面一起保留，支持离线双击打开。
