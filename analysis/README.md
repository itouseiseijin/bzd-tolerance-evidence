# Python 与数学分析 / Python and mathematical analysis

在仓库根目录使用 Python 3.12。建议使用独立环境。Run from the repository root in a Python 3.12 virtual environment.

~~~sh
python -m pip install -r requirements.txt
python analysis/camkii.py
python analysis/demo.py --seed 42
python analysis/thr286.py
python analysis/glun2b.py
python -m unittest discover -s analysis -v
~~~

输出写入 results/，可用 --out 指定其他目录。脚本会替换同名结果。模拟使用无量纲参数，频谱示例使用合成波形。没有患者数据、剂量转换或人体恢复时间预测。

Files under results/ are overwritten on rerun. Pass --out to use a different directory. All signals are synthetic. No patient data, dose conversion or clinical recovery estimates are involved.

## V 0.6.1 · GluN2B 结合与周转 / GluN2B binding and turnover

[报告 / Report](GluN2B.md) · [代码 / Code](glun2b.py) · [参数 / Configuration](glun2b_config.json) · [测试 / Tests](test_glun2b.py)

在上一版自磷酸化模型上，比较连续浓度与有限分子数，直接求解概率分布。The extension compares deterministic concentrations with full finite-state probability distributions.

## Thr286 · 双稳态检验 / Bistability test

运行 / Run **python analysis/thr286.py**. [双语报告 / Report](Thr286.md) · [模型 / Model](thr286.py) · [测试 / Tests](test_thr286.py)

复用原有脉冲，增加显式磷酸化状态、分支求解、刺激历史对照和慢衰减检验。The extension reuses the earlier pulses and adds a phosphorylation state, equilibrium analysis, matched input histories and a slow-decay control.

## 1 · CaMKII

[方程、来源和预测 / Equations, sources and predictions](../mechanisms/CaMKII.md) · [代码 / Code](camkii.py)

令 $r=k_{on}h(c)+k_{off}$，$A_{*}=k_{on}h(c)/r$。每一步使用 $A_{j+1}=A_{*}+(A_j-A_{*})\exp(-r\Delta t)$。改变衰减速率，记录相同时间点的活性比例。

The update above is exact within each constant pulse segment. Compare three decay rates at matched times in sensitivity.csv. The full traces are in camkii.csv.

## 2–4 · 增益、拟合与频谱 / Gain, fitting and spectra

![合成信号 / Synthetic signals](overview.svg)

**A · 参数辨识 / Identifiability**　$R=\tanh(E-I-gu)$。令 $(E,I,g)$ 分别为 $(1,0.5,0.6)$ 和 $(1.4,0.5,1)$。当 $u=1$ 时输出相同。多输入可区分斜率，但仅凭输出仍只能辨识 $E-I$，无法单独估计二者。

Both scenarios agree at input 1. Multiple inputs reveal different gains, while excitation and inhibition enter only through their difference. See response.csv.

**B · 时间常数 / Timescales**　$y=w e^{-t/\tau_1}+(1-w)e^{-t/\tau_2}+\epsilon$。生成参数为 3、20 和 0.55，噪声标准差 0.009。用前 36 点拟合，后 25 点评估。以单指数作基线，对双指数使用三组初值，时间常数限制在 0.1–100，权重限制在 0–1。按时间常数由小到大输出。

The generator uses two exponentials with Gaussian noise. Bounded least squares fits the first 36 points and reserves the last 25 for testing. The scale at zero is fixed to one. The two-component fit uses three starts and reports the shorter time constant first.

| 模型 / Model | 估计参数 / Estimates | 留出误差 / Test RMSE |
|---|---|---:|
| 单指数 / Single | 8.756 | 0.04006 |
| 双指数 / Double | 2.958, 20.381, 0.553 | 0.00707 |

合成器预设了双指数，结果只能验证代码。两个时间常数相近或权重接近边界时难以分辨。The generator favors the two-component model by construction. Similar timescales or near-zero component weights make separation unreliable. See decay.csv and [metrics.json](metrics.json).

**C · 频谱 / Spectrum**　128 Hz 采样 16 秒，合成 10 和 20 Hz 正弦波及白噪声。Welch 方法使用 2 秒 Hann 窗、50% 重叠和常数去趋势，频率间隔为 0.5 Hz。wave.csv 保存时域信号，spectrum.csv 保存功率谱密度。

The 16-second synthetic signal combines 10 and 20 Hz tones with noise at a 128 Hz sampling rate. Welch estimation uses two-second Hann windows with half overlap and constant detrending. Bin spacing is 0.5 Hz. These peaks validate the computation. They cannot diagnose tolerance or measure CaMKII.

[源码 / Source](demo.py) · [人体脑电研究 / Human EEG evidence](../EVIDENCE.md#e12)
