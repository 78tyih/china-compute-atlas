• ## Q0｜“分镜”与“单镜头”的裁定

  采用 **“每张图一个固定机位的 6 秒单镜头，镜头内部用 beat 编排动作”**。

  - **镜头 Shot**：从原图出发，6 秒连续时间，不切镜、不推拉摇移、不改变构图。
  - **分镜 Beat**：镜头内部的时间段，是主体动作、电力传导、次级响应和终态定格的编排单位，不是机位切换。
  - **动作层**：主体负责可辨认的语义动作；电力负责沿既有路径定向传播；次级只响应主事件；其余区域保持静止。

  这样取舍是因为 `editorial-comic-motion` 的单镜头要求与既有路径的连续性更强。多机位会切断“起点—路径—终点”的空间关系，也增加线稿、白底和物体身份漂移。“整幅画面动起来”应理解为**各规划区域按因果顺序参与**，而不是所有部件同时抖动。

  ---

  ## Q1｜逐图分镜表

  统一规则：

  - `Camera：固定` 均指原图视角完全锁定，无 pan、zoom、reframe、cut。
  - 通电后的“深蓝”统一实现为**原蓝色像素变为 solid `#4F8CFF`**，不新增色相，不扩大蓝色区域。
  - 所有 Prompt 均少于 110 个英文单词，可单独作为图生视频指令或代码动效规格。
  - 最后 0.7–0.8 秒为稳定终态，不回开头、不循环。

  ### 01 west-east-flow

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 01-B1 | 起势·风轮 | 0–1.2s | 主体 | 风机叶轮顺时针转 90° 并停稳，建立西侧能源输入。 | 固定 | Locked camera. Rotate only the existing wind-turbine rotor clockwise by 90 degrees, then stop. Keep every other object still, the background pure white, and non-moving line art exact. Use only #4F8CFF; no new objects, text, glow, blur, trails, or blue spread. |
  | 01-B2 | 汇流·西段 | 1.2–3.2s | 电力 | 波前从蓝色管路左端向东推进，经过光伏侧，抵达中部枢纽。 | 固定 | Locked camera. Move one directional energizing front from the left end of the existing horizontal blue pipe eastward to the central hub. Passed pipe pixels remain solid #4F8CFF. Keep the rotor and city still. Preserve white and line art; no off-path blue, glow, blur, trails, new objects, or text. |
  | 01-B3 | 输送·东段 | 3.2–5.2s | 电力＋次级 | 电力先由枢纽到城市端，随后底部电路线自西向东依次通电，城市既有蓝点最后响应。 | 固定 | Locked camera. Continue the front from the central hub along the existing blue pipe to the city endpoint. Then energize the bottom parallel circuit lines west to east in sequence. After arrival, switch only existing city blue details to solid #4F8CFF. Preserve masks, white background, and line art; no glow or spreading blue. |
  | 01-B4 | 终态定格 | 5.2–6.0s | 静止 | 风轮保持新角度，全部目标管路保持通电，城市端稳定。 | 固定 | Locked camera. Hold the rotated rotor, fully energized routes, and city destination states completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No new motion, objects, text, glow, blur, trails, blue spread, or reset to the opening state. |

  ### 02 arc-relay

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 02-B1 | 起势·核心收束 | 0–1.3s | 主体 | 脑形轮廓内的黑点核心有序收拢成更紧凑的稳定点簇。 | 固定 | Locked camera. Contract only the existing black-dot core inside the brain outline into a compact, orderly cluster, then lock it. Do not move the brain outline, arcs, globe, or star cloud. Preserve pure white and original line art; no new dots, symbols, text, colors, glow, blur, or trails. |
  | 02-B2 | 弧桥通电 | 1.3–3.8s | 电力 | 从弧线群最左端蓝点起，沿既有点线弧由上至下逐条传向地球左侧节点。 | 固定 | Locked camera. Energize from the leftmost existing blue sample in the arc group, along the existing dotted arcs, toward the globe’s left-side nodes. Run the upper arc first, then lower arcs. Passed samples remain solid #4F8CFF. Never connect gaps with new lines; preserve white, line art, and all other objects. |
  | 02-B3 | 地球响应 | 3.8–5.2s | 主体＋次级 | 地球到达电力后绕竖直轴转 20° 停止，左下星点云从属于该到达事件逐颗转为通电态。 | 固定 | Locked camera. After arc arrival, rotate only the existing wireframe globe around its vertical axis by 20 degrees, then stop. Subsequently switch existing blue stars in the lower-left cloud to solid #4F8CFF one by one. Add nothing. Preserve white, black-gray lines, sharp edges, and fixed composition. |
  | 02-B4 | 终态定格 | 5.2–6.0s | 静止 | 核心保持收束，弧线保持通电，地球与星点云停在新状态。 | 固定 | Locked camera. Hold the contracted core, energized arcs, rotated globe, and activated star cloud completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No further rotation, flicker, new objects, text, glow, blur, trails, blue spread, or loop reset. |

  ### 03 stage-relay

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 03-B1 | 起势·方块启程 | 0–1.1s | 主体 | 数据方块先沿链移动到网络立方体之后的中继位置并短暂停顿。 | 固定 | Locked camera. Move only the existing data square along the established chain to an intermediate position just after the network cube, then pause. Keep all seven stages and the phone in place. Preserve pure white and original line art; no new objects, text, colors, glow, blur, trails, or camera motion. |
  | 03-B2 | 波浪线接力 | 1.1–3.6s | 电力 | 波前从风机、光伏旁的波浪线左端向右，穿过大楼、机柜芯片和网络立方体，追上数据方块。 | 固定 | Locked camera. Move an energizing front from the left end of the existing blue wave line beside wind and solar, rightward through the building, rack-chip, and network-cube stages, ending at the waiting data square. Passed wave pixels remain solid #4F8CFF. Do not move other objects or paint outside the wave mask. |
  | 03-B3 | 方块停靠 | 3.6–5.3s | 主体＋次级 | 数据方块继续向右嵌入手机面板，停靠后小图标群从左到右切换既有蓝色状态。 | 固定 | Locked camera. Continue the same data square rightward along the chain and dock it precisely into the existing phone panel, then stop. After docking, activate only existing blue details in the small icon group from left to right. Preserve white, line art, phone geometry, and the energized wave; no extra squares or effects. |
  | 03-B4 | 终态定格 | 5.3–6.0s | 静止 | 方块保持嵌入，波浪线保持通电，右侧图标保持响应状态。 | 固定 | Locked camera. Hold the docked square, energized wave line, and activated icon states completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No rebound, further movement, new objects, text, glow, blur, trails, blue spread, or return to the initial frame. |

  ### 04 radial-burst

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 04-B1 | 起势·芯片转向 | 0–1.4s | 主体 | 上层中央芯片在画面平面内顺时针转 45° 并锁定，形成明确新姿态。 | 固定 | Locked camera. Rotate only the upper central chip clockwise by 45 degrees in the image plane, then lock its orientation. Keep the lower chip, separator, and all fan lines fixed. Preserve pure white and non-moving line art; no new components, text, symbols, colors, glow, blur, trails, or camera motion. |
  | 04-B2 | 上层汇聚 | 1.4–3.4s | 电力 | 上层左右扇形路径从外侧端点同时向中央芯片汇入，波前方向为向心。 | 固定 | Locked camera. On the upper ecosystem only, move two inward energizing fronts from the far left and far right ends of existing blue fan-line segments toward the rotated central chip. Passed segments remain solid #4F8CFF. Do not cross the horizontal separator or invent missing connectors. Preserve white and all black-gray lines. |
  | 04-B3 | 下层分发 | 3.4–5.2s | 电力＋次级 | 随后下层从中央芯片向左右外端分发，外侧既有节点在波前到达后响应，不虚构上下层连接。 | 固定 | Locked camera. On the separate lower ecosystem, energize existing blue fan-line samples outward from the central chip toward both left and right outer endpoints. Activate only existing endpoint blue details upon arrival. Do not create a vertical connection between ecosystems. Keep passed samples solid #4F8CFF and all other pixels unchanged. |
  | 04-B4 | 终态定格 | 5.2–6.0s | 静止 | 上汇聚、下分发均完成，中央芯片保持转向后的稳定状态。 | 固定 | Locked camera. Hold the rotated upper chip, inward-energized upper fan lines, outward-energized lower fan lines, and endpoint states completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No new motion, connections, objects, text, glow, blur, trails, or blue expansion. |

  ### 05 vertical-fall

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 05-B1 | 顶桥起势 | 0–1.1s | 电力 | 顶部桥架中的既有蓝色走线从左向右推进，依次到达各竖管入口。 | 固定 | Locked camera. Move one energizing front left to right along the existing blue route in the top cable tray, stopping sequentially at each vertical pipe entrance. Passed route pixels remain solid #4F8CFF. Keep pipes, racks, cooling cabinet, and fan still. Preserve white, line art, and exact path masks; no glow or trails. |
  | 05-B2 | 竖管下送 | 1.1–3.6s | 电力＋主体 | 各粗蓝竖管按从左到右顺序自上而下通电，右侧支路到达后冷却风机转 120°。 | 固定 | Locked camera. Energize the existing thick vertical blue pipes top to bottom, one pipe at a time from left to right. When the right branch reaches the cooling cabinet, rotate only its existing fan by 120 degrees. Passed pipe pixels remain solid #4F8CFF. Preserve white, line art, pipe widths, and all unrelated objects. |
  | 05-B3 | 地面分配 | 3.6–5.2s | 电力＋主体＋次级 | 电力由竖管底部沿地面管线送往左侧机柜和右侧冷却端，风机停止，机柜蓝点随后响应。 | 固定 | Locked camera. Continue from the vertical pipe feet along existing floor pipes toward the left rack array and right cooling endpoint. Stop the cooling fan at its new orientation. After floor arrival, activate only existing rack blue indicators. Keep every passed route solid #4F8CFF; no off-path blue, glow, blur, or new objects. |
  | 05-B4 | 终态定格 | 5.2–6.0s | 静止 | 顶桥、竖管、地面管线全部保持通电，风机与机柜响应稳定。 | 固定 | Locked camera. Hold the energized tray, vertical pipes, floor routes, rotated cooling fan, and rack indicators completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No continued rotation, flicker, new objects, text, glow, blur, trails, blue spread, or loop reset. |

  ### 06 ring-expand

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 06-B1 | 起势·中心下压 | 0–1.0s | 主体 | 中央闪电圆章垂直下压一小段距离并保持在按下终态，闪电本身不变形。 | 固定 | Locked camera. Move only the central lightning circular badge downward by a small distance, like a deliberate button press, and keep it pressed. Do not rotate or distort the lightning symbol. Keep all cards and arrows fixed. Preserve pure white, line art, and #4F8CFF only; no new symbols, text, glow, blur, or trails. |
  | 06-B2 | 能源汇入 | 1.0–3.2s | 电力 | 左侧风、光、水三张卡按上中下顺序，沿各自点线箭头向中心通电。 | 固定 | Locked camera. Energize the three existing left-side dotted arrows in top, middle, bottom order, from each energy card toward the central badge. Follow each arrow’s actual curvature and direction. Passed dots remain solid #4F8CFF. Do not draw new connectors or move cards. Preserve white, line art, and sharp dot shapes. |
  | 06-B3 | 算力分发 | 3.2–5.1s | 电力＋次级 | 中心再按上中下顺序向右侧楼宇、机柜、芯片卡分发，底部图标从属于输出完成依次响应。 | 固定 | Locked camera. After all inputs arrive, energize the three existing right-side dotted arrows from the central badge toward the building, rack, and chip cards in top, middle, bottom order. Then activate existing blue details in the bottom icon row left to right. Keep passed dots solid #4F8CFF; add no lines, objects, glow, or text. |
  | 06-B4 | 终态定格 | 5.1–6.0s | 静止 | 中心保持按下，六张卡与底部图标保持各自的新通电状态。 | 固定 | Locked camera. Hold the pressed central badge, all six energized arrows, destination card states, and bottom icon states completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No badge release, new motion, objects, text, glow, blur, trails, blue spread, or loop reset. |

  ### 07 band-reveal

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 07-B1 | 起势·盖板装配 | 0–1.4s | 主体 | GPU 顶层盖板垂直下降并准确贴合，形成明确装配终态。 | 固定 | Locked camera. Lower only the existing GPU top cover vertically until it seats precisely on the GPU assembly, then stop. Keep every callout, panel, and chart fixed. Preserve pure white and non-moving line art; no new components, text, symbols, colors, glow, blur, trails, or camera motion. |
  | 07-B2 | 标注回路 | 1.4–2.8s | 电力 | 电力从既有圆形标注沿各自点线引向 GPU 元件，按先左后右顺序到达。 | 固定 | Locked camera. Energize only existing blue samples on the GPU callout leaders, moving from each circular callout along its existing dotted leader toward the corresponding GPU component, left callouts before right. Passed samples remain solid #4F8CFF. Never create new leader lines or cross empty gaps. Preserve the assembled GPU and white background. |
  | 07-B3 | 分区扫描 | 2.8–5.2s | 电力＋次级 | 中部四格从左到右、底部两格再从左到右逐段通电，折线终点只作从属响应，跨格不补线。 | 固定 | Locked camera. Energize existing blue dotted segments in the four middle panels left to right, then the two bottom panels left to right. Treat disconnected segments separately and never draw across gaps. Activate only existing blue chart endpoints upon arrival. Passed segments remain solid #4F8CFF; preserve white, black-gray dividers, charts, and assembled GPU. |
  | 07-B4 | 终态定格 | 5.2–6.0s | 静止 | GPU 保持装配完成，各分格保留逐段扫描后的稳定终态。 | 固定 | Locked camera. Hold the assembled GPU, energized callout samples, middle and bottom panel states, and chart endpoints completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No further scanning, new objects, text, glow, blur, trails, blue expansion, or reset to the exploded opening state. |

  ### 08 column-cascade

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 08-B1 | 起势·开关锁定 | 0–1.4s | 主体 | 左、中、右三列的开关节点依次沿节点环顺时针转 90° 并锁定。 | 固定 | Locked camera. Move the existing node on each switch ring clockwise by 90 degrees, left column first, then center, then right, locking each node at its new position. Keep rings and all stacked components fixed. Preserve pure white and original line art; no new nodes, symbols, text, colors, glow, blur, or trails. |
  | 08-B2 | 边框巡检 | 1.4–3.7s | 电力 | 波前从外框左上角既有蓝点出发，沿点线边框顺时针走一圈，仅执行一次。 | 固定 | Locked camera. Start at the existing blue dot nearest the outer frame’s upper-left corner and move one energizing front clockwise around the existing dotted border, returning to the start only once. Passed dots remain solid #4F8CFF. Do not continue looping or invent border segments. Preserve all three columns, white background, and line art. |
  | 08-B3 | 三列级联 | 3.7–5.2s | 次级 | 开关与边框完成后，三列错拍地从天线、机柜、芯片、数据库到终端屏幕切换既有蓝色细节。 | 固定 | Locked camera. After the border pass, activate existing blue details within each column from antenna to racks, chips, databases, and terminal screen. Stagger columns left, center, right. This is node-state activation only: do not invent vertical connectors or move components. Preserve white, black-gray geometry, and solid #4F8CFF without area growth. |
  | 08-B4 | 终态定格 | 5.2–6.0s | 静止 | 三列开关保持新位置，边框与纵向节点保持完成后的状态。 | 固定 | Locked camera. Hold the locked switch nodes, completed border, and all top-to-bottom column states completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No second loop, further activation, new objects, text, glow, blur, trails, blue spread, or return to the opening state. |

  ### 09 bar-fill

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 09-B1 | 弧线下送 | 0–1.6s | 电力 | 六条点线弧从地球下方节点向下发散，按从左到右顺序抵达六张卡片。 | 固定 | Locked camera. Energize the six existing downward dotted arcs from their globe-side nodes toward the six cards, in left-to-right card order. Follow only existing blue samples; passed samples remain solid #4F8CFF. Keep the globe and cards fixed. Do not connect gaps, add paths, create glow, or alter white and black-gray line art. |
  | 09-B2 | 液位到位 | 1.6–3.1s | 主体 | 第二张液位柱在电力到达后升至明确的中高位置并停止，不新增蓝色填充块。 | 固定 | Locked camera. After its arc arrives, raise only the existing liquid level inside the second card to a fixed medium-high position, then stop. Preserve the column’s original thin-line style and do not introduce a new filled blue area. Keep all other cards still, background pure white, and original line art intact; no glow, blur, or trails. |
  | 09-B3 | 柱状响应 | 3.1–5.2s | 次级 | 从属于六卡通电事件，三张柱状图卡片从左到右拉高既有柱形轮廓并停在各自终高。 | 固定 | Locked camera. In the first, third, and fifth cards, raise the existing bar outlines sequentially from left to right to distinct final heights, then stop. Preserve outline-only rendering and original geometry elsewhere. Do not fill bars with new blue areas or animate the list and slider. Preserve white, #4F8CFF only, and sharp static edges. |
  | 09-B4 | 终态定格 | 5.2–6.0s | 静止 | 六条弧保持通电，液位与柱状图保持新高度，其余卡片和底部流程链静止。 | 固定 | Locked camera. Hold the six energized arcs, final liquid level, and raised bar outlines completely still. Keep the list, slider, globe, and bottom process icons unchanged. Preserve pure white, original black-gray line art, and only #4F8CFF. No further filling, new objects, text, glow, blur, trails, or blue expansion. |

  ### 10 loop-relay

  | ID | Beat | 时间区间 | 动作层 | 中文一句话 | Camera | Prompt |
  |---|---|---|---|---|---|---|
  | 10-B1 | 起势·齿轮锁定 | 0–1.2s | 主体 | 中央算力卡内的既有齿轮顺时针转 120° 并停在新齿位。 | 固定 | Locked camera. Rotate only the existing gear inside the central compute card clockwise by 120 degrees, then lock it at the new tooth position. Keep all cards, arrows, outer icons, and dotted loop fixed. Preserve pure white and original line art; no new parts, symbols, text, colors, glow, blur, or trails. |
  | 10-B2 | 主箭头传导 | 1.2–3.2s | 电力 | 电力先沿左支粗蓝箭头由能源卡到齿轮卡，再沿右支箭头由齿轮卡到商业场景卡。 | 固定 | Locked camera. Energize the left existing thick blue arrow from the green-energy card toward the compute card, then the right thick arrow from compute toward the business card. Keep wavefronts inside the original arrow masks and passed pixels solid #4F8CFF. Do not widen arrows or move cards. Preserve white, line art, and sharp edges. |
  | 10-B3 | 外圈闭环 | 3.2–5.3s | 电力＋次级 | 从外圈最上方既有蓝点起顺时针通电一整圈，途经图标仅作到达响应，完成一次后停止。 | 固定 | Locked camera. Start at the topmost existing blue dot of the outer dotted loop and move one front clockwise around the complete loop exactly once. Activate existing blue details in file, chart, shield, coin, and bar icons only when reached. Passed dots remain solid #4F8CFF. No continuous looping, new connectors, glow, blur, or trails. |
  | 10-B4 | 终态定格 | 5.3–6.0s | 静止 | 齿轮保持新齿位，两支主箭头与整圈外环保持通电，视频不循环。 | 固定 | Locked camera. Hold the locked gear, both energized thick arrows, completed outer loop, and reached icon states completely still. Preserve pure white, original black-gray line art, and only #4F8CFF. No second circuit, further rotation, new objects, text, glow, blur, trails, blue spread, or reset to the opening frame. |

  ---

  ## Q2｜技术落地：优先选 B，生成式主体层＋代码通电层

  **B 最稳。** 它把“物体有没有做对”与“电力有没有沿路径走对”拆成两个可独立验收的问题。01、03、07 已验证的主体动作可以复用其运动思路，不必要求一次生成同时学会主体、通电方向、多段时序和终态。

  ### 推荐的分层方式

  1. **底层：原图 immutable base**
     - 白底直接锁定为纯白色，不做整帧色彩转换。
     - 非运动区每帧恢复原图像素，避免生成模型造成整幅线稿漂移。
     - 主体移动后露出的原位置用局部 clean plate 恢复；能用白底和原有线稿恢复的，不做整幅生成式修补。

  2. **主体层：生成式真运动**
     - 只要求风轮、数据方块、盖板、齿轮等主体动作，不在生成 Prompt 中同时要求复杂通电。
     - 用主体 ROI／mask 合成，遮罩外不采用生成帧。
     - 对 mask 内出现的新颜色、灰底、额外线条进行拒绝或重生成，而不是用 blur 掩盖。
     - 主体边缘保留清晰抗锯齿，不做发光、拖尾或大范围 feather。

  3. **电力层：代码驱动 path reveal**
     - 从原图提取既有 `#4F8CFF` 像素，按连通分量或人工校正的 path graph 组织。
     - 为每条路径标注起点、终点、方向、开始时间和传播速度。
     - 以路径距离控制波前：到达部分变为 solid `#4F8CFF`，未到部分保持原状。
     - **不 dilation、不 additive glow、不新增路径像素、不用粒子替代波前。**
     - 波后状态保持，不倒退；闭环路径 10 只走一次。

  4. **次级层：小范围状态切换**
     - 只操作既有蓝色指示灯、节点或图表端点。
     - 开始时间绑定主事件到达时间，不做独立的随机闪烁。
     - 主体运动期间，无关次级层保持静止，避免视觉竞争。

  5. **最终保护**
     - 合成后再次检查 mask 外白底和黑灰线稿。
     - 蓝色变化必须落在既有蓝色 mask 内；主体运动 ROI 是几何运动的唯一例外。
     - 最后 0.7–0.8 秒冻结所有层，输出单次 6 秒视频，不靠首尾相似制造 loop。

  ### 三条路线比较

  | 路线 | 稳定性与成本 | 主要失败点 |
  |---|---|---|
  | A 单条强化 Prompt | 直接生成成本最低，但复杂节拍的重试成本不可控 | 多事件顺序失控；电力变成发光扩散；主体和路径一起变形；结尾不能稳定保持 |
  | **B 主体生成＋代码通电** | **通常每张一次主体生成，加一次路径标注与合成；工程成本中等，最可控** | 主体 mask 边缘闪烁、移动后背景恢复不干净、路径拓扑标注错误、主体与代码层时间未对齐 |
  | C 多段视频拼接 | 每张约需 3–4 段生成，成本和失败概率最高 | 接缝处构图和物体身份跳变；终态难传到下一段；即使无切镜也容易出现“隐性跳剪” |

  A 适合快速试动作，C 只适合不同镜头，不适合这次固定构图的连续电力传导。

  ---

  ## Q3｜验收还缺什么

  现有幅度、首尾差和漂移指标能证明“变了多少”，不能证明“是否按 planned beats 有逻辑地变”。建议增加以下六组验收。

  ### 1. 主体终态命中，而不只是动作区有差异

  为每张定义可检查的几何终态：

  - 01：叶轮角度达到目标。
  - 03：数据方块与手机停靠区域重合。
  - 07：盖板达到装配位置。
  - 09：液位停在指定高度。
  - 10：齿轮停在新齿位。

  验收应包含 `terminal_state_hit`，并检查终态在最后一段时间持续存在。**主体运动不能用蓝色亮度变化代替**，应看 landmark、轮廓、边缘或几何位置。

  ### 2. Beat 顺序和因果时延

  给主体、路径检查点、终点和次级响应分别标注 onset time：

  - 主体起势必须先于其触发的传导。
  - 路径检查点必须按空间顺序到达。
  - 终点响应不得早于波前到达。
  - 次级响应必须落在主事件之后。
  - 建议允许约 ±2 帧检测误差，而不是要求所有动作同时开始。

  这会直接排除“全图都在动，但彼此没有关系”。

  ### 3. 通电路径的方向性、覆盖率与保持率

  每条指定路径至少测：

  - `on_path_ratio`：通电变化落在原蓝色路径 mask 内的比例，目标应接近 100%。
  - `path_coverage`：规划路径最终实际通电的比例。
  - `front_monotonicity`：波前沿路径距离是否单调前进，不能来回跳。
  - `arrival_order`：多分支是否按设计的先后到达。
  - `post_wave_persistence`：通过后是否保持 solid `#4F8CFF`，不能随后熄灭。
  - `off_path_growth`：路径外新增蓝色必须为零。

  还需要检查波前速度没有瞬移，起止点与分镜一致。

  ### 4. 计划区域参与率，而非“全图变化率”

  为每张预先划定主体区、电力区、次级区和静止区：

  - 每个规划主体区、电力区都必须出现有效事件。
  - 不应只提高一个 ROI 的亮度就通过。
  - 未规划区域继续满足静态漂移约束。
  - 热力图应与**planned spatiotemporal template** 对应：在对的时间出现在对的区域。

  这里的“整幅画面动起来”是 planned ROI 全覆盖，不是追求 100% 像素变化。

  ### 5. 运动相干性及固定机位

  增加：

  - 主体 ROI 的 coherent motion／landmark trajectory，排除高频随机抖动。
  - 全图 camera transform 估计，确认无缩放、平移和呼吸式 reframing。
  - 静态区逐帧方向随机性检查，识别低幅度但全图一致的“果冻抖动”。
  - 蓝色传导与主体几何运动分开统计，避免通电变化掩盖主体失败。

  ### 6. 终态差异结构与末段稳定性

  首尾差必须进一步拆成：

  - 差异是否只出现在计划终态区域。
  - 主体终态是否与设计一致。
  - 电力终态是否覆盖完整路径。
  - 最后约 0.6–0.8 秒是否近似逐帧无变化。
  - 结尾是否错误回到开头，或为了 loop 自动复位。

  此外保留白底、第三色、新增蓝块、文字／符号检查。**最终仍需一次人工逐拍验收**，因为“风轮转动导致电力输出”这类语义合理性，不能只靠像素指标证明。

  ---

  ## Q4｜风险与小样选择

  ### 最强反对者的意见

  > “这不是整幅真运动，而是生成式主体加 v3.6 扫蓝光；动作更多可能只是把技术线稿变成仪表盘灯光秀。芯片转向、圆章下压等动作也未必有真实物理必要，结尾全蓝反而削弱原来的白底线稿。”

  这个反对成立的前提是：把“动感”理解成同时运动和增加亮度。应对方式不是继续加效果，而是坚持：

  - 每张一个核心语义动作，次级层最多一个。
  - 蓝色只改变既有路径像素的通电状态，不扩张面积。
  - 各区域错峰参与，保留足够静止参照。
  - 以主体终态和路径到达顺序验收，而不是以幅度越大越好验收。

  ### 最可能失败的一处

  **生成主体层与原图合成时，运动物体边缘和原位置出现闪边、残影或线稿错位。** 代码通电本身很可控，但它不能修复主体生成造成的身份漂移；主体与路径交接处还可能发生遮挡关系错误。

  因此应优先采用局部 mask、clean plate 和 mask 外原帧恢复。若主体本身没有稳定达到终态，不应靠增加电力效果掩盖。

  ### 建议先做 3 张小样

  1. **01 west-east-flow**
     - 已有风轮真运动基础。
     - 验证开放型水平路径、两段接力、底部多线顺序和城市端响应。
     - 最适合作为基础时序与 mask 合成基准。

  2. **05 vertical-fall**
     - 验证顶部横线、多个竖管、地面分支组成的三维方向编排。
     - 同时测试主体风机与电力传播交叠时是否互相干扰。
     - 与 01 的单一水平方向差异最大。

  3. **10 loop-relay**
     - 验证粗箭头内部通电、外圈点线闭环、齿轮主体和图标响应。
     - 特别检查“闭环路径只走一次，但 6 秒视频不循环”。
     - 能暴露终点保持、箭头 mask 扩张及闭环重复传播问题。

  这三张覆盖 **水平开放路径、垂直分支路径、闭环路径**，也覆盖旋转主体与多段电力接力。三者通过后，再推广到 02 的离散弧线、07 的分区点线和 08 的规则级联，风险更可控。

