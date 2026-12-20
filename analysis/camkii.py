"""Illustrative CaMKII-inspired kinetics. All inputs and times are dimensionless."""
import argparse
from pathlib import Path
import numpy as np


def integrate(c, dt, kon=2., koff=.4, hill=3.):
    """Exact step for piecewise constant input. Return state including time zero."""
    c = np.asarray(c, float)
    params = np.array([dt, kon, koff, hill])
    if (c.ndim != 1 or not c.size or not np.isfinite(c).all() or (c < 0).any()
            or not np.isfinite(params).all() or (params <= 0).any()):
        raise ValueError("Positive finite parameters and nonnegative finite input required")
    drive = kon * (1 - 1/(1+c**hill))
    rate = drive + koff
    change = -np.expm1(-rate*dt)
    a = np.zeros(len(c)+1)
    for i, frac in enumerate(change):
        a[i+1] = a[i] + frac*(drive[i]/rate[i] - a[i])
    return a


def pulses(gap):
    # Four 0.5-unit pulses, aligned to the same last offset at step 800.
    c = np.zeros(1200)
    for j in range(4):
        end = 800 - j*gap
        c[end-50:end] = 1
    return c


def run(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.fonttype":"none", "svg.hashsalt":"camkii",
                         "axes.spines.top":False, "axes.spines.right":False})
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    dt = .01
    t = np.arange(1201)*dt
    fig, axes = plt.subplots(3,1,figsize=(9,5.2),sharex=True,
                            height_ratios=[1,1,3],layout="constrained")
    fig.suptitle("CaMKII-inspired model   /   Equal input area, different timing", weight="bold")
    cols = [t]
    sensitivity = []
    for i,(label,gap,color) in enumerate([("Spaced",220,"#086765"),("Clustered",75,"#af460c")]):
        c = pulses(gap)
        a = integrate(c,dt)
        cols.extend([np.r_[c,0],a])
        edges = np.r_[0, np.flatnonzero(np.diff(c))+1, len(c)]
        axes[i].stairs(c[edges[:-1]],t[edges],fill=True,color=color)
        axes[i].set_ylabel(label,rotation=0,ha="right",va="center")
        axes[i].set_yticks([0,1])
        axes[2].plot(t,a,label=f"{label}   A(8) = {a[800]:.3f}",color=color,lw=2)
        for k in (.1,.4,1.6):
            z = integrate(c,dt,koff=k)
            sensitivity.append([gap*dt, k, c.sum()*dt, z[800], z[-1]])
    for ax in axes:
        ax.axvline(8,color="#64748b",ls="--",lw=1)
        ax.set_xlim(0,12)
    axes[2].set(xlabel="Model time (arbitrary units)",ylabel="Active fraction",ylim=(0,1))
    axes[2].legend(frameon=False,loc="upper left")
    fig.savefig(out/"camkii.svg",metadata={"Date":None})
    plt.close(fig)
    np.savetxt(out/"camkii.csv",np.column_stack(cols),delimiter=",",comments="",
               header="time,c_spaced,a_spaced,c_clustered,a_clustered",fmt="%.8f")
    np.savetxt(out/"sensitivity.csv",sensitivity,delimiter=",",comments="",
               header="onset_interval,koff,input_area,A8,A12",fmt="%.6f")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results"))
    run(parser.parse_args().out)
