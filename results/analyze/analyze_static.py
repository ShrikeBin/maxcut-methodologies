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

No significance tests: methods are compared through gap, gap_ub, hit rate, rank and time (cold and warm groups
are ranked separately). Warm vs cold is a paired comparison of Warm X and X on the same graphs.

Graphs not named N<n>_<TYPE>_D<d>_E<e>_<i> are ignored.
Bounds: every *bounds*.csv under --bounds-root with columns filename,low,up[,gap,opt] (opt==1 -> low is optimal).

Splitting algorithms (by default all configurations of an algorithm are averaged into ONE method).
Config strings are parsed as `name=value` pairs, e.g. "k=2,mode=1,T0=0.5".
  --split-mode [ALGO ...]        split by `mode` (readable labels in CONFIG_LABELS); no names = algorithms in CONFIG_LABELS
  --split-param "ALGO:P1,P2"     split ALGO by the listed parameters (jointly); other parameters stay averaged
  --split-param "ALGO:*"         split ALGO by ALL its parameters (every distinct config = separate method)
  --split-param                  (no arguments) the same for EVERY algorithm
  --split-param "ALGO:T0" "ALGO2:k"   several algorithms at once; give a parameter in a separate run for one-at-a-time
Splitting applies to rankings and warm vs cold alike (Warm X is paired with X per split).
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


# ------------------------------------------------------------------ warm vs cold
def warm_vs_cold(gm):
    """Paired comparison of Warm X vs X on the same graphs (gain_pp = cold gap - warm gap; > 0 => warm is better)."""
    w, c = gm[gm.is_warm], gm[~gm.is_warm]
    m = w[["graph", "base_method", "gap", "time", "hit_rate"]].merge(
        c[["graph", "base_method", "gap", "time", "hit_rate"]], on=["graph", "base_method"], suffixes=("_warm", "_cold"))
    m["gain_pp"] = m["gap_cold"] - m["gap_warm"]
    m["extra_time"] = m["time_warm"] - m["time_cold"]
    out = m.groupby("base_method").agg(
        graphs=("graph", "nunique"), gap_cold=("gap_cold", "mean"), gap_warm=("gap_warm", "mean"),
        gain_pp=("gain_pp", "mean"), warm_better_frac=("gain_pp", lambda x: (x > 1e-12).mean()),
        hit_cold=("hit_rate_cold", "mean"), hit_warm=("hit_rate_warm", "mean"),
        extra_time_s=("extra_time", "mean")).reset_index()
    return out.rename(columns={"base_method": "method"})


# ------------------------------------------------------------------ reporting
def show(title, d):
    print(f"\n=== {title} ===")
    with pd.option_context("display.width", 200, "display.max_columns", 40, "display.float_format", "{:.3f}".format):
        print(d.to_string(index=False) if len(d) else "(empty)")


def run_group(gm, label, outdir):
    os.makedirs(outdir, exist_ok=True)
    print(f"\n{'#' * 80}\n# {label.upper()} ({gm.method.nunique()} methods, {gm.graph.nunique()} graphs)\n{'#' * 80}")
    per_g = gm.groupby("graph")["method"].nunique()
    if per_g.nunique() > 1:
        print(f"[!] methods per graph differ ({per_g.min()}..{per_g.max()}): partial run? ranks are only comparable "
              f"between methods that ran on the same graphs")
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+", help="CSV(s) from benchmark_all.py")
    ap.add_argument("--bounds-root", default=".")
    ap.add_argument("--out-dir", default="analysis")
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
        run_group(per_graph_method(df[mask]), label, os.path.join(args.out_dir, label))

    if df.is_warm.any() and (~df.is_warm).any():
        wc = warm_vs_cold(per_graph_method(df))
        wc.to_csv(os.path.join(args.out_dir, "warm_vs_cold.csv"), index=False)
        show("Warm vs cold (gain_pp > 0 => warm better)", wc)
    print(f"\nEverything written to {args.out_dir}/")


if __name__ == "__main__":
    main()