# IC Design Agent Skills


🌐 **Project homepage / 项目主页: https://ai4icer.github.io/ic-agent-skills/**
English | [简体中文](README.zh-CN.md)

Nineteen agent skills for IC designers who work with AI coding/research assistants daily — spanning digital RTL/verification, analog/mixed-signal & RF design, analog layout signoff, Virtuoso/Verilog-A workflows, schematic generation, EDA operations, and research methodology. Each skill is a self-contained `SKILL.md` playbook (YAML frontmatter + Markdown) that encodes what to check first, what evidence to demand, and what mistakes to avoid.

## Skills

### 1. Digital IC & Verification

| Skill | What it does | Use it when |
|---|---|---|
| [`skills/ic-design-research`](skills/ic-design-research/SKILL.md) | RTL review checklist, synthesis & timing analysis (WNS/TNS, constraints, critical paths), EDA log triage, PPA trade-off discipline | Reviewing Verilog/SystemVerilog, debugging synthesis/timing reports, comparing design options |
| [`skills/hdl-verification`](skills/hdl-verification/SKILL.md) | Verification planning, self-checking testbenches, SVA assertions, coverage, formal verification, waveform failure localization | Writing/debugging testbenches, planning coverage, chasing simulation failures |

### 2. Analog, Mixed-Signal & RF IC

| Skill | What it does | Use it when |
|---|---|---|
| [`skills/analog-ic-research`](skills/analog-ic-research/SKILL.md) | Spec tables, gm/ID sizing, noise & mismatch, loop stability, PVT corners, layout constraints, post-layout checks | Designing or reviewing op-amps, OTAs, LDOs, bandgaps, PLLs, or ADC/DAC blocks |
| [`skills/analog-layout-flow`](skills/analog-layout-flow/SKILL.md) | Foundry-agnostic 10-stage gated analog/mixed-signal layout flow: `m`-splitting with linked dummies, common-centroid placement, 45° cross-routing & `C_cc` control, coplanar shielding, continuous guard rings, latch-up/EM/via audits, Calibre DRC/LVS/ERC/PEX signoff, paired pre/post-sim & review validator | Planning, executing, auditing, or closing signoff reviews on analog/mixed-signal IC layouts |
| [`skills/rf-layout`](skills/rf-layout/SKILL.md) | RF/mmWave layout rules: spiral inductors, PGS, baluns, multi-finger RF MOSFETs, PA/LNA/mixer/SerDes front-ends, EM-PEX partitioning | Designing or reviewing RF/mmWave/high-speed analog layouts |
| [`skills/power-hv-esd-layout`](skills/power-hv-esd-layout/SKILL.md) | Power FET arrays, BCD/LDMOS high-voltage layout, ESD clamps & ballasting, latch-up guard rings | Planning or reviewing power/HV/ESD blocks |
| [`skills/data-converter-layout`](skills/data-converter-layout/SKILL.md) | ADC/DAC layout: CDAC arrays & shielding, dynamic comparator kickback, sampling charge injection, R-2R matching | Designing or auditing SAR/pipelined/TI-ADC and DAC layouts |
| [`skills/device-layout-effects`](skills/device-layout-effects/SKILL.md) | Layout-dependent effects: LDE/WPE/LOD/STI stress, DNW substrate networks, FinFET/GAA quantization, BSPDN constraints | Matched-array, substrate-isolation, or advanced-node layout review |
| [`skills/reliability-signoff`](skills/reliability-signoff/SKILL.md) | EM/IR-drop/thermal/aging layout signoff: Black's equation, via arrays, power grids, dummy fill, 3D-IC thermal | Power-grid design and reliability layout reviews |
| [`skills/physical-backend-packaging`](skills/physical-backend-packaging/SKILL.md) | Digital physical backend (floorplan/PDN/standard cells) plus 2.5D/3D/Chiplet/CPO packaging co-design and tapeout signoff chain | Backend implementation, advanced packaging, tapeout closure |
| [`skills/deepseek-search`](skills/deepseek-search/SKILL.md) | Zero-dependency DeepSeek Search client for Chinese web sources (Zhihu/WeChat/forums) with explicit spend gate | Chinese-language search when built-in recall is weak |
| [`skills/virtuoso-ic-design`](skills/virtuoso-ic-design/SKILL.md) | Cadence Virtuoso SKILL safety rules, schematic/symbol/layout automation, Spectre/ADE Maestro, DRC/LVS/GDS, `virtuoso-bridge` | Scripting or automating Virtuoso flows and debugging CIW/Spectre issues |
| [`skills/verilog-ams-veriloga`](skills/verilog-ams-veriloga/SKILL.md) | Verilog-A / Verilog-AMS disciplines, analog blocks, contributions, noise, convergence aids, Spectre/AMS setup | Authoring or debugging `.va`/`.vams` behavioral models and connectrules |
| [`skills/rf-wakeup-receiver`](skills/rf-wakeup-receiver/SKILL.md) | Analytical equations and Spectre verification patterns for nW-class passive 1-D/2-D SFED RF wake-up receivers | Designing or reproducing ultra-low-power OOK wake-up receivers (*IEEE JSSC* 2026) |

### 3. EDA Schematics & Operations

| Skill | What it does | Use it when |
|---|---|---|
| [`skills/circuit-schematic`](skills/circuit-schematic/SKILL.md) | Analog Canvas MCP workflow + offline `netlist.json` → SVG/PNG layout engine with ERC/geometry gates & generic Virtuoso SKILL export | Drawing verified circuit schematics or exporting Virtuoso schematic scripts |
| [`skills/cadence-copilot-operations`](skills/cadence-copilot-operations/SKILL.md) | Checklist for verifying SSH tunnels, remote Virtuoso Bridge sessions, CIW endpoints, and Analog Copilot MCP connectivity | Bringing up or troubleshooting remote EDA host connectivity |

### 4. Research & Tool Evaluation

| Skill | What it does | Use it when |
|---|---|---|
| [`skills/ai-paper-research`](skills/ai-paper-research/SKILL.md) | Literature search & screening, close reading, cross-paper comparison matrices, reproduction planning (arXiv / IEEE / ISSCC / DAC / JSSC) | Surveying a topic, comparing published results fairly, planning a reproduction |
| [`skills/ic-ai-tool-evaluation`](skills/ic-ai-tool-evaluation/SKILL.md) | Evidence-based evaluation, pinned installation, verification, and recurring tracking of IC & AI research tools | Assessing GitHub skills, plugins, agent harnesses, or MCP servers |
| [`skills/agentic-eda-scaffold`](skills/agentic-eda-scaffold/SKILL.md) | Referee-closed-loop scaffold pattern (distilled from lamda-bbo/Agentic-EDA, MIT): deterministic mini-engine + time-boxed fault-branch playbook + independent evaluator contract, strong model builds, weaker models reuse | Designing agent harnesses for digital P&R, timing closure, or behavioral-model optimization loops |

## Bundled Scripts & Tests

- [`scripts/eda_log_scan.py`](scripts/eda_log_scan.py) — zero-dependency EDA log summary (errors/warnings, `Critical Warning`, worst WNS/TNS `slack_min`, CI exit codes; clean summaries such as `Errors: none` / `Timing: no violations found` do not trip the gates).
- [`skills/circuit-schematic/scripts/schematic.py`](skills/circuit-schematic/scripts/schematic.py) — deterministic schematic layout, ERC/geometry checks, SVG/PNG rendering, Analog Canvas style metrics, and parameterized Virtuoso SKILL export (`--map` accepts custom PDK `pin_offsets` and `orient` locally without hardcoding foundry data).
- [`skills/analog-layout-flow/scripts/verify_review_manifest.py`](skills/analog-layout-flow/scripts/verify_review_manifest.py) — zero-dependency signoff review validator verifying 100% Calibre PEX GID coverage (including `<noref>`), recursive `.pex`/`.pxi` SHA-256 alignment, zero-null post-sim summaries, and forbidden overconfident wording checks (with a synthetic demo in `skills/analog-layout-flow/examples/diff_amp_demo/`).
- [`scripts/privacy_audit.py`](scripts/privacy_audit.py) — zero-dependency privacy and secret scanner enforcing clean public commits (blocks foundry PDK names, local paths, private IPs, and secrets; person-specific identifiers go in a local uncommitted `--extra-patterns` file outside the tree, never in the repo).

```bash
python3 scripts/eda_log_scan.py <logfile> --json            # summarize EDA log
python3 scripts/privacy_audit.py --profile public .         # verify zero leaks
python3 -m unittest discover -s tests -v                    # offline test suite
```

## How to Use

1. Copy any skill folder under `skills/` into your agent's skills directory (e.g., `~/.agents/skills/`, `~/.claude/skills/`, or `~/.codex/skills/`), preserving the folder name.
2. Or reference a `SKILL.md` directly from your project instructions (`AGENTS.md`, `CLAUDE.md`, etc.).
3. Add `scripts/` to your `PATH` if using `eda_log_scan.py` or `privacy_audit.py`.

Frontmatter uses English for cross-agent discovery; most bodies are written in Chinese (`rf-wakeup-receiver` is in English). All files are sanitized and contain no commercial PDK data, credentials, or machine-specific paths.

## Related & Upstream Projects

- [`ai4icer/analog-checker-mcp`](https://github.com/ai4icer/analog-checker-mcp) — companion deterministic Python/MCP checkers for PLL phase-noise, jitter integration, spur masks, FoM, and analog/layout checks (formerly `analog-agent-skills`).
- [`wsunskyr/analog-copilot`](https://github.com/wsunskyr/analog-copilot) — Analog Copilot MCP server and native analog sign-off skill library.
- [`Arcadia-1`](https://github.com/Arcadia-1) — open-source AMS skills (`virtuoso-bridge-lite`, `gmoverid-skill`, `veriloga-skills`, `analog-circuit-skills`, `ams-skills`, `analog-agents`).
- [`lamda-bbo/Agentic-EDA`](https://github.com/lamda-bbo/Agentic-EDA) — MIT-licensed referee-closed-loop physical-design agent study (arXiv:2612.35488); `agentic-eda-scaffold` distills its skill form.
- [`LouiShark/powerful-matlab-simulink-skill`](https://github.com/LouiShark/powerful-matlab-simulink-skill) — MIT-licensed Simulink IC behavioral modeling skill (linked here rather than duplicated).

## License

[MIT](LICENSE)

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=ai4icer/ic-agent-skills&type=Date)](https://star-history.com/#ai4icer/ic-agent-skills&Date)
