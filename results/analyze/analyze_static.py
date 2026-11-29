"""
Simplified analysis of benchmark_all.py results.

  python3 analyze_results_simple.py bench.csv [bench_warm.csv ...] --bounds-root <root> --out-dir analysis
  python3 analyze_results_simple.py bench.csv --list-params                      # show config parameters per algorithm

Metrics (per graph x method; first averaged over repetitions, then over configurations with equal weight):
  gap      = 100 * (ref - weight) / ref   [%]   ref = proven optimum, otherwise max(MIP lower bound, best weight seen)
  gap_ub   = 100 * (ub - weight) / ub     [%]   ub = optimum if proven, otherwise the upper bound from the bounds
             files (min of the SDP bound and the best MIP upper bound) -> worst-case distance from the true optimum
  hit_rate = fraction of runs with weight >= ref
  std_gap  = standard deviation of gap across repetitions [pp]
  time     = run time [s] (Warm variants include the Goemans-Williamson preparation)
  rank     = rank of the method on the graph by mean gap (1 = best, ties get the average rank)

Statistical tests (separately for the cold and warm groups; only graphs on which ALL methods ran):
  Friedman  -> are there any differences between the methods at all?
  Nemenyi   -> critical difference CD: methods whose average ranks differ by more than CD differ significantly
Warm vs cold: paired Wilcoxon signed-rank test over graphs, one test per algorithm, Holm correction across algorithms.

Graphs not named N<n>_<TYPE>_D<d>_E<e>_<i> are ignored.
Bounds: every *bounds*.csv under --bounds-root with columns filename,low,up[,gap,opt] (opt==1 -> low is optimal).

Splitting algorithms (by default all configurations of an algorithm are averaged into ONE method).
Config strings are parsed as `name=value` pairs, e.g. "k=2,mode=1,T0=0.5".
  --split-mode [ALGO ...]        split by `mode` (readable labels in CONFIG_LABELS); no names = algorithms in CONFIG_LABELS
  --split-param "ALGO:P1,P2"     split ALGO by the listed parameters (jointly); other parameters stay averaged
  --split-param "ALGO:*"         split ALGO by ALL its parameters (every distinct config = separate method)
  --split-param                  (no arguments) the same for EVERY algorithm
  --split-param "ALGO:T0" "ALGO2:k"   several algorithms at once; give a parameter in a separate run for one-at-a-time
Splitting applies to rankings, Friedman/Nemenyi and warm vs cold alike (Warm X is paired with X per split).
Dropping configs:
  --exclude "ALGO:REGEX"         drop configs of ALGO whose config string matches REGEX (document it in the thesis!)
Put these options AFTER the result CSVs, otherwise they swallow them.
"""
import argparse
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

NAME_RE = re.compile(r"N(\d+)_(.+?)_D(\d+)_E(\d+)(?:WG)?(?:_(\d+))?$", re.IGNORECASE)
PARAM_RE = re.compile(r"([A-Za-z_][\w.\-]*)\s*=\s*([^\s,;|]+)")
# Readable names of `mode` values: {"<algorithm as in CSV>": {"mode=<x>": "label"}}
CONFIG_LABELS = {
    "LocalSearch": {"mode=0": "1-flip", "mode=1": "K-Flip", "mode=2": "KN"},
    "TabuSearch": {"mode=0": "Short-Term", "mode=1": "Short+Long-Term"},
}


def graph_key(s):
    b = os.path.basename(str(s).strip().replace("\\", "/"))
    return re.sub(r"\.graph$", "", b, flags=re.I).lower()


def parse_name(key):
    m = NAME_RE.match(key)
    return (int(m[1]), m[2].lower(), int(m[3])) if m else None


def config_params(config):
    """'k=2,mode=1' -> {'k': '2', 'mode': '1'} (order of appearance kept)."""
    return dict(PARAM_RE.findall(str(config)))


def value_label(algo, key, val):
    if key == "mode":
        return CONFIG_LABELS.get(algo, {}).get(f"mode={val}", f"mode={val}")
    return f"{key}={val}"


def parse_split_specs(split_modes, split_params):
    """-> {algo: [param names]} ('*' = all parameters). `--split-mode` is shorthand for splitting by `mode`."""
    specs = {}
    if split_modes is not None:
        for a in (split_modes or list(CONFIG_LABELS)):
            specs.setdefault(a, []).append("mode")
    for s in split_params or []:
        algo, _, keys = s.partition(":")
        ks = [k.strip() for k in keys.split(",") if k.strip()] or ["*"]
        specs.setdefault(algo.strip(), []).extend(ks)
    return {a: list(dict.fromkeys(k)) for a, k in specs.items()}


# ------------------------------------------------------------------ loading
def load_bounds(root):
    files = sorted(glob.glob(os.path.join(root, "**", "*bounds*.csv"), recursive=True))
    if not files:
        sys.exit(f"No *bounds*.csv under {root}")
    frames = []
    for f in files:
        d = pd.read_csv(f)
        d.columns = [c.strip().lower() for c in d.columns]
        if not {"filename", "low", "up"} <= set(d.columns):
            continue
        d["key"] = d["filename"].map(graph_key)
        d["opt"] = pd.to_numeric(d.get("opt", 0), errors="coerce").fillna(0).astype(int)
        frames.append(d[["key", "low", "up", "opt"]])
    b = pd.concat(frames, ignore_index=True)
    return b.groupby("key", as_index=False).agg(low=("low", "max"), up=("up", "min"), opt=("opt", "max"))


def load_results(paths, split_modes=None, exclude=None, split_params=None):
    """split_modes: None = off, [] = algorithms from CONFIG_LABELS, else the named ones.
    split_params: ["ALGO:P1,P2", "ALGO2:*", ...].  exclude: ["ALGO:REGEX", ...]."""
    df = pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
    df = df.dropna(subset=["weight"]).copy()
    df["key"] = df["graph"].map(graph_key)
    parsed = {k: parse_name(k) for k in df["key"].unique()}
    df = df[df["key"].map(lambda k: parsed[k] is not None)].copy()
    if df.empty:
        sys.exit("No runs left after filtering by graph name")
    df["is_warm"] = df["method"].str.startswith("Warm ")
    df["algo"] = df["method"].str.replace(r"^Warm ", "", regex=True)      # algorithm without splitting suffix
    df["base_method"] = df["algo"]

    for spec in exclude or []:
        algo, _, rx = spec.partition(":")
        drop = (df["algo"] == algo.strip()) & df["config"].astype(str).str.contains(rx, regex=True)
        print(f"Excluding {int(drop.sum())} run(s) of {algo.strip()} with config matching /{rx}/")
        df = df[~drop].copy()

    df["N"] = df["key"].map(lambda k: parsed[k][0])
    df["gtype"] = df["key"].map(lambda k: parsed[k][1])
    df["density"] = df["key"].map(lambda k: parsed[k][2] / 1000)   # D in the name = target density in per-mille

    if split_params is not None and len(split_params) == 0:      # bare --split-param: every algorithm, all parameters
        split_params = [f"{a}:*" for a in sorted(df["algo"].unique())]
    specs = parse_split_specs(split_modes, split_params)
    if specs:
        params = df["config"].map(config_params)
        suffix = pd.Series("", index=df.index)
        for algo, keys in specs.items():
            sel = df["algo"] == algo
            if not sel.any():
                print(f"[!] split: no such algorithm in the data: {algo!r}; available: {sorted(df['algo'].unique())}")
                continue
            ps = params[sel]
            missing = [k for k in keys if k != "*" and not ps.map(lambda p, k=k: k in p).any()]
            if missing:
                print(f"[!] split: {algo}: no config has parameter(s) {missing}; "
                      f"available: {sorted({k for p in ps for k in p})}")

            def suf(p, algo=algo, keys=keys):
                ks = list(p) if "*" in keys else [k for k in keys if k in p]
                return " [" + ", ".join(value_label(algo, k, p[k]) for k in ks) + "]" if ks else ""

            suffix.loc[sel] = ps.map(suf)
        df["base_method"] = df["algo"] + suffix      # keeps warm-vs-cold pairing per split
        df["method"] = np.where(df["is_warm"], "Warm ", "") + df["base_method"]
        print(f"Split: {df['method'].nunique()} methods after splitting")
        if df["method"].nunique() > 30:
            print("[!] more than 30 methods - rankings and tests get hard to read; consider splitting fewer parameters")

    prep = pd.to_numeric(df["gw_prep_s"], errors="coerce").fillna(0) if "gw_prep_s" in df else 0
    df["time"] = df["time_s"] + prep
    return df


def list_params(df):
    """Print the config parameters (and their values) of every algorithm."""
    print("Config parameters per algorithm (use with --split-param \"ALGO:PARAM\"):")
    for algo, s in df.groupby("algo"):
        vals = {}
        for cfg in s["config"].astype(str).unique():
            for k, v in config_params(cfg).items():
                vals.setdefault(k, set()).add(v)

        def key(x):
            try:
                return (0, float(x), x)
            except ValueError:
                return (1, 0.0, x)

        desc = "; ".join(f"{k}: {{{', '.join(sorted(v, key=key))}}}" for k, v in vals.items()) or "(no parameters)"
        print(f"  {algo}  [{s['config'].nunique()} configs]  {desc}")


def attach_reference(df, b):
    df = df.merge(b, on="key", how="left")
    seen = df.groupby("key")["weight"].transform("max")
    proven = df["opt"].fillna(0).eq(1)
    df["proven"] = proven
    df["ref"] = np.where(proven, df["low"], np.fmax(df["low"].fillna(-np.inf), seen))
    df["gap"] = 100 * (df["ref"] - df["weight"]) / df["ref"]
    df["ub"] = np.where(proven, df["low"], df["up"])
    df["gap_ub"] = 100 * (df["ub"] - df["weight"]) / df["ub"]
    df["hit"] = (df["weight"] >= df["ref"] - 1e-9).astype(float)
    return df


# ------------------------------------------------------------------ aggregation
KEYS = ["graph", "gtype", "N", "density", "method", "base_method", "is_warm"]


def per_graph_method(df):
    cfg = df.groupby(KEYS + ["config"], dropna=False).agg(
        gap=("gap", "mean"), gap_ub=("gap_ub", "mean"), std_gap=("gap", "std"), hit=("hit", "mean"),
        time=("time", "mean")).reset_index()
    gm = cfg.groupby(KEYS, dropna=False).agg(
        gap=("gap", "mean"), gap_ub=("gap_ub", "mean"), std_gap=("std_gap", "mean"), hit_rate=("hit", "mean"),
        time=("time", "mean")).reset_index()
    gm["rank"] = gm.groupby("graph")["gap"].rank(method="average")
    return gm


def summarize(gm, by):
    s = gm.groupby(by).agg(graphs=("graph", "nunique"), mean_gap=("gap", "mean"), mean_gap_ub=("gap_ub", "mean"),
                           std_gap=("std_gap", "mean"),
                           hit_rate=("hit_rate", "mean"), mean_rank=("rank", "mean"),
                           mean_time=("time", "mean"), median_time=("time", "median")).reset_index()
    return s.sort_values([c for c in by if c != "method"] + ["mean_gap"]).reset_index(drop=True)


def bound_tightness(df):
    """Per graph type: how many graphs have a proven optimum and how far the upper bound is above the reference
    (100 * (ub - ref) / ub; 0 for proven optima). Tells how much the gap_ub of any method can be trusted."""
    g = df.drop_duplicates("graph").copy()
    g["bound_gap_pct"] = 100 * (g["ub"] - g["ref"]) / g["ub"]
    return g.groupby("gtype").agg(graphs=("graph", "size"), proven=("proven", "sum"),
                                  mean_bound_gap_pct=("bound_gap_pct", "mean"),
                                  max_bound_gap_pct=("bound_gap_pct", "max")).reset_index()


# ------------------------------------------------------------------ tests
def friedman_nemenyi(gm, alpha):
    """Friedman test + Nemenyi critical difference. Blocks = graphs, treatments = methods, value = mean gap.
    Returns None when there are fewer than 3 graphs or 3 methods with complete results."""
    from scipy.stats import friedmanchisquare, studentized_range
    piv = gm.pivot_table(index="graph", columns="method", values="gap").dropna()
    n, k = piv.shape
    if n < 3 or k < 3:
        return None
    chi2, p = friedmanchisquare(*[piv[c] for c in piv.columns])
    ranks = piv.rank(axis=1).mean().sort_values()
    q = studentized_range.ppf(1 - alpha, k, np.inf) / np.sqrt(2)
    cd = q * np.sqrt(k * (k + 1) / (6 * n))
    out = pd.DataFrame({"method": ranks.index, "avg_rank": ranks.values,
                        "mean_gap": piv.mean()[ranks.index].values})
    out["indistinguishable_from_best"] = out["avg_rank"] - out["avg_rank"].iloc[0] <= cd
    return dict(n=n, k=k, chi2=chi2, p=p, cd=cd, ranks=out)


def plot_ranks(res, path, label):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    r = res["ranks"]
    fig, ax = plt.subplots(figsize=(7, 0.35 * len(r) + 1.8))
    ax.barh(r["method"], r["avg_rank"], color="tab:blue", alpha=.85)
    best = r["avg_rank"].iloc[0]
    ax.axvline(best + res["cd"], color="red", ls="--", label=f"best + CD ({res['cd']:.2f})")
    ax.invert_yaxis()
    ax.set_xlabel("average Friedman rank (lower = better)")
    ax.set_title(f"[{label}] Friedman p={res['p']:.3g}, {res['n']} graphs x {res['k']} methods", fontsize=9)
    ax.legend(fontsize=8)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def holm(p):
    """Holm step-down adjustment of p-values."""
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty(len(p))
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (len(p) - r) * p[i])
        adj[i] = min(1.0, run)
    return adj


def warm_vs_cold(gm):
    from scipy.stats import wilcoxon
    w, c = gm[gm.is_warm], gm[~gm.is_warm]
    m = w[["graph", "base_method", "gap", "time", "hit_rate"]].merge(
        c[["graph", "base_method", "gap", "time", "hit_rate"]], on=["graph", "base_method"], suffixes=("_warm", "_cold"))
    rows = []
    for a, s in m.groupby("base_method"):
        d = s["gap_cold"] - s["gap_warm"]                 # > 0 => warm is better
        try:
            p = float(wilcoxon(d).pvalue) if (d.abs() > 1e-12).any() else 1.0
        except ValueError:
            p = 1.0
        rows.append(dict(method=a, graphs=len(s), gap_cold=s["gap_cold"].mean(), gap_warm=s["gap_warm"].mean(),
                         gain_pp=d.mean(), warm_better_frac=(d > 1e-12).mean(),
                         hit_cold=s["hit_rate_cold"].mean(), hit_warm=s["hit_rate_warm"].mean(),
                         extra_time_s=(s["time_warm"] - s["time_cold"]).mean(), p=p))
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out["p"].values)
    return out


# ------------------------------------------------------------------ reporting
def show(title, d):
    print(f"\n=== {title} ===")
    with pd.option_context("display.width", 200, "display.max_columns", 40, "display.float_format", "{:.3f}".format):
        print(d.to_string(index=False) if len(d) else "(empty)")


def run_group(gm, label, outdir, alpha, plots):
    os.makedirs(outdir, exist_ok=True)
    print(f"\n{'#' * 80}\n# {label.upper()} ({gm.method.nunique()} methods, {gm.graph.nunique()} graphs)\n{'#' * 80}")
    overall = summarize(gm, ["method"])
    tables = {"summary_overall": overall, "summary_by_type": summarize(gm, ["gtype", "method"]),
              "summary_by_N": summarize(gm, ["N", "method"]), "summary_by_density": summarize(gm, ["density", "method"]),
              "per_graph_method": gm}
    for k, d in tables.items():
        d.to_csv(os.path.join(outdir, f"{k}.csv"), index=False)
    show(f"[{label}] overall (sorted by mean gap)", overall)
    for by in ["gtype", "N", "density"]:
        p = gm.pivot_table(index="method", columns=by, values="gap", aggfunc="mean").reindex(overall["method"])
        show(f"[{label}] mean gap (%) by {by}", p.reset_index())

    try:
        res = friedman_nemenyi(gm, alpha)
    except ImportError:
        print("scipy not installed -> no statistical tests (pip install scipy)")
        return
    if res is None:
        print(f"[{label}] tests skipped (need >= 3 graphs and >= 3 methods with complete results)")
        return
    print(f"\n[{label}] Friedman: chi2={res['chi2']:.2f}, df={res['k'] - 1}, p={res['p']:.3g} "
          f"({res['n']} graphs x {res['k']} methods); Nemenyi CD (alpha={alpha:g}) = {res['cd']:.3f}")
    show(f"[{label}] average ranks", res["ranks"])
    res["ranks"].to_csv(os.path.join(outdir, "friedman_ranks.csv"), index=False)
    pd.DataFrame([dict(group=label, n_graphs=res["n"], k_methods=res["k"], chi2=res["chi2"], p=res["p"],
                       cd=res["cd"], alpha=alpha)]).to_csv(os.path.join(outdir, "friedman_summary.csv"), index=False)
    if plots:
        plot_ranks(res, os.path.join(outdir, "ranks_cd.png"), label)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+", help="CSV(s) from benchmark_all.py")
    ap.add_argument("--bounds-root", default=".")
    ap.add_argument("--out-dir", default="analysis")
    ap.add_argument("--alpha", type=float, default=0.05, help="significance level (default 0.05)")
    ap.add_argument("--no-plots", action="store_true")
    ap.add_argument("--list-params", action="store_true", help="print config parameters per algorithm and exit")
    ap.add_argument("--split-mode", nargs="*", default=None, metavar="ALGO",
                    help="split by `mode` (no names: algorithms in CONFIG_LABELS)")
    ap.add_argument("--split-param", nargs="*", default=None, metavar="ALGO:PARAMS",
                    help='split ALGO by parameters, e.g. "Simulated Annealing:T0" or "TabuSearch:mode,tenure" '
                         'or "Genetic:*" (all parameters); with no arguments: every algorithm by all parameters')
    ap.add_argument("--exclude", nargs="*", default=None, metavar="ALGO:REGEX",
                    help='drop configs of ALGO whose config string matches REGEX, e.g. "Simulated Annealing:T0=0.1"')
    args = ap.parse_args()

    if args.list_params:
        list_params(load_results(args.results))
        return

    os.makedirs(args.out_dir, exist_ok=True)
    df = attach_reference(load_results(args.results, args.split_mode, args.exclude, args.split_param),
                          load_bounds(args.bounds_root))
    g = df.drop_duplicates("graph")
    print(f"{len(df)} runs | {len(g)} graphs ({int(g.proven.sum())} with proven optimum) | "
          f"{df.method.nunique()} methods")
    if (~g.proven).any():
        print(f"[!] {int((~g.proven).sum())} graph(s) without proven optimum -> reference = best known")
    bad = df[df["weight"] > df["ub"] + 1e-6]
    if len(bad):
        print(f"[!] {bad.graph.nunique()} graph(s) have runs ABOVE the upper bound / proven optimum -> "
              f"check bounds vs graphs: {sorted(bad.graph.unique())[:5]}")
    bt = bound_tightness(df)
    bt.to_csv(os.path.join(args.out_dir, "bound_tightness.csv"), index=False)
    show("Bound tightness by graph type (bound_gap = 100*(ub-ref)/ub)", bt)

    for label, mask in [("cold", ~df.is_warm), ("warm", df.is_warm)]:
        if df[mask].empty:
            print(f"\n(no {label} runs found)")
            continue
        run_group(per_graph_method(df[mask]), label, os.path.join(args.out_dir, label), args.alpha, not args.no_plots)

    if df.is_warm.any() and (~df.is_warm).any():
        try:
            wc = warm_vs_cold(per_graph_method(df))
            wc.to_csv(os.path.join(args.out_dir, "warm_vs_cold.csv"), index=False)
            show("Warm vs cold (gain_pp > 0 => warm better; p_holm = Wilcoxon with Holm correction)", wc)
        except ImportError:
            print("scipy not installed -> no warm vs cold test")
    print(f"\nEverything written to {args.out_dir}/")


if __name__ == "__main__":
    main()