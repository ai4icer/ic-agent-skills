---
name: rf-layout
description: "RF and mmWave CMOS physical layout design, review, and verification guide covering spiral inductors, PGS, baluns, transmission lines (S-CPW), multi-finger RF MOSFETs, MOM/MIM capacitor arrays, PA/LNA/Mixer/VCO/PLL/SerDes front-end floorplanning, RDL/Bump return paths, and EM-PEX partitioning. Use when designing, reviewing, or debugging RF/mmWave/high-speed analog layouts, resolving substrate coupling, CMP dummy fill exclusions, PAE antenna fixes, or Calibre SVRF DRC/LVS/PEX sign-off issues (射频/毫米波版图、电感、巴伦、多指管、混频器、锁相环、EM-PEX切分)."
---

# RF/毫米波版图设计与物理验证规范（rf_layout）

## 何时用

- 规划或评审 RF/毫米波/高速前端模块版图：包括螺旋电感（Inductor）、图案化地屏蔽（PGS）、巴伦（Balun）、慢波传输线（S-CPW）、VCO/PLL、LNA、混频器（Mixer）、PA/大电流驱动及 SerDes 前端接口（注：PA 与巴伦专属拓扑细节材料未覆盖，适用通用无源磁耦、开槽地环、大电流锥化均流与高容 ESD 规则）。
- 处理芯片-封装协同（Die-RDL-Bump）高频回流路径、星型开尔文电源/地隔离及深 N 阱（DNW）三维保护环。
- 优化多指 RF 晶体管栅距/单指宽、MOM/MIM 电容阵列对称性、高阻节点（如 Vtune）三维同轴屏蔽及工艺天线效应（PAE）修复。
- 制定 CMP 金属密度滑窗填充与无源器件 Dummy Exclusion 策略。
- 执行高频 EM-PEX 边界切分（`xCell`）、CP-PLL 寄生约简控制以及 Calibre SVRF DRC/LVS 增量调试。

## 工作流

1. **芯片-封装与顶层 Floorplan 锚定**：在早期将 Die、RDL、Bump Map、Substrate 与 SI/PI 约束并入统一 DRC/LVS 环境，建立顶层非制造 Review Layer（含 `Bump Outline`、`RDL Escape Direction`、`Package/Thermal Keepout`、`TSV/TPV Site`、`Sensitive Analog Keepout`），统一坐标原点并交付含 7 类标准字段的 Bump Map；划定模数物理分区、电感净空区（KOZ）与星型开尔文独立供电通道。
2. **无源器件与高频传输线构建**：选用顶层超厚金属（UTM）或顶层铝+超厚铜并联绘制电感线圈，配置正交 PGS 与单边开槽保护环；构建底层复合网格地传输线或 S-CPW，严控电感间磁耦间距与地平面边缘垂直切槽。
3. **RF 有源核与匹配阵列实现**：按应力与栅阻折中原则拆分 RF 多指管，完成混频开关对/差分对共质心或 $2\times 2$ 对称布局；高层金属构建 MOM 电容法拉第笼阵列，正交引出 RF/LO/IF 端口并补齐跨线虚拟交叉线（Dummy Line）。
4. **敏感走线屏蔽、PAE 修复与衬底隔离**：极限压缩 VCO/CP 高阻调谐线与未缓冲高频振荡线，实施上下地平面+伴行地过孔围栏（Via Fence）或等电位驱动屏蔽；敏感栅极紧贴入口跳高层金属消除天线效应；部署独立 DNW 与物理断开的 AGND/DGND/ESD_VSS 保护环。
5. **CMP 密度控制与 Pad/ESD 协同**：在电感与电容核心区铺设禁填阻断层，滑窗超限时在底层实施正交切分细条或浮空 Dummy 条；剥离高频 Pad 底层金属减容，核查 CUP 禁区与定制低容 ESD 泄放路径电流密度。
6. **SVRF DRC/LVS 调试与 EM-PEX 联合后仿**：基于只读主 Deck + 本地 Wrapper 架构清洗布尔派生层，按五层顺序排查 LVS 器件/软连接违例；设定多指管展开属性重置，按工作频段无盲区切分 EM `xCell` 与模拟无约简 PEX 网表完成联合仿真。

## 核心规则

### 一、 芯片-封装协同、宏观分区与供电隔离

- **早期协同环境与 7 字段 Bump Map**：Die、RDL、Bump Map 与衬底约束须在早期合并验证，严禁仅按 Die 内边界独立规划；统一芯片与封装坐标防差分对镜像错位，Bump 交付表须含 `Net Name`、`Bump Coordinate`、`Die Coordinate`、`Pad Text Coordinate`、`Power/Return Domain`、`Lane Group`、`Shield Group` 共 7 类字段，Flip-chip/u-Bump/Cu-to-Cu 的 Text Port 须零偏差对齐 Pad 中心或 Landing Metal 边缘防 Assembly LVS 误报悬空。
- **RDL 回流连续性与跨界 EMIR**：RDL Escape 须强约束 L/S、Via 阵列与电流密度；敏感线旁配连续参考地与 Return Via（如 `5×5 TSV Array` 中心与边缘耦合差异显著），双面微带经穿透转接（TPV）须配过渡 Return Via/Plane [239, 248]；大电流 Power Bump 须联合封装入口做全路径 EMIR 检查 [239, 248]。
- **模数退让与高频直连**：模拟参考/去耦与数字接口严禁在同一 RDL/逃线走廊交织；数字核退让至电感下边缘外，大功率模块（如 DPA）远置；未缓冲高频输出（VCO/DCO 至缓冲器/分频器/TDC）走线须控制在**数十微米以内**，锁相后闲置数字辅助电路（AFC、初始分频器）应彻底断电关断 [387, 397]。
- **星型开尔文供电与本地去耦**：严禁仅靠网络名区分 AVDD/DVDD，须从金属、通孔、Pad 到键合线（单根电感约 $1\text{--}3\text{ nH}$）物理隔绝 VCO 静态电流、CP/PFD 脉冲与缓冲器瞬态大电流，AGND 与 DGND 焊盘片内分离、片外单点汇接 [309, 326, 357, 362]。高频开关模块（DTC/时钟缓冲）配独立本地 PMOS 去耦电容（容值按单周期瞬态总电荷 **5 倍**估算），将电源轨纹波压在 **$10\text{--}45\text{ mV}$** 内 [357, 387]。
- **宽金属顺流开槽、消感与 Kelvin 采样**：宽电源/地铜皮（如 $>50\,\mu\text{m}$）应力槽必须平行于主电流方向（骨架宽 $\ge 15\,\mu\text{m}$）[341, 404]；大电流阵列用锥化梯形均流，上下拉走线多层垂直正对重叠自抵消电感（压至 $<500\text{--}800\text{ pH}$）[350, 364, 389, 394]；功率管驱动源极与分流检测端须从 M1/有源区独立引出 Kelvin 连线（互连误差由 $28\%$ 压至 $0.4\%$）[350, 389, 394]。

### 二、 电感、传输线与 CMP 金属填充

- **超厚金属线圈与引出过渡**：主线圈须用顶层 UTM（厚 $>3\,\mu\text{m}$），或 65nm 下将顶层铝（$1.325\,\mu\text{m}$）与超厚铜（$3.3\,\mu\text{m}$）大面积通孔并联；多圈采用“内细外宽”渐变线宽可提峰值 $Q$ 值 $15\%\text{--}25\%$ 并推高 SRF [345, 388]。VDD 厚金属对称直连中心抽头；内圈设换层窗口经大容量通孔阵列换至次厚金属穿出，有源核几微米宽 MOS 端子须经多层通孔阵列带逐级汇流至宽馈线。外围回流地线不宜盲目增加（1 根增至 4 根会使 SRF 从 $>75\text{ GHz}$ 跌至 $\sim 62\text{ GHz}$，$Q$ 从 $31$ 降至 $26$）。
- **净空区（KOZ）、磁耦隔离与地平面切槽**：八边形差分电感正下方严禁走任何信号线（可设半径 **> 电感直径 2 倍**禁布区）；两臂对称电感中轴镜像放置，间距 $\ge 3\text{--}5\times$ 线宽或互感系数 $k < 0.02$，多支路无源网络中轴插接地隔离带 [345, 365, 388]。底层地平面紧邻电感挖空（如间距缩至 $5\,\mu\text{m}$）时，须沿边缘切入 $20\,\mu\text{m}$ 垂直开路窄缝斩断涡流，否则感值缩水 $10\%$、$Q$ 跌 $25\%$。
- **传输线叠层与 PGS 几何**：55/65nm 传输线底层须将 M1+M2（或 M2+M3）叠连为网格地防回流渗入硅衬底（如 55nm 8 层金属下顶层 $10\,\mu\text{m}$ 信号线距 M2+M3 地垂直 $7.704\,\mu\text{m}$，两侧设间距 $10\,\mu\text{m}$、宽 $10\,\mu\text{m}$ 满孔金属墙，M1 走直流）[381, 388]。S-CPW 多余金属只可向上堆叠加厚信号与共面地（$Q$ 由 $50$ 提至 $70$），**严禁**向下加厚屏蔽层（$Q$ 恶化至 $21$）；屏蔽条长 $S_L$ 取极小值（$S_L/S_S = 1/3\,\mu\text{m}$ 或 $1/1\,\mu\text{m}$，禁拓宽至 $35/1\,\mu\text{m}$），多层屏蔽须上下垂直重叠。电感 PGS 条宽取 $1\text{--}2\,\mu\text{m}$、间距 $0.5\text{--}1\,\mu\text{m}$（或铺设多晶硅与底层金属交错梳状 PGS），与电场严格正交并经中央骨干引至专用 RF 地，严禁共数字地。
- **CMP 滑窗密度与分级填充**：$50\times 50\,\mu\text{m}$ 至 $100\times 100\,\mu\text{m}$ 滑窗局部覆盖率控在 $25\%\text{--}70\%$，顶底层对应密度差 $\le 3.0\%$ [286, 341, 354]。电感与 MOM/MIM 正上方必画阻断层（如 `IND_NO_FILL`）；滑窗超限时顶层/次顶层死守 Exclusion，底层 M1/M2 用正交切分不相连细条（Slotted Bar）或同向浮空 Dummy 条（65nm 下兼顾波长压缩 $42.8\%$ 与密度签核）[345, 354, 404]。

### 三、 RF 有源管、无源匹配阵列与天线效应（PAE）

- **多指管拆分、栅距与匹配**：65nm（$L_g = 35\text{ nm}$）下严禁盲目缩窄单指宽 $W_F$（如忌拆为 $1\,\mu\text{m}\times 32$ 或 $0.5\,\mu\text{m}\times 64$）防 STI 压应力劣化 $G_m$ 及边缘电容恶化 $f_T/f_{\max}/NF_{\min}$；闭合环形栅纵向栅至 STI 间距 $SA$ 须由 $0.3\,\mu\text{m}$ 放宽至 $3\,\mu\text{m}$。放宽至 2 倍最小栅距可降单指 $R_g$ 约 $47\%$；大电流管栅距由外向内递增（如 $0.28\,\mu\text{m}\to 1.56\,\mu\text{m}$）抑热致 $\Delta g_{ds}$ 约 $20\%$。尾电流管取 $\ge 2\times$ 非最小沟道长并共质心分指；电流镜用 **ABBA/BAAB** 共质心、统一栅向、外加至少 **2 条 Dummy 指**，TDC/DTC 首尾配同构 Dummy，64 级长阵列拆双行镜像折返排布 [326, 387]。
- **混频/振荡对称、开关线性度与 MOM 阵列**：混频开关对采用 $2\times 2$ 或共质心紧贴排布，下方禁用大面积地屏蔽压低 $C_p$ [365, 396]；开关电容管经 $10\text{ k}\Omega$ 电阻交流浮空，变容管背靠背反串联对称排布；XO 模式开关要求 $R_{on} \le 20\,\Omega$ 防相噪退化超 $3\text{ dBc/Hz}$；采样/插值优先用反相时钟偏斜控在**皮秒级**的 CMOS 传输门，CP/采样输出串联宽为 **$W/2$** 的反相半尺寸虚拟开关吸纳注入电荷 [326, 357, 397]。MOM 电容宜用高层金属（**M4–M7**）避开 M1–M2 削弱底板寄生（底板对地寄生约标称值 **5%–15%**，底板接低阻/开关端、顶板接高阻敏感端）[357, 387, 399]；中间层上极板内嵌、下极板闭合外框加密集孔形成法拉第笼，桥接电容下极板接 LSB 上极板、上极板接 MSB 上极板，外围布连续 **3 圈** Dummy 电容，共质心 R/C 匹配失配控在 **1%** 内 [389, 399, 403]。
- **差分正交隔离、高阻线同轴屏蔽与 PAE 铁律**：RF/LO/IF 正交引出，高幅 LO 双侧包地（每 $20\,\mu\text{m}$ 打孔）保 LO-RF 隔离 $>40\text{ dB}$、LO-IF $>50\text{ dB}$ [341, 365]；单端线跨单侧差分线时另一侧必补等宽 Dummy Line，差分线宽波动严控（如 $\pm 20\text{ nm}$）[341, 364, 365, 396]；不同时钟域奇偶层正交走线，共面平行段严禁超 **$20\,\mu\text{m}$**、间距 **$\ge 5\times$ 线宽**，换层旁紧贴配 Return Via [236, 348, 352, 387]。CP 至 LPF 控制线（Vtune）压在**数十微米内**（65nm LC-VCO 可将 $K_{VCO}$ 压至 **$25\text{ MHz/V}$** 降敏），走上层厚金属配上下 AVSS 层与伴行地线（全摆幅高阻节点改用低阻输出端等电位驱动 Driven Guard Shield）[309, 326, 357, 397]。**PAE 修复**：LNA/VCO/Mixer 输入栅等敏感节点**严禁**挂天线二极管，必须在紧贴栅极数微米内跳高层金属（小扩散区 `<0.1 μm²` 通孔天线比上限低至 $10$）；非敏感节点接二极管须在 M1 紧贴栅极短接；宏模块直通栅极 Pin 须在入口内侧先跳高层并保留 LEF 属性。

### 四、 衬底隔离、DNW 与 Pad/ESD 签核

- **地环物理断开与三维 DNW 墙**：低阻衬底（$0.1\text{--}10\,\Omega\cdot\text{cm}$）下 AGND、DGND 与 ESD_VSS 的 P+ 保护环必须物理断开；不同电位 N 阱（1.2V/1.8V/3.3V）间距防填充误连。敏感核（VCO/CP/XO）置独立 DNW 内，外绕内 P+ 接地、外 N 阱接电源的多重闭合环，一路叠孔至顶层厚金属形成三维屏蔽墙 [319, 326, 352, 357, 362]；DNW 可经面对面二极管接法 PMOS 提供交流高阻反偏（面积缩 $100\times$，寄生 $<1\%$），或作接自举轨的浮置 DNW 阻断高 $\text{d}V/\text{d}t$ 位移电流 [389, 394]。
- **Pad 剥离减容、CUP 禁区与可靠性**：高频 Pad 可剥离底层金属仅留顶层 2–3 层锚定；CUP 严禁用于楔形键合，Pad 正下方**严禁**放应变敏感器件、精密匹配 R/C/MOS 及 RF 元件，CUP 金属排成顺流条带/网格配受控小通孔簇（禁 sea of vias），审查须叠加 Top/Top-1 金属、via、opening、passivation、keepout 与 ESD 层。数字输出驱大容（如 $10\text{ pF}$）须串阻尼电阻或控斜率 [236, 357]；关键与大电流节点强制双孔/多孔冗余 [319, 352]。

### 五、 SVRF DRC/LVS 架构与 EM-PEX 后仿

- **Wrapper 隔离与派生层清洗**：Foundry 主 Deck 保持只读，用环境变量 `INCLUDE "$PDK_ROOT/calibre/drc.rul"` 引入，本地 Wrapper 重定向输出并用 `#DEFINE/#IFDEF`（独立置行首）封装，本地派生层加独立前缀（如 `LOCAL_`、`LRH_`），严禁用 `DRC CHECK MAP` 伪装官方规则名或将 `DRC SELECT CHECK`/`DRC MAXIMUM RESULTS` 用于最终签核 [255, 256, 257, 267, 268, 270]。`LAYER` 显式指定 `DATATYPE` 滤除 fill/pin/dummy，严格区分 `POLY NOT ACTIVE`（场区栅）与 `ACTIVE NOT POLY`（源漏），禁全局 `OR` 丢失溯源 [220, 257, 266, 269]；遵循 `INTERNAL`（如 `< 0.10` um）、`EXTERNAL ... SPACE`/`NOTCH`（如 `< 0.12` um）及内层在前的 `ENCLOSURE`（如 `< 0.04` / `< 0.03` um）语法，先过微型边界 GDS（如宽 `0.08`/`0.12`、距 `0.10`/`0.14`、包围 `0.02`/`0.04` um）单变量回归 [220, 258, 259, 266, 280]。
- **LVS 连通、软连接与五层排错**：跨层逐层声明 `CONNECT M1 M2 BY VIA1_VALID`（上下导体交叠派生），**严禁** `CONNECT POLY ACTIVE` 或用 `CONNECT` 硬连衬底 [260, 264, 276]；阱/衬底必须用单向独立 `SCONNECT`（慎用 `STAMP`）[260, 276]；显式分离声明 `TEXT LAYER` 与 `PORT LAYER TEXT` [220, 260, 282]；量产配 `LVS REPORT OPTION NONE` 防 SVDB 暴涨，查短路临时开 `LVS ISOLATE SHORTS YES`（禁靠 `LVS Maximum Short Results` 或 `LVS Short Equivalent Nodes` 掩盖物理短路）[263, 264, 279]。器件问题严格按 `seed（用 DEVICE LAYER 诊断）-> component type -> pin/bulk（MOS 仅 S/D 可换，G/B 禁换；内置 [0.5] 等参数勿乱改）-> property（核对 LVS Report Units 控制的 L/W/AD/AS/PD/PS/A/P/C/R 10 项属性与 ohm/kohm 量级，用 LVS PROPERTY MAP 对齐，禁放宽 tolerance）-> model mapping` 收束，底层未抽出前**严禁**用 `LVS Map Device` [254, 261, 262, 263, 265, 277, 279]；无识别层自绘螺旋电感报 `NET_ONLY` 时须按签核规范配置接口映射/短路放过。
- **PEX 多指重置与约简禁令**：PEX 独立于 LVS compare（受 `PEX Netlist Mosfet Property` 等独立控制），校准按“单指 -> 双指 -> 弯折栅”递进；多指抽取开 `SOURCENAMES`，导入 Virtuoso Calibre View Setup 时必须在 `Reset Properties` 显式填 `m=1`（及 `nf=1`/`mult=1`）防电流虚增，沟道宽 $<5\,\mu\text{m}$ 管在沟道中点加 $0.01\,\mu\text{m}$ `gate_cut` 等分栅阻。CP-PLL 与飞法级开关电容保持 `PEX REDUCE ANALOG YES` 并增跑 `calibre_noreduction`，**严禁**套用数字 `TICER` 约简；紧邻敏感线 Dummy 岛精细悬浮求解，预表征硬核设 `xCell` 仅留跨层 `Cc`。

## 冲突口径

1. **电感外围禁填（Dummy Exclusion）距离**： 要求电感投影外延 **$15\,\mu\text{m}$** 内禁布有源区/高阻电阻并全程严禁填铜；而 实测距线圈边缘 **$12\,\mu\text{m}$** 以外填充时 $S_{21}$ 恶化已 $<0.01\text{ dB}$（全填恶化 $0.107\text{ dB}$）。工程默认按 $15\,\mu\text{m}$ 严控，仅在 CMP 滑窗密度报错无法收敛时经 EM 评估退让至 $12\,\mu\text{m}$。
2. **屏蔽与填充金属的“接地 vs 浮空”**：电感 PGS、高隔离模拟区 Tied Fill 及低阻抗传输线（$Z_0 \approx 25\,\Omega$ 防宽线涡流） 必须**固定接地**；高阻抗传输线（$Z_0 \ge 40\,\Omega$，浮空 $Q\approx 50$ 优于接地 $Q\approx 36$）、65nm 底层同向周期 Dummy 条 及 MOM 电容最顶层覆盖金属 优先采用**电气浮空**。须依局部阻抗与器件类型分治。
3. **保护环/地环的“闭合 vs 开槽”**：DNW 环路与高压隔离环必须**连续完全闭合**防隔离 P 阱与衬底短路 [344, 350]；而电感/巴伦的 PGS 外围地线、外围衬底环及 M1 地框**严禁闭合**，必须留单边或对角开槽（Slit/Cut）斩断单匝短路次级涡流（注： 提及电感外围全层叠孔闭合环仅适用于远离主磁通的远端外框，紧邻线圈保护环一律开槽）[345, 354]。
4. **接地 P+ 衬底环的常规部署与负压禁用**：常规模拟/RF 敏感区外侧须布高覆盖率接地 P+ 环吸纳载流子 [344, 350, 365]；但存在负压摆幅（$-0.7\text{ V}\sim -3\text{ V}$）的低侧续流/开关管近旁**严禁**紧贴低阻接地 P+ 接触，防压低 $R_{\text{sub}}$ 加剧结正偏与少子注入。
5. **同轴屏蔽伴行地打孔（Via Fence）间距**：防串扰关键信号要求每 **$10\,\mu\text{m}$** 打密集孔（串扰 $<0.1\%$）；高速差分线要求每 **$15\,\mu\text{m}$** 打孔；低抖动采样时钟要求每 **$10\text{--}20\,\mu\text{m}$** 打孔（高幅 LO 为每 **$20\,\mu\text{m}$**）[341, 357]。按信号串扰敏感度分级执行 $10\,\mu\text{m}$ 至 $20\,\mu\text{m}$。
6. **高频差分走线转角限制**：通用物理规则仅允许 **0°、45°、90°** 且禁圆弧，所有拐角禁 $90^\circ$ 统一用 $45^\circ$；超高速差分规则允许 **45° 或圆弧角**（要求偏斜 $<50\text{ fs}$ / 长度差 $<3.5\,\mu\text{m}$，弯折后 **5 倍线宽**内原位蛇形补偿，禁末端集中补偿）。55/65nm 标准 PDK 下统一采用 45° 折线加原位对称补偿。
7. **定制 ESD 寄生电容指标**：片上晶振（XO）引脚要求 $C_{\text{ESD}} < \mathbf{0.5\text{--}1\text{ pF}}$（`XIN/XOUT` 间插独立地隔离带压互容至 $<50\text{--}100\text{ fF}$）；超高速 RF/SerDes 引脚采用 STI-SCR 要求总寄生控制在 **$35\text{--}45\text{ fF}$**（满足 HBM 2000V / CDM 500V）。须按端口工作频段分别卡控。
8. **EM 强制介入与 PEX `xCell` 切分频率边界**： 要求 **$\ge 5\text{ GHz}$** 时 RF/LO 路径、中和网络与电感即强制抽多端口 S 参数做 EM-Schematic 联合签核；[395, 396] 指出 **$20\text{ GHz}$ 以上**厚金属无源区必须通过 `xCell` 从 PEX 中无重叠无盲区剔除（漏抽 $30\,\mu\text{m}$ 过渡线对应 $20\text{--}30\text{ pH}$ 即致失真，端口参考地须紧贴有源地环）。实战中 $\ge 5\text{ GHz}$ 核心谐振/匹配网即启动 EM 建模，$\ge 20\text{ GHz}$ 严格执行全路径 `xCell` 物理挖空防 RC+EM 双重计入。
9. **SVRF `DRC CHECK TEXT COMMENTS RFI` 声明**： 指其为手册默认生效；[258, 266, 268] 要求全局显式声明否则 `@` 说明不进 RVE。自定义 Wrapper 中一律显式声明。

## 验证与签核

- **芯片-封装与物理几何检查**：核对顶层 5 类 Review Layer 与 7 字段 Bump Map 坐标零偏移；确认 Foundry 官方 DRC Deck 全芯片零违例（临时调试宏、`DRC SELECT CHECK` 与截断开关全部剥离），CMP 滑窗金属密度落在 $25\%\text{--}70\%$ 且顶底层差 $\le 3.0\%$。
- **LVS、软连接与 PAE 签核**：`LVS REPORT` 确认零 Short/Open、零 Property/Pin Mismatch 及零 Softchk 违例（AGND/DGND/ESD_VSS P+ 环物理隔离、DNW 闭合无缺口、电感外环单边开槽）；PAE 天线报告确认所有 RF/模拟敏感栅极零天线二极管违规且满足通孔跳层天线比。
- **Pad/CUP 与全链路 EMIR**：叠加 Top/Top-1、passivation、opening 与 ESD 边界层确认 CUP 禁区无敏感/RF 器件；完成大电流 Power Bump 至片内功率阵列及 ESD 泄放路径的逐级电流密度与 EMIR 签核。
- **EM-PEX 联合后仿闭环**：确认 Calibre View 导入已重置 `m=1`，CP-PLL/开关电容已跑 `calibre_noreduction`；核对 EM S 参数模型与 PEX `xCell` 切分边界零重叠、零漏抽过渡线，联合后仿验证 VCO 相噪/$K_{VCO}$、LO-RF/IF 隔离度（$>40/50\text{ dB}$）及抖动/增益指标达标。

## 边界

- **二手经验整理**：本 Skill 规则由 55/65nm RF CMOS（BLE/PLL 等）跨篇技术文档二手提炼合并，文中几何数值（如 SVRF 训练示例线宽/间距）仅供规则逻辑参考。
- **本地 PDK/PEX 强制复核**：不同 Foundry 与金属叠层（如 UTM 厚度、MIM/MOM 层定义、ESD 器件库、DRC 密度滑窗尺寸及 PEX 抽取 Deck）存在显著差异，落地前必须对照目标项目本地 PDK DRM、LVS/PEX Rule Deck 与封装设计规范逐项复核校准；材料未覆盖的特定模块（如毫米波 PA 功率合成器、复杂巴伦叠层拓扑）须补充专项 EM 仿真验证。
- **不作最终签核依据**：本文件仅作版图设计指导与内部评审 Checklist，严禁替代 Foundry 官方 Sign-off Deck 及正式 Tape-out 签核流程。

### 六、片外匹配与输入寄生电容预算（Pad/ESD 协同）

适用：靠片外电感/匹配网络谐振输入寄生电容获得无源电压增益的窄带或多频段接收前端（sub-GHz 至数 GHz）。失效边界：宽带低 Q 匹配、片上变压器匹配或毫米波前端的主导寄生不同，本节的电容预算方法仍可用，但最优电容谷值须按各自匹配拓扑重算，不得套用窄带谐振的数值结论。

- **输入总电容先预算后布局**：`C_in,total = C_pad + C_ESD + C_route + C_gate` 四项逐项估算并留余量；片外电感与该总电容谐振时，任一项失控都会同时抬高 NF 并压低无源增益，评审时四项缺一不可。
- **ESD 尺寸是 NF 变量不是固定件**：在满足 HBM/CDM 目标的前提下，ESD 二极管尺寸、折叠方式与焊盘金属层数都进电容预算；缩小 ESD 换 NF 时须同步复核泄放路径电阻与闩锁环，不能只报电容收益。
- **最优电容是谷值不是越小越好**：谐振匹配下 NF 对总输入电容呈谷形，过小会使匹配电感过大、Q 与自谐振恶化；布局评审应给出 NF 随 `C_in,total` 的扫描曲线并标出设计点距谷底的余量，而非只报单点 NF。
- **输入走线按电容而非长度验收**：Pad 到栅极的走线以提取电容计入预算，走线下方参考地挖空与否须与电容预算一致；PEX 后 `C_route` 超预算时先改走线/挖空，再考虑改匹配元件。
- **多频段共用前端查两端**：同一前端覆盖宽频段时，电容预算与匹配扫描须在频段两端各做一次；高频端通常先被寄生电容卡住，只验低频端视为未验。
