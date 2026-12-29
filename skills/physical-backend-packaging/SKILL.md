---
name: physical-backend-packaging
description: Trigger when executing or reviewing digital physical backend design (Floorplan, PDN, BSPDN, 2nm GAA/CFET standard cells, P&R, High-NA EUV stitching), 2.5D/3D/Chiplet/CoWoS-L/Glass-substrate/Panel-level advanced packaging, Silicon Photonics/CPO co-design, and Post-Fill tapeout signoff chains. 适用于数字物理后端实现、供电网络、先进节点标准单元、Chiplet/先进封装与光电共封装协同设计及流片签核。
---

# 数字物理后端、先进封装协同与 Tapeout 签核指南

## 何时用
1. **数字后端与先进节点规划**：开展 RTL-to-GDSII 物理实现、2nm GAA（异构单元）标准单元拼接、CFET 三维堆叠、前侧/背面供电（BSPDN/BPR/nTSV）架构定义、曲线金属布线及 High-NA EUV 半场拼接规划。
2. **混合信号顶层集成与可视化调试**：进行数模混合顶层多电源域隔离、硬宏通道预留、Seal Ring 闭合核查，或使用 OpenROAD 进行无显示截图与网页端物理拥塞/时序调试。
3. **2.5D/3D/Chiplet 与大面板封装协同**：规划 UCIe/Chiplet 芯片-封装四件套交接、CoWoS-L 硅桥（LSI）与 RDL 布局、Cu-Cu 混合键合（CoW/WoW）、玻璃基板、面板级翘曲控制及 CMOS-MEMS 合封保护。
4. **硅光与光电共封装（CPO）**：设计硅光波导几何路由、欧拉弯折、热光调制器隔热与大电流地回流隔离、光学禁布区及四方联合签核。
5. **物理验证、批处理与 Tapeout 交付**：执行 DRC/LVS/PEX/EMIR 闭环调试、Calibre 批量调度、Post-Fill 唯一签核、Stream Out/In DBdiff 比对、Waiver 逐条审批及 AI 辅助脚本边界管控。

## 工作流
1. **工艺代际与成套输入锁定**：确认前侧供电或 BSPDN 代际基线，成套锁定同一批准版本的 techfile、PCell、model、rule deck 与 layer map；新节点或 BSPDN 导入前，先用最小测试单元跑通布局布线与 DRC/LVS/PEX/EMIR 闭环。
2. **协同 Floorplan 与供电/拼接硬约束**：前置导入 Bump Map 并冻结芯片-封装坐标系；预留宏通道、decap/filler 空间及 High-NA EUV 缝合线隔离带；将 BPR、nTSV、Guard Ring、DNW、CPO 禁区及敏感模块 Keepout 设为可视硬约束层，严禁跨电源域提前合并。
3. **标准单元布局、CTS 与互连实现**：对齐 site row 与齿轮比（插入必要的偏移/过渡单元），执行 trial route 评估 pin access 与拥塞；基于物理分布闭合 PVT/OCV 下的时钟 latency 与 skew；高速 RDL、硅桥、波导与差分线严格按优选方向、屏蔽及等长/等相规范布线。
4. **合封保护、填充阻挡与 Signoff Fill**：在自动填充前绑定光器件、敏感模拟宏及释放窗的 Fill Blockage，禁用冲突的自动打孔/去耦脚本；将 Final Signoff Fill 合入最终版图数据库，冻结唯一 Release 基线（任何改动必须新建独立编号目录）。
5. **Post-Fill 全量重验与四方/封装联审**：在合入 Final Fill 的同库上重跑 DRC、LVS（必用设计意图 source CDL）、PEX、后仿、EM/IR、ESD/PERC 与天线检查；锁定芯片-封装交接四件套或 CPO 四方独立签核报告。
6. **Stream 回读比对、Waiver 审计与交付**：导出 GDS/OASIS 并逐行核查日志，回读至独立空白库执行 DBdiff/XOR 几何等价性比对；逐条审批 Waiver（与 Foundry 识别数量严格一致），打包 sha256 与 manifest，以取得 Foundry 正式接收回执（Tapeout accepted/receipt）结项。

## 核心规则

### 1. 数字后端、GAA/CFET 标准单元与先进布线
- **RTL-to-GDSII 闭环与宏布局陷阱**：综合前闭合时钟/IO/负载/异常路径约束；Placement 严格对齐 site row 并留出宏边缘与高扇出区余量。宏单元布局严禁单追 `MacroHPWL`（线长虽降但会导致 WNS 恶化至 1.556×、TNS 恶化至 11.007×），必须引入规整度约束。
- **OpenROAD 物理调试约束**：无显示导出 `save_image -web` 默认宽 1024 px（上限 16384 px），`-area` 单位为 µm；启动 `web_server -port`（0 为自动分配）须预加载 `.odb` 或完整 LEF/Liberty/DEF/SDC；RUDY 热图仅限早期拥塞评估；高逻辑深度且集中优先查 cell sizing，低深度跨宏优先调 floorplan；调试须解耦可见性与可选性并隔离背面层。
- **2nm GAA 标准单元拼接与扩散断开**：2nm GAA 节点 的 M1 pitch 约 20 nm，需将部分 pin 引至高层或背面金属；异构单元架构 异构混用须前置提取 pin access report 并跑 trial route。在 3:2 齿轮比下，3-CPP 整数倍单元可无缝拼接，4/5-CPP 须配 Offset Cell 或网格对齐块（ECG）并嵌相位对齐 Marker 层；高矮单元（如 6T 与 4T）水平并排须插过渡单元维持供电连续。关键路径须用双扩散断开（DDB，边界增 1-CPP 开销）抑制单扩散断开（SDB）带来的 3%–8% $I_{dsat}$ 衰减；满足 2-CPP 最小切口宽度，横向 M0 引脚配合分离与开孔约束（如 MPO $\alpha=4$ 轨）。Nanosheet 须在 2/3/4-sheet 与宽度变体中匹配选型以应对 LDE [194, 272]。
- **CFET 三维堆叠参数**：CFET 垂直堆叠缩减标准单元宽度约 40%~50%，6T-SRAM 较 Nanosheet 再缩 >30%；双面走线 Flip FET 面积再缩约 12.5%，但 DRC 规则数可能翻倍。版图须含 tier-aware 三维定义，Sequential 路线顶层热预算须 ≤500 °C（常规约 900 °C）；上下沟道间 MDI 介质厚 10–15 nm，垂直栅切割距上层沟道 >8 nm，外延合并突出 4–7 nm，上下内侧墙厚度比锁定 0.95–1.05 [298, 332]。
- **新金属互连与曲线布线**：16 nm 节距（线宽 8 nm）直接刻蚀钌（Ru）M0 平均线阻为 656 Ω/μm；≤25 nm 节距结合空气间隙可降线间电容 25%–35%、内阻 15%。在 18 nm 钌节距、10–12 nm CD 下，用曲线斜向布线替代 90° 折线配 OPC，可将线端到侧边（T2S）裕量从 11 nm 扩至 23 nm，光刻景深（DOF）从约 20 nm 扩至约 70 nm。
- **High-NA EUV（0.55 NA）半场拼接**：缝合线须对齐模块隔离带，禁穿标准单元行、SRAM 阵列或差分对；两侧各 500 nm 缓冲区禁最小节距（如 24/28 nm），跨缝走线放宽至 1.5~2 倍节距，垂直跨缝线宽加粗 15%~30%（容忍 2 nm 错位）；重叠带及外围 150 nm 内严禁放通孔/接触孔（Via-KOZ），跨缝全局线升至 M6 及以上，供电网加粗并设多重冗余。

### 2. 前侧供电与背面供电（BSPDN）及热管理
- **供电代际隔离基线**：2nm GAA 节点、首版 1.4nm 级节点及同代另一 2nm 节点 为前侧供电，严禁按背面假设削减前侧 Power Track、Shield 或 Decap；后续背面供电节点、背面供电版后续节点及 Intel 18A 采用背面供电，须重建 cell rail 抽象、via stack 与独立 EMIR setup，严禁跨路线混用 Runset（N2 迁 背面供电节点/SPR 须建两套 EMIR Setup）[250, 272]。
- **BSPDN 几何、套刻与混合架构**：背面 Nano-TSV 对正面 M0 套刻偏差须 <2.5 nm；每 8 个接触节距强制插背面散热盲孔；严禁同一节点正反面重叠打孔（防 DS Pin Clash）。20 nm 底径无阻挡层钼通孔（Mo-TDV，节距 120 nm）接 55 nm 宽背面金属时，单边套刻裕量锁定 15 nm（接触孔阻降 >50%）。无 BPR 的纯 nTSV（90 nm 孔+50 nm KOZ）需插 6 CPP 双高 Tap Cell 致面积恶化 +1%~+4%；配埋入式电源轨（BPR，占 2 CPP）压至 5T 高度可缩面积 15%~18%、改善电压 +17%。115 nm 单元高与 500 nm 衬底厚下，Local-BDI 套筒允许 TSV 直径放宽 50%、串联电阻降至 1/3、MOL-Via 套刻容差放宽至 30 nm。2 nm 将常开电源移至 BM0/BM1、开关电源走 M0，可降 IR Drop 122 mV、缩核面积 22%；极窄单元可背面送 VDD、正面 M1 经 Supervia 送 VSS。
- **跨面隔离与高密散热**：AVDD/DVDD 与净/噪地严禁在背面跨区共用，模拟 DNW 与背面 PDN 须同步定义防 KOZ 冲突；缺背面 keepout 抽象时模拟侧须自绘边界防 ECO 打入 power via。减薄晶圆需将 Bump Map、热路径、IR Hotspot 与 Strap 同表对齐；高功率密度（如 7.6 W/mm GaN）紧邻 3D 去耦电容层上下须设双层散热扩散层（热阻由 7.50 降至 3.60 K·mm/W，温升降低 33 °C）。

### 3. 2.5D/3D、Chiplet 与大面板封装协同
- **UCIe/Chiplet 交接四件套**：初版 Floorplan 须纳入 Bump Map；RDL 按 lane group 布线并保持 GSG/地屏蔽连续；等长等相须计入切层、过孔与返回路径，蛇形线经 SI 确认；交接须冻结坐标系并绑定四件套版本（bump map CSV、die top pin、RDL 约束、SI/PI deck）。
- **CoWoS-L 硅桥与 RDL 密度**：LSI 硅桥外围 25 µm 环形禁布 TIV 导电柱；硅桥须相对封装中心对称排布以防 260 °C 回流翘曲；硅桥内走高速线（0.4/0.4 µm 线宽/距），外围聚合物 RDL 用 2/2 µm 布线且局部铜密度控在 35%–65%（空白填分级网格 dummy），大电流供电与低速线走粗 TIV 直达基板。
- **3D 混合键合、玻璃基板与面板级翘曲**：晶圆级 Cu-Cu 混合键合间距 <10 µm（寄生压至数 fF），6 µm 节距 CoW 混合键合要求晶圆表面起伏 <200 nm；WoW 混合键合与 Mini-TSV 多层堆叠须扣除有源区 KOZ，在 1–10 GHz 预留约 15 dB 串扰裕量及 31–62 ps 抖动裕量。玻璃基板 CTE 须控在 5–7.5 ppm/°C（匹配约 17 ppm/°C 铜通孔防裂），500 µm 厚玻璃表层铜 RDL 厚约 5 µm（优化值 5.1 µm）。310×310 至 320×320 mm 方形面板级封装（离面翘曲达 ~3000 µm，马鞍状约 63%/碗状约 37%）版图须做非对称铜密度均衡与动态光刻缩放补偿。
- **CMOS-MEMS 合封与 Seal Ring**：释放窗（`MEMS_OPEN`）边界须用满布通孔环从顶层金属堆至 Poly/STI 作密封墙（0.18 µm 1P6M 下抵御约 45 µm XeF₂ 横向钻蚀）；毫米级薄膜外围设同叠层悬空卷曲匹配外框（匹配约 20 µm 上翘，弹簧线宽 ≥4 µm）；双裸片合封模拟焊盘紧贴单侧边缘短距等长对称键合。Seal Ring 须调 Foundry 验证单元匹配封装变体，从底层有源区至顶层金属四边及拐角连续闭合，人工逐层查“not coded”规则（如 GF180MCU：环宽约 16 µm、错列最小孔、距核心 ≥10 µm、直连 VSS pad/bus）[290, 291]。

### 4. 硅光与光电共封装（CPO）
- **波导几何与低损交叉**：单晶硅波导间距须 >1.5–2 µm 防倏逝波串扰；弯折严禁直角或恒定圆弧，须用欧拉曲线（降 >60% 模式损耗）；同层交叉须 90° 绝对正交（倾斜交叉串扰恶化至 <-20 dB），交叉点前后将 500 nm 波导绝热展宽至 >1.5 µm（插损 <0.05 dB、串扰 <-45 dB）；飞秒级互补通路在直道插微米级蛇形线平衡光程。
- **热光隔热与地回流隔离**：微环/MZI 加热器周围数十微米设禁区或隔热深槽，级联微环调制器（MRM）正下方留悬空隔热槽（Undercut）并就近集成加热器与监控 PD 闭环；大电流加热器地回流严禁穿过 PLL/VCO/TIA/ADC/基准/时钟的地回流路径。
- **专用禁区层与四方签核**：顶层必须建专用图层绘出切割道、FAU/玻璃盖板/环氧树脂禁区及 EIC 焊点禁区（如 55 µm 倒装间距验证），严禁仅用文字备注；Fill Blockage 须在密度检查前与光器件绑定，禁光学路径上方进 dummy，禁用常规自动填充/打孔/去耦脚本；波导 DRC 按 `PCell_generated`、`manual_polygon`、`stream_precision`、`deck_limitation` 四类处置；同一版本号须锁定电学、光子、填充密度、封装装配四份独立签核报告。

### 5. 顶层混合集成、验证批处理与 AI/脚本边界
- **多电源域、敏感区保护与 Drawn 口径**：跨电源域（AVDD/DVDD/高压域）严禁合并 Nwell，Nwell 须具完整物理链路与贯通命名，逐段核查 corner/filler/cut cell 方向及跨层 via ladder 瓶颈 [245, 291]。0.18 µm BCD 中 NBL-GCSCR（维持电压 24.03 V/失效电流 1.71 A）与 DNW-GCSCR（5.15 V/20.99 A）严禁混用。敏感宏（PLL/VCO/RF/ADC 等）严禁全局自动 fill，须设 blockage 或冻结对称 dummy，并与 micro-bump/TSV/高速通道设物理 keepout（0.5 µm 弱电前端距数字区 >1 mm），严禁标准单元压缩外围隔离带 [216, 233, 250, 390]。版图必须提交 Drawn 尺寸（`W_drawn`/`S_draw`），严禁填硅片尺寸（`W_si`）或手绘布尔派生层、严禁 flatten PCell [293, 296]。
- **验证绑定、自定义 DRC 与 Calibre 批处理**：验证须绑定 8 项输入（版图库、顶层/层次、源网表、PDK 版本、rule deck、开关/layer map、工具版本、结果目录）。禁改原生 PDK deck，独立补充检查参考：CT 外扩（如 0.18 µm）未盖 Tap 宽 ≥0.3 µm；M1–M4 内角 270° 且边长 <0.3 µm（28 nm 以下 <0.1 µm）毛刺；`HOLES`/`NOT TOUCH` 查保护环闭合；电源 M1 交 VIA1 总面积 <0.05 少孔筛查。`CalibreBatchRunner` 仅支持 `maskLayout` 单进程序列化调度，Lib/Cell/View 禁含空格，规则文件用绝对路径，调用必带 `-gui` 与 `-batch`。天线插 diode 或跳层修复后必须重跑 DRC、PEX 与后仿。
- **脚本防呆与 AI 治理边界**：SKILL 批处理禁依赖 `geGetEditCellView()`，须用 `dbOpenCellViewByType` 显式 `"a"` 模式（禁滥用 `"w"`）并用 `dbCreateParamInst` 传严格大小写三元组实例化 PCell；跨库迁移须做“绑库+映射/跳过计数+重读总数+归属”四重校验；派生层工具 `geomSize` 禁填 0，`SIZE`/`PREV` 禁置首步。严禁大模型直写 GDS 多边形坐标（RC-PEX-20 实测通过率 0%），须限在 25–60 行只读意图层由确定性编译器展开；模拟无参考 floorplan 会致面积膨胀 2.8×，58–110 器件扁平生成通过率 0%（拆为 11–23 器件叶模块用 M3–M5 拼装升至 75.0%）；数字多模块粘合生成（通过率 0%–25%）及 P&R/封装严禁纯 Agent 闭环，零容忍 1% 错误，严禁用 AI 替代商业确定性引擎签核或批高风险 waiver [195, 275, 285, 287, 378, 408]。

## 冲突口径
1. **高密度面积微缩 vs. 性能/供电/良率开销**：
   - 2nm GAA 中 SDB 虽省面积但带来 3%–8% $I_{dsat}$ 衰减，**关键时序路径强制优先采用 DDB（承担边界 +1-CPP 面积开销）**。
   - BSPDN 中纯 nTSV 因双高 Tap Cell 会反致面积恶化 +1%~+4%，**高密度设计须协同 BPR（压至 5T 缩面积 15%~18%）或采用常开/开关电源正背面分流架构**。
   - CFET 双面走线（Flip FET）虽再缩 12.5% 面积但 DRC 规则数翻倍，须评估工程收敛周期后再启用。
2. **前侧供电 vs. 背面供电（BSPDN）迁移冲突**：
   - N2/首版 后续节点 与 背面供电节点/SPR 版 后续节点/18A 物理机制互斥。**严禁在非 BSPDN 节点削减正面供电轨与去耦空间；跨代迁移项目必须维护两套独立的单元抽象与 EMIR Setup，严禁混用 Runset** [250, 272]。
3. **全局铜密度均匀填充 vs. 光学/高频/敏感区隔离**：
   - Foundry 制造与面板/RDL 翘曲控制要求填满 dummy（如 RDL 维持 35%–65% 铜密度、大面板非对称均衡）[331, 409]，但自动填充会破坏光波导耦合与敏感模拟匹配。**冲突时物理隔离优先级更高：必须在密度检查前前置硬绑定 CPO 光路、MEMS 窗与敏感宏的 Fill Blockage，禁用通用自动填充脚本，改用冻结的对称网格 dummy 并经四方/后仿联合确认** [216, 218, 233]。
4. **AI 优化线长指标 vs. 真实时序收敛**：
   - AI 宏布局单追 `MacroHPWL` 最小化会导致通道拥塞与时序崩溃（WNS 1.556×、TNS 11.007×），**当线长指标与规整度/时序冲突时，强制服从规整度约束与实抽寄生时序结果** [302, 408]。

## 验证与签核
1. **Post-Fill 唯一签核铁律**：严禁以 Pre-Fill 结果替代最终签核。Signoff fill 合入最终库后，必须在**同一 Post-Fill 数据库**上全量重跑 DRC、LVS（强制使用设计意图 source CDL，严禁误用 PEX 网表）、实抽 PEX、后仿、时序、EM/IR、ESD/PERC、Antenna 与密度检查 [288, 291, 292, 302]。
2. **多域协同冻结交付物**：
   - *Chiplet / 先进封装*：签核前完成封装联审，锁定同一坐标系下的 `bump map CSV`、`die top pin`、`RDL 约束` 与 `SI/PI deck` 四件套 [216, 288]。
   - *硅光 / CPO*：同一版本号下集齐并锁定**电学、光子、填充密度、封装装配**四份独立签核报告。
   - *人工专项复核*：独立分组逐层人工审查 Seal Ring 闭合、scribe lane、passivation opening 及 DRC deck 中标记为“not coded”的规则；Latch-up 综合核查 tap 密度与短回流路径（不以闭合环单点判通过）[290, 291, 294]。
3. **Stream 导出回读与 Waiver 清单**：
   - 切换 OASIS 格式须确认 Foundry 正式接收且全链路等价支持；导出后逐条清查日志，必须 **Stream In 回读至空白独立库执行 DBdiff/XOR 比对**，确保 0 几何偏差、0 unmapped layer、0 missing ref [288, 291, 292]。
   - 所有 Waiver（含 45°/欧拉曲线/非曼哈顿误报）严禁批量豁免，须逐条记录图层、坐标、rule ID、风险评估与审批人，且本地统计数量必须与 Foundry 识别数量严格一致 [216, 288]。
   - 附带 sha256 校验值与交付 manifest，取得 Foundry 正式 `Tapeout accepted/receipt` 方可视为签核闭环 [291, 292]。
4. **其余芯片级功能/可靠性测试项（如 ATE 向量生成、HTOL 老化测试细则等）**：材料未覆盖。

## 边界
- **二手规则整理**：本 Skill 提炼自公开技术文献与工程经验汇编，具体数值（如节距、线阻、套刻裕量、热阻、翘曲量等）仅反映特定文献与测试平台条件。
- **本地 PDK / 实抽 PEX 强制复核**：不同 Foundry、工艺节点变体及 OSAT 封装平台的设计规则差异极大；所有物理尺寸、叠层参数、KOZ 范围及寄生效应，必须以项目本地绑定的官方生效 PDK、Foundry/OSAT Signoff Rule Deck 及商业确定性 EDA 工具实抽 PEX 后仿结果为准。
- **不作签核依据**：本指南仅用于设计规划辅助与评审自查，**严禁作为任何形式的 Tapeout 最终签核放行依据或 DRC/LVS Waiver 豁免凭证**。
