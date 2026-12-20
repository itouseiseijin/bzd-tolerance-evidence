# 苯二氮卓类药物耐受能否逆转？

**Can benzodiazepine tolerance be reversed?**

中英双语文献库与 Python 模型，研究苯二氮卓类药效为何减弱，以及如何判断药效是否持续恢复。

A bilingual evidence review and Python models exploring why benzodiazepine effects fade and how to recognize lasting recovery.

[**V 0.6.1**](VERSION) · 中文 / English · [MIT](LICENSE) · Python 3.12 · Node.js 22+

[![Python models](https://github.com/itouseiseijin/bzd-tolerance-evidence/actions/workflows/models.yml/badge.svg?branch=main)](https://github.com/itouseiseijin/bzd-tolerance-evidence/actions/workflows/models.yml)
[![Literature watch](https://github.com/itouseiseijin/bzd-tolerance-evidence/actions/workflows/watch.yml/badge.svg?branch=main)](https://github.com/itouseiseijin/bzd-tolerance-evidence/actions/workflows/watch.yml)

[最新模拟 · Results](#results)　[证据 · Evidence](#evidence)　[假说 · Hypotheses](#hypotheses)　[复现 · Run](#run)　[版本 · History](#history)　[贡献 · Contribute](#contribute)

**临床结论**　收录的人体研究尚未证实有方法能让长期用药者安全、持续地恢复对同一药物的反应，也没有给出通用的恢复时间。我们分别追踪药效、减停药和戒断症状，因为这三项可以各自变化。

**Clinical finding**　The human studies reviewed here have yet to establish a safe, lasting way to restore response to the same drug after long-term use or a universal recovery time. We track drug response, dose reduction or discontinuation, and withdrawal symptoms separately because they can change independently.

> [!WARNING]
> 规律用药后可能出现身体依赖。突然停药或过快减量可能引起癫痫发作。请与处方医生讨论调整，切勿自行停药再服或联用其他药物测试耐受。出现抽搐或严重意识混乱时立即寻求急救。
>
> Regular use can lead to physical dependence. Abrupt cessation or rapid reductions can cause seizures. Discuss changes with your prescriber. Do not stop, restart or combine medicines to test tolerance. Seek emergency care for seizures or severe confusion. [联合指南 / Joint guideline](https://pmc.ncbi.nlm.nih.gov/articles/PMC12463801/)

<a name="results"></a>

## V 0.6.1 · 高磷酸化能保留刺激历史吗？ / Can high phosphorylation preserve pulse history?

我们给模型两种输入，一次短脉冲和一次长脉冲。刺激结束后，两组都回到相同的基线。**如果最后都处于高磷酸化状态，还能从分子计数判断哪组接受了长脉冲吗？**

We compare a short pulse with a long pulse. Both end at the same time and return to the same baseline. **If phosphorylation stays high in both groups, can a molecular count still reveal which pulse a group received?**

[完整双语报告 / Full report](analysis/GluN2B.md) · [Python](analysis/glun2b.py) · [参数 / Parameters](analysis/glun2b_config.json) · [数据 / Data](analysis/glun2b_memory.csv) · [文献 / Evidence](EVIDENCE.md#e14)

![GluN2B 结合、蛋白质周转和有限分子数下的历史可区分度 / GluN2B binding, turnover and pulse-history separation at finite copy numbers](analysis/glun2b.png)

| 图 / Panel | 中文 | English |
|---|---|---|
| **A** | 在默认结合保护和周转条件下，确定性模型有两个稳定点，磷酸化比例约为 **0.70% 和 73.32%**。周转率升至 0.45 时只剩低稳态。 | With binding protection and turnover, the deterministic model has stable fractions of **0.70% and 73.32%**. Only the low state remains at a turnover rate of 0.45. |
| **B** | 有效亚基数 N = 40 时，短、长脉冲组在时刻 20 的平均磷酸化比例分别为 54.51% 和 71.95%。到时刻 200，两组均约为 **72.02%**。 | With N = 40 effective units, mean phosphorylation is 54.51% after a short pulse and 71.95% after a long one at time 20. Both reach about **72.02%** by time 200. |
| **C** | 在测试的 N = 10、20、40、80 中，较大的系统能更长时间保留历史差异。各系统最终都趋向各自唯一的平稳分布。 | Larger populations among the four sizes tested retain differences for longer. Each finite system approaches its own unique stationary distribution. |
| **D** | 结合保护最强时，短脉冲也容易留下高磷酸化。N = 40、时刻 20 时，四组中可区分度最高的是剩余去磷酸化系数 r = 0.75 的一组。 | Strong protection also raises the short-pulse response. Of four settings at N = 40 and time 20, the largest separation occurs at residual loss factor r = 0.75. |

**怎样读图 C？** 总变差距离（TV）比较两组磷酸化计数的完整分布。0 表示相同，1 表示完全分离。N = 40 时，TV 从脉冲结束时的 **0.959** 降到时刻 100 的 **0.00134**。此时只看磷酸化计数，几乎无法辨别之前的刺激。

**Reading panel C.** Total variation distance (TV) compares the two distributions of phosphorylated counts. Zero means identical distributions and one means complete separation. At N = 40, TV falls from **0.959** at pulse offset to **0.00134** at time 100. A count then offers almost no information about the earlier pulse.

> **解释边界 / Scope**　模型中的“记忆”指同一基线下仍可区分先前刺激。所有动力学参数均为假设值。模型时间不能换算成人体耐受恢复时间。
> “Memory” means that earlier inputs remain distinguishable at a shared baseline. The kinetic parameters are hypothetical. Model time cannot predict recovery in people.

<details>
<summary><strong>方程、对照和完整数据 / Equations, controls and data</strong></summary>

令 $p$ 为 Thr286 磷酸化亚基比例，$b$ 为其中与 GluN2B 结合的亚基占总数的比例。$q$ 表示有效 Ca²⁺/钙调蛋白输入，$\mu$ 表示周转率。结合态去磷酸化后释放位点，新亚基以未磷酸化状态补入。

Let $p$ be the phosphorylated fraction and $b$ the fraction of all units that are both phosphorylated and bound to GluN2B. The effective Ca²⁺/calmodulin input is $q$ and the turnover rate is $\mu$. Bound dephosphorylation frees a site. Replacement introduces unphosphorylated units.

$$
g=kq(1-p)[q+\alpha(1-q)p],\qquad d(p)=\frac{V}{K+p}
$$

$$
\dot p=g-d(p)[p-(1-r)b]-\mu p
$$

$$
\dot b=k_{\rm on}(p-b)(L-b)-[k_{\rm off}+r d(p)+\mu]b
$$

高稳态消失的临界周转率从无结合时的 0.17037 变为有保护时的 0.43535。确定性模型通过雅可比矩阵判断局部稳定性。有限分子模型用连续时间马尔可夫链（CTMC）求解完整概率分布。模型仅显式追踪磷酸化结合池，未纳入独立的结合诱导活性、全酶环结构或整环更新。

The high state disappears at a turnover rate of 0.17037 without binding and 0.43535 with protection. The deterministic model uses the Jacobian to assess local stability. The finite model solves a continuous-time Markov chain for the full probability distribution. Only the phosphorylated bound pool is explicit. Independent binding-induced activity, ring geometry and whole-holoenzyme replacement are omitted.

| 数据 / Data | 文件 / Files |
|---|---|
| 稳态与周转 / Stability and turnover | [平衡点 / Roots](analysis/glun2b_roots.csv) · [折叠点 / Folds](analysis/glun2b_folds.csv) · [参数扫描 / Scan](analysis/glun2b_scan.csv) |
| 刺激后响应 / Pulse response | [确定性轨迹 / ODE](analysis/glun2b_ode.csv) · [均值与 TV / Means and TV](analysis/glun2b_memory.csv) |
| 长期分布 / Long-run behavior | [平稳均值 / Means](analysis/glun2b_stationary.csv) · [计数概率 / Count probabilities](analysis/glun2b_distribution.csv) |

</details>

<a name="evidence"></a>

## 什么证据能说明耐受逆转？ / What would demonstrate reversal?

耐受是相近药物暴露下某一特定效应随重复使用减弱。要检验持续逆转，研究需先确认耐受已经形成，再比较相近暴露下的同一项药效，并在干预的急性作用消退后随访。镇静、抗焦虑和抗惊厥作用需要分开评价。

Tolerance means a specific effect diminishes with repeated use at comparable exposure. A study of lasting reversal first documents tolerance, then reassesses the same effect at comparable exposure after acute intervention effects have subsided. Sedation, anxiety relief and seizure protection require separate assessment.

身体依赖可表现为减量时出现戒断症状。仅凭睡眠变差，很难区分耐受、失眠复发与减量后反跳。就诊时可向医生说明症状出现的时间、近期用药变化及白天功能。

Physical dependence may manifest as withdrawal during dose reduction. Poor sleep alone cannot distinguish tolerance, recurrent insomnia and rebound. A timeline of symptoms, medication changes and daytime functioning can help a clinical review.

### 证据索引 / Evidence index

[证据库 / Evidence notes](EVIDENCE.md) · [检索与筛选标准 / Methods](METHODS.md) · [41 条筛选记录 / Screening log](SCREENING-2026-12-20.md)

| ID | 研究问题与观察 | Question and finding |
|---|---|---|
| [E01](EVIDENCE.md#e01) | **氟马西尼**。12 名健康志愿者的短期研究未证实可靠逆转。 | **Flumazenil.** A brief study in 12 healthy volunteers did not establish reliable reversal. |
| [E02](EVIDENCE.md#e02) | **减药安全**。联合指南因癫痫发作和心律失常风险建议避免用氟马西尼减药。 | **Tapering safety.** The joint guideline advises against flumazenil for tapering because of seizure and arrhythmia risks. |
| [E03](EVIDENCE.md#e03) | **失眠认知行为治疗**。与渐进减量联用改善了停药结局，未测再次暴露的敏感性。 | **CBT-I.** Adding behavioral treatment improved discontinuation. Sensitivity on re-exposure was unmeasured. |
| [E04](EVIDENCE.md#e04) | **药效差异**。不同药效的耐受进程可能不同。 | **Effect specificity.** Tolerance may develop differently across effects. |
| [E05](EVIDENCE.md#e05) | **右美沙芬与右啡烷**。多靶点作用使机制归因困难，缺乏直接人体逆转证据。 | **DXM and dextrorphan.** Multiple targets complicate attribution. Direct human evidence of reversal is lacking here. |
| [E06](EVIDENCE.md#e06) | **NMDA 拮抗剂**。氯胺酮、美金刚及 MK-801 的动物研究区分了耐受形成和表现，尚未确立持续恢复。 | **NMDA antagonists.** Animal studies of ketamine, memantine and MK-801 distinguish development from expression. Lasting recovery remains open. |
| [E07](EVIDENCE.md#e07) | **临床结局**。处方减量、完全停药、同一药效恢复需分别记录。 | **Clinical endpoints.** Track dose reduction, cessation and restored response separately. |
| [E08](EVIDENCE.md#e08) | **大鼠抗惊厥作用**。氟马西尼干预后观察到神经元敏感性和抗惊厥反应恢复。 | **Seizure protection in rats.** Neuronal sensitivity and anticonvulsant response recovered after flumazenil in this experiment. |
| [E09](EVIDENCE.md#e09) | **结合与功能**。大鼠 GABA 结合亲和力升高时，神经元反应仍可减弱。 | **Binding and function.** Higher GABA affinity coexisted with weaker neuronal responses in rats. |
| [E10](EVIDENCE.md#e10) | **地西泮耐受小鼠**。皮层 CaMKII α、β、δ 肽段丰度达到对照的 1.43–1.60 倍。催化活性需另测。 | **Diazepam-tolerant mice.** Cortical CaMKII α, β and δ peptide levels reached 1.43–1.60 times control. Activity needs separate measurement. |
| [E11](EVIDENCE.md#e11) | **氟西泮戒断大鼠**。海马 CA1 突触后 CaMKIIα 总量下降，pThr286 未见相应下降。 | **Flurazepam withdrawal in rats.** Postsynaptic CA1 CaMKIIα decreased without a corresponding drop in pThr286. |
| [E12](EVIDENCE.md#e12) | **人体脑电**。脑电、精神运动表现及主观感受出现不同的急性耐受模式。 | **Human EEG.** Acute tolerance patterns differed across EEG, performance and subjective measures. |
| [E13](EVIDENCE.md#e13) | **Thr286 与 PP1**。部分体系出现滞后，慢失活也能造成持续的表象。 | **Thr286 and PP1.** Some preparations exhibit hysteresis. Slow deactivation can mimic persistence. |
| [E14](EVIDENCE.md#e14) | **GluN2B 复合物**。结合可减慢去磷酸化。蛋白周转和分子数量可能限制信息保持。 | **GluN2B complexes.** Binding can slow dephosphorylation. Turnover and copy number may limit retention. |

**筛选快照 / Screening snapshot · 2026-12-20**　41 个唯一 PMID 中，4 篇保留作临床背景，2 篇用于方法学，35 篇排除，0 篇直接检验持续逆转。E08–E14 来自后续定向查阅。14 个编号代表证据主题，每个主题可引用多篇文献。

Of 41 unique PubMed records, four informed clinical context, two informed methods and 35 were excluded. None directly tested sustained reversal. E08–E14 came from separate targeted reading. Each of the 14 entries covers a topic and may cite multiple papers.

<a name="hypotheses"></a>

## 从受体到神经网络 / From receptors to networks

[四个研究模块 / Four mechanisms](mechanisms/README.md) · [CaMKII 专题 / CaMKII focus](mechanisms/CaMKII.md) · [五项可检验假说 / Five testable hypotheses](hypotheses/README.md)

| 假说 / Hypothesis | 如何区分不同解释？ | What would distinguish the explanations? |
|---|---|---|
| H01 · GABA-A | 控制受体组成与数量后，相同占有率下的电流增强是否仍减弱？ | Does potentiation fall at matched occupancy after controlling for receptor composition and number? |
| H02 · E/I | 同一回路中，兴奋性传递增强能否抵消抑制？ | Can increased excitation offset inhibition within the same circuit? |
| H03 · NMDA | 耐受形成后，维持它是否仍需要 NMDA 信号？ | Does established tolerance still depend on NMDA signaling? |
| **H04 · CaMKII** | 当局部催化活性恢复基线，突触与药效改变能否持续？ | Do synaptic and drug responses remain altered after local catalytic activity normalizes? |
| H05 · 时间尺度 / Timescales | 多个时间常数能否更准确地预测独立随访数据？ | Do several time constants improve prediction on independent follow-up data? |

<details>
<summary><strong>V 0.6.0 · Thr286 自磷酸化与 PP1 / Autophosphorylation and PP1</strong></summary>

![Thr286 双稳态和复位 / Thr286 bistability and reset](analysis/thr286.png)

**双稳态与缓慢衰减如何区分？** 默认基线输入 q = 0.02 时，低、高稳定点分别为 0.00439 和 0.72874，中间的不稳定点为 0.21287。输入为零时，仅剩零平衡点。10,989 组参数中有 3,554 组出现两个稳定点，计数取决于所选网格。

**How can we distinguish bistability from slow decay?** At baseline q = 0.02, two stable fractions (0.00439 and 0.72874) flank an unstable one (0.21287). Only zero remains at zero input. Two stable states appeared at 3,554 of 10,989 grid points. The count depends on the grid.

单稳态慢衰减对照在时刻 20 仍为 0.70114，到时刻 2,000 降至 0.00239。短期内看似稳定的曲线需要结合平衡点分析判断。

The slow, single-attractor control stayed at 0.70114 at time 20 but reached 0.00239 by time 2,000. Equilibrium analysis helps interpret an apparently persistent trace.

[方程与阈值 / Equations and thresholds](analysis/Thr286.md) · [Python](analysis/thr286.py) · [结果 / JSON](analysis/thr286.json) · [测试 / Tests](analysis/test_thr286.py)

</details>

<details>
<summary><strong>V 0.5.0 · 钙脉冲、增益、恢复曲线与频谱 / Calcium pulses, gain, recovery and spectra</strong></summary>

![等面积输入的响应 / Responses to equal-area inputs](analysis/camkii.svg)

**钙脉冲**　两组各有四个脉冲，总面积相同，末次脉冲同时结束。分散与集中两组的抽象活性 A(8) 分别为 0.4785 和 0.6264。即使模型没有显式的自磷酸化，脉冲间隔也会影响结果。

**Calcium pulses**　Two four-pulse trains with equal area and identical end times produced active fractions A(8) of 0.4785 and 0.6264. Pulse timing matters even without explicit autophosphorylation.

[CaMKII 模型 / Model](analysis/camkii.py) · [敏感性 / Sensitivity](analysis/sensitivity.csv) · [测试 / Tests](analysis/test_camkii.py)

![增益、指数拟合和 Welch 频谱 / Gain, decay fitting and Welch spectra](analysis/overview.svg)

| 分析 / Analysis | 观察 / Observation |
|---|---|
| 增益 / Gain | 兴奋增强和抑制增益下降能在一个输入点产生相同输出。Higher excitation and reduced inhibitory gain can give the same response at one input. |
| 拟合 / Fit | 双指数生成数据的留出 RMSE 为单指数 0.04006、双指数 0.00707。该设计用于验证代码。On synthetic two-component data, held-out RMSE was 0.04006 for one exponential and 0.00707 for two. This checks the implementation. |
| 频谱 / PSD | Welch 方法检出合成信号中预设的 10 Hz 和 20 Hz 分量。Welch estimation recovers the 10 Hz and 20 Hz components of the synthetic signal. |

[数学说明 / Mathematics](analysis/README.md) · [Python](analysis/demo.py) · [拟合结果 / Metrics](analysis/metrics.json) · [测试 / Tests](analysis/test_demo.py)

</details>

<a name="run"></a>

## 本地复现 / Reproduce the simulations

使用 Python 3.12，在仓库根目录运行。建议在独立虚拟环境中安装[指定版本的 NumPy、SciPy 和 Matplotlib](requirements.txt)。

Use Python 3.12 from the repository root. Install the [pinned NumPy, SciPy and Matplotlib versions](requirements.txt) in a virtual environment.

~~~sh
git clone https://github.com/itouseiseijin/bzd-tolerance-evidence.git
cd bzd-tolerance-evidence
python -m pip install -r requirements.txt
python -m unittest discover -s analysis -v
python analysis/glun2b.py
~~~

先打开 `results/glun2b.png` 查看四联图，再用 `results/glun2b_memory.csv` 核对每个时点的分布距离。再次运行会覆盖同名文件。用 `--out` 指定其他目录。缺少支持的中文字体时，图表使用英文。

Open `results/glun2b.png` for the four panels and `results/glun2b_memory.csv` for distances at each time point. Reruns overwrite matching files. Pass `--out` to choose another directory. Plots fall back to English when a supported Chinese font is unavailable.

<details>
<summary><strong>复现早期模型或只查看云端结果 / Earlier models and cloud results</strong></summary>

~~~sh
python analysis/thr286.py
python analysis/camkii.py
python analysis/demo.py --seed 42
~~~

[Python models](https://github.com/itouseiseijin/bzd-tolerance-evidence/actions/workflows/models.yml) 在推送、合并请求或手动触发时运行测试与四个脚本。打开成功运行的记录，在 Artifacts 下载 `synthetic-results`。V 0.6.1 包含 23 项测试。

The workflow runs the tests and all four scripts on pushes, pull requests or manual dispatch. Download `synthetic-results` under Artifacts on a successful run. V 0.6.1 includes 23 tests.

</details>

<a name="history"></a>

## 版本沿革 / Version history

每个版本号链接到当次提交。完整记录见 [CHANGELOG](CHANGELOG.md)。Each version links to its commit. See the [changelog](CHANGELOG.md) for details.

| 版本 / Version | 中文 | English |
|---|---|---|
| [**V 0.6.1**](https://github.com/itouseiseijin/bzd-tolerance-evidence/commit/14089fdef55e9045f648e1cc63d1fa2139e971b4) | GluN2B 结合、蛋白质周转、分子随机性、历史可区分度，E14 | GluN2B binding, turnover, molecular noise and history separation, E14 |
| [V 0.6.0](https://github.com/itouseiseijin/bzd-tolerance-evidence/commit/d59d14da0d9fdcbff6a3e2857dc56a18cc3ec741) | Thr286–PP1 双稳态、脉冲阈值与慢衰减对照，E13 | Thr286–PP1 bistability, switching thresholds and slow decay, E13 |
| [V 0.5.0](https://github.com/itouseiseijin/bzd-tolerance-evidence/commit/4203a071b0322fbdee59e105f64c4005fb7ff366) | 四个研究模块、五项假说、Python 模拟与测试，E10–E12 | Four mechanisms, five hypotheses and tested Python models, E10–E12 |
| [V 0.4.0](https://github.com/itouseiseijin/bzd-tolerance-evidence/commit/af56c96834b208de268650732403bbf03e76fe2c) | 大鼠结合亲和力、神经元敏感性与抗惊厥反应，E08–E09 | Binding affinity, neuronal sensitivity and seizure protection in rats, E08–E09 |
| [V 0.3.0](https://github.com/itouseiseijin/bzd-tolerance-evidence/commit/8e1052b75f0e33ea2f466c81f1f936cf0a0c3c44) | 41 条 PubMed 记录逐篇筛选与临床结局辨析，E07 | Screening of 41 records and clinical endpoint distinctions, E07 |
| [V 0.2.0](https://github.com/itouseiseijin/bzd-tolerance-evidence/commit/8279a8bc591ba9677973fc977071747351a30ef3) | DXM 与 NMDA 拮抗剂，区分形成、表现和持续逆转，E05–E06 | DXM and NMDA antagonists across stages of tolerance, E05–E06 |
| [V 0.1.0](https://github.com/itouseiseijin/bzd-tolerance-evidence/commit/72e1b0e7b086f25f756eab49ea2ac04af1783dab) | 氟马西尼、安全指南、失眠干预、耐受机制与月度检索，E01–E04 | Flumazenil, safety guidance, insomnia care, mechanisms and monthly search, E01–E04 |

<a name="contribute"></a>

## 检索与维护 / Screening and contributions

[文献检索 / Literature watch](https://github.com/itouseiseijin/bzd-tolerance-evidence/actions/workflows/watch.yml) 每月 1 日 UTC 03:17 回查 PubMed 最近 62 天的入库记录。重叠月份按 PMID 去重，人工核对原文和结局后再更新结论。检索摘要最多列出 100 条，完整结果见摘要内的检索链接。

On the first of each month at 03:17 UTC, the workflow searches 62 days of PubMed entry dates. Reviewers deduplicate overlapping results by PMID and check sources and endpoints before revising conclusions. The summary lists up to 100 records and links to the full search.

~~~sh
# Node.js 22+
node scripts/check.mjs
node scripts/watch.mjs
~~~

- [提交文献或勘误 / Submit evidence or a correction](https://github.com/itouseiseijin/bzd-tolerance-evidence/issues/new?template=evidence.md)　请附 PMID、DOI 或公开链接，勿上传个人医疗资料。Include a public reference and omit personal medical details.
- [贡献指南 / Contributing](CONTRIBUTING.md)　同步修改中英文、保留编号、注明局限与利益冲突。Update both languages, preserve IDs and disclose limitations and conflicts.
- [检索方法 / Methods](METHODS.md) · [检索脚本 / Search query](scripts/watch.mjs) · [校验脚本 / Checks](scripts/check.mjs) · [PR 模板 / Pull request template](.github/pull_request_template.md)

本项目是持续更新的文献选编，未经独立临床审稿。原创内容采用 [MIT 许可](LICENSE)，第三方文献保留原权利。

This selective, living evidence collection has not undergone independent clinical review. The [MIT license](LICENSE) covers original contributions. Third-party publications retain their own rights.
