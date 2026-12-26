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
| `focus` | 否 | 本轮有代表性的 slot ID 数组。评审页缺省时兼容旧字段 `main`。优先于 slot 的 `featured`。都没有时，6 项以内全部展示，较多时自动跨组抽样 |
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
| [`review`](#画面评审) | 看录像或截图定位问题 | 点录像暂停或继续，「看框」查看关键帧标框，开启「标注」后可点画面标位置、回答体验问题、单独留意见 |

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
| `candidates` | 是 | 至少 1 个。普通单选只有 1 个时可通过或打回。`review` 的单个候选用作评审素材 |
| `suggestion` | 否 | 选择题默认给短建议和依据，按显示顺序引用 A/B/C。盲选时省略 |
| `question` | 否 | 具体的选择题，标题已经问清时省略 |
| `change` | 否 | 和上一轮相比改在哪里，便于验证 |
| `featured` | 否 | 布尔值。未提供 `focus` 时优先展示 |
| `action` | 否 | 覆盖本轮的 `pick` 或 `flag` |

## 画面评审

`preset: "review"` 指定评审工具。顶层的 `review: "sample"` 或 `"all"` 仍只管展示范围。旧清单中预设为 `media`、`approve` 或未指定，且题目含 `frames`、`clip`、`options` 之一时，也按评审题处理。

```json
{
  "id": "sidebar", "topic": "侧栏操作", "round": 1, "preset": "review", "fps": 24,
  "slots": [{
    "id": "reopen", "name": "收起侧栏", "scene": "在编辑器中收起左侧工具栏。",
    "candidates": [{"id":"capture","type":"video","src":"media/editor.mp4","label":"编辑器实录","source":"本轮录屏","license":"project"}],
    "clip": [48, 144],
    "frames": [{"src":"media/closed.png","label":"收起后","frame":96,"boxes":[[2,4,5,8,"展开按钮"]]}],
    "question": "收起侧栏后，还找得到打开它的入口吗？",
    "options": ["一眼看到", "找了一会", "没找到"],
    "suggestion": "让展开按钮停在原处，收起后视线不用跟着移动。"
  }]
}
```

- 每题放一个 `video` 或 `image`，使用单选。视频须给出顶层帧率 `fps` 和题内 `clip`。帧号从源录像第 0 帧起算，含起点、不含终点。示例播放第 48 至 143 帧。可用 `audio` 附独立音频相对路径。
- `frames` 可放多张关键帧或补充截图。每张给出 `src`、`label`，从录像截取时写源帧号 `frame`，单独拍摄时填 `null`。可放片段外的参照图。`boxes` 每个框写成 `[左, 上, 宽, 高, 说明]`，以原图左上角为起点，单位为百分比，整个框须在图内。
- 题内设 `startStill: true` 可先看首张关键帧，`compare: true` 可并排看两张关键帧。盲评用 `blind: true` 隐藏建议和 AI 框。含剧透的题用 `spoiler: true` 遮住整项，点击后揭示。后两个开关可在顶层设默认值，以题内设置为准。
- 需要人判断时，用 `question` 配 2–4 个互不重复的 `options` 短句。按看见或听见的差异写选项，改法写进 `suggestion`。仅供查看和标注时省略选项或给空数组。不要替用户回答。
- 新一轮可用 `previous: {"round":1,"decisions":[{"id":"reopen","note":"入口难找","interpretation":"展开按钮移出了视线"}]}` 附上历史。`note` 保留原话，`interpretation` 单列 AI 理解。历史仅供参考。继续同一轮用 [`--feedback`](./cli.md)。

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

### 评审题反馈

```json
{
  "id": "sidebar", "round": 1,
  "decisions": [{
    "id": "reopen", "answer": "找了一会", "chosen": null, "priority": true,
    "pins": [{"src":"media/editor.mp4","frame":96,"x":0.04,"y":0.08,"note":"图标和底色太接近"}]
  }]
}
```

- `answer` 是本题 `options` 的原文或 `null`。回答体验问题和决定如何处理是两件事。`verdict` 可留空，旧版“保留”对应 `chosen` 为素材 ID，“微调”“重做”对应 `more: true`，“再看”单独记录。优先处理用 `priority: true`。
- `pins` 每题最多保存 50 个画面标记，`src` 必须对应本题素材或关键帧。录像标记的 `frame` 在片段内，截图沿用原图帧号或 `null`。`x`、`y` 是从画面左上角起的宽高比例，范围为 0–1，和标框的百分比单位不同。`note` 可空。
- `previousFeedback` 记录历史原话和 AI 理解。只含历史或浏览状态的条目不算新表态。续评页的 `changed` 表示本题反馈相对同轮 `initialFeedback` 有无变化。撤回原有反馈时保留一条 `changed: true`、`reviewed: false` 的空记录，按未答统计。

## 操作与生成

默认做题模式每次显示一道代表题。单选和“都不要”自动前进，最后一题预览反馈，不自动交回。多选、打标和写评价时留在原题。列表模式一次展示全部，选择后原地保留。两种模式下每题的评价框都默认展开，可留空。候选批注在候选右侧展开。切换模式不丢选择或评价。数字键选择，J/K 切换，N 补充意见。复制反馈可直接粘贴回对话，预览与下载提供明细和文件。

优先走[生成脚本](./cli.md)。手工生成时复制 `assets/gallery-template.html`，只替换 `<script id="manifest" type="application/json">` 中的内容。将 JSON 序列化结果每个 `<` 转为字面量 `\u003c`，避免内嵌内容提前闭合脚本。相对路径媒体连同页面一起保留，支持离线双击打开。
