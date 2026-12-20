"""V 0.6.1 | Reduced CaMKII-GluN2B kinetics and finite copy-number dynamics.

p is total pThr286, b is the GluN2B-bound, phosphorylated subset.
Time and all parameters are dimensionless. No measured rates are inferred.
"""
import argparse
import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, root
from scipy.sparse import coo_matrix, vstack
from scipy.sparse.linalg import expm_multiply, spsolve

if __package__:
    from .thr286 import BASE, DEFAULT, PULSE, save_csv
else:
    from thr286 import BASE, DEFAULT, PULSE, save_csv


@dataclass(frozen=True)
class Coupling:
    sites: float = .4
    on: float = 4.
    off: float = .35
    residual: float = .25
    turnover: float = .1

    def __post_init__(self):
        if (not np.isfinite(list(asdict(self).values())).all()
                or not 0 <= self.sites <= 1 or not 0 <= self.residual <= 1
                or min(self.on, self.off) <= 0 or self.turnover < 0):
            raise ValueError("Use finite physical rates and fractions")

    def rates(self, p, b, q):
        # Each rate is per total subunit. A replacement returns a site to U.
        d = DEFAULT.v / (DEFAULT.km + p)
        gain = DEFAULT.k*q*(1-p)*(q + DEFAULT.alpha*(1-q)*p)
        return (gain, d*(p-b), self.residual*d*b,
                self.on*(p-b)*(self.sites-b), self.off*b,
                self.turnover*(p-b), self.turnover*b)

    def flux(self, p, b, q=BASE):
        gain, du, db, bind, off, tu, tb = self.rates(p,b,q)
        return np.array([gain-du-db-tu-tb, bind-off-db-tb])

    def jacobian(self, p, b, q=BASE):
        d = DEFAULT.v/(DEFAULT.km+p)
        dd = -d/(DEFAULT.km+p)
        r, a = self.residual, DEFAULT.alpha*(1-q)
        return np.array([
            [DEFAULT.k*q*(a-q-2*a*p) - d - dd*(p-(1-r)*b) - self.turnover,
             (1-r)*d],
            [self.on*(self.sites-b)-r*dd*b,
             -self.on*(self.sites+p-2*b)-self.off-r*d-self.turnover]])

    def bound(self, p):
        # The smaller quadratic root is the unique physical b-nullcline.
        z = self.sites+p+(self.off+self.turnover+
                          self.residual*DEFAULT.v/(DEFAULT.km+p))/self.on
        return 2*self.sites*p/(z+np.sqrt(z*z-4*self.sites*p))

    def equilibria(self, q=BASE, steps=4000):
        """Bracket sign-changing roots. A tangency needs separate fold analysis."""
        if not 0 <= q <= 1:
            raise ValueError("Invalid q")
        def scalar(p):
            return self.flux(p,self.bound(p),q)[0]
        grid = np.linspace(0.,1.,steps+1)
        values = scalar(grid)
        roots = list(grid[values==0])
        for i in np.flatnonzero(values[:-1]*values[1:] < 0):
            roots.append(brentq(scalar,grid[i],grid[i+1],xtol=1e-14))
        result = []
        for p in sorted(roots):
            b = self.bound(p)
            eig = np.linalg.eigvals(self.jacobian(p,b,q))
            result.append((float(p),float(b),float(max(eig.real))))
        return result


COUPLED = Coupling()
CASES = {
    "original": Coupling(sites=0,turnover=0),
    "binding_only": Coupling(turnover=0),
    "turnover_only": Coupling(sites=0),
    "coupled": COUPLED,
    "partial_50": Coupling(residual=.50),
    "partial_75": Coupling(residual=.75),
    "no_protection": Coupling(residual=1),
    "fast_turnover": Coupling(turnover=.45),
}
TIMES = (0,1,2,3,5,7,10,15,20,30,40,50,75,100,150,200)
WIDTHS = (.02,.2)
# Counts are (phosphorylated including bound, bound and phosphorylated).
JUMPS = np.array([(1,0),(-1,0),(-1,-1),(0,1),(0,-1),(-1,0),(-1,-1)])


def ode_history(m, width, times=TIMES):
    y = np.zeros(2)
    if not 0 < width < 2.2:
        raise ValueError("Invalid pulse width")
    for q, dt, sample in [(BASE,2.2-width,None),(PULSE,width,None),(BASE,times[-1],times)]:
        sol = solve_ivp(lambda _,v: m.flux(*v,q), (0.,dt), y,
                        t_eval=sample,
                        method="LSODA", rtol=1e-10, atol=1e-12)
        if not sol.success:
            raise ArithmeticError(sol.message)
        y = sol.y[:,-1]
    return sol.y.T


def generator(m, n, q):
    """Column generator on the physical triangular lattice. No random sampling."""
    if not isinstance(n,int) or n < 1 or not 0 <= q <= 1:
        raise ValueError("Invalid count or input")
    sites = round(m.sites*n)
    if abs(sites-m.sites*n) > 1e-9:
        raise ValueError("Choose N with an integer number of binding sites")
    states = np.array([(i,j) for i in range(n+1) for j in range(min(sites,i)+1)])
    lookup = {tuple(s): idx for idx,s in enumerate(states)}
    rows,cols,data = [],[],[]
    for source,(i,j) in enumerate(states):
        for delta,rate in zip(JUMPS,m.rates(i/n,j/n,q)):
            if rate > 0:
                rows.append(lookup[tuple(states[source]+delta)])
                cols.append(source)
                data.append(rate*n)
    G = coo_matrix((data,(rows,cols)),shape=(len(states),)*2).tocsc()
    G.setdiag(-np.asarray(G.sum(axis=0)).ravel())
    return states,G.tocsr()


def stationary(G):
    # Replace one dependent balance equation with probability normalization.
    A = vstack((G[:-1],np.ones((1,G.shape[0]))),format="csc")
    rhs = np.zeros(G.shape[0])
    rhs[-1] = 1.
    prob = spsolve(A,rhs)
    if np.min(prob) < -1e-9 or np.linalg.norm(G@prob,1) > 1e-8:
        raise ArithmeticError("Stationary probability check failed")
    return prob


def pair_history(m,n,times=TIMES):
    """Exact finite-state formulation, numerical matrix exponential propagation."""
    states,G = generator(m,n,BASE)
    _,H = generator(m,n,PULSE)
    start = np.zeros(len(states))
    start[0] = 1
    Y = np.column_stack([expm_multiply(H*w,expm_multiply(G*(2.2-w),start))
                         for w in WIDTHS])
    stat = stationary(G)
    i = states[:,0]
    fractions = states.T/n
    last = 0
    rows = []
    for time in times:
        if time > last:
            Y = expm_multiply(G*(time-last),Y)
        if (np.min(Y)<-1e-9 or np.max(np.abs(Y.sum(axis=0)-1))>1e-8):
            raise ArithmeticError("Master equation normalization failed")
        marg = np.array([np.bincount(i,weights=col,minlength=n+1) for col in Y.T])
        ps,pl = fractions[0]@Y
        bs,bl = fractions[1]@Y
        tv = .5*np.abs(marg[0]-marg[1]).sum()
        rows.append((time,ps,pl,bs,bl,pl-ps,tv,.5*np.abs(Y[:,1]-Y[:,0]).sum()))
        last = time
    return rows, fractions@stat, np.bincount(i,weights=stat,minlength=n+1)


def fold(m, guess):
    """Refine the high-state fold suggested by a turnover scan."""
    def equations(x):
        p,b,rate = x
        trial = replace(m,turnover=rate)
        return [*trial.flux(p,b),np.linalg.det(trial.jacobian(p,b))]
    solution = root(equations,guess,tol=1e-11)
    p,b,rate = solution.x
    if (not solution.success or max(abs(solution.fun)) > 1e-8
            or not -1e-10 <= b <= min(p,m.sites)+1e-10 or not 0 < p < 1):
        raise ArithmeticError(str(solution))
    return float(p),float(max(0.,b)),float(rate)


def run(out):
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    fixed, det, traces, stats, marginals = [], [], [], [], []
    for name,m in CASES.items():
        fixed.extend((name,*x) for x in m.equilibria())
        short,long = [ode_history(m,w) for w in WIDTHS]
        det.extend((name,t,*s,*l) for t,s,l in zip(TIMES,short,long))
    for name in CASES:
        for n in ((10,20,40,80) if name=="coupled" else (40,)):
            rows, means, marg = pair_history(CASES[name],n)
            traces.extend((name,n,*r) for r in rows)
            stats.append((name,n,*means))
            marginals.extend((name,n,k,float(x)) for k,x in enumerate(marg))
    scan = []
    for name in ("coupled","turnover_only"):
        for rate in np.linspace(0,.5,101):
            m = replace(CASES[name],turnover=rate)
            scan.extend((name,rate,*x) for x in m.equilibria())
    folds = [(name,*fold(CASES[name],start)) for name,start in
             [("coupled",(.255,.13,.435)), ("turnover_only",(.39,0.,.17))]]
    tables = {
        "folds":("case,p,b,turnover",folds),
        "roots":("case,p,b,max_real_eigenvalue",fixed),
        "ode":("case,time,p_short,b_short,p_long,b_long",det),
        "memory":("case,N,time,p_short,p_long,b_short,b_long,delta_p,tv_p,tv_joint",traces),
        "stationary":("case,N,p_mean,b_mean",stats),
        "distribution":("case,N,phosphorylated_count,stationary_probability",marginals),
        "scan":("case,turnover,p,b,max_real_eigenvalue",scan)}
    for name,(header,data) in tables.items():
        save_csv(out,"glun2b_"+name+".csv",header,data)
    config = {"version":"V 0.6.1","synthetic":True,"original_model":asdict(DEFAULT),
              "cases":{n:asdict(m) for n,m in CASES.items()},
              "base":BASE,"pulse":PULSE,"widths":WIDTHS,"times":TIMES}
    (out/"glun2b_config.json").write_text(json.dumps(config,indent=2)+"\n",encoding="utf8")
    plot(out,tables)
    return tables


def plot(out,tables):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.ticker import PercentFormatter

    fonts = {item.name for item in font_manager.fontManager.ttflist}
    cjk = next((f for f in ("Microsoft YaHei","Noto Sans CJK SC","PingFang SC")
                if f in fonts),None)
    def label(zh,en):
        return zh+"  /  "+en if cjk else en

    if cjk:
        plt.rcParams["font.family"] = ["DejaVu Sans",cjk]
    teal,orange,ink,grey = "#007b76","#bb501b","#193555","#68788a"
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,
                         "axes.titleweight":"bold","axes.titlepad":12,
                         "font.size":10,"axes.titlecolor":ink,"axes.labelcolor":ink,
                         "axes.unicode_minus":False})
    fig,axes = plt.subplots(2,2,figsize=(12.2,8.1),layout="constrained")
    fig.get_layout_engine().set(hspace=.09,wspace=.05)
    fig.suptitle(label("CaMKII 与 GluN2B：高磷酸化能否保留历史？",
                       "Can high phosphorylation retain pulse history?"),fontsize=15,weight="bold")
    ax = axes[0,0]
    for case,color,title in [("coupled",teal,label("结合","Binding")),
                             ("turnover_only",orange,label("无结合","No binding"))]:
        for stable in (True,False):
            x,y = np.array([(v,p) for n,v,p,b,e in tables["scan"][1]
                            if n==case and (e<0)==stable]).T
            ax.scatter(x,y,s=9 if stable else 6,color=color,alpha=1 if stable else .35,
                       edgecolors="none",label=title if stable else None)
        _,p,_,v=next(row for row in tables["folds"][1] if row[0]==case)
        ax.plot(v,p,"o",color=ink)
        ax.annotate(f"{v:.3f}",(v,p),xytext=(4,8),textcoords="offset points",color=ink)
    ax.axvline(.1,lw=1,color=grey,ls=":")
    ax.set(title=label("A   稳态与周转","Equilibria vs turnover"),
           xlabel=label("周转率","Turnover rate"),xlim=(0,.5))
    ax.legend(loc="upper right",frameon=False,fontsize=9)
    for ax in axes[0]:
        ax.set(ylabel=label("磷酸化比例","pThr286"),ylim=(-.025,1))
    ax=axes[0,1]
    vals = np.array([row[2:] for row in tables["memory"][1]
                     if row[0]=="coupled" and row[1]==40])
    for idx,color,title in [(1,orange,label("短脉冲","Short")),(2,teal,label("长脉冲","Long"))]:
        ax.plot(vals[:,0],vals[:,idx],".-",color=color,lw=2,label=title)
    ax.set(title=label("B   两种历史趋同","Means converge at N = 40"),xlim=(0,100))
    ax.legend(frameon=False,loc="lower right")
    ax=axes[1,0]
    for n,color in zip((10,20,40,80),(grey,orange,teal,ink)):
        x,y = np.array([(row[2],row[-2]) for row in tables["memory"][1]
                        if row[0]=="coupled" and row[1]==n]).T
        ax.plot(x,y,".-",lw=1.9,color=color,label=f"N = {n}")
    ax.set(title=label("C   有限时间记忆","History separation"),xlim=(0,100))
    ax.legend(frameon=False,fontsize=9)
    for ax in [axes[0,1],axes[1,0]]:
        ax.set_xlabel(label("脉冲后时间（模型单位）","Time after pulse (model units)"))
    ax = axes[1,1]
    sample = [row for row in tables["memory"][1]
              if row[1]==40 and row[2]==20 and row[0] in
              ("coupled","partial_50","partial_75","no_protection")]
    x = np.arange(4)
    bars=ax.bar(x,[row[-2] for row in sample],color=[teal,ink,ink,grey],width=.58)
    ax.bar_label(bars,fmt="%.3f",padding=4)
    ax.set_xticks(x,["0.25","0.50","0.75","1.00"])
    ax.set(title=label("D   保护强度对照","N = 40, t = 20"),
           xlabel=label("结合后剩余去磷酸化比例","Residual loss factor"))
    for ax in axes[1]:
        ax.set(ylabel=label("可区分度","TV distance"),ylim=(0,1.05))
    for ax in axes.flat:
        ax.grid(axis="y",alpha=.2)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(PercentFormatter(1,0))
    fig.savefig(out/"glun2b.png",dpi=145)
    plt.close(fig)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out",type=Path,default=Path("results"))
    args = cli.parse_args()
    run(args.out)
