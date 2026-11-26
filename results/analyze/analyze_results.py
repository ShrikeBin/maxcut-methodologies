"""
Method-level analysis of benchmark_all.py results, against the MIP / Goemans-Williamson bounds.

  python3 analyze_results.py ../classic/benchmark_results.csv --bounds-root ../../implementation/data/benchmarkGraphs/
  python3 analyze_results.py bench.csv bench_warm.csv --bounds-root <root> --out-dir analysis

Output layout (--out-dir):
  graph_inventory.csv, bounds_inconsistencies.csv     graph sizes / densities / bound tightness
  cold/   plain algorithms, ranked only against each other
  warm/   "Warm ..." algorithms, ranked only against each other
  warm_vs_cold/   paired comparison of Warm X vs X on the same graphs

Graphs not named N<n>_<TYPE>_D<d>_E<e>_<i> (tests from other experiments) are ignored.

Bounds: every *bounds*.csv under --bounds-root.  Columns: filename,low,up,gap,opt  (opt==1 -> low is optimal)
Reference per graph (computed from ALL runs, cold + warm, so both groups share one yardstick):
  proven optimum -> low ;  otherwise max(low, best weight seen)
gap_%    = 100 * (ref - weight) / ref
gap_ub_% = 100 * (up  - weight) / up       (hard cap on the true gap)
Warm-method time includes the Goemans-Williamson preparation.

Graph size info: N, E, density = D/1000 (D in the name is the generator's target density in per-mille, so
D100 at N=100 means avg degree ~10), density_actual = 2E/(N(N-1)), avg_deg = 2E/N, plus classes
  size_class  small/medium/large   (thirds of the distinct N values present, or --size-bins)
  dens_class  sparse/medium/dense  (thresholds --dens-bins, default 0.075 0.3 on the target density)
Per graph x method, metrics are computed per config first and then averaged over configs.
"""
import argparse
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

NAME_RE = re.compile(r"N(\d+)_(.+?)_D(\d+)_E(\d+)(?:WG)?(?:_(\d+))?$", re.IGNORECASE)
SIZE_NAMES = ["small", "medium", "large"]
DENS_NAMES = ["sparse", "medium", "dense"]
ORDER = {"size_class": SIZE_NAMES, "dens_class": DENS_NAMES}   # narrowed to the classes actually present


def graph_key(s):
    b = os.path.basename(str(s).strip().replace("\\", "/"))
    return re.sub(r"\.graph$", "", b, flags=re.I).lower()


def parse_name(key):
    m = NAME_RE.match(key)
    return (int(m[1]), m[2].lower(), int(m[3]), int(m[4])) if m else None


def abbr(m):
    w = "W:" if m.startswith("Warm ") else ""
    m = re.sub(r"^Warm ", "", m)
    for a, b in [("Island Genetic Memetic", "Island"), ("Genetic Memetic", "GenMem"), ("Simulated Annealing", "SA"),
                 ("TabuSearch", "Tabu"), ("LocalSearch", "LS"), ("Genetic", "GA")]:
        if m == a:
            m = b
    return w + m


def ordered(by, values):
    vals = list(pd.Series(list(values)).dropna().unique())
    if by in ORDER:
        return [v for v in ORDER[by] if v in vals]
    return sorted(vals)


# --------------------------------------------------------------------------- loading
def load_bounds(root):
    files = sorted(glob.glob(os.path.join(root, "**", "*bounds*.csv"), recursive=True))
    if not files:
        sys.exit(f"No *bounds*.csv found under {root}")
    frames = []
    print("Bounds files:")
    for f in files:
        d = pd.read_csv(f)
        d.columns = [c.strip().lower() for c in d.columns]
        if not {"filename", "low", "up"} <= set(d.columns):
            print(f"  [!] skipping {f}: columns {list(d.columns)}")
            continue
        rel = os.path.relpath(f, root).lower()
        folder = "not_verified" if "not_verified" in rel else "verified" if "verified" in rel else "other"
        d["key"] = d["filename"].map(graph_key)
        d["opt"] = pd.to_numeric(d.get("opt", 0), errors="coerce").fillna(0).astype(int)
        d["folder"] = folder
        print(f"  {os.path.relpath(f, root)}: {len(d)} rows, {int(d['opt'].sum())} with opt=1")
        frames.append(d[["key", "low", "up", "opt", "folder"]])
    b = pd.concat(frames, ignore_index=True)
    b = b.groupby("key", as_index=False).agg(low=("low", "max"), up=("up", "min"), opt=("opt", "max"),
                                             folder=("folder", "first"))
    mism = b[(b.folder == "verified") & (b.opt == 0)]
    if len(mism):
        print(f"  [!] {len(mism)} graph(s) in a verified folder but opt=0 (treated as NOT proven optimal)")
    return b


def tiers(values, names):
    """Split the DISTINCT values into thirds (equal values always share a class)."""
    u = np.sort(pd.Series(values).dropna().unique())
    if len(u) == 0:
        return {}, []
    k = min(len(names), len(u))
    labels = ["all"] if k == 1 else [names[0], names[-1]] if k == 2 else list(names)
    mp = {v: labels[i] for i, ch in enumerate(np.array_split(u, k)) for v in ch}
    return mp, labels


def classify(values, bins, names):
    """Fixed thresholds (<= bin edge goes to the lower class), or adaptive thirds when no bins given."""
    if not bins:
        return tiers(values, names)
    if len(bins) > 2:
        sys.exit("at most 2 thresholds (= 3 groups) are supported")
    labels = list(names) if len(bins) == 2 else [names[0], names[-1]]
    edges = sorted(bins)
    mp = {v: labels[int(np.digitize(v, edges, right=True))] for v in pd.Series(values).dropna().unique()}
    return mp, [l for l in labels if l in set(mp.values())]


def load_results(paths, size_bins=None, dens_bins=None):
    df = pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
    df = df.dropna(subset=["weight"]).copy()
    df["key"] = df["graph"].map(graph_key)
    parsed = {k: parse_name(k) for k in df["key"].unique()}
    bad = [k for k, v in parsed.items() if v is None]
    if bad:
        print(f"Ignoring {len(bad)} graph(s) not matching N<n>_<TYPE>_D<d>_E<e>_<i> (e.g. {bad[:3]})")
    df = df[df["key"].map(lambda k: parsed[k] is not None)].copy()
    if df.empty:
        sys.exit("No runs left after filtering by graph name")
    df["N"] = df["key"].map(lambda k: parsed[k][0])
    df["gtype"] = df["key"].map(lambda k: parsed[k][1])
    df["D"] = df["key"].map(lambda k: parsed[k][2])
    df["E"] = df["key"].map(lambda k: parsed[k][3])
    df["is_warm"] = df["method"].str.startswith("Warm ")
    df["base_method"] = df["method"].str.replace(r"^Warm ", "", regex=True)
    prep = pd.to_numeric(df["gw_prep_s"], errors="coerce").fillna(0) if "gw_prep_s" in df else 0
    df["ttime"] = df["time_s"] + prep

    # graph size info. In the generator D = target density in per-mille (D100 -> 0.100 -> avg degree ~ 0.1*(N-1)),
    # so the target density is the exact "density level"; actual values are kept for reference.
    df["density"] = (df["D"] / 1000).round(3)
    df["density_actual"] = (2 * df["E"] / (df["N"] * (df["N"] - 1))).round(4)
    df["avg_deg"] = (2 * df["E"] / df["N"]).round(2)
    g = df.drop_duplicates("graph")
    mp_s, sizes = classify(g["N"], size_bins, SIZE_NAMES)
    mp_d, denss = classify(g["density"], dens_bins, DENS_NAMES)
    ORDER["size_class"], ORDER["dens_class"] = sizes, denss
    df["size_class"] = df["N"].map(mp_s)
    df["dens_class"] = df["density"].map(mp_d)
    print("Size classes   :", "; ".join(
        f"{l}: N in {sorted(g.loc[g['N'].map(mp_s) == l, 'N'].unique().tolist())}" for l in sizes))
    print("Density classes:", "; ".join(
        f"{l}: D in {sorted(g.loc[g['density'].map(mp_d) == l, 'density'].unique().tolist())}" for l in denss))
    return df


def attach_reference(df, b):
    df = df.merge(b, on="key", how="left")
    seen = df.groupby("key")["weight"].transform("max")
    verified = df["opt"].fillna(0).eq(1)
    df["status"] = np.where(verified, "optimal", "no_bounds")
    df["ref"] = np.where(verified, df["low"], np.fmax(df["low"].fillna(-np.inf), seen))
    df["ub"] = np.where(verified, df["low"], df["up"])
    df["gap"] = 100 * (df["ref"] - df["weight"]) / df["ref"]
    df["gap_ub"] = 100 * (df["ub"] - df["weight"]) / df["ub"]
    df["hit"] = (df["weight"] >= df["ref"] - 1e-9).astype(float)
    return df


def graph_inventory(df):
    cols = ["graph", "gtype", "N", "E", "D", "density", "density_actual", "avg_deg", "size_class", "dens_class", "status",
            "low", "up", "ref"]
    inv = df.drop_duplicates("graph")[cols].copy()
    inv["bound_gap_pct"] = np.where(inv.status == "optimal", 0.0, 100 * (inv["up"] - inv["low"]) / inv["low"])
    return inv.sort_values(["gtype", "N", "density", "graph"]).reset_index(drop=True)


# --------------------------------------------------------------------------- aggregation
GKEYS = ["graph", "gtype", "N", "E", "density", "avg_deg", "size_class", "dens_class", "status",
         "method", "base_method", "is_warm"]


def per_graph_method(df):
    cfg = df.groupby(GKEYS + ["config"], dropna=False).agg(
        mean_gap=("gap", "mean"), best_gap=("gap", "min"), mean_gap_ub=("gap_ub", "mean"),
        hit=("hit", "mean"), std_w=("weight", "std"), mean_w=("weight", "mean"),
        time=("time_s", "mean"), ttime=("ttime", "mean")).reset_index()
    cfg["cv"] = 100 * cfg["std_w"] / cfg["mean_w"]
    gm = cfg.groupby(GKEYS, dropna=False).agg(
        mean_gap=("mean_gap", "mean"), best_cfg_gap=("mean_gap", "min"), best_run_gap=("best_gap", "min"),
        mean_gap_ub=("mean_gap_ub", "mean"), hit_rate=("hit", "mean"), cv=("cv", "mean"),
        time=("time", "mean"), ttime=("ttime", "mean"), n_cfg=("config", "size")).reset_index()
    gm["rank"] = gm.groupby("graph")["mean_gap"].rank(method="min")
    gm["win"] = (gm["rank"] == 1).astype(int)
    return gm


def summarize(gm, by):
    s = gm.groupby(by, dropna=False).agg(
        graphs=("graph", "nunique"), mean_gap=("mean_gap", "mean"), median_gap=("mean_gap", "median"),
        p90_gap=("mean_gap", lambda x: x.quantile(.9)), worst_gap=("mean_gap", "max"),
        best_cfg_gap=("best_cfg_gap", "mean"), best_run_gap=("best_run_gap", "mean"),
        mean_gap_ub=("mean_gap_ub", "mean"), hit_rate=("hit_rate", "mean"), cv_pct=("cv", "mean"),
        mean_rank=("rank", "mean"), wins=("win", "sum"), mean_time=("time", "mean"),
        median_time=("time", "median"), mean_total_time=("ttime", "mean")).reset_index()
    return s.sort_values([c for c in by if c != "method"] + ["mean_gap"]).reset_index(drop=True)


def pivot(gm, by, col):
    p = gm.pivot_table(index="method", columns=by, values=col, aggfunc="mean")
    return p[ordered(by, p.columns)]


def pairwise_wins(gm, order):
    piv = gm.pivot_table(index="graph", columns="method", values="mean_gap")
    W = pd.DataFrame(np.nan, index=order, columns=order)
    for a in order:
        for b in order:
            if a == b or a not in piv or b not in piv:
                continue
            both = piv[[a, b]].dropna()
            if both.empty:
                continue
            d = both[a] - both[b]
            W.loc[a, b] = ((d < -1e-12).sum() + 0.5 * (d.abs() <= 1e-12).sum()) / len(both)
    return W


def best_cells(gm):
    cell = gm.groupby(["gtype", "N", "density", "method"]).agg(
        mean_gap=("mean_gap", "mean"), hit_rate=("hit_rate", "mean"), time=("ttime", "mean"),
        graphs=("graph", "nunique")).reset_index()
    return cell.loc[cell.groupby(["gtype", "N", "density"])["mean_gap"].idxmin()].reset_index(drop=True)


def warm_vs_cold(gm):
    w, c = gm[gm.is_warm], gm[~gm.is_warm]
    if w.empty or c.empty:
        return pd.DataFrame()
    m = w[["graph", "gtype", "size_class", "dens_class", "base_method", "mean_gap", "ttime", "hit_rate"]].merge(
        c[["graph", "base_method", "mean_gap", "ttime", "hit_rate"]], on=["graph", "base_method"],
        suffixes=("_warm", "_cold"))
    m["gain_pp"] = m["mean_gap_cold"] - m["mean_gap_warm"]
    m["extra_time"] = m["ttime_warm"] - m["ttime_cold"]
    m["ALL"] = "ALL"
    rows = []
    for by in ["ALL", "gtype", "size_class", "dens_class"]:
        a = m.groupby(["base_method", by]).agg(
            graphs=("graph", "nunique"), warm_better_frac=("gain_pp", lambda x: (x > 1e-12).mean()),
            mean_gain_pp=("gain_pp", "mean"), mean_gap_cold=("mean_gap_cold", "mean"),
            mean_gap_warm=("mean_gap_warm", "mean"), mean_extra_time_s=("extra_time", "mean"),
            hit_cold=("hit_rate_cold", "mean"), hit_warm=("hit_rate_warm", "mean")).reset_index()
        a = a.rename(columns={by: "group"})
        a.insert(0, "by", by)
        rows.append(a)
    return pd.concat(rows, ignore_index=True)


def inconsistencies(df):
    bad = df[(df.weight > df.ub + 1e-6) | ((df.status == "optimal") & (df.weight > df.low + 1e-6))]
    return bad.groupby(["graph", "status", "low", "up"], dropna=False)["weight"].max().reset_index()


# --------------------------------------------------------------------------- plotting
def import_mpl():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.lines import Line2D
        return plt, Line2D
    except ImportError:
        print("matplotlib not installed -> no plots (pip install matplotlib)")
        return None, None


def hbox(ax, data):
    kw = dict(showmeans=True, patch_artist=True, showfliers=False)
    try:
        return ax.boxplot(data, orientation="horizontal", **kw)
    except TypeError:                       # matplotlib < 3.10
        return ax.boxplot(data, vert=False, **kw)


def make_plots(gm, order, outdir, label):
    plt, Line2D = import_mpl()
    if plt is None:
        return
    cmap = plt.get_cmap("tab20")
    COL = {m: cmap(i % 20) for i, m in enumerate(order)}
    types = ordered("gtype", gm.gtype.unique())
    sizes = ordered("size_class", gm.size_class.unique())
    denss = ordered("dens_class", gm.dens_class.unique())

    def sty(m):
        w = m.startswith("Warm ")
        return dict(color=COL[m], ls="--" if w else "-", marker="s" if w else "o", ms=4)

    def grid(n, w=4.6, h=3.6):
        c = min(3, n)
        r = int(np.ceil(n / c))
        fig, axes = plt.subplots(r, c, figsize=(w * c, h * r), squeeze=False)
        flat = axes.ravel().tolist()
        for ax in flat[n:]:
            ax.axis("off")
        return fig, flat[:n]

    def save(fig, name, legend=False, title=True):
        if title:
            fig.suptitle(f"[{label}] " + name.rsplit(".", 1)[0], fontsize=9, x=0.01, ha="left", color="gray")
        if legend:
            fig.legend(handles=[Line2D([0], [0], label=m, **sty(m)) for m in order], loc="lower center",
                       ncol=min(6, len(order)), fontsize=8, frameon=False)
            fig.tight_layout(rect=[0, 0.07 + 0.03 * (len(order) // 6), 1, 0.97])
        else:
            fig.tight_layout(rect=[0, 0, 1, 0.97])
        fig.savefig(os.path.join(outdir, name), dpi=140)
        plt.close(fig)

    subsets = [("ALL", gm)] + [(f"type: {t}", gm[gm.gtype == t]) for t in types] + \
              [(f"size: {s}", gm[gm.size_class == s]) for s in sizes] + \
              [(f"density: {d}", gm[gm.dens_class == d]) for d in denss]

    # 01 distributions
    fig, axs = plt.subplots(1, 3, figsize=(17, 0.38 * len(order) + 2.5))
    for ax, (col, lab, lg) in zip(axs, [("mean_gap", "gap to reference (%) per graph", False),
                                        ("ttime", "time per run (s, log)", True),
                                        ("cv", "trial-to-trial CV of weight (%)", False)]):
        bp = hbox(ax, [gm.loc[gm.method == m, col].dropna() for m in order])
        for p, m in zip(bp["boxes"], order):
            p.set_facecolor(COL[m])
        if ax is axs[0]:
            ax.set_yticks(range(1, len(order) + 1))
            ax.set_yticklabels(order)
        else:
            ax.tick_params(labelleft=False)
        ax.invert_yaxis()
        ax.set_xlabel(lab)
        if lg:
            ax.set_xscale("log")
        ax.grid(alpha=.3)
    save(fig, "01_distributions.png")

    # 02 heatmaps method x groups
    def composite(col, groupings):
        cols, seps = {"ALL": gm.groupby("method")[col].mean()}, []
        for by, pref in groupings:
            seps.append(len(cols))
            for v in ordered(by, gm[by].dropna().unique()):
                cols[f"{pref}: {v}"] = gm[gm[by] == v].groupby("method")[col].mean()
        return pd.DataFrame(cols).reindex(order), seps

    def heat(col, title, name, fmt, cmap_name, groupings, log=False):
        piv, seps = composite(col, groupings)
        v = piv.values.astype(float)
        cv = np.log10(np.maximum(v, 1e-9)) if log else v
        rng = np.nanmax(cv, 0) - np.nanmin(cv, 0)
        norm = (cv - np.nanmin(cv, 0)) / np.where(rng == 0, 1, rng)
        fig, ax = plt.subplots(figsize=(0.95 * piv.shape[1] + 3.5, 0.42 * len(order) + 2.2))
        ax.imshow(norm, cmap=cmap_name, aspect="auto", vmin=0, vmax=1)
        ax.set_xticks(range(piv.shape[1]))
        ax.set_xticklabels(piv.columns, rotation=40, ha="right", fontsize=8)
        ax.set_yticks(range(len(order)))
        ax.set_yticklabels(order)
        for s in seps:
            ax.axvline(s - .5, color="white", lw=4)
        for i in range(v.shape[0]):
            for j in range(v.shape[1]):
                if not np.isnan(v[i, j]):
                    ax.text(j, i, fmt.format(v[i, j]), ha="center", va="center", fontsize=7.5)
        ax.set_title(title + "  (colour normalised per column)", fontsize=10)
        save(fig, name, title=False)

    coarse = [("gtype", "type"), ("size_class", "size"), ("dens_class", "dens")]
    fine = [("N", "N"), ("density", "dens")]
    for col, t, nm, fmt, cm, lg in [
        ("mean_gap", "Mean gap to reference (%)", "02_heat_gap", "{:.2f}", "RdYlGn_r", False),
        ("mean_gap_ub", "Mean gap to upper bound (%)", "02_heat_gap_ub", "{:.2f}", "RdYlGn_r", False),
        ("hit_rate", "Fraction of runs reaching the reference", "02_heat_hit", "{:.2f}", "RdYlGn", False),
        ("ttime", "Mean time per run (s)", "02_heat_time", "{:.3g}", "RdYlGn_r", True),
        ("rank", "Mean rank (1 = best)", "02_heat_rank", "{:.1f}", "RdYlGn_r", False)]:
        heat(col, t, nm + ".png", fmt, cm, coarse, lg)
    heat("mean_gap", "Mean gap (%) by exact N and density", "02b_heat_gap_by_N_density.png", "{:.2f}",
         "RdYlGn_r", fine)
    heat("ttime", "Mean time (s) by exact N and density", "02b_heat_time_by_N_density.png", "{:.3g}",
         "RdYlGn_r", fine, log=True)

    # 03 quality vs time
    def pareto(ax, sub, title):
        s = sub.groupby("method").agg(t=("ttime", "mean"), g=("mean_gap", "mean"))
        for m, r in s.iterrows():
            ax.scatter(r.t, r.g, color=COL[m], marker="s" if m.startswith("Warm ") else "o", s=45, zorder=3)
            ax.annotate(abbr(m), (r.t, r.g), fontsize=6.5, xytext=(3, 3), textcoords="offset points")
        f = s.sort_values("t")
        front = f[f.g < f.g.cummin().shift(fill_value=np.inf)]
        ax.step(front.t, front.g, where="post", color="k", lw=1, alpha=.5)
        ax.set_xscale("log")
        ax.set_xlabel("mean time (s)")
        ax.set_ylabel("mean gap (%)")
        ax.set_title(title, fontsize=9)
        ax.grid(alpha=.3)

    fig, axes = grid(len(subsets), 4.6, 3.8)
    for ax, (t, sub) in zip(axes, subsets):
        pareto(ax, sub, t)
    save(fig, "03_quality_vs_time.png")

    # 04 scaling: rows = gap/time/hit, columns = ALL + types, one figure per size descriptor
    cols = [("ALL", gm)] + [(t, gm[gm.gtype == t]) for t in types]
    metrics = [("mean_gap", "mean gap (%)", False), ("ttime", "mean time (s)", True), ("hit_rate", "hit rate", False)]
    for xcol, xlab, nm in [("N", "N (vertices)", "04_scaling_vs_N.png"), ("density", "density", "04_scaling_vs_density.png"),
                           ("E", "E (edges)", "04_scaling_vs_E.png"), ("avg_deg", "average degree", "04_scaling_vs_avgdeg.png")]:
        fig, axes = plt.subplots(3, len(cols), figsize=(3.3 * len(cols), 9.5), squeeze=False)
        for j, (t, sub) in enumerate(cols):
            for i, (ycol, ylab, lg) in enumerate(metrics):
                ax = axes[i, j]
                for m, s in sub.groupby("method"):
                    a = s.groupby(xcol)[ycol].mean().sort_index()
                    ax.plot(a.index, a.values, **sty(m))
                ax.set_xscale("log")
                if lg:
                    ax.set_yscale("log")
                if i == 0:
                    ax.set_title(t, fontsize=9)
                if i == 2:
                    ax.set_xlabel(xlab)
                if j == 0:
                    ax.set_ylabel(ylab)
                ax.grid(alpha=.3)
        save(fig, nm, legend=True)

    # 05 ECDF
    fig, axes = grid(len(subsets), 4.6, 3.6)
    for ax, (t, sub) in zip(axes, subsets):
        for m, s in sub.groupby("method"):
            x = np.sort(s["mean_gap"].values)
            ax.step(x, np.arange(1, len(x) + 1) / len(x), where="post", color=COL[m],
                    ls="--" if m.startswith("Warm ") else "-")
        ax.set_title(t, fontsize=9)
        ax.set_xlabel("gap to reference (%)")
        ax.set_ylabel("fraction of graphs <= x")
        ax.grid(alpha=.3)
    save(fig, "05_gap_ecdf.png", legend=True)

    # 06 rank / wins
    s = summarize(gm, ["method"]).set_index("method").reindex(order)
    fig, axs = plt.subplots(1, 2, figsize=(14, 0.35 * len(order) + 2.5))
    sd = gm.groupby("method")["rank"].std().reindex(order)
    axs[0].barh(order, s["mean_rank"], xerr=sd, color=[COL[m] for m in order], alpha=.85)
    axs[0].set_xlabel("mean rank (lower is better, bar = std)")
    axs[1].barh(order, s["wins"], color=[COL[m] for m in order], alpha=.85)
    axs[1].set_xlabel("graphs where method has the best mean gap (ties count)")
    axs[1].tick_params(labelleft=False)
    for ax in axs:
        ax.invert_yaxis()
        ax.grid(alpha=.3)
    save(fig, "06_rank_wins.png")

    # 07 pairwise
    W = pairwise_wins(gm, order)
    fig, ax = plt.subplots(figsize=(0.55 * len(order) + 4, 0.55 * len(order) + 3))
    ax.imshow(W.values.astype(float), cmap="RdYlGn", vmin=0, vmax=1)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(order, rotation=60, ha="right", fontsize=8)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order, fontsize=8)
    for i in range(len(order)):
        for j in range(len(order)):
            if not np.isnan(W.values[i, j]):
                ax.text(j, i, f"{W.values[i, j]:.2f}", ha="center", va="center", fontsize=6.5)
    ax.set_title("fraction of graphs where ROW beats COLUMN (lower mean gap)", fontsize=10)
    save(fig, "07_pairwise_wins.png", title=False)

    # 08 mean vs best run, gap to UB
    fig, axs = plt.subplots(1, 2, figsize=(14, 0.35 * len(order) + 2.5))
    y = np.arange(len(order))
    axs[0].barh(y - .2, s["mean_gap"], .4, label="mean over runs", color="tab:blue")
    axs[0].barh(y + .2, s["best_run_gap"], .4, label="best single run", color="tab:green")
    axs[0].set_yticks(y)
    axs[0].set_yticklabels(order)
    axs[0].set_xlabel("gap to reference (%)")
    axs[0].legend()
    axs[1].barh(y, s["mean_gap_ub"], color="tab:orange")
    axs[1].set_yticks(y)
    axs[1].tick_params(labelleft=False)
    axs[1].set_xlabel("mean gap to upper bound (%)  (worst-case distance from true optimum)")
    for ax in axs:
        ax.invert_yaxis()
        ax.grid(alpha=.3)
    save(fig, "08_mean_vs_best_and_ub.png")

    # 09 best method per (type, N, density) cell
    bc = best_cells(gm)
    Ns = sorted(bc.N.unique())
    Ds = sorted(bc.density.unique())
    fig, axes = grid(len(types), max(4.6, 1.5 * len(Ns) + 1.5), max(3.4, 0.95 * len(Ds) + 1.5))
    vmax = max(bc.mean_gap.max(), 1e-9)
    for ax, t in zip(axes, types):
        sub = bc[bc.gtype == t]
        val = sub.pivot(index="density", columns="N", values="mean_gap").reindex(index=Ds, columns=Ns)
        nm = sub.pivot(index="density", columns="N", values="method").reindex(index=Ds, columns=Ns)
        ax.imshow(val.values.astype(float), cmap="RdYlGn_r", vmin=0, vmax=vmax, aspect="auto")
        ax.set_xticks(range(len(Ns)))
        ax.set_xticklabels(Ns)
        ax.set_yticks(range(len(Ds)))
        ax.set_yticklabels(Ds)
        ax.set_xlabel("N")
        ax.set_ylabel("density")
        ax.set_title(t, fontsize=9)
        for i in range(len(Ds)):
            for j in range(len(Ns)):
                if isinstance(nm.values[i, j], str):
                    ax.text(j, i, f"{abbr(nm.values[i, j])}\n{val.values[i, j]:.2f}%", ha="center",
                            va="center", fontsize=7)
    save(fig, "09_best_method_per_cell.png")
    print(f"  plots -> {outdir}/")


def plot_warm_vs_cold(wc, outdir):
    plt, _ = import_mpl()
    if plt is None or wc.empty:
        return
    for col, title, nm, fmt, cm in [("mean_gain_pp", "Gap reduction from warm start (pp, >0 = warm better)",
                                     "gain", "{:.2f}", "RdYlGn"),
                                    ("mean_extra_time_s", "Extra time of warm start incl. GW prep (s)",
                                     "extra_time", "{:.3g}", "RdYlGn_r"),
                                    ("warm_better_frac", "Fraction of graphs where warm beats cold",
                                     "better_frac", "{:.2f}", "RdYlGn")]:
        p = wc.assign(c=wc["by"].map({"ALL": "", "gtype": "type: ", "size_class": "size: ",
                                      "dens_class": "dens: "}) + wc["group"].astype(str))
        p = p.pivot(index="base_method", columns="c", values=col)
        cols = ["ALL"] + [c for pref, by in [("type: ", "gtype"), ("size: ", "size_class"), ("dens: ", "dens_class")]
                          for v in ordered(by, wc[wc["by"] == by]["group"]) for c in [pref + str(v)] if c in p]
        p = p[[c for c in cols if c in p]]
        v = p.values.astype(float)
        fig, ax = plt.subplots(figsize=(0.95 * p.shape[1] + 3, 0.5 * len(p) + 2.2))
        lim = np.nanmax(np.abs(v)) or 1
        ax.imshow(v, cmap=cm, vmin=-lim if col == "mean_gain_pp" else np.nanmin(v),
                  vmax=lim if col == "mean_gain_pp" else np.nanmax(v), aspect="auto")
        ax.set_xticks(range(p.shape[1]))
        ax.set_xticklabels(p.columns, rotation=40, ha="right", fontsize=8)
        ax.set_yticks(range(len(p)))
        ax.set_yticklabels(p.index)
        for i in range(v.shape[0]):
            for j in range(v.shape[1]):
                if not np.isnan(v[i, j]):
                    ax.text(j, i, fmt.format(v[i, j]), ha="center", va="center", fontsize=8)
        ax.set_title(title, fontsize=10)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, f"warm_vs_cold_{nm}.png"), dpi=140)
        plt.close(fig)
    print(f"  plots -> {outdir}/")


# --------------------------------------------------------------------------- reporting
def show(title, d, n=80):
    print(f"\n=== {title} ===")
    with pd.option_context("display.width", 250, "display.max_columns", 60, "display.max_rows", 500,
                           "display.float_format", "{:.3f}".format):
        print(d.head(n).to_string() if len(d) else "(empty)")


def run_group(gm, label, outdir, plots):
    os.makedirs(outdir, exist_ok=True)
    print(f"\n{'#' * 100}\n# {label.upper()}  ({gm.method.nunique()} methods, {gm.graph.nunique()} graphs)\n{'#' * 100}")
    per_g = gm.groupby("graph")["method"].nunique()
    if per_g.nunique() > 1:
        print(f"[!] methods per graph differ ({per_g.min()}..{per_g.max()}): partial run? ranks/wins are only "
              f"comparable on graphs where all methods ran")

    overall = summarize(gm, ["method"])
    order = overall["method"].tolist()
    tables = {
        "summary_overall": overall,
        "summary_by_type": summarize(gm, ["gtype", "method"]),
        "summary_by_size_class": summarize(gm, ["size_class", "method"]),
        "summary_by_density_class": summarize(gm, ["dens_class", "method"]),
        "summary_by_N": summarize(gm, ["N", "method"]),
        "summary_by_density": summarize(gm, ["density", "method"]),
        "summary_by_type_N_density": summarize(gm, ["gtype", "N", "density", "method"]),
        "best_method_per_cell": best_cells(gm),
        "per_graph_method": gm,
        "pairwise_wins": pairwise_wins(gm, order).reset_index(),
    }
    for name, d in tables.items():
        d.to_csv(os.path.join(outdir, f"{name}.csv"), index=False)

    show(f"[{label}] OVERALL (sorted by mean gap)", overall.set_index("method"))
    for by, nm in [("gtype", "graph type"), ("size_class", "size class (N)"), ("dens_class", "density class"),
                   ("N", "N"), ("density", "density")]:
        show(f"[{label}] mean gap to reference (%) by {nm}", pivot(gm, by, "mean_gap").reindex(order))
    for col, title in [("hit_rate", "fraction of runs reaching the reference"), ("mean_rank", "mean rank"),
                       ("wins", "graphs won"), ("mean_gap_ub", "mean gap to upper bound (%)"),
                       ("mean_time", "mean time per run (s, excl. GW prep)")]:
        show(f"[{label}] {title} by graph type",
             tables["summary_by_type"].pivot(index="method", columns="gtype", values=col).reindex(order))

    try:
        from scipy.stats import friedmanchisquare
        piv = gm.pivot_table(index="graph", columns="method", values="mean_gap").dropna()
        if piv.shape[0] >= 3 and piv.shape[1] >= 3:
            st, p = friedmanchisquare(*[piv[c] for c in piv.columns])
            print(f"\n[{label}] Friedman test on mean gap ({piv.shape[0]} graphs x {piv.shape[1]} methods): "
                  f"chi2={st:.2f}, p={p:.3g}")
    except ImportError:
        pass
    if plots:
        make_plots(gm, order, outdir, label)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+", help="CSV(s) from benchmark_all.py")
    ap.add_argument("--bounds-root", default=".")
    ap.add_argument("--out-dir", default="analysis")
    ap.add_argument("--no-plots", action="store_true")
    ap.add_argument("--dens-bins", type=float, nargs="*", default=[0.075, 0.3],
                    help="density thresholds (target density = D/1000) separating sparse|medium|dense "
                         "(default 0.075 0.3)")
    ap.add_argument("--size-bins", type=float, nargs="*", default=None,
                    help="N thresholds separating small|medium|large (default: adaptive thirds of the N values)")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    df = attach_reference(load_results(args.results, args.size_bins, args.dens_bins), load_bounds(args.bounds_root))
    print(f"\n{len(df)} runs | {df.graph.nunique()} graphs | {df.method.nunique()} methods "
          f"({df[~df.is_warm].method.nunique()} cold, {df[df.is_warm].method.nunique()} warm)")
    nb = df[df.status == "no_bounds"].graph.nunique()
    if nb:
        print(f"[!] {nb} graph(s) not proven optimal -> reference = best known (max of MIP low and best weight seen)")

    inv = graph_inventory(df)
    inv.to_csv(os.path.join(args.out_dir, "graph_inventory.csv"), index=False)
    show("Graph inventory: number of graphs by type / density (rows) and N (columns)",
         inv.pivot_table(index=["gtype", "density"], columns="N", values="graph", aggfunc="count", fill_value=0))
    show("Bound tightness by graph type (MIP/GW): how many proven optimal, mean gap between low and up",
         inv.groupby("gtype").agg(graphs=("graph", "size"), optimal=("status", lambda s: (s == "optimal").sum()),
                                  mean_bound_gap_pct=("bound_gap_pct", "mean"),
                                  max_bound_gap_pct=("bound_gap_pct", "max")))
    show("Bound tightness by N", inv.groupby("N").agg(
        graphs=("graph", "size"), optimal=("status", lambda s: (s == "optimal").sum()),
        mean_bound_gap_pct=("bound_gap_pct", "mean")))
    bad = inconsistencies(df)
    bad.to_csv(os.path.join(args.out_dir, "bounds_inconsistencies.csv"), index=False)
    if len(bad):
        show("!! Runs beating a proven optimum / upper bound (check bounds vs graphs)", bad)

    plots = not args.no_plots
    for label, mask in [("cold", ~df.is_warm), ("warm", df.is_warm)]:
        sub = df[mask]
        if sub.empty:
            print(f"\n(no {label} runs found)")
            continue
        run_group(per_graph_method(sub), label, os.path.join(args.out_dir, label), plots)

    if df.is_warm.any() and (~df.is_warm).any():
        wc = warm_vs_cold(per_graph_method(df))
        d = os.path.join(args.out_dir, "warm_vs_cold")
        os.makedirs(d, exist_ok=True)
        wc.to_csv(os.path.join(d, "warm_vs_cold.csv"), index=False)
        show("Warm vs cold, all graphs (gain_pp > 0 => warm better)", wc[wc["by"] == "ALL"].drop(columns=["by"]))
        show("Warm vs cold by graph type", wc[wc["by"] == "gtype"].drop(columns=["by"]))
        if plots:
            plot_warm_vs_cold(wc, d)
    print(f"\nEverything written to {args.out_dir}/")


if __name__ == "__main__":
    main()