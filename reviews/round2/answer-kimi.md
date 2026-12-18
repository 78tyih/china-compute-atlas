• 先明确一个约束解释：如果“黑灰线稿不得旋转”也包括运动部件，就会与“风车应该转动”直接矛盾。以下按 **“非运动结构逐像素固定；只有指定的既有部件可以旋转、平移或缩放”** 设计。Q1 只使用你列出的真实部件。

  ## Q1. 逐图语义动作表

  01 | 风机叶片 | 左侧风机叶片绕固定轮毂顺时针旋转 90°，减速停住；不能用 120°，否则三叶风机首尾可能看起来相同。 | Camera: locked off | Prompt: Over six seconds, rotate only the existing wind-turbine blades clockwise by 90 degrees around the fixed hub, easing into a final hold. Keep the tower, mountains, solar panels, racks, bridge, city, pipes and circuit lines perfectly static. Preserve the white background, fine black-gray technical linework and single muted blue #4F8CFF. No new objects, text, glow, color spread, camera motion or looping.

  02 | 右侧线稿地球 | 地球在画面平面内绕圆心顺时针旋转 25° 后停住，脑形芯片和外围弧线保持原位。 | Camera: locked off | Prompt: Rotate only the existing line-art globe clockwise in the image plane by 25 degrees around its center, then stop and hold. Keep the brain-shaped chip outline, dense dot core, arc network and independent star cloud perfectly static. Preserve the original white background, fine black-gray linework and muted blue #4F8CFF. No axial redraw, new continents, text, particles, glow, blue diffusion, camera motion or looping.

  03 | 数据方块 | 一枚既有数据方块离开中部方块组，沿七层链水平移动，最终停靠在手机面板左缘。 | Camera: locked off | Prompt: Move one existing cube from the central data-block group horizontally along the established chain to the phone panel's left edge, dock beside the phone and hold. Keep the energy sources, building, rack chip, network cube, remaining blocks, icons, phone and wave line fixed. Preserve the white technical-line style and only muted blue #4F8CFF. No new path, object, text, trail, glow, color spread, camera motion or looping.

  04 | 上下两块中央芯片 | 两块芯片短距离垂直相向合拢，最终分别贴住水平分隔线的上下两侧，形成闭合堆叠。 | Camera: locked off | Prompt: Move the two existing central square chips vertically toward each other like a closing two-part package, stopping immediately above and below the horizontal divider. Hold the assembled final pose. Keep every fan-shaped line, separator and surrounding detail fixed. Preserve the white background, upper blue linework, lower black-gray linework and single accent #4F8CFF. No new components, text, glow, color bleeding, structural drift, camera motion or looping.

  05 | 右侧冷却风机叶轮 | 冷却柜风机叶轮绕固定轴旋转 135°，由加速到减速，最终停在新的叶片角度。 | Camera: locked off | Prompt: Rotate only the existing impeller inside the right-side cooling fan by 135 degrees around its fixed axle, accelerating gently and then easing to a final hold. Keep the fan housing, cooling cabinet, overhead trays, vertical pipes, server racks and floor piping perfectly static. Preserve the white background, precise black-gray linework and muted blue #4F8CFF. No airflow effects, new objects, text, glow, blue spread, camera motion or looping.

  06 | 左侧风机能源卡 | 风机能源卡沿既有汇入箭头方向平移到中央闪电圆章边缘，完成一次“能源输入”后停住。 | Camera: locked off | Prompt: Slide the existing wind-energy card from the left energy group along the established incoming arrow direction until it docks at the edge of the central lightning medallion, then hold. Keep the other energy cards, all computing cards, medallion, arrows and bottom icons fixed. Preserve the white background, fine black-gray technical linework and single muted blue #4F8CFF. No new cards, text, trails, glow, color diffusion, camera motion or looping.

  07 | GPU 爆炸图最上层元件 | 顶部爆炸图的最上层元件沿原装配轴下落，贴合 GPU 主体，完成装配并保持终态。 | Camera: locked off | Prompt: Lower the uppermost existing component of the exploded GPU along its established assembly axis until it seats onto the GPU body, then hold the completed assembly. Keep all other exploded components, circular callouts, middle panels, bottom charts and dotted dividers perfectly static. Preserve the white background, precise black-gray linework and muted blue #4F8CFF. No new parts, labels, glow, blue diffusion, perspective change, camera motion or looping.

  08 | 三列开关节点环 | 左、中、右三列的开关节点环依次顺时针转动 60°，像三个机械拨盘接力切换，最后全部保持新节点位置。 | Camera: locked off | Prompt: Turn the three existing switch-node rings clockwise in left-to-right sequence, each by 60 degrees around its own fixed center, until all three hold their new node positions. Keep antennas, rack rows, chips, databases, terminal screens, border and corner marks perfectly static. Preserve the white background, fine black-gray linework and single muted blue #4F8CFF. No new nodes, text, pulses, glow, color spread, camera motion or looping.

  09 | 第六张卡片的胶囊滑块 | 滑块 knob 从胶囊左端平移到右端，到位后停住，形成明确的开关状态切换。 | Camera: locked off | Prompt: Slide the existing knob inside the sixth card's capsule slider from its left end to its right end, then stop and hold the switched state. Keep the globe, six downward arcs, other five cards, all charts, lists, liquid column and bottom process icons perfectly static. Preserve the white background, fine black-gray technical linework and muted blue #4F8CFF. No new controls, text, glow, blue fill expansion, camera motion or looping.

  10 | 中央算力卡内齿轮 | 齿轮绕固定轴旋转 35° 后停住；采用非整齿距角度，避免首尾因齿形对称而看似相同。 | Camera: locked off | Prompt: Rotate only the existing gear inside the central computing card by 35 degrees around its fixed axle, then ease to a stop and hold. Keep the three main cards, both thick arrows, outer dotted loop, documents, charts, shield, coins, bar icons and side icons perfectly static. Preserve the white background, precise black-gray linework and single muted blue #4F8CFF. No new objects, text, glow, color diffusion, camera motion or looping.

  全部锁定机位是有意为之：任何 push-in、pan 或 tilt 都会让本应固定的线稿产生全局像素变化，也会削弱“部件自己运动”的证据。

  ## Q2. 技术路线：以 B 为主，不先做整图 VideoGen

  选择 **B：代码局部几何变换**。Q1 的 Prompt 用作统一动作规格，也可供后续局部生成实验使用，但不代表主路线改成 A。

  ### 理由

  - 已经实测 A 的两个典型失败端点：保守提示词动作不足，强动作提示词则蓝色扩散、线稿被覆盖。当前硬约束没有给整图重绘留下多少容错空间。
  - B 能把“谁动、动多少、在哪里停”写成确定参数，而不是依赖提示词概率。
  - B 可以保证非运动区不变，也不会自行发明物件、文字、蓝块或隐藏结构。
  - 15fps 下的可读性主要取决于清晰的大轮廓动作，不需要复杂物理模拟。90° 风机旋转、方块跨场景位移、GPU 装配，都比增加更多光效更直接。

  ### 实施方式

  1. **每图拆成三层**：固定底版、运动部件、固定前景遮挡层。运动部件 mask 要包含抗锯齿边缘，不能简单按蓝色取 mask，因为本次多数运动件是黑灰线稿。
  2. **建立无运动件的原始位置底板**。叶片、卡片或元件移走后，原位置应恢复为白底或原本存在的静态结构，不能残留旧姿态形成重影。
  3. **只变换运动层**：使用 `rotate / translate / scale` 和 eased keyframes；前段起步、中段主动作、末段至少约 0.8 秒稳定停留。禁止 trail、glow、blur、粒子及额外蓝色叠加。
  4. **遮挡关系显式处理**：例如 07 的 GPU 元件落到主体后方时，应由固定前景层遮住相应边缘，而不是把整个元件始终贴在最上层。
  5. **颜色锁定**：运动件只能携带其原有颜色；原来不是蓝色的部件，运动后仍不得变蓝。抗蚂蚁色阶只能沿用原图的白、灰阶和蓝色 hue，不做全局调色。
  6. **GIF 编码也要锁定**：使用共享 palette，避免逐帧自适应调色板和时域 dithering，否则静态区即使合成时没有变化，编码后仍可能出现像素噪声。
  7. **不伪造隐藏表面**：02 明确采用画面平面内旋转，而不是要求生成看不见的地球背面。若动作必须依赖真实 3D 信息，应改动作设计，而不是让模型猜。

  ### 代价

  - 十张都需要人工检查或修整运动 mask，尤其是线与面相连的部件。
  - 视觉会更接近精密的 2D mechanical animation，而非真实三维摄影。
  - 平移卡片会留下空位，移动芯片可能使其与固定汇聚线产生连接关系问题；其中 **04 最需要警惕“芯片动了，但线还钉在原处”**。
  - 复杂遮挡、透视和真实轴向自转仍是 B 的弱项，不能靠增加插值帧解决。

  A 可以生成更自然的遮挡和体积，但针对这组图，它的收益不足以抵消已经验证过的结构与色彩风险。C 也不应成为默认答案，因为“只让 AI 动局部”仍可能在该局部改线、改色，而且难以保证首尾姿态精确。

  ## Q3. 增加“指定部件确实完成指定动作”的验收

  现有整图幅度和热力图相关性只能说明“画面变了”，不能证明“运动件动了”。应为每张建立动作真值，包括运动部件 mask、全时段运动区域、目标姿态和关键路径。

  建议增加以下检查：

  - **静态区逐像素一致性**  
    定义 `M_action` 为运动部件整个轨迹的 swept mask，加上原位置修复区。对 B 路线，`M_action` 外的黑灰线稿、白底和蓝色像素应逐帧不变，目标就是变化率为 0，而不是设一个较宽松的阈值。

  - **部件姿态跟踪**  
    对旋转件估计角度，对平移件估计 centroid，对装配件估计与目标接合位置的距离。每帧与目标轨迹比较；终帧应达到目标角度或位移的至少 95%，最后约 12 帧姿态稳定。

  - **变换模板匹配，而非普通物体检测**  
    把原始运动件按预期姿态做 warp，再与实际帧的运动区比较 edge Chamfer distance、mask IoU 或 SSIM。正确姿态的匹配必须显著优于“原始姿态不运动”和错误方向姿态。这样蓝色覆盖物、光斑不能冒充部件运动。

  - **动作专属状态机**  
    每张除通用指标外再验一个语义条件，例如：
    - 01、05、10：角度从初值到目标值，方向正确。
    - 03：同一方块从方块组出发，经过中间 waypoint，最终到达手机边缘。
    - 06：风机卡从左侧卡位到中央圆章边缘。
    - 07：元件与 GPU 主体的装配间隙持续下降，终帧接合。
    - 08：左、中、右的动作时间窗顺序正确。
    - 09：knob 的相对位置从胶囊左侧切换到右侧。

  - **身份与无重影检查**  
    全过程中只能追踪到同一个运动件；原位置不得残留其完整旧姿态，也不得出现一个额外副本。运动前后应能保持主要轮廓、线段和内部细节对应。

  - **首尾差必须落在运动件上**  
    分别计算运动区与静态区的首尾差。验收依据是运动区达到目标姿态差，同时静态区无差，不再用整图首尾差代替。

  - **颜色越界检查**  
    蓝色像素不得出现在原蓝色区域及运动件合法轨迹之外；检查 hue 偏移、蓝色面积增长和白色背景污染。仅检查平均色不够，因为局部蓝块可能被平均数掩盖。

  现有累积幅度、瞬时峰值和 45 对相关性可以保留，但降为辅助指标。最后仍应加一项盲测：不看标题，让验收者回答“哪个部件做了什么”，用于发现指标正确但语义仍不可读的情况。

  ## Q4. 最强反对意见与最小样片

  最强的反对意见会是：

  > 这不是“真实世界运动”，只是把线稿剪下来做 2D 纸片旋转和平移；没有透视、遮挡和结构联动，可能比抽象光效更像 PPT。

  这个批评成立，但本次优先级应当是 **先让动作主体和结果可读，同时守住线稿与颜色**，而不是追求完整物理仿真。

  最可能失败的一处是 **运动件与固定线稿无法干净分离**：旋转后原位置残留、移动后露出错误背景、固定连线仍指向旧位置，最终产生重影或“贴纸滑动”。04 尤其容易暴露这个问题，因此不适合作为第一张验证样片。

  最小可行样片建议选三张：

  1. **01 west-east-flow**：直接回应用户的风车例子，验证旋转、旧姿态擦除和固定轮毂。
  2. **03 stage-relay**：验证同一方块跨场景平移、路径可读性和终态停靠。
  3. **07 band-reveal**：验证最困难的爆炸图装配、遮挡和精细线稿保持。

  01、03 必须通过再扩展；07 用来决定复杂装配件是否仍适合纯 B。不要先用十张批量生成来验证路线，也不要为了救复杂样片立即回到整图 VideoGen。

