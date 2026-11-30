"""
Print basic per-algorithm results of benchmark_all.py as Markdown (tables only, no plots).
AI assistance: written with the assistance of Claude (Anthropic); reviewed and tested by the author.

  python3 print_basic_info.py bench.csv [bench_warm.csv ...] --bounds-root <root> > out.md

Standalone: the loading / reference / metric code is the same as in the interactive explorer, so the numbers
are identical to it. Methods are averaged over graphs (one row per algorithm), never per graph.
LocalSearch and TabuSearch are split by `mode` (labels in CONFIG_LABELS below), the other parameters of an
algorithm stay averaged. Cold and warm algorithms are ranked separately.

  --no-split              do not split anything (one row per algorithm)
  --split-mode ALGO ...   split by mode only the named algorithms instead of those in CONFIG_LABELS
  --split-param ALGO:P    split by any parameter, e.g. "Simulated Annealing:initial_temp" (see the library part below)
  --exclude ALGO:REGEX    drop configs of ALGO whose config string matches REGEX
  --decimals N            number of decimals (default 2)
"""
import argparse
import contextlib
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

# ====================================================================== analysis library (inlined)
NAME_RE = re.compile(r"N(\d+)_(.+?)_D(\d+)_E(\d+)(?:WG)?(?:_(\d+))?$", re.IGNORECASE)
PARAM_RE = re.compile(r"([A-Za-z_][\w.\-]*)\s*=\s*([^\s,;|]+)")
# Readable names of config fields: {"<algorithm as in CSV>" | "*": {"<field>=<val>": "label"}}
CONFIG_LABELS = {
    "LocalSearch": {"mode=0": "1-flip", "mode=1": "K-Flip", "mode=2": "KN"},
    "TabuSearch": {"mode=0": "Short-Term", "mode=1": "Short+Long-Term"},
    "Simulated Annealing": {"initial_temp=25": "Hotter", "initial_temp=5": "Colder"},
}


def graph_key(s):
    b = os.path.basename(str(s).strip().replace("\\", "/"))
    return re.sub(r"\.graph$", "", b, flags=re.I).lower()


def parse_name(key):
    m = NAME_RE.match(key)
    return (int(m[1]), m[2].lower(), int(m[3])) if m else None


def config_params(config):
    """'k=2,mode=1' -> {'k': '2', 'mode': '1'} (order of appearance kept)."""
    if config is None or (isinstance(config, float) and np.isnan(config)):
        return {}
    return dict(PARAM_RE.findall(str(config)))


def value_label(algo, key, val):
    expr = f"{key}={val}"
    algo_labels = CONFIG_LABELS.get(algo, {})
    if expr in algo_labels:
        return algo_labels[expr]
    return CONFIG_LABELS.get("*", {}).get(expr, expr)


def parse_split_specs(split_modes, split_params):
    """-> {algo: [param names]} ('*' = all parameters). `split_modes=[]` splits known algos by `mode`."""
    specs = {}
    if split_modes is not None:
        targets = split_modes if split_modes else [
            algo for algo, labels in CONFIG_LABELS.items()
            if algo != "*" and any(k.startswith("mode=") for k in labels)
        ]
        for a in targets:
            specs.setdefault(a, []).append("mode")
    for s in split_params or []:
        algo, _, keys = s.partition(":")
        ks = [k.strip() for k in keys.split(",") if k.strip()] or ["*"]
        specs.setdefault(algo.strip(), []).extend(ks)
    return {a: list(dict.fromkeys(k)) for a, k in specs.items()}


def split_group_label(algo, params, keys):
    """Build a readable group label/key for arbitrary split fields (or '*' for all params)."""
    selected_keys = list(params.keys()) if keys == ["*"] else keys
    parts = []
    for k in selected_keys:
        if k in params:
            parts.append(value_label(algo, k, params[k]))
        else:
            parts.append(f"{k}=<missing>")
    return ", ".join(parts) if parts else "default"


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
    if not frames:
        sys.exit(f"No valid bounds columns (filename, low, up) in *bounds*.csv under {root}")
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
    df["is_warm"] = df["method"].astype(str).str.startswith("Warm ")
    df["algo"] = df["method"].astype(str).str.replace(r"^Warm ", "", regex=True)
    df["base_method"] = df["algo"]

    for spec in exclude or []:
        algo, _, rx = spec.partition(":")
        drop = (df["algo"] == algo.strip()) & df["config"].astype(str).str.contains(rx, regex=True)
        print(f"Excluding {int(drop.sum())} run(s) of {algo.strip()} with config matching /{rx}/")
        df = df[~drop].copy()
    if df.empty:
        sys.exit("No runs left after exclusions")

    df["N"] = df["key"].map(lambda k: parsed[k][0])
    df["gtype"] = df["key"].map(lambda k: parsed[k][1])
    df["density"] = df["key"].map(lambda k: parsed[k][2] / 1000)  # D in the name = target density in per-mille

    if split_params is not None and len(split_params) == 0:  # bare --split-param: every algorithm, all parameters
        split_params = [f"{a}:*" for a in sorted(df["algo"].unique())]
    specs = parse_split_specs(split_modes, split_params)
    if specs:
        params = df["config"].map(config_params)
        suffix = pd.Series("", index=df.index, dtype=str)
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
        df["base_method"] = df["algo"] + suffix  # keeps warm-vs-cold pairing per split
        df["method"] = np.where(df["is_warm"], "Warm ", "") + df["base_method"]
        print(f"Split: {df['method'].nunique()} methods after splitting")
        if df["method"].nunique() > 30:
            print("[!] more than 30 methods - rankings and tests get hard to read; consider splitting fewer parameters")

    time_s = pd.to_numeric(df["time_s"], errors="coerce").fillna(0) if "time_s" in df else 0
    prep = pd.to_numeric(df["gw_prep_s"], errors="coerce").fillna(0) if "gw_prep_s" in df else 0
    df["time"] = time_s + prep
    return df


def attach_reference(df, b):
    df = df.merge(b, on="key", how="left")
    seen = df.groupby("key")["weight"].transform("max")
    proven = df["opt"].fillna(0).eq(1)
    df["proven"] = proven
    df["ref"] = np.where(proven, df["low"], np.fmax(df["low"].fillna(-np.inf), seen))
    df["gap"] = np.where(df["ref"] != 0, 100 * (df["ref"] - df["weight"]) / df["ref"], np.nan)
    df["ub"] = np.where(proven, df["low"], df["up"])
    df["gap_ub"] = np.where(df["ub"] != 0, 100 * (df["ub"] - df["weight"]) / df["ub"], np.nan)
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
    s = gm.groupby(by, dropna=False).agg(
        graphs=("graph", "nunique"), mean_gap=("gap", "mean"), mean_gap_ub=("gap_ub", "mean"),
        std_gap=("std_gap", "mean"), hit_rate=("hit_rate", "mean"), mean_rank=("rank", "mean"),
        mean_time=("time", "mean"), median_time=("time", "median")).reset_index()
    return s.sort_values([c for c in by if c != "method"] + ["mean_gap"]).reset_index(drop=True)


def bound_tightness(df):
    """Per graph type: how many graphs have a proven optimum and how far the upper bound is above the reference
    (100 * (ub - ref) / ub; 0 for proven optima). Tells how much the gap_ub of any method can be trusted."""
    g = df.drop_duplicates("graph").copy()
    g["bound_gap_pct"] = np.where(g["ub"] != 0, 100 * (g["ub"] - g["ref"]) / g["ub"], np.nan)
    return g.groupby("gtype", dropna=False).agg(
        graphs=("graph", "size"), proven=("proven", "sum"),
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
    out = m.groupby("base_method", dropna=False).agg(
        graphs=("graph", "nunique"), gap_cold=("gap_cold", "mean"), gap_warm=("gap_warm", "mean"),
        gain_pp=("gain_pp", "mean"), warm_better_frac=("gain_pp", lambda x: (x > 1e-12).mean()),
        hit_cold=("hit_rate_cold", "mean"), hit_warm=("hit_rate_warm", "mean"),
        extra_time_s=("extra_time", "mean")).reset_index()
    return out.rename(columns={"base_method": "method"})


# ====================================================================== report

COLS = {"graphs": "graphs", "mean_gap": "gap [%]", "mean_gap_ub": "gap_ub [%]", "std_gap": "std gap [pp]",
        "hit_rate": "hit rate", "mean_rank": "mean rank", "mean_time": "time [s]"}


def md_table(df, dec=2):
    """DataFrame -> GitHub-style Markdown table (numeric columns right-aligned)."""
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if pd.isna(v) else f"{v:.{dec}f}"
        return str(v)

    cols = list(df.columns)
    num = [pd.api.types.is_numeric_dtype(df[c]) for c in cols]
    out = ["| " + " | ".join(str(c) for c in cols) + " |",
           "|" + "|".join("---:" if n else "---" for n in num) + "|"]
    out += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(out)


def section(title, df, dec, note=None):
    print(f"\n### {title}\n")
    if note:
        print(f"{note}\n")
    print(md_table(df, dec))


def group_tables(gm, label, dec):
    overall = summarize(gm, ["method"])
    order = overall["method"].tolist()
    t = overall[["method"] + list(COLS)].rename(columns=COLS)
    section(f"{label}: all graphs", t, dec,
            f"{gm.method.nunique()} methods, {gm.graph.nunique()} graphs, sorted by mean gap. "
            "Mean rank is computed among the methods of this group only.")
    for by, name in [("gtype", "graph type"), ("N", "N"), ("density", "density")]:
        p = gm.pivot_table(index="method", columns=by, values="gap", aggfunc="mean").reindex(order)
        p.columns = [str(c) for c in p.columns]
        section(f"{label}: mean gap [%] by {name}", p.reset_index(), dec)
    p = gm.pivot_table(index="method", columns="gtype", values="rank", aggfunc="mean").reindex(order)
    p.columns = [str(c) for c in p.columns]
    section(f"{label}: mean rank by graph type", p.reset_index(), dec)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+", help="CSV(s) from benchmark_all.py")
    ap.add_argument("--bounds-root", default=".")
    ap.add_argument("--no-split", action="store_true")
    ap.add_argument("--split-mode", nargs="*", default=[], metavar="ALGO")
    ap.add_argument("--split-param", nargs="*", default=None, metavar="ALGO:PARAMS")
    ap.add_argument("--exclude", nargs="*", default=None, metavar="ALGO:REGEX")
    ap.add_argument("--decimals", type=int, default=2)
    args = ap.parse_args()
    dec = args.decimals

    with contextlib.redirect_stdout(sys.stderr):  # keep warnings out of the Markdown
        df = load_results(args.results, None if args.no_split else args.split_mode,
                          args.exclude, args.split_param)
        df = attach_reference(df, load_bounds(args.bounds_root))

    g = df.drop_duplicates("graph")
    print("# Basic results (per algorithm)\n")
    print(f"- runs: {len(df)}, graphs: {len(g)} ({int(g.proven.sum())} with proven optimum), "
          f"methods: {df.method.nunique()} ({df[~df.is_warm].method.nunique()} cold, "
          f"{df[df.is_warm].method.nunique()} warm)")
    print("- gap = 100*(ref - weight)/ref, gap_ub = 100*(ub - weight)/ub; ref = optimum or best known, "
          "ub = optimum or min(SDP, MIP upper bound)")
    print("- hit rate = fraction of runs reaching ref; std gap = std of gap across repetitions; "
          "time includes the GW preparation for warm variants")
    inv = g.pivot_table(index="gtype", columns="N", values="graph", aggfunc="count", fill_value=0)
    inv.columns = [f"N={c}" for c in inv.columns]
    section("Graphs by type and size", inv.reset_index(), dec)
    section("Bound tightness (bound_gap = 100*(ub - ref)/ub)", bound_tightness(df), dec)

    for label, mask in [("Cold", ~df.is_warm), ("Warm", df.is_warm)]:
        if df[mask].empty:
            continue
        group_tables(per_graph_method(df[mask]), label, dec)

    if df.is_warm.any() and (~df.is_warm).any():
        wc = warm_vs_cold(per_graph_method(df))
        section("Warm start vs cold start (same graphs)", wc, dec,
                "gain_pp = gap_cold - gap_warm (> 0: warm start is better), warm_better_frac = fraction of graphs "
                "where warm has a smaller gap, extra_time_s = additional time incl. GW preparation.")


if __name__ == "__main__":
    main()