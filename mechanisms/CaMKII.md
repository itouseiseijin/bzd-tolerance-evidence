# CaMKII 信号如何维持耐受？ / Does CaMKII signaling maintain tolerance?

**核心问题 / Central question**　耐受形成后，CaMKII 的催化活性或突触定位能否预测同一药效的持续减弱？现有证据没有证明这种依赖关系。

After tolerance develops, does catalytic activity or synaptic localization of CaMKII predict a persistent loss of the same drug effect? This dependence remains unproven.

## V 0.6.1 · 复合物与周转 / Complex formation and turnover

[耦合模型 / Coupled model](../analysis/GluN2B.md) · [证据 / Evidence](../EVIDENCE.md#e14)

把磷酸化比例、结合比例和刺激历史的可区分度分别报告。结合保护使模型高稳态能承受更快的周转，也可能使短脉冲后的系统同样趋向高磷酸化。仅追踪平均活性可能遗漏这种差异。

Track phosphorylation, bound fraction and history separation independently. Binding protection lets the modeled high state survive faster turnover but can also drive the short-pulse response high. Mean activity alone can miss this distinction.

## 三组实验，三个问题 / Three distinct experiments

| 来源 / Source | 实际观察 / Observation | 推断边界 / Limit |
|---|---|---|
| [地西泮耐受小鼠，图 5 / Diazepam-tolerant mice, Fig. 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10578451/) | 皮层靶向质谱检测到 CaMKII α、β、δ 亚型肽段丰度为对照的 1.43–1.60 倍。另一种蛋白组学方法也观察到升高。Targeted cortical proteomics found peptide abundance ratios of 1.43–1.60 across α, β and δ. A second proteomic method agreed on direction. | 丰度变化不能量化催化速率。Abundance cannot quantify catalytic rate. |
| [氟西泮戒断大鼠 / Flurazepam withdrawal in rats](https://pubmed.ncbi.nlm.nih.gov/22830051/) | 戒断两天后海马 CA1 突触后致密区 CaMKIIα 总量下降，Thr286 自磷酸化形式未见相应下降。After two days of withdrawal, total CaMKIIα fell in CA1 postsynaptic densities without a corresponding fall in the Thr286-autophosphorylated form. | 脑区、组分、药物与阶段均不同，不能拼成同一时间序列。Different regions, fractions, agents and stages preclude a shared time course. |
| [体外钙脉冲 / In vitro calcium pulses](https://pubmed.ncbi.nlm.nih.gov/9422695/) | CaMKII 的响应取决于钙振荡的频率和脉冲特性。CaMKII responses depend on oscillation frequency and pulse characteristics. | 提供建模动机，未测苯二氮卓耐受。Motivates modeling without measuring benzodiazepine tolerance. |

## 测量顺序 / Measurement plan

1. **输入 / Input**　记录胞内钙信号的峰值、宽度、间隔与积分。区分 NMDA 受体相关钙流和其他来源。Record intracellular calcium peaks, widths, intervals and area. Separate NMDAR-associated influx from other sources.
2. **状态 / State**　分开提取总 CaMKIIα、pThr286、二者比值和直接活性测量。总量下降时比值可被动上升。Extract total CaMKIIα, pThr286, their ratio and direct activity separately. A falling denominator alone can raise the ratio.
3. **定位与输出 / Localization and output**　区分全组织与突触后致密区，记录 GluN2B 结合、GluA1 Ser831 磷酸化和 AMPA 电流。保留非催化支架作用及其他激酶的解释。Separate tissue from postsynaptic density. Track GluN2B association, GluA1 Ser831 phosphorylation and AMPA currents. Consider scaffolding and other kinases.
4. **功能终点 / Functional endpoint**　控制暴露和急性作用后，分别评价镇静、运动及抗惊厥反应。分析是否先出现信号改变、后出现持续的药效改变。Compare sedation, motor and seizure outcomes separately at matched exposure after acute effects subside. Check temporal ordering.

**关键反例 / Critical counterexample**　如果干预在耐受建立后确实改变了局部激酶活性，却未改变既有耐受或其持续时间，将削弱“持续催化活性必需”的假说。还需核对观察窗口、统计精度和代偿通路。

Verified changes in local kinase activity after tolerance has developed, with no detectable change in tolerance or its duration, would weaken the catalytic-maintenance hypothesis. Check observation windows, precision and compensatory pathways.

## Thr286 自磷酸化 / Thr286 autophosphorylation

[模拟报告与方程 / Report and equations](../analysis/Thr286.md) · [证据 / Evidence](../EVIDENCE.md#e13)

CaM 结合使底物亚基的 Thr286 可被相邻有活性的亚基磷酸化。磷酸化供体具有一定自主活性，但新底物仍需 CaM。模型将这种反馈与 PP1 型去磷酸化结合，比较相同输入、不同历史下的稳定状态。

CaM binding exposes substrate Thr286 for phosphorylation by an active neighbor. A phosphorylated donor can retain activity while the next substrate still requires CaM. We combine this feedback with PP1-like removal to compare stable states after different histories.

![磷酸化保持、复位和稳定点 / Retention, reset and equilibria](../analysis/thr286.png)

**模型边界 / Distinction**　下方旧模型的 A 代表抽象活性，新模型的 p 代表磷酸化比例。两者量纲均为一，但不能相互替代。The original model below tracks an abstract activity A. The extension tracks phosphorylation fraction p. These quantities are not interchangeable.

## Python 实验 / Python experiment

![等面积钙脉冲及模型响应 / Equal-area pulses and model response](../analysis/camkii.svg)

$$
h(c)=\frac{c^n}{1+c^n},\qquad
\frac{dA}{dt}=k_{\rm on}h(c)(1-A)-k_{\rm off}A
$$

归一化钙输入为 $c$，$A$ 是抽象活性比例。设 $A(0)=0$、$n=3$、$k_{\rm on}=2$、$k_{\rm off}=0.4$。两组均有四个宽 0.5、高 1 的脉冲，在模型时间 8 同时结束。起点间隔分别为 2.2 和 0.75。每个常值区间使用解析更新。

Here $c$ is normalized calcium input and $A$ is a hypothetical active fraction. Both trains contain four unit-height pulses of width 0.5 ending at model time 8, with onset intervals of 2.2 and 0.75. The solver uses the exact update for each constant segment.

| 输入 / Input | 面积 / Area | A(8) | A(12) |
|---|---:|---:|---:|
| 分散 / Spaced | 2 | 0.4785 | 0.0966 |
| 集中 / Clustered | 2 | 0.6264 | 0.1265 |

**解释 / Interpretation**　较近的脉冲之间衰减较少。输入消失后，两条曲线均按相同比率指数下降。这个简单模型就能产生间隔效应，所以仅凭这种差异无法证明自磷酸化、双稳态或长期分子记忆。没有用动物肽段倍数拟合任何参数。

Less decay occurs between closely spaced pulses. Both trajectories decay at the same fractional rate after input ends. Timing sensitivity alone therefore cannot establish autophosphorylation, bistability or long-term memory. No parameter was fitted to peptide abundance. This model has no explicit CaM binding, subunits, synaptic trafficking or clinical timescale.

[运行方法 / Run](../analysis/README.md) · [源码 / Code](../analysis/camkii.py) · [衰减参数敏感性 / Sensitivity](../analysis/sensitivity.csv) · [假说 / Hypotheses](../hypotheses/README.md)
