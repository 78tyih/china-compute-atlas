**主路线选 B：原图部件分层 + 局部几何变换 + 遮挡合成。** 保留代码驱动，改变代码控制的对象：从额外生成的蓝色效果，转为原图已有的风机、芯片、卡片、方块等部件。

但必须先指出一个约束冲突：**如果“黑灰线稿不得旋转、漂移”也包括风机叶片本身，那么风机旋转就不可能实现。** 可执行的约束应改为：

> 非动作区域的黑灰线稿逐帧不变；指定动作部件允许受控的刚体平移、旋转或等比缩放，部件自身线条不得扭曲、增删或变色。

以下方案以这条明确的局部豁免为前提。如果原约束一字不改，就无法完成这次主体运动转向。

## Q1. 逐图语义动作表

以下仅依据你提供的画面描述，没有假定已经看到原图。涉及部件能否独立抠出、遮挡后是否存在完整轮廓，需要制作时检查。**卡片与图标的运动按信息图语义表达，不冒充真实设备内部机制。**

全部采用 **Camera: locked off**，先证明部件本身在动。统一时序建议：0–0.6 秒展示起点，0.6–4.8 秒完成动作，4.8–6 秒保持终态。英文 Prompt 均少于 110 words，可作为动作说明或备选生成式测试提示词；主路线 B 的保真依赖分层与合成规则。

| ID | 动作部件 | 中文一句话 | Camera | Prompt |
|---|---|---|---|---|
| **01 west-east-flow** | 左侧一台既有风机的叶轮 | 风机叶轮绕原轴心平稳转动，再减速停在与起点明显不同的角度，塔架及其他能源设施保持静止。 | locked off | Animate only the existing rotor of one left-side wind turbine. Rotate it rigidly around its original hub, then decelerate and stop at a visibly different orientation, avoiding a symmetry-equivalent final angle. Keep its tower, mountains, solar panels, racks, bridge, city, and pipelines fixed. Preserve the white background, fine black and gray linework, and existing muted blue #4F8CFF accents. No glow, trails, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, with a clear final hold. |
| **02 arc-relay** | 左下角既有独立星点云 | 左下角星点云作为一个整体向脑形核心靠拢，停在核心外围，形成从分散到归集的构图变化。 | locked off | Translate the existing isolated lower-left star-point cluster as one rigid group toward the brain-shaped core. Preserve every point and their internal spacing. Stop just outside the core without covering its dense black center. Keep the brain outline, globe, arc network, and all other marks fixed. This is a discrete information-group movement, not a light effect. Preserve white, fine black and gray linework, and existing #4F8CFF accents. No trails, glow, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, ending with a hold. |
| **03 stage-relay** | 右侧一枚既有小方块 | 一枚既有小方块从右侧散布区域移到手机面板边缘并被其遮挡，表达一个数据单元交付到终端。 | locked off | Move one existing small square from the right-side scattered blocks toward the existing phone panel. Keep the square rigid and unchanged in color and size. Let it pass behind the phone boundary and remain occluded, representing delivery to the terminal. Keep the seven-stage chain, phone geometry, wave line, and every other block fixed. Preserve the white background and fine black-gray technical drawing with existing #4F8CFF accents. No luminous packets, trails, glow, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, with a final hold. |
| **04 radial-burst** | 上层中央方形芯片 | 上层芯片沿竖直方向抬离原位并停住，下层芯片保持原位，形成可直接对照的局部分解示意。 | locked off | Lift only the upper ecosystem's existing central square chip vertically as a rigid cutout, stopping clearly above its original position. Keep its size, orientation, and internal drawing unchanged. Treat this as a diagrammatic exploded separation; do not invent a socket or hidden hardware. The horizontal divider, fan-shaped connections, lower chip, and surrounding structures remain fixed. Preserve white, fine black-gray linework, and existing muted #4F8CFF. No stretching connections, glow, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, ending with a hold. |
| **05 vertical-fall** | 右侧冷却柜整体 | 右侧冷却柜沿等轴测地面方向侧移，与机房主体拉开一个清晰间隙，展示冷却模块的分解位置。 | locked off | Translate the existing right-side cooling cabinet outward along an isometric floor direction, opening a clear gap from the server-room assembly. Move the cabinet as one rigid module, preserving its fan and all visible details. This is an exploded technical diagram, not a claim that the cabinet rolls or disconnects in operation. Keep racks, overhead trays, blue pipes, and floor routes fixed. Preserve white, fine black-gray linework, and existing #4F8CFF accents. No new wheels, connectors, hidden surfaces, glow, text, symbols, or additional colors. Six seconds, one play, final hold. |
| **06 ring-expand** | 左侧三张能源卡 | 三张既有能源卡依次向中心靠拢，收成紧凑但互不遮挡的一组，表达多种能源汇聚。 | locked off | Move the three existing left-side energy cards inward, one after another, into a tighter non-overlapping group beside the central lightning badge. Preserve each card's size, orientation, border, and internal artwork. End with all three cards visibly closer together. Keep the central badge, right-side compute cards, dotted arrows, outer frame, and bottom icons fixed. Treat this as information grouping. Preserve the white background, fine black-gray linework, and existing #4F8CFF accents. No moving lights, glow, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, final hold. |
| **07 band-reveal** | 顶部 GPU 爆炸图的既有分层零件 | GPU 爆炸图中的既有零件沿原分解轴依次合拢，最终形成比开头更紧凑的装配状态。 | locked off | Animate only the existing separated components in the top GPU exploded drawing. Translate them sequentially along their existing exploded axis into a compact assembled arrangement. Preserve every component's shape, orientation, scale, and artwork; use correct overlap rather than morphing. Do not invent hidden surfaces or additional parts. Keep circular callouts, middle panels, bottom charts, and dividers fixed. Preserve white, fine black-gray technical linework, and existing #4F8CFF accents. No glow, new text, numbers, symbols, objects, or additional colors. Six seconds, one play, with a clear assembled final hold. |
| **08 column-cascade** | 中间一列的三枚芯片 | 中间列的三枚芯片从并排位置依次叠合成带错位边缘的紧凑芯片组，表达资源池化，其余两列作为静态参照。 | locked off | In the middle column only, translate the three existing chip icons into a compact, slightly offset stack, one after another. Keep enough of each chip visible to preserve the count of three. Preserve their shapes, orientation, scale, and original colors. This is a diagrammatic resource-pooling action, not physical chip installation. Keep both outer columns, antennas, node rings, racks, databases, screens, and border fixed. Preserve white, fine black-gray linework, and existing #4F8CFF accents. No light cascades, glow, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, final hold. |
| **09 bar-fill** | 第六张卡片的胶囊滑块 | 胶囊滑块中的既有滑动部件沿原轨道从当前位置移到另一端，并停住，表达一次明确的参数调节。 | locked off | Move the existing movable element inside the sixth card's capsule slider along its original track to a clearly different endpoint. Preserve the element's shape, size, and color. Keep the track, card border, globe, dotted arcs, other five cards, and bottom process icons fixed. Do not add a handle if none is visibly present in the source. Preserve the white background, fine black-gray technical linework, and existing muted #4F8CFF accents. No glow, trails, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, with a final hold. |
| **10 loop-relay** | 中央商业场景主卡 | 商业场景卡以中心为锚点适度放大并保持，表达从能源与算力链路中选中、突出最终应用。 | locked off | Uniformly enlarge only the existing business-scenario card around its own center, ending at a modest but clearly larger size. Scale its border and internal artwork together without distortion. Keep it within available clearance, without covering the thick blue arrows or outer loop. Keep the energy card, compute card, surrounding icons, and dotted loop fixed. This is a diagrammatic focus action. Preserve white, fine black-gray linework, and existing #4F8CFF accents. No camera zoom, glow, new objects, text, numbers, symbols, or additional colors. Six seconds, one play, final hold. |

这里有两项明确的制作门槛：

- **09**：描述里有“胶囊滑块”，但没有证实存在可独立移动的滑块头。若原图没有，不能补画；应改用同图已知存在的液位柱，移动其既有液面边界。
- **04、05、07**：分离或装配会改变遮挡关系。若必须凭空补出隐藏结构才能完成，就缩短位移或收紧动作范围，不能自行发明底座、插槽、接口。

十张的动作分别是：轴转、整体归集、遮挡交付、垂直分离、等轴测侧移、顺序聚组、轴向装配、错位叠合、轨道调节、局部放大。差异来自部件状态变化，而非仅换运动曲线。

## Q2. 技术路线

### 选择 B 的理由与代价

已核验的失败记录说明，A 在这组素材上的主要矛盾是：动作约束弱时几乎不动，动作加强后又破坏强调色与线稿。B 可以直接指定“哪个部件、绕哪个轴、移动多少、被谁遮挡”，也能在静态区做到像素级保真。

**代价是逐图资产拆分。** 一张扁平 PNG 没有真实的前后层关系；把风机叶轮或 GPU 零件拿走，原位置留下什么，是比写动画函数更难的问题。工作重心会从十套几何特效引擎，转成十套经过核对的局部图层与遮挡关系。

建议把现有引擎保留为技术底座，替换其动作对象与合成方式：

1. **拆分原有主体。** 提取实际轮廓与 Alpha，不旋转带白底的矩形裁片，避免白色矩形擦掉邻近线稿。
2. **建立静态底板。** 动作部件离开的位置只能恢复有依据的背景。白底可恢复白色；被遮住的复杂线稿没有依据时，不使用生成式猜补。
3. **设置前后遮挡。** 例如 03 的方块进入手机区域后，由原手机图层遮住；不能靠透明度渐隐冒充进入。
4. **执行确定性变换。** 每帧从原始部件重采样，不用上一帧继续旋转或缩放，避免细线逐帧变软。
5. **统一导出。** 保持 90 帧、960×549、单次播放；15fps 的帧延时用 60/70ms 分配，总和精确到 6000ms，并检查播放器的实际单次播放行为。

### 防止蓝色扩散与结构漂移

- **颜色跟着原部件走。** 不加发光、模糊、加色混合、运动拖尾，也不根据颜色阈值重新“生长”蓝色区域。
- **只在授权遮罩内变化。** 遮罩覆盖部件运动扫过的范围、原位置修补区与必要遮挡区；其外直接复制原图。
- **保持蓝色覆盖量可解释。** 平移和旋转时，蓝色面积应近似守恒；缩放时按面积比例变化；进入遮挡时只能按实际遮挡减少。
- **固定 GIF 全局调色板。** 使用原图的白、灰阶和蓝色抗锯齿色阶，避免逐帧量化造成闪色；白底固定为纯白。这里的抗锯齿过渡不应变成新的色相。
- **缩放与旋转先在较高分辨率合成，再统一降采样。** 这是减少细线闪烁的方法，不能替代最终 960×549 成片检查。

当前不选 C：生成式补洞或生成局部运动，会把最敏感的线稿结构重新交给不稳定环节，增加验证成本。

## Q3. 增加“具体部件真的动了”的量化检查

现有变化热力图证明“哪里发生了变化”，不能证明“变化的是那个部件”。应为每张增加一个 **对象级动作契约**：对象遮罩、运动参数、预期终态、静态保护区。

下面阈值是小样起始建议，不是已验证结果。

| 检查 | 量化方法 | 验收关注点 |
|---|---|---|
| **对象身份保持** | 将每帧部件按预期变换逆变换回原位，比较边缘轮廓与原部件；对遮挡区只比较可见部分 | 确认始终是原来的部件，建议容许约 1px 边缘误差，边缘匹配 F1 起始目标 ≥0.95 |
| **实际位姿变化** | 从最终导出帧追踪轮廓或特征点，测量角度、质心、缩放比例，而不是只读动画参数 | 实际运动与计划轨迹一致；位置偏差可先以 ≤1–2px 为目标 |
| **终态关系成立** | 检查部件间距离、层间距、重叠率或轨道位置 | 如 07 分层间距明显缩小；09 滑块处于新位置；03 方块遮挡比例按过程增加 |
| **运动可见度** | 测量部件尺寸、轮廓位移与最终可见面积，并在交付尺寸查看 | 防止“数学上旋转了，但部件太小，看不出来” |
| **静态区保护** | 在动作扫掠区外，对原图与各帧做逐像素差分 | 合成母版应为零差异；GIF 与采用同一调色板编码的静态基准比较，避免把量化误差当运动 |
| **蓝色面积与外溢** | 比较蓝色覆盖量和变换、遮挡所预测的面积；检查授权区域外新增蓝色 | 无无法解释的蓝色增量，无区域外扩散 |
| **终态稳定** | 比较最后约 1 秒各帧的对象位姿和像素差 | 动作已经完成并停住，而不是停在半途或继续闪烁 |

特别要补两条：

**旋转必须排除对称终态。** 若风机是三叶片，转 120°可能与起点几乎相同；验收应比较可见轮廓差异，不能只看累计旋转角度。

**“语义可读”还需要盲测。** 不展示文件名和动作说明，让观看者回答“哪个部件做了什么、最后变成什么状态”。小样可用 5 人中至少 4 人答对作为初筛门槛。十张动作互异也应检查观看者是否能区分，而不能只依赖热力图相关性。

## Q4. 最强反对意见与最小小样

最强反对者会说：

> 你把蓝色特效换成了 PNG 零件搬家。卡片聚拢、芯片叠合虽然可读，却未必解释算力产业的因果关系；如果底板和遮挡处理不好，还会像剪纸拼贴。

这个反对意见成立。**主体发生位移，是必要条件；动作表达了正确关系，才是目标。** 尤其 04、05、06、08、10 属于分解、分组或强调表达，不能宣传成真实设备运行机制。

最可能失败的一处，是**原图缺少可独立运动的完整部件和可信底板**：叶轮与塔架线条粘连、GPU 零件互相遮挡、卡片周围没有移动空间。此时增加动作幅度只会暴露缺口。

建议先做三张：

| 小样 | 验证目标 | 通过的关键 |
|---|---|---|
| **01 风机旋转** | 最直接回应用户“风车就应该转”的要求 | 叶轮可辨、塔架不动、无双影、终态不与起点对称重合 |
| **07 GPU 装配** | 验证动作是否真正解释结构关系 | 原有零件能沿原轴合拢，遮挡合理，不补造零件 |
| **09 滑块调节** | 建立最简单、最清楚的状态变化基准 | 原图确有可动滑块；轨道和卡片不动，最终位置一眼可辨 |

若只做两张，优先 **01 + 07**。这两张分别检验用户明确要求的物理运动，以及最能体现技术内容的装配语义；通过后，再扩展信息图分组与强调动作。