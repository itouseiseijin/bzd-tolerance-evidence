# 可检验假说 / Testable hypotheses

各条均为待检验预测。预先指定脑区、暴露、药效终点和时间窗。All entries are proposals. Prespecify region, exposure, endpoint and observation window.

| ID | 预测 / Prediction | 哪些结果会削弱假说？ / What would weaken it? |
|---|---|---|
| H01 | 变构解耦使相同占有率下的电流增强变弱。Uncoupling reduces current potentiation at matched occupancy. | 控制受体组成与表面数量后，增强比例保持稳定。Stable potentiation after controlling for composition and surface number. |
| H02 | 兴奋性突触传递增强有助于抵消抑制。Increased excitation offsets inhibition. | 在同一回路和效应下耐受稳定出现，却无可检测的兴奋性改变。Reproducible tolerance with preserved excitation in the matched circuit. |
| H03 | 既有耐受仍依赖 NMDA 信号。Established tolerance still requires NMDA signaling. | 已确认靶点效应，却只影响形成过程，后期没有持续改变。Verified target engagement affects acquisition alone, with no persistent late effect. |
| **H04** | [CaMKII](../mechanisms/CaMKII.md) 局部催化活动维持突触改变。Local CaMKII catalysis maintains synaptic change. | 催化活动恢复基线后，突触及药效改变仍持续。Synaptic and drug responses remain altered after activity normalizes. |
| H05 | 多时间尺度比单一衰减更能预测后续观测。Multiple timescales improve later prediction. | 独立序列上双指数无稳定优势，或参数无法辨识。No reproducible held-out advantage or poorly identified parameters. |

### H04 · Thr286 的可证伪预测 / Testable Thr286 prediction

[模型与对照 / Model and controls](../analysis/Thr286.md) · 只在限定参数区间内，输入恢复为相同的非零基线后，长短脉冲才可能产生可区分的持续状态。如果延长观察后两种历史收敛到同一状态，应优先考虑缓慢衰减。需分别测量磷酸化、激酶活性和药效。

The model predicts distinct persistent states after short and long pulses only within a parameter window at matched nonzero input. Convergence during longer follow-up favors slow decay. Measure phosphorylation, catalytic activity and drug response separately.

### H04 · 结合保护与信息保持 / Protection and retention

[耦合模型 / Coupled model](../analysis/GluN2B.md) · 若结合保护同时提高短、长脉冲后的磷酸化水平，刺激历史的可区分度可以下降。需要在相同读取时间和分子数下比较两种分布。若分布可区分度随保护程度稳定上升，则需重新评估本模型的假设和参数。

If binding protection elevates both post-pulse responses, history separation can fall. Compare distributions at matched times and counts. A consistent increase in separation with protection would warrant reassessing the assumed mechanism and parameter range.

阴性结果需有足够精度与观察时间。不同物种、戒断阶段和药效不合并。A null result needs adequate precision and follow-up. Keep species, withdrawal states and effects separate.

[研究框架 / Framework](../mechanisms/README.md) · [计算分析 / Computation](../analysis/README.md)
