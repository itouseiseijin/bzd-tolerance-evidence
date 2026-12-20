"""Dimensionless CaMKII alpha Thr286 mean-field model. No clinical calibration."""
import argparse
import csv
import json
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

if __package__:
    from .camkii import pulses
else:
    from camkii import pulses


@dataclass(frozen=True)
class Model:
    k: float = 100.0
    alpha: float = 0.6
    v: float = 0.25
    km: float = 0.02
    linear: bool = False

    def __post_init__(self):
        if (not all(np.isfinite([self.k, self.alpha, self.v, self.km]))
                or min(self.k, self.km, self.v) <= 0 or not 0 <= self.alpha <= 1):
            raise ValueError("Rates and Km must be positive, alpha in [0,1]")

    def flux(self, p, q):
        """q is effective Ca/CaM occupancy. A substrate must have bound CaM."""
        kinase = self.k*q*(1-p)*(q + self.alpha*(1-q)*p)
        removal = self.v*p/(self.km if self.linear else self.km+p)
        return kinase - removal

    def slope(self, p, q):
        b = self.alpha*(1-q)
        loss = self.v/self.km if self.linear else self.v*self.km/(self.km+p)**2
        return self.k*q*(b-q-2*b*p) - loss

    def equilibria(self, q):
        """Solve the cleared polynomial and check each physical root in the ODE."""
        if not 0 <= q <= 1:
            raise ValueError("CaM occupancy must be in [0,1]")
        b = self.alpha*(1-q)
        gain = self.k*q*np.array([-b, b-q, q])
        denom = [self.km] if self.linear else [1., self.km]
        poly = np.polysub(np.polymul(gain, denom), [self.v, 0.])
        roots = []
        for z in np.roots(poly):
            if abs(z.imag) > 1e-7 or not -1e-10 <= z.real <= 1+1e-10:
                continue
            p = float(np.clip(z.real, 0., 1.))
            if abs(self.flux(p, q)) > 1e-8:
                raise ArithmeticError("Equilibrium residual too large")
            slope = float(self.slope(p, q))
            state = "fold" if abs(slope) < 1e-6 else ("stable" if slope < 0 else "unstable")
            roots.append((p, slope, state))
        return sorted(roots)

    def inverse(self, p):
        """Solve F(p,q)=0 for the positive q, rationalized quadratic formula."""
        d = self.km if self.linear else self.km+p
        r = self.v*p/(self.k*(1-p)*d)
        b = self.alpha*p
        return 2*r/(b+np.sqrt(b*b+4*(1-b)*r))

    def folds(self):
        """Bracket sign changes of dF/dp on the equilibrium locus."""
        def g(p):
            return self.slope(p, self.inverse(p))
        grid = np.linspace(1e-8, .999999, 4001)
        val = g(grid)
        points = []
        for j in np.flatnonzero(np.diff(np.signbit(val))):
            p = brentq(g, grid[j], grid[j+1], xtol=1e-14)
            q = float(self.inverse(p))
            if 0 < q < 1:
                points.append((q, p))
        return sorted(points)


BASE = .02
PULSE = .15
DEFAULT = Model()
CASES = {"feedback": DEFAULT, "higher_loss": replace(DEFAULT, v=.4),
         "no_feedback": replace(DEFAULT, alpha=0),
         "linear_loss": replace(DEFAULT, linear=True)}


def evolve(model, p, q, duration, samples=2, rtol=1e-10):
    if not (0 <= p <= 1 and 0 <= q <= 1 and np.isfinite(duration) and duration > 0
            and samples >= 2):
        raise ValueError("Invalid state, drive, duration or sample count")
    sol = solve_ivp(lambda t, z: model.flux(z, q), (0.,duration), [p],
                    t_eval=np.linspace(0,duration,samples), method="DOP853",
                    rtol=rtol, atol=rtol*1e-3)
    if not sol.success or sol.y.min() < -1e-8 or sol.y.max() > 1+1e-8:
        raise ArithmeticError(sol.message)
    return sol.t, np.clip(sol.y[0], 0., 1.)


def protocol(model, width=.2):
    """Last column in each phase includes the state at the end of that phase."""
    p = model.equilibria(BASE)[0][0]
    t = 0.
    rows = []
    for name, q, dt in [("baseline",BASE,2.2-width), ("pulse",PULSE,width),
                        ("hold",BASE,20.), ("reset",0.,5.), ("return",BASE,10.)]:
        x, y = evolve(model,p,q,dt,max(21,round(dt*40)+1))
        # Repeat the boundary with both q values for a vertical step in the plot.
        rows.extend((name,t+s,q,a) for s,a in zip(x,y))
        t += dt
        p = y[-1]
    return rows


def threshold(model=DEFAULT):
    low, sep, high = model.equilibria(BASE)
    if [x[2] for x in (low,sep,high)] != ["stable","unstable","stable"]:
        raise ValueError("Two stable branches required")
    def distance(dt):
        return evolve(model, low[0], PULSE, dt)[1][-1]-sep[0]
    return brentq(distance,1e-6,1.)


def save_csv(out, name, header, rows):
    with (out/name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split(","))
        writer.writerows(rows)


def replay(gap):
    """Reuse the earlier equal-area binary calcium traces with an explicit q mapping."""
    c = pulses(gap)
    q = BASE + 2*(PULSE-BASE)*c**3/(1+c**3)
    edges = np.r_[0,np.flatnonzero(np.diff(q))+1,len(q)]
    p = DEFAULT.equilibria(BASE)[0][0]
    rows = [(0.,p)]
    for i,j in zip(edges[:-1],edges[1:]):
        t, a = evolve(DEFAULT,p,q[i],(j-i)*.01,samples=j-i+1)
        rows.extend(zip(i*.01+t[1:],a[1:]))
        p = a[-1]
    return rows


def slow_control():
    """Matched high start, 100-fold slower kinetics, same unique equilibrium."""
    m = replace(DEFAULT, k=1., v=.004)
    start = DEFAULT.equilibria(BASE)[-1][0]
    return {str(t): float(evolve(m,start,BASE,t)[1][-1]) for t in (20,200,2000)}


def run(out):
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    traces = {name: protocol(m) for name,m in CASES.items()}
    traces["short_pulse"] = protocol(DEFAULT, .02)
    traces["no_pulse"] = [("baseline", t, BASE, traces["feedback"][0][3])
                           for t in (0.,37.2)]
    save_csv(out,"thr286_traces.csv","case,phase,time,q,p",
             ((key,*row) for key, trace in traces.items() for row in trace))
    replays = {str(gap): replay(gap) for gap in (220,75)}
    save_csv(out,"thr286_replay.csv","gap_steps,time,p",
             ((g,t,p) for g,rows in replays.items() for t,p in rows))
    branches = [(q,*point) for q in np.linspace(0,.05,1001)
                for point in DEFAULT.equilibria(q)]
    save_csv(out,"thr286_branches.csv","q,p,slope,state",branches)
    grid_q = np.linspace(.001,.05,99)
    grid_v = np.linspace(.05,.60,111)
    counts = np.array([[sum(r[2]=="stable" for r in replace(DEFAULT,v=v).equilibria(q))
                        for q in grid_q] for v in grid_v])
    save_csv(out,"thr286_map.csv","q,v,stable_count",
             ((q,v,counts[i,j]) for i,v in enumerate(grid_v) for j,q in enumerate(grid_q)))
    summary = dict(slow_control=slow_control(),
                   replay_p8_p12={g:[rows[800][1],rows[-1][1]] for g,rows in replays.items()},
                   synthetic=True, base=BASE, pulse=PULSE, parameters=vars(DEFAULT),
                   folds_q_p=DEFAULT.folds(), pulse_width_threshold=threshold(),
                   equilibria_p_slope_state={n:m.equilibria(BASE) for n,m in CASES.items()},
                   phase_end_p={n:{row[0]:float(row[3]) for row in trace}
                                for n,trace in traces.items()},
                   grid_points=counts.size, bistable_points=int((counts==2).sum()))
    (out/"thr286.json").write_text(json.dumps(summary,indent=2)+"\n", encoding="utf8")
    plot(out, traces, branches, grid_q, grid_v, counts)
    return summary


def plot(out, traces, branches, grid_q, grid_v, counts):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    plt.rcParams.update({"svg.fonttype":"none","svg.hashsalt":"thr286",
                         "axes.spines.top":False,"axes.spines.right":False,
                         "font.size":10,"axes.titleweight":"bold","axes.titlepad":12})
    green, red, blue = "#00796b", "#b84a15", "#273b60"
    fig = plt.figure(figsize=(11,7.6),layout="constrained")
    gs = fig.add_gridspec(2,2,hspace=.1,wspace=.05)
    ax = fig.add_subplot(gs[0,:])
    for key,label,color,style in [
        ("feedback","Feedback",green,"-"),("higher_loss","Higher PP1 capacity",red,"-"),
        ("short_pulse","Short pulse",blue,":")]:
        x,y = np.array([(t,p) for _,t,q,p in traces[key]]).T
        ax.plot(x,y,style,color=color,lw=2.4,label=label)
    ax.axvspan(2,2.2,color=blue,alpha=.3)
    ax.axvspan(22.2,27.2,color="#dee5ee",zorder=-1)
    ax.text(24.7,.91,"Reset: q = 0",ha="center",color=blue)
    ax.text(2.5,.9,"Pulse",color=blue)
    ax.set(title="A    Same baseline after stimulation",ylabel="pThr286 fraction",
           xlabel="Model time (arbitrary units)",ylim=(-.02,1),xlim=(0,37.2))
    ax.legend(frameon=False,loc="center right")
    ax = fig.add_subplot(gs[1,0])
    for state,color in [("stable",green),("unstable",red)]:
        x,y=np.array([(q,p) for q,p,d,s in branches if s==state]).T
        ax.scatter(x,y,s=4,c=color,label=state.capitalize(),edgecolors="none")
    ax.axvline(BASE,ls=":",color=blue)
    for q,p in DEFAULT.folds():
        ax.scatter([q],[p],c=blue,s=28,zorder=5)
    ax.set(title="B    Fixed points at V = 0.25",ylabel="pThr286 fraction",
           xlabel="CaM input q",ylim=(-.025,1),xlim=(0,.05))
    ax.legend(frameon=False,loc="lower right",markerscale=3)
    ax = fig.add_subplot(gs[1,1])
    ax.pcolormesh(grid_q,grid_v,counts,cmap=ListedColormap(["#e5eef5",green]),
                  vmin=1,vmax=2,shading="nearest",rasterized=True)
    ax.scatter([BASE,BASE],[.25,.4],color=[blue,red],edgecolors="white",s=55)
    ax.text(.032,.4,"Two stable",color="white",ha="center",weight="bold")
    ax.text(.009,.5,"One stable",color=blue,ha="center")
    ax.set(title="C    Sensitivity to phosphatase capacity",xlabel="CaM input q",
           ylabel="PP1 capacity V")
    fig.suptitle("Thr286   /   Conditional bistability in a synthetic model",weight="bold")

    fig.savefig(out/"thr286.png",dpi=135)
    plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path("results"))
    print(json.dumps(run(parser.parse_args().out),indent=2))
