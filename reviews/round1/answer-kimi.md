• ## 第 1 部分｜设计令牌

  ### 1.1 CSS 变量

  ```css
  :root {
    /* 仅使用已确认色值 */
    --color-bg: #FFFFFF;
    --color-primary: #4F8CFF;
    --color-title: #111111;
    --color-text: #555555;
    --color-grid: #E5E7EB;

    /* 字号阶梯 */
    --font-size-footnote: 12px;
    --font-size-axis: 12px;
    --font-size-label: 13px;
    --font-size-body: 14px;
    --font-size-subtitle: 16px;
    --font-size-chart-title: 20px;
    --font-size-kpi: 28px;

    /* 字重 */
    --font-weight-regular: 400;
    --font-weight-medium: 500;
    --font-weight-title: 600;

    /* 线宽 */
    --line-width-grid: 1px;
    --line-width-axis: 1px;
    --line-width-series: 2px;
    --line-width-emphasis: 3px;

    /* 间距 */
    --space-1: 4px;
    --space-2: 8px;
    --space-3: 12px;
    --space-4: 16px;
    --space-5: 24px;
    --space-6: 32px;
    --space-7: 48px;

    /* 字体 */
    --font-family-sans: -apple-system, BlinkMacSystemFont, "Segoe UI",
      "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Arial, sans-serif;
    --font-family-number: "SFMono-Regular", Consolas, "Liberation Mono", monospace;

    /* 网格 */
    --grid-dash: 4px 4px;
  }
  ```

  使用规则：

  - 背景为 `#FFFFFF`，标题为 `#111111`，正文、坐标轴和来源行为 `#555555`。
  - `#4F8CFF` 用于数据线、柱、节点和选中态，不用于小号正文，避免蓝字对比度不足。
  - 网格统一为 `#E5E7EB / 1px / 4px 4px 虚线`；不使用渐变、阴影、玻璃拟态。
  - 数字使用等宽字体并启用 `font-variant-numeric: tabular-nums`。
  - 同系列只能依靠蓝色深浅透明度区分时，必须同时增加文字标签或不同形状，不允许只换颜色。

  ### 1.2 六档状态视觉编码

  事实底座实际列出了五种核验状态；渲染层增加 `placeholder` 作为第六种**无数据状态**，不把它冒充为事实证据等级。

  | 状态 | 固定中文标签 | 点标记 | 线/边框编码 | 使用约束 |
  |---|---|---|---|---|
  | `official` | 官方确认 | 实心方形 `■` | 实线 | 不省略状态文字 |
  | `reported` | 公开报道 | 空心圆形 `○` | 实线 | 不得升级为官方确认 |
  | `derived` | 官方值推算 | 空心三角形 `△` | `6px 3px` 虚线 | 必须显示 `derivedFrom` |
  | `sample` | 收录样本非全国 | 空心菱形 `◇` | `2px 2px` 虚线 | 必须同时显示样本量及样本警告 |
  | `unverified` | 待核验 | 虚线方框内 `?` | `1px 3px` 点线 | 原样保留“规划”“非投运”等警告 |
  | `placeholder` | 结构占位 | 虚线方框内 `＋` | `4px 4px` 虚线框 | 不绘制任何数值图形 |

  无障碍要求：

  1. 每个状态都同时具有**形状、中文全文和线型**，不依赖颜色。
  2. 每个 SVG 包含 `<title>`、`<desc>`、`role="img"` 和 `aria-labelledby`。
  3. 每张图自动生成“查看数据表”的 HTML `<details><table>`，屏幕阅读器可读取原始值、日期和状态。
  4. `≈`、`超`、`>` 等限定词存入 `display`，不得只在数值转换后丢失。
  5. 无数据统一显示：**“数据待接入，本图仅示结构与字段”**。

  ---

  ## 第 2 部分｜渲染器规格

  ### 2.1 单文件与数据组织

  单个 HTML 内包含：

  1. 原生 JavaScript；
  2. 内联 SVG 样式；
  3. 一个 `<script type="application/json" id="report-data">`；
  4. 中国地图 GeoJSON 内联在 JSON 的 `geometry` 中，不请求地图切片、字体、CDN 或第三方库。

  替换数据时只替换该 JSON。逻辑上可保存为 `data.json`，发布时内联，避免 `file://` 环境下的 `fetch` 限制。

  统一数据项：

  ```js
  {
    key: "national-2026-06",
    label: "全国智算规模",
    value: 2185,
    display: "2185",
    unit: "EFLOPS（FP16）",
    date: "2026-06",
    status: "official",
    source: "全国智算规模趋势",
    derivedFrom: []
  }
  ```

  缺失值必须为 `value: null`、`status: "placeholder"`，禁止使用 `0`、随机数或插值补齐。`display` 是最终展示原文；例如 `{ value: 2000, display: "超2000" }`。

  图表配置：

  ```js
  {
    id: "04",
    title: "各地区算力增长趋势",
    panels: [
      { renderer: "line", dataKey: "...", encoding: {}, layout: {} }
    ],
    source: [],
    date: [],
    status: [],
    placeholder: false
  }
  ```

  多个面板可以组合 `kpi + bar`、`geoMap + kpi` 等，但同一编号只输出一个图表容器和一条底部标注。

  ### 2.2 通用渲染管线

  入口为 `renderReport(manifest)`，内部固定执行：

  `校验 schema → 创建 SVG → 建立比例尺 → 绘制网格/坐标轴 → 绘制数据 → 状态标记 → 直接标注 → 图例 → 来源行 → 数据表`

  通用辅助函数：

  - `createSVG(spec)`：创建 SVG、标题、描述和图层。
  - `scaleLinear()`、`scaleBand()`、`scaleTime()`：原生数值计算，无外部库。
  - `drawAxis()`：生成刻度、轴线、单位和网格。
  - `drawStatusMark()`：按六档状态输出形状和文字。
  - `drawLegend()`：同时解释数据系列、状态和占位状态。
  - `drawSourceLine()`：固定输出 `来源｜统计日期｜核验状态`。
  - `drawPlaceholder()`：只绘制字段结构和空白坐标框，不生成柱长、点位或曲线。
  - `formatDisplay()`：优先使用原始 `display`，不擅自四舍五入。
  - `validateData()`：检查单位、日期、状态及 `derivedFrom`，发现缺失时停止绘制该数据项。

  默认尺寸为 `viewBox="0 0 1200 640"`，边距为 `{top:72, right:40, bottom:88, left:80}`；地图为 `1200×720`。SVG 宽度 `100%`，高度按 `viewBox` 等比缩放。来源行位于图表底部，12px、`#555555`，上方有一条 `#E5E7EB` 横线。

  ### 2.3 七个通用图表函数

  | 函数 | 输入结构 | 输出 SVG 要点 |
  |---|---|---|
  | `bar` | `{rows, x, y, series, unit, mode:"horizontal/vertical/stacked", placeholder}` | 使用 `<rect>`；数值柱从零基线开始；水平柱高 20px、间距 12px；端点显示原始 `display`；缺失值不生成柱 |
  | `line` | `{series:[{key,label,points:[{date,value,display,status}]}], x:"date", y:"value"}` | x 轴按真实日期间隔，不把不等间隔月份等距排列；线宽 2px；点半径 4px；`null` 断线；每个点直接标值和状态形状 |
  | `geoMap` | `{geometry, regions:[], points:[{adcode,lon,lat,label,value,display,status,category}]}` | 原生 Mercator 投影，支持 Polygon/MultiPolygon；区域为 `<path>`，节点为 `<circle>` 或状态形状；无数值的节点固定半径 6px，不伪造大小编码 |
  | `mapMatrix` | `{rows, columns, cells, groups, annotations}` | 用 `<g>`、`<rect>`、`<text>` 表达行政或企业矩阵；单元格支持多行文本和状态徽记；不是地理面积图 |
  | `flow` | `{nodes:[{id,layer,label,value,status}], links:[{source,target,value,status}]}` | 按 `layer` 等距分列；有真实数值时才按比例设置流宽；结构占位时节点统一高 32px、连线统一 1px 灰色虚线 |
  | `heatgrid` | `{rows, columns, cells:[{row,column,value,display,status,qualitative}]}` | 单元格为 `<rect>`；数值使用同一蓝色的透明度和直接数字双编码；定性值显示全文；空值只显示“待”，不填底色 |
  | `kpi` | `{items:[{label,value,display,unit,date,status,note}]}` | 每项独立 `<g>`；28px 数字、13px 标签、12px 状态；完整保留 `≈/超/>`；不同日期和口径必须分卡，不合并成比较柱 |

  补充约束：

  - 派生值只能由配置中的明确公式计算，并保存公式及来源字段；不允许渲染器自动推算省级、全国或企业份额。
  - 占位图不显示数值刻度，不生成示例柱、示例曲线、示例流量或企业排序。
  - 所有地图和城市点位只表达位置及档案，不自动形成排行榜。

  ---

  ## 第 3 部分｜24 张图配置表

  以下“来源字段”是 `data.json` 中建议采用的字段名，并对应题设事实底座。

  ### 第一部分｜地理布局

  **01｜全国算力产业地图**  
  核心发现：2026-06 全国智算规模为 2185 EFLOPS（FP16），东部占 55.9%；八大枢纽之外还存在需单独标记的产业热点。  
  图表类型：`geoMap + bar + kpi`。  
  数据来源字段：`nationalScaleTrend[2026-06]`、`tenThousandCardFacilityCount=52`、`regionalDistribution202606`、`hubClusterList`、`industryHotspotsNonInitial`、`cityProfiles`。  
  视觉编码：地图标八大枢纽、十大集群；廊坊/乌兰察布/郑州使用“产业热点—非国家最初批复集群”独立形状。侧栏四柱表示东部 55.9%、西部 32.6%、中部 10.6%、东北 0.9%；旁注推算值 1221.4/712.3/231.6/19.7 EFLOPS，全部带 `derived` 三角标。KPI 显示 2185 和 52。城市档案只作无序标注：庆阳 40.55万P、张家口 31.8万P、中卫 23.13万P、韶关 4万P；乌兰察布显示“规划>5GW，unverified，非投运”，不得换算成算力。  
  底部标注：来源＝全国规模趋势、区域分布、设施清单、城市档案；日期＝全国 2026-06，城市逐条标 2026-05/08/12；状态＝official/reported/derived/unverified。  
  性质：**真数据，含明确警告；不是城市排行榜。**

  **02｜八大枢纽十大集群**  
  核心发现：八大枢纽对应十个国家最初批复集群，枢纽投资与机架数据采用 2024-06 口径。  
  图表类型：`mapMatrix + kpi`。  
  数据来源字段：`hubClusterList`、`hubInvestment202406`、`hubComputeShare202408`。  
  视觉编码：八行依次为京津冀—张家口；长三角—芜湖、长三角一体化示范区；粤港澳—韶关；成渝—天府、重庆；内蒙古—和林格尔；贵州—贵安；甘肃—庆阳；宁夏—中卫。廊坊/乌兰察布/郑州放在矩阵外“产业热点”区。KPI 分列“直接投资超435亿元”“拉动总投资超2000亿元”“机架超195万架”“上架率约63%”；另以 `reported` 单独显示“2026-08八大枢纽智算规模占比超80%”，不与2024指标合并。  
  底部标注：来源＝枢纽集群名单、八大枢纽投资事实底座、枢纽智算占比报道；日期＝投资与机架 2024-06，占比 2026-08；状态＝official/reported。  
  性质：**真数据，多日期分卡。**

  **03｜各省智能算力规模**  
  核心发现：当前只有四大区域汇总，不能拆分或推算各省规模，更不能生成省际排名。  
  图表类型：`bar + kpi`。  
  数据来源字段：省级主图为“无—结构占位”；参考区使用 `regionalDistribution202606`。  
  视觉编码：省级主图保留横轴“EFLOPS（FP16）”和字段 `province/adcode/value/date/status/source`，所有省份行显示“待”，柱长为零绘图而非数值零。参考区只显示四大区域官方占比及四个 `derived` EFLOPS 值，不把区域值分配给成员省份。图例写明“数据待接入，本图仅示结构与字段”。  
  占位 schema：`province, adcode, region, efLOPSFP16, display, date, status, source, derivedFrom`。  
  底部标注：来源＝区域分布事实底座，省级来源待接入；日期＝区域 2026-06，省级待接入；状态＝official/derived/placeholder。  
  性质：**省级结构占位，区域参考为真数据。**

  **04｜各地区算力增长趋势**  
  核心发现：全国智算规模从 2026-03 约1900 EFLOPS 上升至 2026-09 的2592 EFLOPS；区域时间序列仍未接入。  
  图表类型：`line` 主图＋独立 `line` 城市案例＋区域占位面板。  
  数据来源字段：`nationalScaleTrend`、`qingyangTrend`；区域序列“无—结构占位”。  
  视觉编码：全国线依次标 `2026-03≈1900 derived`、`2026-06=2185 official`、`2026-08≈2490 derived（由249万PFLOPS换算）`、`2026-09=2592 official`，并注释“同比+146%”。庆阳案例使用独立单位和坐标轴：2023底≈1、2024底≈6、2025底≈12、2026-12≈40万P，整体标“精度待统一”；旁注城市档案另有 `40.55万P，2026-12-06，reported`，不得互相覆盖。东部/西部/中部/东北四条区域线仅列字段，不画线。  
  区域 schema：`region, date, efLOPSFP16, display, status, source`。  
  底部标注：来源＝全国智算规模趋势、庆阳增长趋势及城市档案；日期＝逐点显示；状态＝official/derived/reported/unverified，庆阳趋势保留“精度待统一”。  
  性质：**全国与城市案例为真数据，区域趋势结构占位。**

  **05｜算力项目建设与投运**  
  核心发现：SMM 搜索索引样本收录642个项目，其中已投运341个、在建拟建301个；样本不能外推为全国项目总量。  
  图表类型：双面板 `bar + kpi`。  
  数据来源字段：`smmIndexSample.operating={projects:341,efLOPS:1317}`、`smmIndexSample.pipeline={projects:301,efLOPS:1258}`。  
  视觉编码：项目数与 EFLOPS 分面板绘制，不使用双y轴；左面板两根柱为341/301，右面板两根柱为1317/1258。所有柱带 `sample` 菱形和“搜索索引汇总，完整页未读，642项目未逐一核实”。不计算全国占比，不与2185作覆盖率比较。  
  底部标注：来源＝SMM智算中心地图搜索索引汇总；日期＝以索引记录为准、完整统计日期待补；状态＝sample。  
  性质：**样本真数据，非全国统计。**

  **06｜中国算力需求分布**  
  核心发现：需求规模、行业构成和区域流向均缺少同口径数据，当前只定义需求矩阵。  
  图表类型：`heatgrid`。  
  数据来源字段：无—结构占位。  
  视觉编码：行字段为区域，列字段为行业/工作负载，单元格显示“待”；不使用西迁适配度代替需求量，不画需求热点。  
  Schema：`region, industry, workload, demandType, demandCompute, computeUnit, demandShare, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  ### 第二部分｜产业链与企业

  **07｜中国算力产业链全景**  
  核心发现：产业链按通用环节组织，企业名单、份额和供应关系尚待证据接入。  
  图表类型：`flow`。  
  数据来源字段：无—结构占位。  
  视觉编码：层字段预设为电力与制冷、芯片、服务器与网络、数据中心、云服务、模型与应用；只画等宽虚线连接，不填企业、不放市场份额。  
  Schema：`nodes{id,layer,label,company,date,status,source}`；`links{source,target,relationship,evidence,date,status}`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **08｜数据中心投资主体**  
  核心发现：63个项目样本中，运营商20个、第三方IDC16个、云厂商自建13个；该分布不是全国投资份额。  
  图表类型：水平 `bar`。  
  数据来源字段：`investorSample63[]`。  
  视觉编码：x轴固定0—100%，依次为运营商20/31.7%、第三方IDC16/25.4%、云厂商自建13/20.6%、互联网与AI6/9.5%、国资与科研5/7.9%、外资3/4.8%；端点同时显示项目数和原始百分比，不把合计99.9%归一化。标题旁固定“n=63，原始清单未取得”。  
  底部标注：来源＝63个项目样本；统计日期＝原始清单日期未取得；核验＝sample。  
  性质：**样本真数据，非全国份额。**

  **09｜三大运营商算力布局**  
  核心发现：运营商比较需要统一节点、投运状态和算力精度口径，当前不填企业数值。  
  图表类型：`mapMatrix`。  
  数据来源字段：无—结构占位。  
  视觉编码：三列企业字段、行字段为枢纽/集群/城市；空单元格显示“待”，不画规模圆、不生成排序。  
  Schema：`operator, site, province, city, hub, cluster, operationStatus, efLOPSFP16, rackCount, networkProduct, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **10｜第三方IDC企业地图**  
  核心发现：企业、园区和投运容量尚未形成可核验清单，当前仅定义地图连接字段。  
  图表类型：`geoMap`。  
  数据来源字段：无—结构占位。  
  视觉编码：只显示底图和字段图例，不预置企业点；未来按 `operationStatus` 区分已投运/在建/规划，并用状态文字防止混淆。  
  Schema：`company, project, province, city, adcode, lon, lat, operationStatus, efLOPSFP16, rackCount, itLoadMW, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **11｜国产算力芯片生态**  
  核心发现：生态评估需同时覆盖硬件、互联和软件适配，当前不建立企业或芯片排名。  
  图表类型：`flow`。  
  数据来源字段：无—结构占位。  
  视觉编码：通用层为芯片设计、制造、封测、整机、互联、软件栈、框架与模型适配；节点不填厂商，性能单元格不显示示例值。  
  Schema：`vendor, chip, process, memory, interconnect, server, softwareStack, frameworkCompatibility, modelCompatibility, precision, performance, powerW, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **12｜英伟达与昇腾供应链**  
  核心发现：两套生态应按相同组件层级核验供应关系，当前不预设依赖强度或替代关系。  
  图表类型：双泳道 `flow`。  
  数据来源字段：无—结构占位。  
  视觉编码：泳道标签仅为“英伟达”“昇腾”；组件层字段一致，连线全部为结构虚线，不填供应商名单和供应份额。  
  Schema：`ecosystem, componentLayer, component, vendor, product, dependency, substitute, evidence, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  ### 第三部分｜能源、成本与投资

  **13｜中国绿电与算力地图**  
  核心发现：绿电供给与智算布局的空间关系尚不能量化，当前不作资源丰富度或成本高低判断。  
  图表类型：双层 `geoMap`。  
  数据来源字段：无—结构占位。  
  视觉编码：电力层和算力层分别开关联动；无数据时不生成区域填色，图例只列字段与单位。  
  Schema：`province, adcode, renewableGenerationKWh, renewableCapacityMW, greenPowerTradingKWh, greenPowerPrice, curtailmentRate, efLOPSFP16, dataCenterLoadMW, PUE, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **14｜各区域工业电价对比**  
  核心发现：电价必须按地区、电压等级和计费组成同口径比较，当前不提供价格排序。  
  图表类型：水平 `bar`。  
  数据来源字段：无—结构占位。  
  视觉编码：保留“元/kWh”单位及分组字段，不画柱、不显示数值刻度；未来输配电价、政府性基金和绿电溢价分别存字段，不混成一个未经说明的价格。  
  Schema：`region, province, voltageLevel, tariffType, energyPrice, transmissionDistributionPrice, governmentFunds, surcharges, greenPremium, totalPrice, currency, unit, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **15｜智算中心建设成本**  
  核心发现：建设成本需区分土建、机电与IT设备，当前不填单瓦成本、总投资或成本占比。  
  图表类型：`bar`，支持后续堆叠。  
  数据来源字段：无—结构占位。  
  视觉编码：只列成本科目，不生成堆叠段；金额、币种和成本基准全部来自数据。  
  Schema：`project, currency, landCost, civilCost, powerSystemCost, coolingCost, networkCost, itEquipmentCost, otherCost, totalCapex, rackCount, itLoadMW, costBasis, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **16｜GPU服务器资产折旧**  
  核心发现：折旧曲线取决于采购价、折旧方法、年限和残值，当前不预设年限或残值率。  
  图表类型：`line`。  
  数据来源字段：无—结构占位。  
  视觉编码：x轴字段为持有月份，y轴字段为账面价值；无数据时只显示空白坐标框，不生成下降曲线。  
  Schema：`serverModel, accelerator, purchaseCost, currency, depreciationMethod, depreciationYears, residualValue, maintenanceCost, periodMonth, bookValue, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **17｜算力租赁投资回报**  
  核心发现：回报必须由租金、可计费利用率、电费和运维现金流共同计算，当前不展示示例收益率或回收期。  
  图表类型：`kpi + line`。  
  数据来源字段：无—结构占位。  
  视觉编码：KPI 字段为累计现金流、IRR、回收期，曲线字段为逐期净现金流；全部为空时不计算、不画盈亏平衡时间。  
  Schema：`projectId, capex, financingCost, rentalPrice, rentalUnit, billableHours, utilization, powerPrice, PUE, opex, tax, period, netCashFlow, cumulativeCashFlow, irr, paybackPeriod, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **18｜算力上架率与利用率**  
  核心发现：全国设施71.4%与八大枢纽约63%的统计时间和范围不同，只能分别披露，不能据此判断枢纽低于全国。  
  图表类型：独立 `kpi` 卡组，不绘制同轴比较柱。  
  数据来源字段：`facilityRackRateNational`、`hubRackRate2024`、`hubInvestment202406.racks`、`hubInvestment202406.unusedRacksDerived`。  
  视觉编码：卡一为“全国算力设施上架率71.4%，2026-06，official”；卡二为“八大枢纽上架率约63%，2024-06，official”；卡三为“机架超195万架，2024-06，official”；卡四为“推算未上架约72万架，195×37%，derived”。卡片之间使用分隔线，不使用下降箭头或优劣结论。  
  底部标注：来源＝全国上架率与八大枢纽投资事实底座；统计日期＝全国2026-06、枢纽2024-06；核验＝official/derived。  
  性质：**真数据，明确禁止直接横向比较。**

  ### 第四部分｜Token 经济

  **19｜从电力到Token的产业链**  
  核心发现：该链条用于核验电力、设备、推理产出和Token收入之间的转换，当前不标转化率。  
  图表类型：`flow`。  
  数据来源字段：无—结构占位。  
  视觉编码：通用节点为电力、数据中心、加速芯片/服务器、推理服务、模型API、Token服务；全部等宽虚线，不以线宽暗示产出。  
  Schema：`nodeId, layer, electricityKWh, PUE, itPowerMW, hardware, throughputTokensPerSecond, utilization, tokenCount, energyPerToken, costPerToken, revenue, currency, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **20｜主流模型Token生产成本**  
  核心发现：模型成本必须绑定硬件、精度、批量、输入输出结构和延迟目标，当前不进行成本排名。  
  图表类型：分组 `bar`。  
  数据来源字段：无—结构占位。  
  视觉编码：输入Token和输出Token使用不同纹理及直接标签；空数据时不生成模型行或示例柱。  
  Schema：`provider, model, hardware, precision, quantization, batchSize, inputOutputRatio, latencySLO, throughputTokensPerSecond, energyKWh, totalCost, inputCostPerMillionTokens, outputCostPerMillionTokens, currency, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **21｜国产算力Token经济性**  
  核心发现：国产算力经济性需同时核验吞吐、能耗、利用率和软件适配，当前不填性价比分数。  
  图表类型：`heatgrid`。  
  数据来源字段：无—结构占位。  
  视觉编码：行字段为硬件与模型组合，列字段为吞吐、能耗、单位Token成本、适配状态；所有单元格显示“待”，兼容性不得仅用勾号表示。  
  Schema：`vendor, chip, server, model, precision, softwareStack, batchSize, throughputTokensPerSecond, powerW, utilization, energyPerMillionTokens, costPerMillionTokens, compatibilityEvidence, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **22｜全球Token服务价格**  
  核心发现：全球价格比较需区分输入、输出、缓存、币种和计费日期，当前不生成供应商排名。  
  图表类型：分组 `bar`。  
  数据来源字段：无—结构占位。  
  视觉编码：输入、输出、缓存输入采用不同纹理；汇率为独立字段，未提供汇率时不换算、不合并币种。  
  Schema：`provider, model, serviceRegion, inputPrice, outputPrice, cachedInputPrice, billingTokenUnit, currency, fxRate, fxDate, billingMode, priceDate, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **23｜中国算力与Token出海**  
  核心发现：出海判断需要同时核验目的地、时延、合规、服务价格和真实需求，当前不断言出海规模或可行性。  
  图表类型：`flow`。  
  数据来源字段：无—结构占位。  
  视觉编码：源地、目的地和链路均为字段占位；箭头表示待核验的分析方向，不表示已发生贸易，流量宽度不编码数值。  
  Schema：`originProvince, originHub, destinationCountry, destinationRegion, serviceModel, route, latencyMS, bandwidthMbps, complianceRequirement, tokenVolume, price, currency, revenue, evidence, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

  **24｜算力产业商业机会地图**  
  核心发现：商业机会需由市场、收入模式、资本开支和风险证据共同判断，当前不给机会评分或优先级。  
  图表类型：`heatgrid`。  
  数据来源字段：无—结构占位。  
  视觉编码：行字段为建设、运营、硬件、软件、租赁、能源、Token服务等通用类别；列字段为客户、收入模式、市场规模、资本开支、利润、风险、证据；不画气泡、不填高中低评分。  
  Schema：`opportunity, segment, customer, revenueModel, marketSize, currency, capex, margin, paybackPeriod, entryBarrier, risk, evidence, date, status, source`。  
  底部标注：来源＝待接入；统计日期＝待接入；核验＝placeholder。  
  性质：**结构占位。**

