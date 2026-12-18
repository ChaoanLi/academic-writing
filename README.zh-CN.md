<div align="center">

<img src="assets/banner.svg" alt="academic-writing：面向数学、统计、不确定性量化与机器学习论文的学术写作与结构诊断 Skill" width="880">

<br>

[![CI](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml/badge.svg)](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml)
&nbsp;[![version](https://img.shields.io/badge/version-0.3.0-1f5c4b?style=flat-square)](CHANGELOG.md)
&nbsp;[![license](https://img.shields.io/badge/license-MIT-1f5c4b?style=flat-square)](LICENSE)
&nbsp;![python](https://img.shields.io/badge/python-3.10%2B_%C2%B7_零第三方依赖-334155?style=flat-square)
&nbsp;![formats](https://img.shields.io/badge/formats-LaTeX_%C2%B7_Markdown-475569?style=flat-square)

**[English](README.md)** · **简体中文**

</div>

```bash
npx skills add ChaoanLi/academic-writing -g
```

[Claude Code](#claude-code) · [Codex](#codex) · [Antigravity 与 Cursor](#antigravitycursor-与手动安装) · [CLI 诊断与证据锁](#cli-审计脚本与证据锁定门控) · [即拷即用提示词](#即拷即用提示词模板)

**不用命令行？** 直接打开 [`skills/academic-writing/SKILL.md`](skills/academic-writing/SKILL.md)，复制进 ChatGPT 或 Claude 网页对话框，在下方粘贴你的 `.tex` 或 Markdown 草稿即可。

---

## 为什么做这个工具

用大模型辅助写或改**数学、统计学、不确定性量化（UQ）与机器学习/计算机科学**论文时，最让人读着累的往往是两类问题：

1. **表层的“AI 学术八股”疲劳**：百来个词就插一个小标题或 `- **加粗标签**：` 列表；动辄自己造一堆首字母大写复合黑话（如 *"Dual-Stage Synergistic Calibration Paradigm"*）；满篇分号 `;` 与破折号 `—` 硬拼长句；为了“避免重复”把同一个数学对象在 `estimator → approach → procedure → framework` 之间来回换词；句首堆满过度防御的免责铺垫（*"It is worth noting that while our method does not universally..."*），把真正的重点彻底淹没。
2. **深层的“把逻辑泥潭抛光成丝绒废话”**：市面上的通用 Humanizer 是给博客和营销文案设计的——拿来改理论或方法论文，常会把严谨的统计限定语（`asymptotically pivotal`、`pointwise in \theta`、`suggests` vs. `proves`）一并抹平，甚至悄悄改掉收敛指数或弄丢 `\cite`；更糟糕的是，当某段话其实是因为**符号冲突**、**80 行证明没有路标**、或**实验证据撑不起结论**而说不清楚时，普通 AI 只会用更华丽的套话替你硬圆。

`academic-writing` 将 **Terence Tao、Paul Halmos、Donald Knuth、Scott Aaronson** 的数学与计算机写作准则、**普林斯顿 Z-Lab 论文写作与图表视觉规范**、**10 万词统计学/UQ 顶刊 LaTeX 语料基准**、**三级结构诊断工作流**与**零依赖 LaTeX/Markdown 词法审计器（`aw_lint`）** 合为一体：**能直接把话说清楚的地方果断去八股；图表字号失调或图注残缺的地方按学术排版标准重整；不靠含糊其辞就说不清楚的地方，立刻停下来诊断是该重整符号、拆分引理/加证明路线图、直接收窄过宽结论（0 实验），还是补一个方差对齐的最小压力测试。**

## 学术规范与伦理声明

本工具仅服务于学术表达清晰度与手稿结构诊断，**绝不编造实验数值、定理、未经证明的充分条件或参考文献**，也**不是**用于规避 AI 检测器或隐瞒 AI 辅助写作的工具。投稿时请严格遵守目标期刊或会议关于 AI 辅助工具的披露规定。

---

## 效果对比（改写 + 自动结构诊断）

> [!CAUTION]
> **改写前** *（典型 AI 辅助 LaTeX 草稿：小标题轰炸、自造黑话、分号破折号堆叠、符号撞车、心虚防御）*：
>
> `\subsubsection{The Dual-Stage Synergistic Calibration Paradigm}`
> It is worth noting that computer model calibration plays a pivotal role in modern uncertainty quantification — moreover, delving into discrepancy projection sheds light on complex physical dynamics `\cite{wahba1990spline,santner2003design}`. `$x_i$` denotes the design point, and `$m$` denotes the Sobolev smoothness; furthermore, we run `$m$` simulator evaluations. It is important to emphasize that while our approach does not universally dominate under arbitrary heavy-tailed noise, under mild regularity conditions our simulations prove that the framework is robust and insensitive to `$\lambda$`.

> [!TIP]
> **改写后** *（`stats-journal` 统计期刊风格：连贯成段、术语锁定、证据强度严格对齐、引用与公式零损耗）*：
>
> In computer experiments, calibration estimates unknown simulator parameters `$\theta \in \Theta$` from noisy physical observations `\cite{wahba1990spline,santner2003design}`. Let `$x_1,\ldots,x_n \in \Omega$` denote the physical design points, let `$m > d/2$` denote the Sobolev smoothness of `$\mathcal{H}$`, and let `$N$` denote the number of simulator runs. Projecting the nonparametric regression estimator onto the simulator manifold separates smoothing error from parametric curvature. Under the Gaussian and Student-`$t$` settings in Section~5, the plug-in estimator maintains empirical coverage near the nominal `0.95` level when `$\lambda$` is selected by generalized cross-validation.

> [!IMPORTANT]
> **自动附带的结构诊断（Diagnostic Triage）** *（不替逻辑漏洞硬圆场，把主动权交给作者）*：
> - **`[Notation 符号冲突]`**：同一作用域内 `$m$` 同时表示 Sobolev 光滑阶数与计算机模拟次数；建议保留 `$m$` 表示光滑度，将模拟次数改为 `$N$`。
> - **`[Statement Placement 假设锚定]`**：正文中的 `"under mild regularity conditions"` 缺乏编号锚点；若对应正文假设，请明确写为 `Under Assumptions 1--3`。
> - **`[Empirical Evidence 实验证据]`**：原稿声称对重尾噪声普遍稳健且对 `$\lambda$` 不敏感，但第 5 节仅测试了 GCV 选出的 `$\lambda$`。上方改写已按**方案 A（0 新实验）**将表述精确收窄至已测设定；若确实需要主张 `$\lambda$` 不敏感性，可按**方案 B**补充一组 `$\lambda / \hat{\lambda}_{\mathrm{GCV}} \in \{0.25, 0.5, 1, 2, 4\}$` 的敏感性表。

更多包含长证明路标重构与方差对齐重尾实验设计的完整示例见 [`examples/before-after-walkthrough.md`](examples/before-after-walkthrough.md)。

---

## 工作流与五级决策优先级

<div align="center">
<img src="assets/workflow.svg" alt="五阶段工作流：场景与保护区识别、词法预检、三级结构诊断、证据锁定改写、改后一致性门控" width="880">
</div>

当不同规则发生冲突时，严格按以下**五级优先级**从高到低执行（低优先级偏好绝不能推翻高优先级约束）：

1. **数学语义与证据真实性（Epistemic Lock）**：严格保持量词顺序（$\forall\exists$ vs. $\exists\forall$）、逐点收敛 vs. 一致收敛、充分条件 vs. 必要条件、所有公式指数、表格数值、引用键与不确定性程度（`suggests` 绝不拔高为 `proves`）。
2. **合作者保护区与投稿场景规范**：严禁触碰 `% aw:protect-begin ... % aw:protect-end` 包裹的合作者段落；尊重当前投稿模板（统计长刊 vs. 机器学习顶会）。
3. **论证架构与读者防迷航**：每个 `Assumption` 后解释其在证明中的作用；复杂长证明开头给出与实际推导严格对应的分步路线图与常数选取顺序；写不清处主动升级为 `[Triage]`。
4. **句法清晰度与技术指代一致性**：同一数学对象固定使用唯一术语（严禁同义词轮换），用因果推导词（`Therefore`、`Thus`、`Specifically`、`However`）替代空洞过渡词。
5. **定量指标仅作“烟雾报警器”**：标题词数比、分号率等仅用于定位可疑段落，绝不为凑指标数字而机械切碎正常的数学长句。

---

## 核心治理的 16 类学术写作与图表排版痛点

| # | 痛点类型 | 典型 AI 草稿毛病 | 校准后的学术表达 |
|---:|---|---|---|
| 1 | **小标题与列表碎片化** (`AW301`) | 每 90 词一个 `\subsubsection` 或加粗冒号列表 | 期刊模式下合并为连贯自然段（均值 ~300–460 词/标题），靠主题句自然推进 |
| 2 | **生造大写黑话** (`AW206`) | *Dual-Regime Variance-Regularized Paradigm* | 使用领域标准小写术语（*the penalized least-squares estimator*）；全篇最多只允许一个核心新方法名 |
| 3 | **技术名词同义词轮换** | *estimator → approach → procedure → framework* | 固定唯一技术指代（全文统一称 *the plug-in estimator `$\hat{\theta}_n$`*），杜绝误导读者 |
| 4 | **分号链与破折号滥用** (`AW101`–`103`) | 用 `; moreover,` 和 `—` 拼贴松散分句 | 完整英文分句一律改句号；`;` 仅用于多文献引用或紧凑并列数学情形；基本清零破折号 |
| 5 | **过度防御性清嗓子** (`AW204`) | *It is worth noting that while we do not universally...* | 结论先行、条件定量（*Under Assumptions 1--2, Theorem 1 establishes...*） |
| 6 | **证据强度虚标** | 把有限样本模拟写成 *proves universal robustness* | 动词严格匹配证据类型（*maintains empirical coverage near 0.95 across Settings 1--3*） |
| 7 | **误伤合法统计学术语** | 把 *pivotal quantity* 或检验显著性当成 AI 废话删掉 | 自动豁免枢轴量等统计专有名词；将 *significant(ly)* 严格保留给带检验水平的统计显著性 |
| 8 | **数学符号裸开句** (`AW401`) | `$x_i$ denotes the input. $\forall f \in \mathcal{H}$, ...` | `Here $x_i$ denotes the input. For every $f \in \mathcal{H}$, ...`（遵循 Knuth–Halmos 数学英语语法） |
| 9 | **数学证明易迷失** (`AW501`–`502`) | 一上来 `Let \epsilon > 0` 连推几十行无注释不等式 | 复杂证明开头给出 2–4 句分步路线图与选常数防循环顺序；关键放缩注明定理/不等式名称 |
| 10 | **引理归属不清** | 借用结论、改编引理与原创结果混写不标来源 | 明确标注 `[Lemma 3.9 of \cite{...}]`（直接引用）、`[Adapted from ...]`（说明放宽了什么条件）或原创 |
| 11 | **引用语法错乱与无空格粘连** (`AW210`) | `\citep{wahba1990} show that...` 或 `model\citep{...}` | 作主语一律用 `\citet{wahba1990} show that...`（满足删去括号引用仍通顺）；补齐 `model~\citep{...}` 并按机制分组 |
| 12 | **首句复读标题与自我叙述** (`AW303`) | *In this section, we discuss complexity. The table below...* | 删掉废话开场白，首句直接给出复杂度结论或表格核心数值规律 |
| 13 | **口语缩写与无引用的“普遍认为”** (`AW208`–`209`) | *It's commonly assumed that... We don't need...* | 全部展开为正式书面语（*it is*、*do not*）；凡声称 *commonly assumed* 必须在同句给出 `\cite` 依据 |
| 14 | **表格竖线与虚假有效数字** (`AW601`) | `\begin{tabular}{|l|c|}` 配 `83.4217%` | 全面采用 `booktabs` 三线表（零竖线），仅保留有统计意义的有效位数 |
| 15 | **位图发虚与网页风示意图** (`AW602`) | `.png` 截图、字号忽大忽小全加粗、浅灰 `#64748b` 卡片 | 统一矢量 `.pdf`（或 HTML → 无头 Chrome PDF + `pdfcrop`），纯黑边框高对比度，100% 缩放下 Arial/Helvetica 字号对齐图注，坐标轴整刻度 |
| 16 | **残缺图注与孤立裸图表** (`AW603`–`605`) | `\caption{Results.}` 或整个小节只放一张表零正文 | **图表自包含扫读测试**：`\captionsetup{font=footnotesize}` 写清设定与核心结论，所有图表正文必有 `\ref`，诚实展示失败案例 |

---

## 即拷即用提示词模板

### 1. 润色期刊章节（保留每行一句的 Git / Overleaf 友好格式）
```text
用 academic-writing（stats-journal 模式）帮我修改 sections/intro.tex 和 sections/method.tex。
保留我原有的换行结构以便查看 Git diff，锁死所有公式、数值和 \cite 引用；如果遇到符号或假设没交代清楚的地方，写进 [Triage] 提醒我，不要自己猜。
```

### 2. 理顺容易读迷糊的数学证明 + 排查符号冲突
```text
用 academic-writing 检查并整理 appendix_proofs.tex 里 Theorem 2 的证明。
不要改动任何数学推导步骤或收敛阶：帮我在证明开头补一段与实际步骤严格对应的路线图，检查有没有局部记号和正文全局符号撞车，并指出哪一段适合抽成独立 Lemma。
```

### 3. 诊断写得心虚的实验/模拟讨论（“收窄结论”还是“补最小实验”？）
```text
Section 5 这段 simulation 讨论我写得比较心虚、废话很多。请用 academic-writing 先把表述改直白；
凡是原话超出了 Table 2 实际验证范围的地方，直接告诉我应该（a）收窄文字结论（0 新实验），还是（b）补一个方差对齐的最小压力测试。
```

### 4. 修改页数受限的机器学习顶会论文（保护合作者段落）
```text
用 academic-writing 的 ml-conference 模式修改 paper.tex。保留实验部分用于快速检索的 \paragraph{} 小标题，
并且绝对不要改动 % aw:protect-begin 到 % aw:protect-end 之间我合作者写的段落。
```

### 5. 投稿 / 传 arXiv 前的图表、图注与引用语法专项体检
```text
用 academic-writing（结合 references/figures-and-tables.md）全面检查 main.tex（开启 --follow-inputs）里的所有图表、图注和文献引用。
按“自包含扫读测试”改写过短的 \caption，排查带竖线的表格、.png 位图、未被引用的浮动体、\citet 与 \citep 混用和漏空格问题，并提醒传 arXiv 前需要清理的注释残留。
```

### 6. 只读体检模式（不改文件，只出定位报告）
```text
用 academic-writing 的只读审查模式扫描 main.tex（开启 --follow-inputs），按文件与行号列出最需要优先处理的表达、符号冲突、证明路标、图表规范和证据缺口，不要直接改文件。
```

---

## 场景配置（Profiles）与 13 篇论文实证语料基准

35 页的 *Annals of Statistics* 与 9 页双栏的 *ICML* 显然需要不同的结构密度标准。所有定量阈值统一存放在 [`skills/academic-writing/assets/profiles.json`](skills/academic-writing/assets/profiles.json)：

| Profile 名称 | 适用期刊 / 会议 / 场景 | 标题与结构策略 |
| :--- | :--- | :--- |
| `stats-journal` *（默认）* | *Annals of Statistics*、*JASA*、*Biometrika*、*JRSS-B*、*JMLR* | 鼓励在 `\section` 与 `\subsection` 下连续成段论述；对 `\subsubsection` 与装饰性 `\paragraph` 发出审查提示 |
| `math-journal` | *SIAM* 系列、*SIAM/ASA JUQ*、*Bernoulli*、纯数学与应用数学 | 强调定义—引理—定理依赖链条清晰；允许超长构造性证明内部使用阶段性斜体路标 |
| `ml-conference` | *NeurIPS*、*ICML*、*ICLR*、*AISTATS*、*COLT* | 允许紧凑篇幅下便于审稿人扫读的 `\paragraph{Datasets.}`、`\subsubsection` 与加粗贡献列表 |
| `supplement` | 附录（Appendix）与补充材料（Supplementary Material） | 允许细粒度分节、独立技术引理（需复述激活假设）与多步代数展开 |
| `proposal` | NSF / NIH 等科研基金申请书 | 保留前瞻愿景表达（Vision），重点审查 **愿景主张 ↔ 可行性证据** 的配对 |
| `snippet` | 对话框粘贴的单段文字或局部片段 | 关闭全文级标题密度与万词连接词比率，直接返回精简改写 |

### 13 篇统计学与不确定性量化领域 LaTeX 手稿实测分布

默认 `stats-journal` 的审查水位参考了数学统计、高维推断与不确定性量化领域 13 篇完整 LaTeX 论文手稿（合计 **100,188 个正文词**，涵盖 *AoS*、*JASA*、*Biometrika*、*JMLR*、*SIAM/ASA JUQ* 等；详见 [`benchmarks/README.md`](benchmarks/README.md) 与 [`references/style-calibration.md`](skills/academic-writing/references/style-calibration.md)，你也可以用自带脚本对自己的历史论文校准个人基线）：

| 统计指标（`aw_lint 0.3.0` 统一词法器） | 论文级中位数（四分位距 IQR） | 语料汇总率（Pooled） | `stats-journal` 审查触发线 |
| :--- | :--- | :--- | :--- |
| **每个标题平均正文词数** | **355.9**（236.1–453.6） | 314.1 | `< 250` 词/标题 |
| **完全不使用 `\subsubsection` 的论文比例** | **10 / 13 篇**（77%） | — | 出现 `\subsubsection` |
| **每千词正文分号数** *（已剔除文献引用列表分号）* | **2.33**（1.73–3.61） | 2.90 | `> 4.00` / 千词 |
| **每千词破折号数** | **0.00**（0.00–0.00；13 篇中 10 篇为 0） | 0.08 | `> 0.50` / 千词 |
| **平均句长（词）** | **15.5**（14.6–17.0） | — | 单句 `> 42` 词提示拆分 |

---

## 安装指南

### 方式一：Skills CLI 一键安装（支持 Claude Code、Codex、Cursor、Antigravity、Windsurf 等）

```bash
npx skills add ChaoanLi/academic-writing -g
```

### 方式二：Claude Code 插件市场

```text
/plugin marketplace add ChaoanLi/academic-writing
/plugin install academic-writing@academic-writing
```

### 方式三：Codex

```bash
npx skills add ChaoanLi/academic-writing --global --agent codex
```

### 方式四：Antigravity、Cursor 与手动安装

将自包含的 [`skills/academic-writing`](skills/academic-writing) 目录复制到 `~/.agents/skills/`（或 `~/.claude/skills/`）：

**macOS / Linux：**
```bash
git clone https://github.com/ChaoanLi/academic-writing.git
mkdir -p ~/.agents/skills
cp -R academic-writing/skills/academic-writing ~/.agents/skills/
```

**Windows (PowerShell)：**
```powershell
git clone https://github.com/ChaoanLi/academic-writing.git
New-Item -ItemType Directory -Force -Path "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force ".\academic-writing\skills\academic-writing" "$HOME\.agents\skills\"
```

运行环境要求：Python 3.10+（仅使用 Python 标准库，零第三方运行时依赖）。

---

## CLI 审计脚本与证据锁定门控

`audit_manuscript.py` 基于等长字符掩码词法解析器（`aw_lint`），能够精确处理 `\verb`、`lstlisting`、矩阵换行 `\\[2pt]`、转义 `\$`、跨行公式、`\input`/`\include` 多文件工程、Markdown 代码块与表格分割线、`% aw:protect-begin/end` 保护区，以及白色/极小字号隐藏 Prompt 注入检测（`AW901`）。

```bash
# 扫描多文件统计期刊 LaTeX 工程（自动追踪 \input 与 \include）
python skills/academic-writing/scripts/audit_manuscript.py main.tex --profile stats-journal --follow-inputs

# 扫描机器学习会议论文
python skills/academic-writing/scripts/audit_manuscript.py paper.tex --profile ml-conference

# 改前 vs. 改后证据完整性校验（比对引用次数、标签、交叉引用、归一化公式片段、数值字面量、定理环境数及保护区）
python skills/academic-writing/scripts/audit_manuscript.py --compare before.tex after.tex --strict

# 输出标准 JSON 供自动化流水线调用
python skills/academic-writing/scripts/audit_manuscript.py main.tex --json
```

在 LaTeX 注释中直接锁定合作者段落或按行豁免单条规则：

```latex
% aw:protect-begin
The studentized contrast is an asymptotically pivotal quantity under Assumption 2.
% aw:protect-end

此处保留一个刻意使用的转折词。 % aw-ignore: AW201
```

---

## 配套学术工具链与致谢

本仓库专注于**学术叙述清晰度与手稿结构诊断**，可与同作者的以下学术 Skill 组合使用，形成完整的论文打磨与返修闭环：

- **[paper-audit](https://github.com/ChaoanLi/paper-audit)**：图—文视觉一致性核对、代码—论文公式参数对齐检查、以及全稿冗余删减审查。
- **[paper-revision](https://github.com/ChaoanLi/paper-revision)**：期刊 Revise-and-Resubmit 全流程管理（审稿意见逐字登记、按序计划、逐条提案审批、回复信同步起草与 `latexdiff`）。
- **[academic-code-release](https://github.com/ChaoanLi/academic-code-release)**：科研 Python 代码仓库整理、论文一致性复核与双盲审稿匿名代码包生成。

### 参考来源
- 数学与计算机科学写作指南：Terence Tao (*Advice on Writing Papers*)、Donald E. Knuth, Tracy Larrabee & Paul M. Roberts (*Mathematical Writing*)、Paul R. Halmos (*How to Write Mathematics*)、Scott Aaronson (*Shtetl-Optimized*)、Simon Peyton Jones 与 Zachary C. Lipton。
- 课题组论文写作与图表规范：普林斯顿大学刘壮课题组（Zhuang Liu Lab @ Princeton University）开源的 [zlab-princeton-internal/writing-guide](https://github.com/zlab-princeton-internal/writing-guide) 与 [zlab-princeton-internal/figure-guide](https://github.com/zlab-princeton-internal/figure-guide)（图表自包含扫读准则、HTML 转矢量 PDF 示意图美学、`\citet`/`\citep` 引用语法与投稿前打磨清单）。
- 开源社区参考：[AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer)、[blader/humanizer](https://github.com/blader/humanizer) 与 [WenyuChiou/academic-writing-skills](https://github.com/WenyuChiou/academic-writing-skills)。
- 描述性统计语料基准：基于数学统计与不确定性量化领域 13 篇 LaTeX 论文手稿（合计 100,188 个正文词）统计的匿名章节密度与标点分布汇总基线。

## 本地测试与许可协议

```bash
python -m pytest
```

采用 [MIT License](LICENSE) 开源发布。
