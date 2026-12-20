> [!IMPORTANT]
> **已统一升级并入旗舰总仓 [`ChaoanLi/PaperArsenal`](https://github.com/ChaoanLi/PaperArsenal)** —— 本仓库的全部 4 个技能（`academic-writing`、`paper-workbench`、`paper-rigor`、`code-release`）与 `peer-anchor` 及全闭环自主科研引擎（`arsenal top` SSH 终端看板、`arsenal serve`、苏格拉底式对话对齐）现已合并至单一旗舰仓库持续维护：**[github.com/ChaoanLi/PaperArsenal](https://github.com/ChaoanLi/PaperArsenal)** · **[在线交互展示](https://chaoanli.github.io/PaperArsenal/)**。

<div align="center">

<img src="assets/banner.svg" alt="academic-writing：数学、统计、不确定性量化与机器学习论文写作、交互式 HTML 审阅返修、数据严谨性核查与代码复现套件" width="880">

<br>

[![CI](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml/badge.svg)](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml)
&nbsp;[![version](https://img.shields.io/badge/version-1.5.0-1f5c4b?style=flat-square)](CHANGELOG.md)
&nbsp;[![skills](https://img.shields.io/badge/skills-4_大独立模块-1f5c4b?style=flat-square)](#四大核心-skill-模块)
&nbsp;[![license](https://img.shields.io/badge/license-MIT-1f5c4b?style=flat-square)](LICENSE)
&nbsp;![python](https://img.shields.io/badge/python-3.10%2B_%C2%B7_零第三方依赖-334155?style=flat-square)

**[English](README.md)** · **简体中文** · **[CI 强校验能力清单](CAPABILITIES.md)** · **[智能体工作流协议 (`AGENTS.md`)](AGENTS.md)** · **[先存档后破立生命周期大改指南](docs/LIFECYCLE_OVERHAUL_PLAYBOOK.md)** · **[L0–L5 六层单调棘轮与双边约束手册](docs/LAYERED_WRITING_CONSTRAINTS.md)** · **[交互式审阅台示例](docs/demo/review.html)** · **[旧库合并迁移说明](MIGRATION.md)**

</div>

面向**数学、统计学、不确定性量化（UQ）与机器学习**论文（`.tex` 与 `.md`）的写作去八股、**离线交互式 HTML 分类 Diff 审阅返修**、图表/公式/CSV 数值严谨性核查与 **JASA / NeurIPS 标准复现代码发布**一体化套件。

```bash
# 一键全局安装完整 4 合 1 套件（支持 Claude Code、Codex、Antigravity、Cursor、Windsurf 等）
npx skills add ChaoanLi/academic-writing -g

# 或按需单独安装其中任意一个子模块（每个模块均内置独立零依赖运行时）
npx skills add ChaoanLi/academic-writing -g --skill paper-workbench
```

[四大模块](#四大核心-skill-模块) · [交互式 HTML 审阅与返修工作台](#交互式-html-分类审阅与-rr-返修工作台) · [严格验证的改写示例](#严格验证的改写与诊断示例) · [CLI 审计与证据门控](#cli-审计工具与证据一致性门控) · [姊妹库：期刊/顶会/基金定位 (`peer-anchor`)](#姊妹仓库目标期刊顶会与基金锚定评估-peer-anchor)

---

## 四大核心 Skill 模块

本仓库在 v1.0 中将原有的写作、事实审查、期刊返修与代码整理四个环节统一为同一套高标准工程规范（详见 [`MIGRATION.md`](MIGRATION.md)），每个子目录均可独立运行：

| Skill 名称 | 核心职责与替代关系 | 触发策略 | 核心脚本 / 产物 |
| :--- | :--- | :---: | :--- |
| **[`academic-writing`](skills/academic-writing/SKILL.md)** | 数学/统计学术叙述去八股、普林斯顿 Z-Lab 图表视觉规范、符号冲突与长证明路标诊断、`aw_lint` 词法审计 | 自动按需触发 | `audit_manuscript.py`（支持 `--compare` 与 `git:HEAD:main.tex`） |
| **[`paper-workbench`](skills/paper-workbench/SKILL.md)** | **离线单文件交互式 HTML 分类 Diff 审阅与 R&R 返修工作台**：KaTeX 公式渲染、三段式修改理由卡片、浏览器批量勾选导出 JSON、SHA-256 精确上下文打补丁、自动生成点对点 `response_letter.tex` 与 `latexdiff` *（升级替代原 `paper-revision`）* | 自动按需触发 | `build_review_html.py` $\rightarrow$ [`docs/demo/review.html`](docs/demo/review.html) $\rightarrow$ `apply_decisions.py` |
| **[`paper-rigor`](skills/paper-rigor/SKILL.md)** | Decimal 精确小数溯源（`number_trace.py` 计算巧合匹配率 $p_{\text{coinc}}$ + `trace.json` 行列选择器认证）、数据优先的图文一致性核查、代码—论文公式/随机设计循环对齐与统计量词检验 *（升级替代原 `paper-audit`）* | 自动按需触发 | `number_trace.py`（`--manifest trace.json`、`--emit-macros`） |
| **[`code-release`](skills/code-release/SKILL.md)** | 对标 **JASA ACS 复现指南 + NeurIPS 代码清单**的仓库体检（`CR101`–`CR204`：硬编码路径、随机种子、依赖锁版本、保留数学 Unicode 的中英文注释检查、图表到脚本映射校验）与加固版双盲匿名 `.zip` 打包 *（升级替代原 `academic-code-release`）* | 仅显式调用（`disable-model-invocation: true`） | `release_audit.py` 与 `anonymize_code.py` |

---

## 交互式 HTML 分类审阅与 R&R 返修工作台

以前在聊天框里“一次审批一个 Markdown 提案”效率极低且看不清上下文。`paper-workbench` 将初稿大改或审稿人意见（`ED-1`、`AE-1`、`R1-2`）编译为**零外网依赖也能安全回退的 CSP 加固单文件 HTML 页面**（可直接打开 [`docs/demo/review.html`](docs/demo/review.html) 体验）：

```text
review.json (aw.review/1) ──► build_review_html.py ──► review.html（KaTeX 渲染 + LaTeX 源码 Diff 切换 + 问题分类/审稿人筛选）
                                                               │
      response_letter.tex + receipt.json ◄── apply_decisions.py ◄── decisions.json（浏览器批量勾选 Accept / Reject / 批注导出）
```

- **按问题类别与审稿人双维聚合**：顶部一键筛选 `证据与结论边界`、`数学与证明路标`、`篇章结构`、`图表与图注`、`文献引用`、`表达润色`；R&R 模式下点击 `AE-1 / R1-2` 直接查看每条审稿意见是否已覆盖。
- **完整数学公式原子化渲染 + 源码态一键切换**：在 Python 侧先按完整 `$...$` / `\[...\]` / `align` 数学原子切分 Diff，绝不把残缺公式塞给 KaTeX（开启 `trust: false` 防注入），并支持随时切回等宽 LaTeX 源码对比。
- **三段式理由卡片 + 自动全稿联动扫描**：每张卡片清晰列出 **① 为什么改（原句逻辑或审稿痛点）**、**② 证据来源（CSV 行列 / 定理假设编号）**、**③ 下游联动影响**（构建 HTML 时自动扫描全工程，提示被改数值或 `\label` 在摘要、结论等其他文件中的重复出现位置！）。
- **SHA-256 精确锚定与声明增量门控**：`apply_decisions.py` 严格校验 `review_sha256`（拒绝过期审批单），零模糊匹配，落地前自动调用 `aw_lint --compare` 校验实际变更是否与审批通过的 `declared_deltas` 100% 一致，一旦出现未声明的公式/数字漂移立即自动回滚。

---

## 严格验证的改写与诊断示例

本工具严格区分**纯文字去八股润色**（证据零变动）与**实质科学口径修正**（必须显式声明增量并由作者在工作台拍板）。

### 示例 A —— 严格证据锁定的纯表达润色（`--compare --strict` 实测零差异通过）

> **改写前**：
> ```latex
> It is worth noting that in computer experiments, calibration plays a pivotal role
> in estimating $\theta \in \Theta$ \cite{wahba1990spline}; moreover, under Assumptions 1--3,
> empirical coverage is 0.938 over 500 replications.
> ```
>
> **改写后** *（删去清嗓子废话、非统计含义的 `pivotal` 与分号连接词；所有引用、公式 token、逻辑量词、百分号/数值与顺序 100% 保持不变）*：
> ```latex
> In computer experiments, calibration estimates $\theta \in \Theta$ \cite{wahba1990spline}.
> Under Assumptions 1 to 3, empirical coverage is 0.938 over 500 replications.
> ```

### 示例 B —— 证据越界自动转入 `[Triage]` 与工作台审批

当原稿声称 *"在重尾噪声下普遍占优且达到 0.950 名义覆盖率"*，而 `results/coverage.csv` 第 4 行在方差对齐 Student-$t_4$ 下实测为 `0.938` 时：
- 工具绝不替漏洞硬圆场，而是生成一张 `evidence_claims` 类别的 HTML 审阅卡片，绑定 `results/coverage.csv` 精确单元格并显式声明 `numeric_literals: {"-": ["0.950"], "+": ["0.938"]}`（或给出补跑 $\nu \in \{3, 5, 10, \infty\}$ 方差对齐压力测试的最小实验方案）。

完整长证明重构与实验诊断示例见 [`examples/before-after-walkthrough.md`](examples/before-after-walkthrough.md)。

---

## 13 篇统计学与不确定性量化 LaTeX 论文描述性基线

场景阈值配置位于 [`skills/academic-writing/assets/profiles.json`](skills/academic-writing/assets/profiles.json)（含 `stats-journal`、`math-journal`、`ml-conference`、`supplement`、`proposal`、`snippet`）。默认 `stats-journal` 审查水位参考了数学统计与 UQ 领域 13 篇完整 LaTeX 手稿（合计 **100,188 个正文词**，`aw_lint 0.2.0` 基线提取，详见 [`benchmarks/README.md`](benchmarks/README.md)）：

| 统计指标 | 论文级中位数（IQR） | 语料汇总率 | `stats-journal` 审查触发线 |
| :--- | :--- | :--- | :--- |
| **每个标题平均正文词数** | **355.9**（236.1–453.6） | 314.1 | `< 250` 词/标题 |
| **完全不使用 `\subsubsection` 的比例** | **10 / 13 篇**（77%） | — | 出现 `\subsubsection` |
| **每千词正文分号数** *（剔除并列引用分号）* | **2.33**（1.73–3.61） | 2.90 | `> 4.00` / 千词 |
| **每千词破折号数** | **0.00**（13 篇中 10 篇为 0） | 0.08 | `> 0.50` / 千词 |
| **平均句长（词）** | **15.5**（14.6–17.0） | — | 单句 `> 42` 词提示拆分 |

---

## CLI 审计工具与证据一致性门控

```bash
# 1. 多文件 LaTeX 手稿全面词法与图表规范体检（支持传入 --peer-tex-dir 直接用 5-10 篇同顶会同方向真实 .tex 源码实测校准，自动拦截“用力过猛”的小标题/设问/摘要公式！）
python skills/academic-writing/scripts/audit_manuscript.py main.tex --profile stats-journal --follow-inputs
python skills/academic-writing/scripts/audit_manuscript.py main.tex --profile ml-conference --follow-inputs --peer-tex-dir reviews/peers/tex_src --venue ICML

# 2. 工作区相对于 Git HEAD 的证据一致性门控 + L0..L5 六层单调棘轮防回退校验（精确到单一定理作用域量词、防后轮改坏前轮）
python skills/academic-writing/scripts/audit_manuscript.py --compare git:HEAD:main.tex main.tex --follow-inputs --strict
python skills/academic-writing/scripts/audit_manuscript.py main.tex --follow-inputs --ratchet-init .aw_ratchet.json --peer-tex-dir reviews/peers/tex_src
python skills/academic-writing/scripts/audit_manuscript.py main.tex --follow-inputs --ratchet-verify .aw_ratchet.json --layer L4 --ratchet-advance

# 3. 编译并校验交互式 HTML 审阅台，随后确定性应用审批导出的 decisions.json
python skills/paper-workbench/scripts/build_review_html.py reviews/review.json --project-root . --out reviews/review.html
python skills/paper-workbench/scripts/validate_html.py reviews/review.html
python skills/paper-workbench/scripts/apply_decisions.py reviews/review.json reviews/decisions.json --project-root . --apply

# 4. 手稿小数在结果 CSV/JSON 中的精确溯源与巧合率评估
python skills/paper-rigor/scripts/number_trace.py main.tex --results ../code/results --follow-inputs

# 5. JASA ACS / NeurIPS 代码复现体检与加固版双盲匿名 .zip 打包
python skills/code-release/scripts/release_audit.py ../code --paper main.tex --profile jasa-acs
python skills/code-release/scripts/anonymize_code.py ../code reviews/code_supplement.zip --forbid "UniversityName"
```

---

## 姊妹仓库：目标期刊、顶会与基金锚定评估（`peer-anchor`）

把论文写清楚、核严谨之后，下一步是评估它在目标期刊或基金项目中的真实竞争力与核心短板：

- **[`ChaoanLi/peer-anchor`](https://github.com/ChaoanLi/peer-anchor)** —— 吸收并扩展 `mikutyan4/P-Accept` 的盲审同侪锚定思想，支持自动拉取**统计/数学/UQ 顶刊**（*AoS*、*JASA*、*Biometrika*、*Technometrics*、*SIAM/ASA JUQ*、*JMLR*）、**机器学习顶会**（*ICLR*、*NeurIPS*、*ICML*、*AISTATS*）以及**科研基金**（*NSF DMS / CISE*、*NIH*）近 2–3 年同方向已发表代表作与获批立项摘要，生成确定性**期刊/基金口味画像（Venue Taste Card）**、盲审科学价值 vs. 证据可信度对决分位数、Desk-Reject 风险排查，并将最高杠杆率改稿短板直接导出为 `aw.review/1` 格式送入本仓库的 `paper-workbench` 迭代闭环。

## 学术伦理、致谢与许可协议

本套件仅服务于人类学者的清晰表达、事实溯源与科研可复现性，严禁用于伪造实验结果或规避期刊/会议的 AI 辅助披露规定。

- **写作与图表规范来源**：Terence Tao、Donald E. Knuth、Paul R. Halmos、Scott Aaronson、Simon Peyton Jones、Zachary C. Lipton，以及普林斯顿大学刘壮课题组（[writing-guide](https://github.com/zlab-princeton-internal/writing-guide)、[figure-guide](https://github.com/zlab-princeton-internal/figure-guide)）。
- **复现与交互审阅参考**：[JASA Reproducibility Guide](https://jasa-acs.github.io/repro-guide/)、[NeurIPS Paper Checklist](https://neurips.cc/public/guides/PaperChecklist)、Geoffrey Litt 的交互式 Diff 审阅范式（[explain-diff-html](https://github.com/malav2110/explain-diff-html)）、Claes Bäckman 的 [AI-research-feedback](https://github.com/claesbackman/AI-research-feedback)、[AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer) 与 [blader/humanizer](https://github.com/blader/humanizer)。

采用 [MIT License](LICENSE) 开源发布，引用信息见 [`CITATION.cff`](CITATION.cff)。
