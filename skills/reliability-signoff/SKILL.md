---
name: reliability-signoff
description: "IC layout reliability review and physical design guidance covering Electromigration (EM), IR drop, thermal/self-heating, 3D-IC thermal vias & hybrid bonding density, dummy fill, ESD/Latch-up, and aging. Trigger when designing power grids, high-current/VPD/IVR paths, 3D-IC thermal/Cu-density fill, guard rings, or running reliability layout reviews (可靠性版图评审、电源网络、电迁移、压降、热效应、老化、密度填充与隔离)."
---

# Reliability Layout Review & Physical Design Guide (EM / IR / Thermal / Aging / Density Fill)

## 何时用
- 规划芯片级或模块级供电网格（Power Mesh / VPD / IVR）及大电流驱动通路时。
- 执行模拟/混合信号 IP、高速/高精度电路或 FinFET 先进节点的 EM（电迁移）、IR Drop（压降）与自发热（Self-heating）物理审查时。
- 评估 3D-IC 混合键合（Cu-Cu Hybrid Bonding）铜密度填充、高热流密度区的导热 Dummy Fill 与 TSV 热阻布局时。
- 审查衬底隔离、高低压 DNWELL 隔离、Guard Ring 闭合、ESD 泄放路径、天线效应（Antenna）与老化（HCI/NBTI 等器件级寿命相关项）版图隐患时。
- 准备 ECO 交付物或接入 SoC 顶层电源热图分析前的本地物理自检时。

## 工作流
1. **收集电流、功耗与热源分布**：标注模块内的功率管、LDO、大驱动管、ESD 器件及高功耗热斑（如 $>1000\text{ W/cm}^2$ 区域），明确单向 DC 供电轨与双向 AC 信号网的电流需求及敏感匹配单元位置。
2. **供电拓扑与大电流全链路规划**：在 Placement 前搭建供电网格（若 Boundary Cell 含 Blockage 则先放 Boundary Cell）；打通从 Pad/Bump 到器件 S/D 的完整低阻链路，针对 1000A+ 垂直供电（VPD）或片上稳压（IVR）同步嵌入低感环路与近端深沟槽去耦电容。
3. **热源隔离与温度降额（Derating）预留**：将发热源与敏感匹配器件物理隔离；评估 FinFET 局部自发热及邻近热源温升，对受热区域的金属线宽与 Via 阵列按温度降额提前放大裕量；在 3D 堆叠热斑区部署垂直贯通导热结构。
4. **衬底刚性、ESD、天线与防闩锁加固**：规划短宽、多孔的 ESD 泄放主干；核查各电位域（P-sub、N-well、DNWELL）Tap 密度与电位归属，闭合 Guard Ring 并确保独立低阻回流；处理小栅氧敏感节点的天线跳层或保护二极管。
5. **密度填充（Dummy Fill）与机械应力协同**：在有源区外围、3D 键合界面及发热柱体内按电学、热学与 CMP 工艺窗口回填合规 Dummy，严防浮空低导热 Dummy 阻断散热或遮挡潜在 FIB 修改区。
6. **宏模型提取、非均质网格验证与高亮交付**：提取模拟 IP 的功耗阻抗宏模型（CMM/CPM）或含局部铜占比与界面热阻（TBR）的非均质热网表；完成 DRC/LVS 与 EM/IR 热图审查后，输出标有大电流、ESD、隔离环及热源的高亮图供 ECO 复核。

## 核心规则

### 1. EM / IR Drop 限值与全链路供电架构
- **AC/DC 电流密度差异与局部 IR 上限**：双向 AC 信号线的允许 EM 电流密度比单向 DC 电源/偏置线高 2~10 倍；高速或高精度电路的局部瞬态 IR Drop 必须控制在 $50\sim 80\text{ mV}$ 以内。
- **全路径无颈缩与过孔阵列偏置**：大电流驱动管漏端严禁仅用窄 M1 或少打孔，须沿“Pad/bump $\rightarrow$ ring $\rightarrow$ strap $\rightarrow$ local rail $\rightarrow$ via array $\rightarrow$ S/D”全路径消除锐角转折与宽度瓶颈；空间受限时采用同层分流或立体多层并联缩短路径 [203, 234]。评估 Via 阵列载流上限时，严禁按“单孔极限 $\times$ 总孔数”简单线性累乘，必须排查单侧抽灌导致的边缘孔电流拥挤（28nm 等先进节点底层接入须做独立评估）。
- **四层供电网格拓扑选型**：当主干位置固定且跨层交叉区能铺足 Via 时，选用同层成组拓扑（M1/M2 横向、M3/M4 纵向），换向瓶颈处须拉长 via2 阵列或分散到多个 crossing（单纯加宽金属线无效）；采用错层 Mesh（M1/M3 横向、M2/M4 纵向）时，必须核查交叉节点的 legal via window 以防落孔数量锐减。
- **大型 SoC 协同与电路级内部压降**：大型 SoC 中的模拟 IP 可提取晶体管级功耗阻抗宏模型（CMM/CPM）并入全局电源网，开启即时 EM/IR 热图分析；存算一体（CIM）或 8T/10T SRAM 宏的字线须采用左右双向驱动，并在 M3/M4 每隔 32 列向下插栓，确保全行压降方差 $<1\%$。
- **粗略电阻脚本预估边界**：若使用自动化脚本对选中金属做电阻与最小线宽风险粗估，仅对标准矩形按长边或指定 x/y 流向乘以层方块电阻（Rsq）精确计算方块数，复杂多边形仅能按 BBox 给出警示且不自动追踪整条 Net。

### 2. 超大电流垂直供电（1000A+ VPD）与片上稳压（IVR）
- **分级 DC EM 电流密度上限**：铜微凸块（Micro-bump）$\le 1.2\times 10^5\text{ A/cm}^2$（且内外圈电流差异 $<20\%$）；中介层通孔（TIV）$\le 2.5\times 10^5\text{ A/cm}^2$；顶层厚金属母线 $\le 8.0\times 10^5\text{ A/cm}^2$（须做连续开槽释放应力）。
- **入口微孔均流排布**：电流入口处须采用梯度或交错微孔排布，将单孔电流方差压制在 $15\%$ 以内，防止前排过孔分流超过 $60\%$ 而突破 $10^6\text{ A/cm}^2$ 密度红线。
- **IVR 高频低感环路与去耦电容**：20~100 MHz IVR 的高低侧开关须垂直重叠布线，控制功率环路面积 $\le 0.05\text{ mm}^2$、寄生电感 $\le 50\text{ pH}$，并利用多相交织走线抵消磁通；磁性电感拐角开气隙使饱和电流 $\ge 1.8$ 倍额定值，其外廓 $100\ \mu\text{m}$ 范围内设为敏感信号 KOZ 并加铺指状地屏蔽；深沟槽电容（深宽比 $>30:1$，容值密度 $300\sim 500\text{ nF/mm}^2$，ESL 约 $1\text{ pH}$）须呈蜂窝状嵌入距离供电引脚 $\le 50\ \mu\text{m}$ 范围内。

### 3. 热效应（Thermal）、自发热与 3D-IC 散热签核
- **FinFET 自发热与器件限流**：FinFET 工艺自发热显著，局部温升每增加 $10\ ^\circ\text{C}$ 会导致 EM 寿命缩水数倍；部分设计规范限制单个器件 $\le 4\text{ fin}$ 以抑制局部电流密度与温升 [192, 351]。
- **热源布局隔离与高温降额**：功率管、LDO 等强热源必须远离精密匹配单元（如差分对、电流镜，或采用十字/$2\times 2$ 正交并联抵消压阻与温漂的霍尔阵列）；紧邻热源的电流通道瓶颈必须根据温度降额（Derating）预留额外的金属线宽与 Via 数量裕量。
- **3D 热斑导热阵列与盲区限制**：高功耗热斑（热流密度 $>1000\text{ W/cm}^2$）正上方须布设 Pitch $\le 2\ \mu\text{m}$ 的导热假焊盘阵列并达成 Cu-Cu 冶金互连（实现导热率 $>9.0\text{ W/(m}\cdot\text{K)}$，削减垂向热阻 $>60\%$），严禁出现尺寸 $>20\ \mu\text{m}$ 的纯介质导热盲区。
- **TSV 权衡与微区非均质热网表**：$2.2\ \mu\text{m}$ TSV 严禁盲目加密，须综合权衡铜芯导热收益与侧壁氧化层界面热阻（TBR）惩罚，并严格遵守有源区 KOZ；热签核必须导入包含局部铜占比与实测 TBR 的微区非均质热阻网表（若采用宏观均质假定，温度评估误差会 $>40\%$）。

### 4. 密度填充（Density Fill）、机械应力与工艺兼容
- **3D Cu-Cu 混合键合窗口与铜密度**：键合节距 $0.8\sim 4.0\ \mu\text{m}$（前沿节点 $400\sim 700\text{ nm}$），对准公差控制在 $50\sim 100\text{ nm}$（$700\text{ nm}$ 节距下可配顶层 $270\text{ nm}$ / 底层 $400\text{ nm}$ 非对称焊盘），极限漂移下有效重叠面积必须 $\ge 75\%$；CMP 碟形下陷（Dishing）严控在 $8\sim 10\text{ nm}$（对应 $250\sim 400\ ^\circ\text{C}$ 退火工艺）；在 $20\times 20\ \mu\text{m}$ 或 $50\times 50\ \mu\text{m}$ 滑动窗口内，铜面积占比须严格控制在 $40\%\sim 60\%$ 并填充同尺寸 Dummy Pad。
- **导热 Dummy 替代传统浮空 Dummy**：在 3D 发热柱体内部，严禁填充导热率 $<5\text{ W/(m}\cdot\text{K)}$ 的传统浮空 Dummy，必须改用垂直贯通的 Thermal Mesh Dummy，并在散热死角填补 Dummy Thermal Vias [339, 349]。
- **有源区 Dummy 与外框应力防护**：FinFET 匹配管与阵列严禁断开扩散区（须用 Continuous OD 消除应力突变），外围铺设对齐特定 fin pitch 的 dummy [192, 351]；自举开关阵列须回填有源区 dummy；SRAM 宏外围须加两圈 Dummy Cell Ring 以确保内部尺寸方差 $<0.8\%$；芯片边界强制配备连续多层 Seal Ring 与应力释放槽，应力敏感结构（如霍尔传感器）须向内缩进以避开焊盘环与芯片四角高应力区。
- **DRC 修复次序与 FIB 避让**：跨工艺迁移或版图收尾时，Density 与 Antenna 类 DRC 须排在 Connectivity（短/断路）及 Spacing/Width 修复之后处理；在预留 FIB Circuit Edit 的高层金属潜在 Cut 支路与 Jumper 落点处，必须排查并清理 Dummy Fill 遮挡。

### 5. ESD、Latch-up、衬底隔离与电学过应力/老化防护
- **Guard Ring 物理闭合与专属回流**：逐一核查拐角、Pin 引出缺口及跨层 Via，确保 Guard Ring 物理完全闭合；Contact/Via 数量充足且严禁紧贴最小线宽（规则允许处推荐用 butted contact）；Tap 间距在满足防 Latch-up 规则上限基础上对敏感区进一步加密；严禁将模拟保护环接至数字地（必须接 AVSS 或专属偏置并提供明确低阻回流路径），噪底恶化时须切分电源域、加铺 Shield 并拉大数模间距 [197, 306]。
- **衬底电位刚性与高低压隔离**：高亮核查 P-sub、N-well（接所在区域最高电位）与 DNWELL 的电位归属，严禁通过删减 Tap 或篡改 Label 规避验证报错 [234, 306]；在 GF180MCU 等工艺下，每个 DNWELL 须被接 P-sub 的 PCOMP ring 完整包围，严禁将 3.3V 与 5V/6V 器件共置于同一 DNWELL，高低压域之间推荐采用接不同电位的双环隔离并配合 `GUARD_RING_MK` 标识层识别。
- **热阱防闩锁与过压击穿保护**：自举采样开关的抬升回路 PMOS 体端必须接至自身漏极（采用热阱接法防止闩锁）；当开关栅极峰值电位达到 $V_{\text{in}}+V_{DD}$ 时，必须换用高压 I/O 管或挂载深 N 阱钳位二极管以防栅氧过压击穿/退化。
- **ESD 主干与天线效应（Antenna）复核**：Floorplan 阶段即须规划短而宽、多打 Via 的 ESD 泄放通道并绕开敏感核心区；高阻输入、VCO 控制线、采样电容顶板、电流镜栅极等小栅氧敏感节点，在通过跳层或插入天线二极管消除 Antenna 违例后，必须重新提取并复核引入的寄生结电容与漏电代价。
- **老化（HCI / BTI / TDDB）专项量化寿命模型与退化余量**：材料未覆盖（注：材料仅涵盖电迁移 EM 热缩水寿命规律与上述过压钳位保护，未提供 HCI/NBTI/TDDB 的具体电压/时间退化数字口径）。

## 冲突口径
- **大电流多打孔/加宽金属 vs 寄生电容与高频环路面积**：供电主干与 ESD 路径要求极宽金属与密集过孔以压低 IR Drop 和 EM 风险 [203, 234]，但在高频 IVR 开关节点或高速敏感线上盲目铺大面积金属会增大寄生电容。裁决准则：纯 DC 电源轨与地回流优先铺满宽金属与多交叉点 Via 阵列；高频开关功率级（如 20~100 MHz IVR）则优先采用高低侧垂直重叠紧凑布线，将环路面积压至 $\le 0.05\text{ mm}^2$ 以换取 $\le 50\text{ pH}$ 的极低寄生电感；跳层或加天线二极管后必须复核结电容对电路指标的影响。
- **CMP 铜密度均匀填充 vs 散热通道与 FIB 维修窗口**：CMP 工艺要求滑动窗口内维持严格的金属占比（如键合层 $40\%\sim 60\%$），常规做法是撒浮空 Dummy；但在高热流区浮空 Dummy 会阻断传热（导热率 $<5\text{ W/(m}\cdot\text{K)}$），在预留修改区则会阻挡离子束。裁决准则：3D 发热柱体内部强制替换为垂直贯通的 Thermal Mesh Dummy 与 Dummy Thermal Vias 以兼顾密度与导热 [339, 349]；FIB 潜在 Cut/Jumper 区域须局部调整或避开 Dummy Fill 遮挡，在满足窗口密度下限的前提下留出操作净空。
- **TSV 密集排布散热 vs 界面热阻（TBR）与有源区 KOZ 损耗**：增加垂直通孔有助于导热，但对 $2.2\ \mu\text{m}$ TSV 而言，过度加密不仅吞噬大量有源区面积（违反 KOZ），其侧壁氧化层累积的 TBR 还会抵消铜芯导热增益。裁决准则：严禁盲目加密 TSV，散热重任应交由热斑上方 Pitch $\le 2\ \mu\text{m}$ 的 Cu-Cu 冶金互连假焊盘阵列承担，TSV 布局严格服从 KOZ 与微区非均质热网表仿真最优解。
- **自动布线连通率 vs 可靠性与匹配约束刚性**：自动布线遇到拥塞时，开启 `Prefer finishing over constraints` 可强行布通，但这会破坏电源/关键网的线宽、孔数、Shield 回流及对称性。裁决准则：关键网与大电流网严禁勾选该妥协选项；RCM 约束报错或 Pre-route 红色 Error 必须通过修改版图或调整合法网格参数解决，严禁直接删除违例 Marker [304, 305]。

## 验证与签核
1. **物理规则与连接性闭环（DRC / LVS / Antenna / Density）**：
   - 按“Connectivity（开短路） $\rightarrow$ Spacing/Width $\rightarrow$ Density/Antenna”标准顺序清零 DRC 违例（海量全芯片 DRC 推荐采用 OASIS 格式配合聚类加速审查） [198, 367]。
   - 核查 LVS 提取网表（特别是 28nm 及以下 Stacked MOSFET 内部高阻节点、多电源域衬底/DNWELL 电位连接及 `GUARD_RING_MK` 等标识层），确认无删 Tap 或改 Label 掩盖报错行为 [234, 235, 306]。
   - 检查所有 Shield 走线均具备真实的物理 Tie 点与低阻回流路径，而非悬空金属。
2. **EM / IR Drop 专项核查**：
   - 确认单向 DC 与双向 AC 网分别套用对应限值；复核高速/高精度模块瞬态 IR Drop $\le 50\sim 80\text{ mV}$ [203, 328]。
   - 针对 VPD/IVR 架构，逐项核对 Micro-bump（$\le 1.2\times 10^5\text{ A/cm}^2$，内外差 $<20\%$）、TIV（$\le 2.5\times 10^5\text{ A/cm}^2$）、顶层开槽母线（$\le 8.0\times 10^5\text{ A/cm}^2$）及入口梯度微孔电流方差（$<15\%$）。
   - 单独审查大驱动管漏端、换向交叉区（Crossing）及底层 Via 阵列的边缘孔电流拥挤效应 [234, 252]；大型模拟模块输出 CMM/CPM 模型完成系统级联仿。
3. **热分布与 3D 界面可靠性核查**：
   - 导入含局部铜占比与实测 TBR 的微区非均质热阻网表完成热签核，并根据局部温升（每 $+10\ ^\circ\text{C}$ 折算寿命衰减）复核受热走线的 EM 降额裕量 [234, 328]。
   - 验证 $>1000\text{ W/cm}^2$ 热斑上方导热假焊盘 Pitch $\le 2\ \mu\text{m}$、无 $>20\ \mu\text{m}$ 纯介质盲区、柱体内无传统浮空 Dummy [339, 349]。
   - 验证 3D 键合面 $20\times 20\ \mu\text{m}$ 或 $50\times 50\ \mu\text{m}$ 窗口铜占比处于 $40\%\sim 60\%$，极限对准漂移下焊盘有效重叠率 $\ge 75\%$，外围 Seal Ring 连续闭合。
4. **交付物归档**：
   - 输出明确标注大电流路径、ESD 泄放主干、各级 Guard Ring 电位及高热源分布的高亮版图快照，供团队交叉评审与后续 ECO 复核；若涉及 FIB 备选方案，同步锁定 Mask Revision 与 GDS Checksum。

## 边界
- **二手经验整理**：本 Skill 汇总自公开技术文献与工程实践笔记，相关数值（如电流密度上限、IR 压降窗口、键合铜占比等）仅作物理设计初期规划与本地自检参考。
- **本地 PDK / PEX / Foundry Runset 强制复核**：不同晶圆厂、不同工艺节点（如 GF180MCU、28nm Planar、FinFET 及各类 3D 封装产线）的金属层厚度、电流密度温度降额公式（EM Derating Table）、CMP 密度窗口及 ESD/Latch-up 设计规则存在显著差异，实操中必须以当前项目锁定的官方 DRM（Design Rule Manual）、PEX 寄生提取文件及电热签核工具（如 Voltus / RedHawk 等）结果为准。
- **不作正式 Tape-out 签核依据**：本指南不可替代 Foundry 官方 Signoff Deck 的 DRC/LVS/ERC/Antenna/Density 检查，亦不可替代基于真实激励波形与封装热边界条件的全芯片动态 EM/IR、热力学及老化（Aging）正式签核流程。
