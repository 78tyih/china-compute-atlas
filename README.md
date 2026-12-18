# SeraGPU Research｜中国算力产业地图

一个持续更新的中国算力产业数据库与研究体系。从地理、产业、技术、资本、能源、商业模式六个维度，建立可核验、可追溯、可复用的行业认知资产。

> 原则：**No Evidence = No Insight**。每个数字带来源、统计时间与核验状态；推算值与官方值分离；口径不一致的数字不合并成排行榜；无数据的图只给结构，绝不编造。

## 五个核心问题

1. 中国的算力究竟分布在哪里？由哪些企业控制和运营？
2. 哪些地方在建设机房，哪些地方已经真正形成计算产能？
3. 谁在投资算力，谁在购买算力，谁在利用算力赚钱？
4. 国产算力与英伟达算力分别形成了怎样的产业生态？
5. 中国能否利用能源、算力和模型成本优势，实现大规模 Token 出海？

## 目录结构

```
china-compute-atlas/
├── README.md              # 本文件：研究框架与使用方法
├── data/
│   └── facts.json         # 核验后的事实底座（唯一数据源，带核验状态）
├── content/               # 研究章节（Markdown，源数据）
│   ├── 00-research-framework.md
│   ├── 01-data-verification.md
│   ├── 02-national-landscape.md
│   ├── 03-players-and-capital.md
│   └── 04-token-economics.md
├── charts/                # 10 张概念图 PNG + 12 个零文字 GIF
│   ├── motion/            # 10 套独立动效、recipe 表、验收总览与验收记录
│   │   └── semantic/      # 生成式真运动小样、40 拍分镜、分镜合成小样与验收
│   └── chart-stills/      # SVG 经浏览器渲染的 PNG 源帧（零文字约束后已清空）
├── scripts/               # 报告、地图、渲染、动效生成、分镜与验收脚本
├── reviews/               # 外部模型评审归档（brief 与原始答案，含 round3 分镜）
├── site/
│   ├── index.html         # 单文件 HTML 报告（主交付物，可离线打开）
│   └── storyboard.html    # 单文件可视化分镜（40 拍时间轴 + 10 张源图 + 提示词）
└── .gitignore
```

## v3.8 分镜编排（整幅画面动感，2026-12-18）

Sera 反馈「整个画面的动感还是太微弱了。除了风轮，其实电力也要有一种类似光纤通电的感觉。我们的画面其实整个都应该动起来，你再用 kimi 给我们的整个画面做一些动画分镜，包括每个分镜的提示词」。

- **先证伪一层光效**：`scripts/composite_power_layer.py` 在 01 生成式小样上叠通电波，逐帧均差 0.856→0.872、累积幅度 4.307→4.492，**只提升约 4%**；动作仍集中在 2.46% 面积的细蓝线上。证据见 `reviews/round3/composite-evidence.md`。结论：整幅动感靠**多个有因果/时序关系的事件编排**，不是再叠一层蓝色光效。
- **Kimi Round 3**（实际模型 `kimi-code/k3.1-pro`，brief/原答/收敛记录见 `reviews/round3/`）：Q0 裁定「每张图一个固定机位 6 秒单镜头，镜头内部用 beat 编排动作」；Q1 给出 **10 图 × 4 beat = 40 条分镜**，每条含时间区间、动作层（主体/电力/次级/静止）、中文动作、Camera、英文 <110 words Prompt；Q2 推荐路线 B（生成式主体层 + 代码通电层）；Q4 建议小样 01 / 05 / 10。
- **交付**：`charts/motion/semantic/storyboard.json`（机器可读 40 拍）、`分镜提示词.md`（中文优先，可直接给图生视频模型）、`site/storyboard.html`（单文件可视化：40 拍时间轴矩阵、10 张源图、逐条提示词、播放节拍、中英/日夜 + `?lang=&theme=`）、`分镜计划验收.json`。
- **计划层验收** `scripts/verify_storyboard.py`：10 图 / 40 拍，时间连续覆盖 0–6s，每图 ≥1 主体 + ≥1 电力，末拍静止，Camera 全「固定」，Prompt 42–59 词，跨图词集合 45 对最大 Jaccard 0.456（阈值 <0.75），`ok: true`。
- **3 张分镜小样**（`scripts/compose_storyboard_beats.py` 规格驱动，`beat-specs.json`）：01 复用已验收的生成式风轮主体层，05 / 10 用图生视频补主体层；代码层按 beat 时间编排水平开放路径 / 垂直分支路径 / 外圈闭环三种传导，末段冻结所有层。规格统一 720×405 / 91 帧 / 6.07s / 无 loop。10 的闭环用「顶部为 0 顺时针绕一圈归一角度」参数化，覆盖率 0.03→0.99、趋势 0.971，证明一圈只走一次。
- **成片层验收**：三张均 `ok: true`，规划 ROI 参与 4/4；01 onset 0.20→2.40→3.93→4.67→5.07s、波前单调 0.853 / 0.976 / 0.514，路径外新增蓝 0.00128；05 顶桥/竖管/地面趋势 0.974 / 0.679 / 0.766，off-path 0.00077；10 箭头 0.694 / 0.599 + 闭环覆盖趋势 0.971，off-path 0.00180；末段逐帧差均为 0.000。归档 `分镜小样验收.json` / `-05` / `-10`，零文字对比 `分镜小样-三图四拍对比.png`。
- **Eagle 验收集合**：「动态GIF · 算力产业分镜动效验收（3 张）」（ID `MXSD1A8PIMWJ6`），4 项 = 3 张小样 + 1 张零文字同步动态验收总览；与 v3.6 的 11 项集合完全隔离，不 reset、不改动历史资产。本地预览 `charts/motion/semantic/分镜小样预览.html`（中英/日夜/`?lang=&theme=`）。
- **如实披露**：默认 768P 视频模型给 05 / 10 的主体层首尾差仅 2.8% / 2.1%，主体动作偏弱；这两张的主事件是代码电力层多事件编排，**未**冒充「每张一个可读主体动作达标」。
- **状态**：正式 10 张资产与 `site/index.html` 报告仍为 v3.6 未动；剩余 7 张全量成片未放行。

**新经验**：全帧幅度只作参考——生成式主体层持续重绘会主导整帧差，分镜验收要看「规划区域是否在计划时间参与」与到达顺序；指标修订（初版用整帧差测代码层事件，误判 onsets 与波前趋势）已写进脚本头注释，保留旧口径作参考，不静默放宽。

## v3.6 修订（逐图独立动效，取消统一扫描线）

Sera 反馈「你这动画怎么全都是一样的线条」：v3.5 的强动效虽然可见，但 10 张图共用 `head = (W-1)*t` 的蓝色竖线扫描头，只有蓝色像素分布不同。借鉴 `editorial-comic-motion` 的「逐图写真实画面 brief / 动作只给一个 / 小样是硬门槛」与 `motion-recipe` 的 recipe 生命周期重做。

- **10 张图 = 10 个独立 engine**，见 `scripts/motion_engines.py`；不再是同一个函数换参数。完整逐图 brief（画面实况/固定结构/允许移动部件/期望动作/Camera/Prompt/params）在 `charts/motion/motion-recipes.json` 与 `independent-motion-briefs.md`。

  | ID | 唯一动作 | 几何主运动 | engine |
  |---|---|---|---|
  | 01 | 三组流光点分道东进、末端汇聚 | 水平多道不同速 | `lane_particles` |
  | 02 | 五条弧错时逐点接力 | 贝塞尔弧长 | `bezier_relay` |
  | 03 | 七段整段通电接力 | 离散水平跳段 | `segment_relay` |
  | 04 | 半径波：上外扩、下内收 | 径向正反 | `radial_wave` |
  | 05 | 冷却液沿多根竖管错时下落 | 垂直向下 | `column_injection` |
  | 06 | 三圈同心环外扩 + 六分支接力 | 同心圆扩张 | `concentric_rings` |
  | 07 | 四横带由淡到实 + 折线自绘 | 分带 + 弧长 + 角度 | `band_draw` |
  | 08 | 三列错时自上而下瀑布 | 三列垂直错时 | `three_column_cascade` |
  | 09 | 六卡液位由下往上涨 | 卡内垂直填充 | `card_level_fill` |
  | 10 | 接力点沿闭环顺时针跑满一圈 | 圆角矩形周游 | `closed_loop_relay` |

- **独立性可量化，不靠肉眼**：`scripts/verify_independence.py` 对每张 GIF 算「变化热力图」并两两求 Pearson 相关。45 对里最高 0.494、平均 0.034（阈值 <0.90），归档 `charts/motion/independence-report.json`。
- **验收指标修订**：v3.5 的逐帧均差 0.845 是「全宽竖线每帧平移 11px」制造的瞬时速度；用它当阈值会逼着所有图回到同一种线条。改为累积幅度 `cumulative_mean ≥0.8`、瞬时峰值 `max_frame_diff ≥0.08`、动作波及范围 `motion_spread ≥0.02`、首尾差 `first_last_ratio ≥0.009` 四项，逐帧均差只作参考。10/10 通过；`verify_motion.py` 的帧数/时长/loop/帧间差异也 10/10 通过，规格仍是 960×549 / 90 帧 / 15fps / 6.0 秒 / 单次不循环。
- **小样门槛**：先跑 01（横向）、05（垂直）、06（同心环）三张不同构图自查，再全量；本地代码渲染无生成式视频成本，故未额外卡人工放行。
- **零文字与线稿不变硬约束保留**：所有叠色只在既有蓝像素或白底上的小面积蓝色部件生效（`allow` 掩码），黑灰线稿逐帧不动；不引入第三种颜色，图内零文字。
- **交付链路同步**：`make_motion.py` 改成 recipe 驱动并按 `manifest.json` 校验 recipe 表一致性；动态验收总览重建；报告 caption 逐图标出 recipe 名；Eagle 验收集合清空重导 11 项，annotation 写入各自 recipe/engine；`concept-art-motion` Skill 增加「逐图独立 recipe」硬约束。

## v3.5 修订（零文字图示化 + 强动效）

- **删掉所有图内带文字的配图**：24 张图表动效、24 张图表源帧、工作流提示词动图/源帧、两张带编号的静态联系表、含标题编号的图表验收总览，共 54 个文件从交付目录移除；Eagle 里对应 39 项移入回收站（可恢复，审计 `charts/motion/eagle-retired.json`）。报告里的 24 张数据图表 SVG 是研究主体文字图表，不属于配图，保留。
- **动效重做**：原方案只微调少量蓝像素亮度，逐帧均差 0.008–0.068、首尾差异仅占全图 0.18%–3.66%，肉眼几乎看不出在动。新方案为「通电波 + 960px 移动扫描头」：蓝色光路逐段变为深蓝通电态，一条 3px 细蓝竖线全宽扫过，末帧撤掉。逐帧均差升到 **0.845–0.883**，10/10 通过验收；仍零文字、零漂移、线稿坐标不变，颜色只用既有蓝色系。
- **图示化验收图**：`动态验收-概念图.gif` 改为 `--no-text` 输出，去掉标题栏与编号，10 格纯图示同步播放，规格 1200×310 / 90 帧 / 6.0 秒 / 无 loop。
- **Eagle 验收集合**：清空后重导 11 项（10 张强动效 + 1 张图示化验收总览），全部为 `gif`、图内零文字；`eagle_import_motion.py` 增加 `--reset`（先移入回收站再全量重导，幂等）。
- **主报告**：移除 24 个图表动效折叠区与含文字的工作流动图，改为内嵌零文字图示化验收总览；现在内嵌 11 个 GIF + 24 张 SVG，中英/日夜切换正常。

## v3.4 修订（动态验收图 + Eagle 验收入口）

- **问题**：静态联系表只能看首/中/尾帧，不能证明「图真的在动」；Eagle 偏好里 `alwaysPlayGIF=off`，网格里也看不出动画。
- **补两张自己会动的总览**：`charts/motion/动态验收-概念图.gif`（10 格同步）、`动态验收-数据图表.gif`（24 格同步）。每格按源 GIF 的第 i 帧同步播放，仍是 90 帧 / 6.0 秒 / 无 loop；脚本 `scripts/make_motion_contact_sheet.py`。
- **Minara**：`.miora` 画布已登记 11 个资产（含两张动态验收图）；`Minara.app` 已启动。该格式未注册 LaunchServices 文档类型，不能用 `open -a Minara <file>` 直接打开，需从 Minara 内载入画布。
- **Eagle 验收入口**：「Sera 资源库」顶层文件夹 **「动态GIF · 中国算力产业地图 v3.3 验收」**，共 39 项（37 个 GIF + 2 张静态联系表）。`scripts/eagle_import_motion.py` 按 V2 add + V2 update 绑文件夹 + V1 读回校验三条实测结论实现，幂等可重跑；结果归档 `charts/motion/eagle-import-result.json`。
- **在 Eagle 里看动画**：本机偏好「自动播放 GIF」为关，双击点开预览会播放；若想网格里直接动，需在 Eagle 偏好中打开。

## v3.3 修订（24 张数据图表也动起来）

- **补齐报告里最后一批静态图**：24 张图表原本只有内联 SVG，现在每张都有 6 秒、单次播放、不循环的 GIF 版本，挂在对应图表下方折叠区。
- **动效是「揭示/通电」，不是蓝色像素流**：`scripts/render_chart_svg.py` 用本机 headless Chrome 把 SVG 渲染成保持中文与 CSS 变量的 PNG 源帧；`scripts/make_chart_motion.py` 让白纸从左到右逐段绘出原图，头部一条细蓝扫描线，最后一帧去掉扫描线并定格完整图。
- **零漂移保证**：不重画文字、不改数字、不新增物件，扫描线颜色沿用报告强调色 `#4F8CFF`；所有元素坐标来自原 SVG 渲染结果。
- **规格与验收**：1200 宽（高度按各图真实比例）、90 帧、15fps、精确 6.0 秒、无 loop。24/24 通过 `scripts/verify_motion.py`，帧间变化像素最少 5526；`charts/motion/chart-contact-sheet.png` 为 24 行首/中/尾联系表。
- **主报告**仍是单文件离线 HTML，内嵌 35 个 GIF（10 概念 + 1 工作流 + 24 图表），中英/日夜切换与 `?lang=&theme=` 参数保持可用。
- **Skill 升级**：`concept-art-motion` 增加 Route B（SVG 图表揭示动效），含 `render_chart_svg.py`、`make_chart_motion.py`、`chart-motion.md` 与图表清单示例；两条动效路线在决策表里分开，不再混用。

## v3.2 修订（10 张概念动效 + Skill）

- **10 张概念图全部动化**：路线由 Sera 拍板为「代码驱动动效」，不用图生视频。`scripts/make_motion.py` 只提亮已有蓝色像素，线稿、文字、构图完全不动；移动光斑 + 持久尾迹让动作明显。
- **统一规格**：960×549、90 帧、15fps、精确 6.0 秒、GIF 不写 loop 扩展。全部 10 张通过 `scripts/verify_motion.py`：帧数、时长、loop、帧间差异四项合格。
- **工作流与提示词 GIF**：`charts/motion/流程与提示词.gif` 把选题 → 提示词 → ImageGen → 视觉验收 → 代码动效 → GIF 验收，以及提示词骨架与动效参数画成同一风格的动图。
- **主报告**：`site/index.html` 改为内嵌 10 个 GIF + 工作流 GIF，仍为单文件离线打开；中英/日夜切换与 `?lang=&theme=` 参数保留。概念图 caption 明确标注「6秒单次动效，非数据图」。
- **Skill**：整套流程固化到用户级 Skill `concept-art-motion`，含提示词模板、动效脚本、manifest 格式、验收脚本和独立工作流 GIF 生成器。

新增 5 张概念图：`绿电与算力`、`GPU服务器资产`、`三大运营商算力`、`全球Token价格`、`算力机会`。至此概念视觉共 10 张，全部有对应 GIF。

## v3 修订（真地图 + 概念视觉）

- **01 换真中国地图**：用阿里云 DataV 合规省级行政边界（含台湾省、港澳、海南），Mercator 投影转内联 SVG，叠加十大国家集群（实心）与产业热点（空心菱形）。生成脚本 `scripts/make_china_svg.py`，数据 `data/china_svg.json`。
- **五张概念视觉 PNG**（均 base64 内嵌进单文件，caption 标注"概念视觉，非数据图"，不作为数据证据）：
  - `charts/东数西算概念图.png` — 西部绿电到东部算力
  - `charts/Token出海概念图.png` — 算力到全球服务
  - `charts/电力到Token概念图.png` — 七层转化链
  - `charts/双算力生态概念图.png` — 国产与英伟达供应链结构对照
  - `charts/智算中心剖面概念图.png` — 机柜、液冷、供配电与绿电
- 说明：本机无 GPT-6.3，且 Codex/GPT 为纯文本模型无法出 PNG；概念图由本机图像生成工具产出。

## v2 修订（GPT-6-astra 评审后）

2026-12-15 送 GPT-6-astra 独立点评，实测后采纳以下改动（评审原档见 `reviews/round1/answer-gpt-6-astra.md`）：

- **01**：手绘枢纽点位改为「区域份额条形 + 枢纽归属矩阵」——点位不能证明东密西疏。
- **04**：更名「全国智算规模观测点」，只列点不连线，+146% 只附着 9 月点。
- **05**：升级双面板，同时呈现项目数与算力规模两个独立量纲。
- **06**：用真实西迁适配度数据做成定性决策表，从占位转为真数据。
- **18**：四 KPI 卡改为口径对照表，把「不可比」做成主结构。
- **17 张占位图**：从统一的灰框「待」字改为三类——研究问题—证据矩阵、产业关系框架、字段矩阵，每张有专属命题与判定条件。

未采纳：把占位图强行填入示意数字（违反 No Evidence = No Insight）；用统一卡片网格重排真数据图（会丢失信息关系）。

## 核验状态六档

| 标记 | 含义 |
|------|------|
| `official` | 官方文件/发布会确认 |
| `reported` | 公开报道支持，非一手文件 |
| `derived` | 由官方值推算，注明算式 |
| `sample` | 作者/第三方收录样本，非全国统计 |
| `unverified` | 待获取原始清单或口径待统一 |
| `structure-only` | 无真实数据，仅示结构与字段 |

## 重要口径提示

- **不可直接比较**：八大枢纽上架率约 63%（2024-06）与全国设施上架率 71.4%（2026-06）统计时间与口径不同。
- **不构成排行榜**：庆阳、张家口、中卫、乌兰察布、韶关的智算规模统计时间、精度、稠密/稀疏口径不一致。
- **样本非总体**：63 个项目投资主体分布、SMM 642 个项目均为收录样本，非全国市场份额。

## 如何更新

1. 新数据先写入 `data/facts.json`，逐条标注 source / date / status。
2. 修改后运行 `python3 scripts/build_report.py` 重新生成 `site/index.html`。
3. 新增概念图后：在 `charts/motion/motion-recipes.json` 写一条独立 recipe（含画面实况、唯一动作、params），在 `scripts/motion_engines.py` 实现对应 engine，再同步 `charts/motion/manifest.json` 与 `scripts/build_report.py` 的 `CONCEPT_IMAGES`；依次重跑 `make_motion.py --batch charts/motion/manifest.json`、`verify_motion.py`、`verify_independence.py`、`make_motion_contact_sheet.py --no-text`、`build_report.py`。**不允许新图复用已有 engine 或改用统一扫描线。**
4. 数据图表改动后，依次重跑 `render_chart_svg.py --all`、`make_chart_motion.py --batch charts/motion/chart-manifest.json`、`verify_motion.py charts/motion/chart-manifest.json`、`build_report.py`。
5. 更新 `content/` 中对应章节的论述，保持结论与事实底座一致。
6. 改分镜：`charts/motion/semantic/storyboard.json` 或 `beat-specs.json` → `python3 scripts/export_storyboard_md.py` → `python3 scripts/verify_storyboard.py` → `python3 scripts/compose_storyboard_beats.py --image <ID>` → `python3 scripts/build_storyboard_site.py`。分镜数据改一处，文档/验收/预览都从同一份数据重生成。
7. 大改前先看 `reviews/` 里的评审归档，必要时走外部评审流程。

## 数据来源

国家发改委、国家数据局、工信部、中国信通院、国家能源局、国新办发布会、地方政府/数据局/发改委、巨潮资讯网、全国公共资源交易平台、中国政府采购网。完整清单见 `data/facts.json` 的 `source_registry` 字段。
