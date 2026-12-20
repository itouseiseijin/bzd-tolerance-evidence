# GluN2B 结合、蛋白质周转与分子记忆
# GluN2B binding, turnover and molecular memory

**V 0.6.1** · [代码 / Python](glun2b.py) · [参数 / Parameters](glun2b_config.json) · [测试 / Tests](test_glun2b.py) · [上版 / Previous model](Thr286.md) · [文献 / Evidence](../EVIDENCE.md#e14)

**结论**　在指定参数下，加入复合物与周转后，确定性模型仍有两个吸引子。有限分子模型能暂时区分两段刺激历史，长期只有一个平稳分布。两段历史最终都可以表现为高磷酸化。因此，观察到高磷酸化本身不足以确认模型保留了历史信息。

**Finding**　With the chosen parameters, two deterministic attractors survive binding and replacement. Finite populations retain a transient record of stimulus history but approach one stationary distribution. High phosphorylation can follow either history. Its persistence alone provides insufficient evidence of information storage.

![A 周转与稳态 B 两段历史 C 可区分度 D 结合保护 / A Turnover, B Histories, C Separation, D Protection](glun2b.png)

所有数值均来自无量纲模型。未拟合动物或人体数据，未模拟用药、戒断或临床耐受逆转。All values are dimensionless simulations. No animal or human data were fitted. Drug administration, withdrawal and clinical reversal are outside the model.

## A · 确定性双稳态 / Deterministic bistability

基线输入固定为 0.02。下表列出磷酸化比例 $p$。深色分支稳定，浅色分支不稳定。黑点标出高稳态与鞍点合并的位置。虚线对应周转率 0.10。

The input is fixed at 0.02. Entries are phosphorylated fractions $p$. Dark branches are stable and pale branches unstable. Dots mark collision of the high state with the saddle. The dotted line denotes turnover 0.10.

| 条件 / Condition | 周转 / Turnover | 低态 / Low | 鞍点 / Saddle | 高态 / High |
|---|---:|---:|---:|---:|
| V 0.6.0 极限 / Original limit | 0 | 0.00439 | 0.21287 | 0.72874 |
| 仅结合保护 / Binding protection alone | 0 | 0.00737 | 0.06534 | 0.83161 |
| 仅周转 / Turnover alone | 0.10 | 0.00433 | 0.26643 | 0.59019 |
| **耦合 / Coupled** | **0.10** | **0.00703** | **0.07905** | **0.73317** |
| 耦合与快速周转 / Faster turnover | 0.45 | 0.00616 | — | — |

默认耦合条件下，低态、鞍点和高态的结合比例 $b$ 分别为 0.00257、0.04489、0.30506。二维系统的分界是鞍点的稳定流形，不能把 0.07905 当作任意结合比例下的通用切换阈值。

The corresponding bound fractions $b$ are 0.00257, 0.04489 and 0.30506. The basin boundary is the stable manifold of the saddle in two dimensions. A value of 0.07905 alone cannot classify an arbitrary initial state.

保持其他参数固定，模型失去高稳态的周转率从无结合时的 **0.17037** 移到有保护时的 **0.43535**。这只说明所设保护项扩大了该扫描中的双稳态范围。把结合态去磷酸化速率恢复到未结合水平，结果回到仅周转对照。

Holding other parameters fixed, the high branch ends at **0.17037** without binding and **0.43535** with protection. The assumed shielding widens this particular window. Setting bound and free removal rates equal recovers the turnover-only dynamics for $p$.

[平衡点与特征值 / Equilibria](glun2b_roots.csv) · [扫描 / Scan](glun2b_scan.csv) · [折叠点 / Folds](glun2b_folds.csv) · [确定性轨迹 / ODE](glun2b_ode.csv)

## B–C · 高磷酸化能否保留历史？ / Does high phosphorylation preserve history?

固定初始状态 $p=b=0$。两组从同一时刻开始，在基线上等待，最后分别接受宽度为 0.02 或 0.20、输入为 0.15 的脉冲。脉冲同时在模型时间 2.2 结束，此后输入均为 0.02。下表时间从脉冲末算起。两组时长与总输入量都不同，这项比较无法单独识别时间编码。

Both histories start at $p=b=0$ and wait at baseline until a short (0.02) or long (0.20) input of 0.15. Both pulses end at model time 2.2. Post-pulse input is 0.02. Reported times start at pulse offset. Duration and integrated input both change, so this comparison cannot isolate timing alone.

**指标 / Metric**　$P_s(i,t)$ 和 $P_l(i,t)$ 是两种历史下磷酸化亚基数的概率分布。总变差距离 TV 为 0 时分布相同，为 1 时完全分离。等先验下单次计数最优分类准确率为 $(1+\mathrm{TV})/2$。图中百分数表示 TV。

$$
\mathrm{TV}(t)=\frac12\sum_i \left| P_s(i,t)-P_l(i,t)\right|
$$

TV compares the distributions of phosphorylated counts after the two pulses. Zero means identical distributions and one means disjoint supports. With equal priors, optimal classification accuracy from one count is $(1+\mathrm{TV})/2$. Plot percentages are TV distances.

| 有效亚基数 / Effective units N | TV(0) | TV(20) | TV(100) | TV(200) |
|---:|---:|---:|---:|---:|
| 10 | 0.71981 | 0.07998 | 0.0000157 | 3.67 × 10⁻¹⁰ |
| 20 | 0.85852 | 0.14761 | 0.000117 | 1.57 × 10⁻⁸ |
| 40 | 0.95924 | 0.26588 | 0.001338 | 1.79 × 10⁻⁶ |
| 80 | 0.99608 | 0.47945 | 0.029190 | 0.000883 |

**N = 40**　短脉冲与长脉冲后的平均磷酸化比例在时刻 20 为 54.51% 和 71.95%，到时刻 200 均约 72.02%。此时分类几乎只能猜测。平稳分布在计数 0 和 30 各有一个局部峰，但计数为 0 的概率仅约 0.0057%。两个峰不意味着有两个独立的长期分布。

**N = 40**　Mean phosphorylation after short and long pulses is 54.51% and 71.95% at time 20. Both approach 72.02% by time 200, where history classification is near chance. The stationary marginal has local peaks at counts 0 and 30, yet count 0 carries only about 0.0057% probability. Two peaks can coexist in one stationary distribution.

[时序、均值与 TV / Time series](glun2b_memory.csv) · [平稳均值 / Stationary means](glun2b_stationary.csv) · [概率质量 / Stationary probabilities](glun2b_distribution.csv)

## D · 哪种保护更有利？ / Which protection retains more information?

固定 N = 40，周转率 0.10，在脉冲后 20 个单位读取。$r$ 越小，结合后去磷酸化越慢。At N = 40 and turnover 0.10, read at time 20. Smaller $r$ means slower removal of bound phosphate.

| 剩余去磷酸化系数 / Residual factor | 短脉冲均值 / Short | 长脉冲均值 / Long | TV |
|---:|---:|---:|---:|
| 0.25 | 0.5451 | 0.7195 | 0.2659 |
| 0.50 | 0.2722 | 0.6592 | 0.5915 |
| 0.75 | 0.1163 | 0.5349 | **0.6871** |
| 1.00 | 0.0490 | 0.3331 | 0.5187 |

最强保护提高了短脉冲后的磷酸化水平，缩小了两组的差距。在这四个条件和这个读取时点，0.75 的可区分度最高。未估计普遍最优值。

Strong protection raises the short-pulse response, reducing contrast. The largest TV among these four conditions at this time occurs at 0.75. No universal optimum was estimated.

## 数学模型 / Mathematical model

$U$ 为未磷酸化亚基，$P$ 为游离磷酸化亚基，$B$ 为与 GluN2B 结合的磷酸化亚基。归一化后 $U=1-p$、$P=p-b$、$B=b$。只追踪磷酸化结合池，假定结合态失去磷酸后立即释放。真实的结合可以由 Ca²⁺/CaM 启动。本简化将其他结合态、催化与支架功能留作未建模因素。

$U$ denotes unphosphorylated units, $P$ free phosphorylated units and $B$ phosphorylated GluN2B complexes. Fractions are $1-p$, $p-b$ and $b$. Only the phosphorylated bound pool is explicit. Bound dephosphorylation immediately releases the site. Real binding can be initiated by Ca²⁺/CaM. Other bound states and independent catalytic or scaffolding effects are omitted.

$$
g=kq(1-p)[q+\alpha(1-q)p],\qquad d(p)=\frac{V}{K+p}
$$

$$
\dot p=g-d(p)[p-(1-r)b]-\mu p
$$

$$
\dot b=k_{\rm on}(p-b)(L-b)-[k_{\rm off}+r d(p)+\mu]b
$$

- $q$ 为有效 CaM 输入。沿用 [Thr286 基线模型](Thr286.md) 的 $k=100,\ \alpha=0.6,\ V=0.25,\ K=0.02$。Effective CaM input and phosphorylation parameters follow the earlier model.
- $L=0.4$ 为每亚基可用的结合位点数，$k_{\rm on}=4,\ k_{\rm off}=0.35,\ r=0.25$。Binding sites per unit, association, dissociation and residual loss are illustrative assumptions.
- $\mu=0.10$ 表示每个单位独立更新，磷酸化单位被未磷酸化单位替换，总数恒定。未模拟整环更新、GluN2B 自身周转或空间扩散。Independent replacement resets a unit while holding total count constant. Holoenzyme-wide turnover, receptor turnover and diffusion are omitted.

**求解 / Solution**　用 $\dot b=0$ 的物理解消去 $b$，在 4,000 个区间上夹取变号根，计算二维雅可比特征值。以 0.005 为步长扫描周转率 0–0.5，联立两条稳态方程与雅可比行列式为零的条件精化折叠点。切点可能被变号搜索漏掉，另以加密网格及折叠点两侧检验核对。时序用 LSODA 分段积分。

We eliminate $b$ on its physical nullcline, bracket sign changes on 4,000 intervals and evaluate the two-dimensional Jacobian. A turnover scan from 0 to 0.5 in steps of 0.005 seeds fold calculations using both steady-state equations and the zero determinant condition. Sign changes can miss tangent roots. Tests use a finer grid and points on both sides of each fold. LSODA integrates the pulse segments.

### 有限分子模型 / Finite-population model

计数 $(i,j)=(Np,Nb)$，满足 $0\le j\le\min(i,NL)$ 和 $i\le N$。每项通量乘以 N 得到事件率，零速率事件省略。N 是抽象亚基单位数，不能解释为已测得的全酶数量。下表与源码中的跳变顺序一致。

Counts $(i,j)$ track total phosphorylated units and the bound subset. Multiply each flux below by N for its event rate. N is an effective number of units, not a measured holoenzyme count. Zero-rate events are omitted.

| 事件 / Event | Δ(i,j) | 通量 / Flux |
|---|---|---|
| 磷酸化 / Phosphorylation | (+1,0) | $g$ |
| 游离去磷酸化 / Free loss | (−1,0) | $d(p)(p-b)$ |
| 结合态去磷酸化 / Bound loss | (−1,−1) | $r d(p)b$ |
| 结合 / Binding | (0,+1) | $k_{\rm on}(p-b)(L-b)$ |
| 解离 / Dissociation | (0,−1) | $k_{\rm off}b$ |
| 游离更新 / Free replacement | (−1,0) | $\mu(p-b)$ |
| 结合态更新 / Bound replacement | (−1,−1) | $\mu b$ |

直接求解连续时间马尔可夫链的概率分布。生成矩阵 $G$ 的每列和为零，每个常输入区间按 $\pi(t)=\exp(Gt)\pi(0)$ 数值推进。无蒙特卡洛抽样误差，仍有数值误差与模型不确定性。平稳分布由 $G\pi=0$ 与概率归一化联立求得。对这里的有限 N 和非零基线，所有可达状态相互连通，因此只有一个平稳分布。零输入会改变连通性。

A continuous-time Markov chain propagates the entire probability distribution with a sparse matrix exponential. This avoids Monte Carlo sampling error. Numerical error and model uncertainty remain. The stationary solve imposes zero net flux and unit mass. For the finite systems studied at positive baseline, states communicate, implying one stationary distribution. This argument changes at zero drive.

## 复现和维护 / Reproduction and maintenance

在仓库根目录运行 / Run at the repository root using Python 3.12

~~~sh
python -m pip install -r requirements.txt
python analysis/glun2b.py --out results
python -m unittest discover -s analysis -v
~~~

默认输出目录为 results/。仓库内保留 V 0.6.1 的 CSV、JSON 和双语图。缺少中文字体时重新生成英文图。更改参数后请核对根、单位、两种分布及图注，再决定是否更新存档。

The default output directory is results/. The committed CSV, JSON and bilingual plot preserve this version. Regeneration falls back to English without a supported CJK font. Check equilibria, units, both distributions and captions before replacing the archived results.

[返回项目 / Home](../README.md) · [CaMKII](../mechanisms/CaMKII.md)
