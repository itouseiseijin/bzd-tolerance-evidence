"""Synthetic signals only. Run from repository root with Python 3.12."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.signal import welch


def response(u, excitation, inhibition, gain):
    """Normalized rate with a saturating nonlinearity."""
    return np.tanh(excitation - inhibition - gain * np.asarray(u))


def residual(t, fast, slow, weight):
    return weight * np.exp(-t / fast) + (1 - weight) * np.exp(-t / slow)


def fit(t, y, components):
    """Fit a normalized decay using only observations supplied by the caller."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    if (t.ndim != 1 or t.shape != y.shape or len(t) < 5
            or not np.isfinite([t, y]).all() or t[0] < 0 or np.any(np.diff(t) <= 0)):
        raise ValueError("Need five or more finite samples with increasing times")
    if components == 1:
        starts, bounds = [[5]], ([0.1], [100])
        def predict(p, x):
            return np.exp(-x / p[0])
    elif components == 2:
        starts = [[1, 8, .4], [4, 25, .7], [8, 50, .2]]
        bounds = ([.1, .1, 0], [100, 100, 1])
        def predict(p, x):
            return residual(x, *p)
    else:
        raise ValueError("Expected one or two components")
    fits = [least_squares(lambda p: predict(p, t) - y, p0, bounds=bounds)
            for p0 in starts]
    best = min((r for r in fits if r.success), key=lambda r: r.cost)
    p = best.x
    if components == 2 and p[0] > p[1]:
        p = np.array([p[1], p[0], 1 - p[2]])
    return p, lambda x: predict(p, np.asarray(x))


def spectrum(x, fs):
    """Welch density, 2 s Hann windows, 50% overlap."""
    x = np.asarray(x, float)
    if (not isinstance(fs, int) or fs < 2 or x.ndim != 1
            or len(x) < 2 * fs or not np.isfinite(x).all()):
        raise ValueError("Need a finite 1D signal of at least two seconds")
    return welch(x, fs=fs, window="hann", nperseg=2*fs, noverlap=fs,
                 detrend="constant", scaling="density")


def run(out, seed=42):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "bzd",
                         "axes.spines.top": False, "axes.spines.right": False,
                         "font.size": 9, "axes.titleweight": "bold"})
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    rng = np.random.default_rng(seed)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
    fig.suptitle("Synthetic signals  /  Model demonstrations only", fontsize=14)
    navy, teal, amber = "#233958", "#00796b", "#bd510d"
    u = np.linspace(0, 2, 101)
    a = response(u, 1, .5, .6)
    b = response(u, 1.4, .5, 1)
    ax = axes[0]
    ax.plot(u, a, color=teal, label="Reduced gain")
    ax.plot(u, b, color=amber, label="Higher excitation")
    ax.scatter([1], [a[50]], color=navy, zorder=5)
    ax.set(title="A   Same output at one input", xlabel="Input (a.u.)", ylabel="Response")
    ax.legend(frameon=False)
    t = np.arange(61, dtype=float)
    y = residual(t, 3, 20, .55) + rng.normal(0, .009, t.size)
    split = 36
    ax = axes[1]
    ax.axvspan(split-.5, 60, color="#e6eef5")
    ax.scatter(t, y, s=7, color=navy)
    report = {"synthetic": True, "seed": seed, "holdout_start": split}
    cols = [t, y]
    for k, color in [(1, amber), (2, teal)]:
        p, predict = fit(t[:split], y[:split], k)
        fitted = predict(t)
        rmse = np.sqrt(np.mean((y[split:] - fitted[split:])**2))
        report[str(k)] = {"parameters": p.tolist(), "test_rmse": float(rmse)}
        cols.append(fitted)
        ax.plot(t, fitted, color=color, label=f"{k} exp   RMSE {rmse:.3f}")
    ax.set(title="B   Shaded test interval", xlabel="Time (arbitrary steps)", ylabel="Residual adaptation")
    ax.legend(frameon=False)
    fs = 128
    seconds = np.arange(16 * fs) / fs
    x = (np.sin(2*np.pi*10*seconds) + .6*np.sin(2*np.pi*20*seconds)
         + rng.normal(0, .15, seconds.size))
    f, psd = spectrum(x, fs)
    ax = axes[2]
    ax.semilogy(f, psd, color=navy)
    ax.set(title="C   Known frequency components", xlabel="Frequency (Hz)",
           ylabel="PSD (a.u.²/Hz)", xlim=(0, 35))
    for hz in (10, 20):
        ax.axvline(hz, color=teal, ls=":", alpha=.8)
    for ax in axes:
        ax.grid(axis="y", alpha=.15)
    fig.savefig(out / "overview.svg", metadata={"Date": None})
    plt.close(fig)
    for name, data, header in [
        ("response", [u,a,b], "input,reduced_gain,higher_excitation"),
        ("decay", cols, "step,observed,one,two"),
        ("wave", [seconds,x], "seconds,synthetic_signal"),
        ("spectrum", [f,psd], "hz,psd")]:
        np.savetxt(out / (name+".csv"), np.column_stack(data), delimiter=",",
                   header=header, comments="")
    (out / "metrics.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, default=Path("results"))
    cli.add_argument("--seed", type=int, default=42)
    args = cli.parse_args()
    print(json.dumps(run(args.out, args.seed), indent=2))
