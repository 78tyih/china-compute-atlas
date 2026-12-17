# 逐图独立动效 brief（v3.6）

方法来源：`editorial-comic-motion`（逐图写真实画面 brief / 动作只给一个 / 小样是硬门槛 / 单镜头）
与 `motion-recipe`（`candidate → tested → stable → preferred → deprecated` 生命周期）。

**硬约束**：10 张图 = 10 个不同 engine + 10 个不同几何主运动 + 10 个不同时序。
不再有任何一张图使用「全宽 3px 蓝色竖线扫描头」；不再有共用 `head = (W-1)*t` 的模板。
全部为本地代码渲染，静态 PNG 线稿逐帧像素级不变，只改变既有蓝色像素与少量蓝色移动点。

| ID | 构图类型 | 唯一动作 | 主动运动方向 | engine |
|---|---|---|---|---|
| 01 | 横向管路 / 西部→东部 | 三组流光点分道东进、末端汇聚 | 水平多道不同速 | `lane_particles` |
| 02 | 脑形 + 点线弧 + 地球 | 五条弧错时逐点接力 | 沿贝塞尔弧长 | `bezier_relay` |
| 03 | 横向七层链 | 七段整段通电接力 + 图标逐个亮 | 离散水平跳段 | `segment_relay` |
| 04 | 上下双生态 / 中央芯片 | 半径波：上外扩、下内收 | 径向正反 | `radial_wave` |
| 05 | 等轴测机房剖面 / 竖管 | 冷却液沿多根竖管错时下落 | 垂直向下 | `column_injection` |
| 06 | 中心圆章 + 六卡片 | 三圈同心环外扩 + 六分支接力 | 同心圆扩张 | `concentric_rings` |
| 07 | 分层信息图 | 四横带由淡到实 + 折线自绘 + 环图角度填充 | 分带 + 弧长 + 角度 | `band_draw` |
| 08 | 三列同构纵栈 | 三列错时自上而下瀑布 | 三列垂直错时 | `three_column_cascade` |
| 09 | 顶部地球 + 六卡片 | 六卡液位由下往上涨 | 卡内垂直填充 | `card_level_fill` |
| 10 | 三主卡 + 外围闭环 | 接力点沿闭环顺时针跑满一圈 | 圆角矩形周游 | `closed_loop_relay` |

## 逐图 brief（画面实况写进 brief，不写文件名代替）

每条完整字段见 `motion-recipes.json`：
`画面实况 / 唯一强调色 / 固定结构 / 允许移动部件 / 期望动作 / camera / prompt / params`。

所有 10 条一律 `Camera: locked off`（单镜头、零运镜），
`Prompt` 均 < 110 words 且含「动作 + 固定结构 + 风格约束 + 图内零文字」。
生成式真运动在本地代码引擎里落地，不使用 Ken Burns、呼吸、眨眼或亮度脉冲冒充动作。

## 输出格式（editorial-comic-motion 约定）

```
01 | Camera: locked off | Prompt: Static white-background ink line art ... three groups of small blue light pulses travel eastward along separate horizontal pipelines ...
02 | Camera: locked off | Prompt: White background, grey ink brain-shaped circuit outline ... Five dotted arcs light up one after another ...
03 | Camera: locked off | Prompt: White background isometric ink line art showing a seven-stage left-to-right chain ... Seven horizontal wave segments energise one after another ...
04 | Camera: locked off | Prompt: White background, thin blue and grey technical diagram split by one horizontal rule ... a circular blue brightness wavefront expands outward ... lower half does the reverse ...
05 | Camera: locked off | Prompt: White background isometric cutaway of a data centre hall ... each vertical pipe grows a bright blue liquid column downward ...
06 | Camera: locked off | Prompt: White background, dotted rectangular frame, a central circular lightning emblem ... Three concentric thin blue rings expand outward ...
07 | Camera: locked off | Prompt: White background, layered infographic of an exploded GPU board ... Four horizontal bands resolve from pale to full ink ... donut fills blue clockwise ...
08 | Camera: locked off | Prompt: White background, three near-identical vertical columns ... Column one lights its blue elements top-to-bottom first, column two follows with a visible delay ...
09 | Camera: locked off | Prompt: White background, line-art globe at top with six dotted arcs ... Inside each card in sequence a blue level rises from the bottom ...
10 | Camera: locked off | Prompt: White background, three central cards ... One blue relay dot travels clockwise all the way around the rounded-rectangle dotted loop ...
```

## 小样门槛

`editorial-comic-motion` 要求「先做 2–3 张覆盖不同构图的小样」。
本次是本地代码渲染（无生成式视频付费成本），因此先跑 3 张不同构图小样自查动作可见度：
`01` 横向多道、`05` 垂直下落、`06` 同心环扩张；
三张均通过逐帧均差与首尾差异阈值后，再全量生成 10 张。

## 独立性验收（不靠肉眼说"不一样"）

`scripts/verify_independence.py` 对每张 GIF 抽帧算「变化热力图」，两两求 Pearson 相关：
- 任何一对相关 ≥ 0.90 视为同质化嫌疑，判失败；
- 同时输出每张的逐帧均差、首尾差异占比；
- 结果归档 `charts/motion/independence-report.json`。
