---
name: analog-ic-research
description: Analog and mixed-signal IC research workflow covering specifications, gm/ID sizing, noise, mismatch, stability, PVT corners, layout constraints, and post-layout verification. Use for op-amp, OTA, LDO, bandgap, PLL, ADC/DAC design, analysis, or literature review.
---

# Analog IC 科研工作流

适用场景：用户要做 analog/mixed-signal 电路设计、仿真结果分析、SKILL 脚本、版图自动化或模拟方向文献调研时。

## 第一原则：证据

- 所有仿真数字必须来自实际运行（网表、corner、测量定义、日志），不得凭记忆编造。
- 报告区分 pre-layout / post-layout、typical / corner、开环 / 闭环。
- 每次仿真留 run log：PDK 版本、corner、温度、电源、负载、测量表达式。

## 设计闭环

1. **规格表**：增益、UGBW、相位裕度、输入/输出摆幅、噪声、失调、功耗、电源、温度、负载、建立时间。
2. **拓扑与一阶估算**：先算电流预算、gm 需求、Cgg/CL 比，再决定级数与补偿方式。
3. **gm/ID 选型**：从 PDK 的 gm/ID 查表取 (gm/ID, fT, Vdsat, ro)；核器件 flavor、L 范围、VDS/VSB；再算 W/L 与电流。
4. **噪声**：输入参考热噪声 + 1/f，按测量带宽积分；核对积分上下限与仿真设置一致。
5. **失配**：Pelgrom σ(ΔVT)=AVT/√(WL)，叠加电流镜/差分对失配；有 Monte Carlo 就用 MC，不靠手算冒充 MC。
6. **稳定性**：环路增益看 PM/GM；负载、寄生、补偿电容都要进环路；PM 目标按建立精度反推。
7. **PVT**：PDK 定义的 SS/FF/SF/FS、温度、电源 ±10%；输出角汇总表，标出最差角与余量。
8. **版图**：匹配对称、dummy、guard ring、走线寄生；先 DRC/LVS，再提取后仿。
9. **后仿**：带寄生重跑关键指标；明确 pre/post 差异来源。
10. **记录**：网表、角表、测量定义、波形、结论与未验证项。

## 关键关系

- gm/ID 与 fT ≈ gm/(2πCgg)；弱反型高 gm/ID、强反型高 fT。
- 热噪声：4kTγgm；1/f 噪声：K/(Cox·W·L·f)。
- Pelgrom：σ(ΔVT)=AVT/√(WL)；面积翻倍，失配降 √2。
- 单级 OTA：GBW≈gm1/(2πCL)，PM 由非主极点与补偿决定。
- 摆幅余量：Vdsat + 电流源余度；低压设计先算余度再谈增益。

## 工具路由

| 任务 | Agent 工作流建议 |
| --- | --- |
| 核实 SKILL 签名、检查 CIW 错误和生成修复证据 | 使用已配置的 Cadence 文档检索或静态检查工具（如 SKILL API 查询、静态语法检查）；缺少工具时查阅当前版本的 Cadence 官方手册并明确验证范围。 |
| Virtuoso 会话、原理图、版图、DRC/LVS、ADE Maestro | 使用已配置的 Virtuoso / Analog Copilot MCP 工具。会话或远端连接异常时按 `cadence-copilot-operations` 先确认端点。 |
| 执行 SKILL / 载入 `.il` | 使用已确认目标会话的 Virtuoso Bridge，执行前核对目标 CIW 端点与工作目录。 |
| RF 计算 | 使用已配置的 RF 计算工具，或用 MATLAB / Python 编写脚本并给出公式与单位。 |
| 论文检索、阅读、标注 | 根据已配置的工具选择 Zotero、文献检索或论文阅读技能。 |
| 绘图 | 使用 MATLAB、matplotlib 或 Plotly 生成可复现图表。 |

## 常见坑

- gm/ID 表必须匹配器件 flavor、L 范围与 VDS/VSB，不能拿通用曲线硬套。
- 低频噪声别漏 1/f；积分带宽与仿真测量定义必须一致。
- PM 用环路增益测，不要用闭环 AC 直接读。
- 角定义以 PDK 为准，不要自造 SS/FF 组合。
- 版图匹配靠对称、dummy、guard ring 与走线；后仿必须带提取。
- SKILL：batch 模式禁用 `hi*`/`ge*`/`leHi*`；写代码前先 `skill_api` 核实签名，写完 `skill_check` 清零 error 再交付（未配置该工具时逐条对照手册复核）。

## 交付模板

1. 规格 vs 结果对照表。
2. 关键波形/曲线（标 corner 与负载）。
3. 角汇总与最差角。
4. 风险与未验证项（pre/post、模型版本、测量定义）。

## PLL/VCO 噪声预算与抖动口径检查

适用：CP-PLL、ADPLL、采样/亚采样 PLL 与 LC/环形 VCO 的方案评审和结果汇报。失效边界：以下判据只统一口径与预算分解，不替代 PSS/PNoise、瞬态噪声或硅测；环路模型为线性化近似时，锁定瞬态、周期滑移与大信号杂散须另行验证。

- **抖动必须带积分带**：报 RMS jitter 时同时写积分下限/上限、载波频率、参考频率与参考源相噪档位；缺任一项的抖动数字不可跨方案比较，标为未报告而非默认同口径。
- **噪声预算按传递函数分解**：参考、鉴相/电荷泵或 TDC、分频器、环路滤波、VCO 五项分别乘各自闭环传递（低通/高通/带通）后功率求和；只报总抖动不报分项占比的预算不可验收，因为优化方向取决于主导项所在频段。
- **带宽选择看交点**：环路带宽初选在参考链噪声与 VCO 噪声谱交点附近，再用杂散、锁定时间与稳定性约束收窄；带宽偏离交点一个数量级时须说明是被哪条约束推离的。
- **FoM 复算而非抄录**：引用 FoM 时用原始抖动、功耗、载波频率按声明公式独立复算一遍，复算与原文差 >1 dB 时以复算为准并标注口径差异（如功耗是否含缓冲/分频、抖动积分带是否一致）。
- **杂散与相噪分开报**：参考杂散、分数杂散与随机相噪是不同失效模式；分数型方案须报最差分数杂散的频偏位置与调制条件，只报参考杂散视为不完整。
- **VCO 相噪报频偏点**：至少给两个频偏点（如 100 kHz 与 1 MHz）以区分 1/f^3 与 1/f^2 区；单点相噪无法判断闪烁噪声上变频是否受控。
