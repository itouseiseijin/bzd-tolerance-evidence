# 苯二氮卓类药物耐受能否逆转？
# Can benzodiazepine tolerance be reversed?

**[V 0.6.1](CHANGELOG.md)** · [GluN2B 与 Thr286 双语模拟报告 / Coupled simulation](analysis/GluN2B.md)

[中文证据与 English evidence](EVIDENCE.md) · [检索方法 / Methods](METHODS.md) · [参与维护 / Contribute](CONTRIBUTING.md) · [更新 / Changes](CHANGELOG.md)

**简答**　本项目收录的人体研究尚不能确定哪种方法能安全、可靠地恢复长期用药者对同一药物的反应，也没有给出通用的恢复时间。停药成功、戒断减轻和原来剂量重新有效，是三个不同的问题。

**Short answer**　The human studies collected here do not establish a safe, reliable way to restore response to the same drug after long-term use or a universal recovery time. Successful discontinuation, less withdrawal and restored drug response are separate outcomes.

> [!WARNING]
> 规律使用后可能出现身体依赖。突然停药或过快减量可能引起癫痫发作等严重反应。请与处方医生讨论调整，切勿自行停药再服来测试耐受。发生抽搐或严重意识混乱时立即寻求急救。[联合指南](https://pmc.ncbi.nlm.nih.gov/articles/PMC12463801/)
>
> Regular use can lead to physical dependence. Abrupt cessation or rapid reductions can cause severe withdrawal, including seizures. Discuss changes with your prescriber. Do not stop and restart to test tolerance. Seek emergency care for seizures or severe confusion. [Joint guideline](https://pmc.ncbi.nlm.nih.gov/articles/PMC12463801/)

## 高磷酸化能保留刺激历史吗？ / Can high phosphorylation retain pulse history?

加入 GluN2B 结合保护和蛋白质周转后，确定性模型在部分参数下仍有两个稳定点。有限分子数模型中，短、长脉冲后的磷酸化水平可以同时维持在高位，两种刺激历史却逐渐无法区分。这些模拟没有验证人体耐受机制。

With GluN2B protection and protein turnover, two deterministic stable states coexist under selected conditions. In finite populations, high phosphorylation can persist while short and long pulse histories become indistinguishable. These simulations do not establish human tolerance mechanisms.

[报告与方程 / Report](analysis/GluN2B.md) · [双语图 / Figure](analysis/glun2b.png) · [Python](analysis/glun2b.py) · [时序数据 / Data](analysis/glun2b_memory.csv) · [证据 / Sources](EVIDENCE.md#e14)

## Thr286 双稳态与分子记忆 / Thr286 bistability and molecular memory

[双语模拟报告 / Simulation report](analysis/Thr286.md) · [Python](analysis/thr286.py) · [数值结果 / Results](analysis/thr286.json)

相同的非零基线下，模型可保留两种磷酸化状态。改变去磷酸化条件后只剩一个稳定点，即使短期内仍观察到高磷酸化。这个模型未验证人体耐受机制。

At a fixed nonzero input the model can retain two phosphorylation states. Changing phosphatase dynamics can leave a single attractor despite a prolonged transient. The model does not establish a human tolerance mechanism.

## 神经信号机制与可逆性 / Neural signaling and reversibility

**重点 / Focus**　钙脉冲的间隔能否改变 CaMKII 响应？这种变化能否解释既有耐受的维持？模型演示第一个问题，第二个仍需实验验证。

How does calcium pulse timing affect a CaMKII-like response? Can it explain persistent tolerance? The model illustrates timing sensitivity. The biological link remains open.

[CaMKII 专题 / Focus](mechanisms/CaMKII.md) · [四个模块 / Mechanisms](mechanisms/README.md) · [五项假说 / Hypotheses](hypotheses/README.md) · [Python 与数学分析 / Analysis](analysis/README.md)

![等面积合成输入对比 / Equal-area synthetic inputs](analysis/camkii.svg)

两组输入总量相同，末次脉冲同时结束。曲线来自无量纲模拟，不能预测个人用药反应。Both inputs have equal area and end together. These dimensionless simulations cannot predict individual responses.

## 最近筛选 / Latest screening

[2026-12-20 · 41 篇逐条记录 / 41 screening decisions](SCREENING-2026-12-20.md) · 4 篇临床背景、2 篇方法学、35 篇排除。未发现直接检验持续逆转的研究。

Four clinical context papers, two methods papers and 35 exclusions. None directly tested sustained reversal.

## 从神经信号到药效 / From neural signals to drug effects

为什么 GABA 结合亲和力升高，神经元反应却减弱？先读 [E09 · 1985](EVIDENCE.md#e09)，再看 [E08 · 1988](EVIDENCE.md#e08) 如何追踪大鼠神经元敏感性与抗惊厥作用的恢复。最后对照 [E01 · 1991](EVIDENCE.md#e01) 的人体试验，比较药物、暴露时间和测量指标。两篇动物研究为单独补录，未计入上述 41 篇。

How can higher GABA binding affinity coexist with weaker neuronal responses? Start with [E09 · 1985](EVIDENCE.md#e09), then follow recovery of neuronal sensitivity and anticonvulsant action in rats in [E08 · 1988](EVIDENCE.md#e08). Compare the drugs, exposure periods and outcomes with the human trial in [E01 · 1991](EVIDENCE.md#e01). The two animal studies were added separately from the 41 records above.

## 从问题开始 / Start with a question

| 问题 / Question | 读哪条 / Start here |
| --- | --- |
| 氟马西尼能恢复药效吗？ Can flumazenil restore response? | [E01](EVIDENCE.md#e01) · [E02](EVIDENCE.md#e02) |
| 减量配合心理治疗能说明什么？ What does therapy alongside tapering achieve? | [E03](EVIDENCE.md#e03) |
| 助眠效果变弱意味着其他作用也变弱吗？ Does reduced sedation imply reduced effects across the board? | [E04](EVIDENCE.md#e04) |
| NMDA 受体拮抗剂对耐受形成、表现和持续逆转有何影响？ How do NMDA antagonists affect development, expression and sustained reversal? | [E06](EVIDENCE.md#e06) · 动物研究 / Animal studies |
| 右美沙芬（DXM）拮抗 NMDA 受体能逆转既有耐受吗？ Could NMDA blockade by DXM reverse established tolerance? | [E05](EVIDENCE.md#e05) · 机制假说 / Hypothesis |

耐受指相近暴露下某一特定效应随重复使用减弱。身体依赖可表现为减量时出现戒断症状。仅凭睡眠变差，难以区分耐受、原有失眠复发和减量后的反跳。记录症状出现时间、近期用药变化及白天功能，供就诊讨论。

Tolerance means a specific effect diminishes with repeated use at comparable exposure. Physical dependence may manifest as withdrawal on dose reduction. Poor sleep alone cannot distinguish tolerance from recurrent insomnia or rebound after a reduction. A timeline of symptoms, medication changes and daytime functioning can help a clinical review.

**范围 / Scope**　中文与英文同步维护的文献选编，未经独立临床审稿。A bilingual, selective evidence collection without independent clinical review. [MIT License](LICENSE) covers original contributions only. 第三方文献保留原权利。
