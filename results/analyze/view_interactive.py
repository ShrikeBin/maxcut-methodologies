import argparse
import glob
import os
import re
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ====================================================================== analysis library (inlined)
NAME_RE = re.compile(r"N(\d+)_(.+?)_D(\d+)_E(\d+)(?:WG)?(?:_(\d+))?$", re.IGNORECASE)
PARAM_RE = re.compile(r"([A-Za-z_][\w.\-]*)\s*=\s*([^\s,;|]+)")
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


# ====================================================================== app
st.set_page_config(page_title="Max-Cut results explorer", layout="wide")


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="*")
    ap.add_argument("--bounds-root", default=".")
    return ap.parse_known_args(sys.argv[1:])[0]


args = cli()


@st.cache_data(show_spinner="Loading results and bounds...")
def load(paths, root, split_params, exclude):
    df = attach_reference(load_results(list(paths), None, list(exclude) or None, list(split_params) or None),
                             load_bounds(root))
    df["config"] = df["config"].astype(str)
    return df


def show(fig):
    st.plotly_chart(fig, width="stretch")


def abbr(m):
    w = "W:" if m.startswith("Warm ") else ""
    m = m.removeprefix("Warm ")
    for a, b in [("Island Genetic Memetic", "Island"), ("Genetic Memetic", "GenMem"),
                 ("Simulated Annealing", "SA"), ("TabuSearch", "Tabu"), ("LocalSearch", "LS"), ("Genetic", "GA")]:
        m = m.replace(a, b)
    return w + m


# ------------------------------------------------------------------ sidebar
st.sidebar.title("Data")
paths = st.sidebar.text_input("Result CSV(s), space-separated", " ".join(args.results)).split()
root = st.sidebar.text_input("Bounds root", args.bounds_root)
if not paths:
    st.info("Give at least one results CSV in the sidebar (or on the command line after `--`).")
    st.stop()

raw = load(tuple(paths), root, (), ())          # unsplit, unfiltered: used to discover algorithms and parameters
params_by_algo = {}
for algo, s in raw.groupby("algo"):
    keys = []
    for cfg in s["config"].unique():
        keys += [k for k in config_params(cfg) if k not in keys]
    if keys:
        params_by_algo[algo] = keys

with st.sidebar.expander("Split algorithms by parameter"):
    st.caption("By default all configurations of an algorithm are averaged into ONE method. Pick parameters to make "
               "every value (or combination) a separate method; the other parameters stay averaged. "
               "'(all parameters)' = every distinct config becomes its own method. Affects rankings and tests.")
    chosen = []
    for algo, keys in params_by_algo.items():
        sel = st.multiselect(algo, ["*"] + keys, default=[],
                             format_func=lambda k: "(all parameters)" if k == "*" else k, key=f"split_{algo}")
        if sel:
            chosen.append(f"{algo}:{','.join(sel)}")

with st.sidebar.expander("Exclude configurations"):
    st.caption("One `ALGORITHM:REGEX` per line; configs of that algorithm whose config string matches the regex are "
               "dropped from everything (document it in the thesis).")
    excl_txt = st.text_area("Exclusions", "", placeholder="Simulated Annealing:T0=0.1")
    excl = [l.strip() for l in excl_txt.splitlines() if ":" in l]

df = load(tuple(paths), root, tuple(chosen), tuple(excl))
if df.empty:
    st.warning("No runs left after exclusions.")
    st.stop()

st.sidebar.title("Filters")


def ms(label, col):
    opts = sorted(df[col].dropna().unique())
    return st.sidebar.multiselect(label, opts, default=opts)


sel_type, sel_N, sel_D = ms("Graph type", "gtype"), ms("N", "N"), ms("Density (D/1000)", "density")
kind = st.sidebar.radio("Methods", ["cold + warm", "cold", "warm"])
pool = df if kind == "cold + warm" else df[df.is_warm == (kind == "warm")]
all_m = sorted(pool.method.unique())
sel_m = st.sidebar.multiselect("Method subset", all_m, default=all_m)

fdf = df[df.gtype.isin(sel_type) & df.N.isin(sel_N) & df.density.isin(sel_D) & df.method.isin(sel_m)]
if fdf.empty:
    st.warning("No runs match the filters.")
    st.stop()
gm = per_graph_method(fdf)
n_bad = fdf.loc[fdf["weight"] > fdf["ub"] + 1e-6, "graph"].nunique()
if n_bad:
    st.sidebar.warning(f"{n_bad} graph(s) have runs ABOVE the upper bound / proven optimum - check bounds vs graphs.")
st.sidebar.caption(f"{len(fdf)} runs | {fdf.graph.nunique()} graphs | {fdf.method.nunique()} methods")
st.sidebar.caption("Gap is measured against the reference computed from all non-excluded runs (before filtering). "
                   "Ranks are computed among the currently selected methods only.")

tab_ov, tab_g, tab_cmp, tab_wc, tab_raw = st.tabs(
    ["Overview", "Single graph", "Method vs method", "Warm vs cold", "Raw data"])

# ------------------------------------------------------------------ overview
with tab_ov:
    overall = summarize(gm, ["method"])
    order = overall.method.tolist()
    st.subheader("Leaderboard")
    st.dataframe(overall.set_index("method").style.format(precision=3)
                 .background_gradient(subset=["mean_gap", "mean_gap_ub", "mean_rank", "mean_time"], cmap="RdYlGn_r")
                 .background_gradient(subset=["hit_rate"], cmap="RdYlGn"), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Gap distribution over graphs")
        gcol = st.radio("Measured against", ["gap", "gap_ub"], horizontal=True,
                        format_func=lambda c: "reference (optimum / best known)" if c == "gap" else "upper bound")
        fig = px.box(gm, x=gcol, y="method", points="all", hover_name="graph", hover_data=["N", "density", "gtype"],
                     category_orders={"method": order},
                     labels={gcol: "gap to reference (%)" if gcol == "gap" else "gap to upper bound (%)"})
        fig.update_layout(height=80 + 28 * len(order))
        show(fig)
    with c2:
        st.subheader("Quality vs time")
        s = gm.groupby("method").agg(time=("time", "mean"), gap=("gap", "mean"), hit=("hit_rate", "mean")).reset_index()
        s["warm"] = s.method.str.startswith("Warm ")
        fig = px.scatter(s, x="time", y="gap", text=s.method.map(abbr), symbol="warm", color="hit", log_x=True,
                         color_continuous_scale="RdYlGn", hover_name="method",
                         labels={"time": "mean time incl. GW prep (s, log)", "gap": "mean gap (%)"})
        fig.update_traces(textposition="top center", marker_size=11)
        fig.update_layout(height=80 + 28 * len(order))
        show(fig)

    st.subheader("Heatmap: method x group")
    h1, h2 = st.columns(2)
    metric = h1.selectbox("Metric", ["gap", "gap_ub", "hit_rate", "std_gap", "time", "rank"])
    by = h2.selectbox("Group by", ["gtype", "N", "density"])
    p = gm.pivot_table(index="method", columns=by, values=metric, aggfunc="mean").reindex(order)
    fig = px.imshow(p, text_auto=".2f", aspect="auto",
                    color_continuous_scale="RdYlGn" if metric == "hit_rate" else "RdYlGn_r")
    fig.update_xaxes(type="category")
    fig.update_layout(height=100 + 32 * len(order))
    show(fig)

    st.subheader("Scaling")
    x = st.selectbox("x axis", ["N", "density"])
    y = st.selectbox("y axis", ["gap", "gap_ub", "time", "hit_rate", "std_gap"])
    a = gm.groupby(["method", x])[y].mean().reset_index()
    show(px.line(a, x=x, y=y, color="method", markers=True, log_x=True, log_y=(y == "time"),
                 category_orders={"method": order}))

    st.subheader("Bound tightness")
    st.caption("gap_ub is the distance to the upper bound = optimum if proven, otherwise min(SDP bound, best MIP "
               "upper bound). bound_gap = 100*(ub - ref)/ub shows how loose that bound is for the selected graphs: "
               "a method's gap_ub can never be smaller than this when its gap is 0.")
    st.dataframe(bound_tightness(fdf).style.format(precision=2), hide_index=True, width="stretch")

# ------------------------------------------------------------------ single graph
with tab_g:
    glist = gm.drop_duplicates("graph").sort_values(["gtype", "N", "density", "graph"]).graph.tolist()
    g = st.selectbox("Graph", glist)
    gr = fdf[fdf.graph == g]
    info = gr.iloc[0]
    m = st.columns(6)
    m[0].metric("Type", info.gtype)
    m[1].metric("N", int(info.N))
    m[2].metric("Density", f"{info.density:.3f}")
    m[3].metric("Reference", f"{info.ref:.0f}")
    m[5].metric("Upper bound", f"{info.ub:.0f}" if pd.notna(info.ub) else "n/a",
                help="optimum if proven, otherwise min(SDP bound, best MIP upper bound)")
    m[4].metric("Optimum proven", "yes" if info.proven else "no",
                help="no = the reference is the best known solution")

    gg = gm[gm.graph == g].sort_values("gap")
    st.subheader("Every trial of every method")
    o1, o2, o3 = st.columns(3)
    by_cfg = o1.checkbox("Colour by config", False)
    xaxis = o2.radio("x axis", ["weight", "gap", "gap_ub"], horizontal=True)
    show_ub = o3.checkbox("Show upper bound line (weight axis)", True)
    hover = [c for c in ["config", "weight", "gap", "time_s", "seed", "trial"] if c in gr.columns]
    fig = px.strip(gr, x=xaxis, y="method", color="config" if by_cfg else None, hover_data=hover,
                   category_orders={"method": gg.method.tolist()})
    fig.update_traces(marker=dict(size=9, opacity=.75))
    fig.add_vline(x=info.ref if xaxis == "weight" else 0, line_dash="dash", line_color="green")
    if xaxis == "weight" and show_ub and pd.notna(info.ub):
        fig.add_vline(x=info.ub, line_dash="dot", line_color="red", annotation_text="upper bound")
    fig.update_layout(height=140 + 34 * len(gg), showlegend=by_cfg)
    show(fig)

    st.subheader("Per method")
    st.dataframe(gg[["method", "gap", "gap_ub", "std_gap", "hit_rate", "time", "rank"]].set_index("method")
                 .style.format(precision=3).background_gradient(subset=["gap"], cmap="RdYlGn_r"), width="stretch")
    st.subheader("Per method x config")
    pc = gr.groupby(["method", "config"]).agg(
        runs=("weight", "size"), mean_w=("weight", "mean"), best_w=("weight", "max"), worst_w=("weight", "min"),
        mean_gap=("gap", "mean"), mean_gap_ub=("gap_ub", "mean"), hit=("hit", "mean"),
        time=("time_s", "mean")).reset_index()
    st.dataframe(pc.sort_values("mean_gap").style.format(precision=3), width="stretch", hide_index=True)

# ------------------------------------------------------------------ method vs method
with tab_cmp:
    ms_ = sorted(gm.method.unique())
    if len(ms_) < 2:
        st.info("Select at least two methods.")
    else:
        c1, c2, c3 = st.columns(3)
        A = c1.selectbox("Method A", ms_, index=0)
        B = c2.selectbox("Method B", ms_, index=1)
        colby = c3.selectbox("Colour by", ["gtype", "N", "density"])
        piv = gm.pivot_table(index=["graph", "gtype", "N", "density"], columns="method", values="gap").reset_index()
        piv = piv.dropna(subset=[A, B])
        piv["diff"] = piv[A] - piv[B]
        lim = max(piv[A].max(), piv[B].max()) * 1.05
        fig = px.scatter(piv, x=A, y=B, color=piv[colby].astype(str), hover_name="graph",
                         hover_data=["N", "density", "diff"])
        fig.add_trace(go.Scatter(x=[0, lim], y=[0, lim], mode="lines", line=dict(color="gray", dash="dash"),
                                 showlegend=False))
        fig.update_layout(height=550)
        show(fig)
        st.caption("Points BELOW the diagonal: B is better (smaller gap). ABOVE: A is better.")
        a_w, b_w = (piv["diff"] < -1e-12).mean(), (piv["diff"] > 1e-12).mean()
        st.write(f"**{A}** is better on {a_w:.0%} of graphs, **{B}** on {b_w:.0%}, tied on {1 - a_w - b_w:.0%} "
                 f"({len(piv)} graphs). Mean difference A-B: {piv['diff'].mean():.3f} pp.")
        x1, x2 = st.columns(2)
        x1.markdown(f"**Where {A} beats {B} the most**")
        x1.dataframe(piv.nsmallest(10, "diff")[["graph", A, B, "diff"]], hide_index=True)
        x2.markdown(f"**Where {B} beats {A} the most**")
        x2.dataframe(piv.nlargest(10, "diff")[["graph", A, B, "diff"]], hide_index=True)

# ------------------------------------------------------------------ warm vs cold
with tab_wc:
    sub = df[df.graph.isin(fdf.graph.unique())]
    if not (sub.is_warm.any() and (~sub.is_warm).any()):
        st.info("Need both warm and cold runs in the loaded CSVs.")
    else:
        wc = warm_vs_cold(per_graph_method(sub))
        mt = st.selectbox("Metric", ["gain_pp", "warm_better_frac", "extra_time_s", "gap_cold", "gap_warm",
                                     "hit_cold", "hit_warm"])
        show(px.bar(wc, x="method", y=mt, hover_data=["graphs"]))
        st.caption("gain_pp > 0: warm start reduces the gap (percentage points), averaged over the same graphs. "
                   "Time includes the GW prep.")
        st.dataframe(wc.style.format(precision=3), hide_index=True, width="stretch")

# ------------------------------------------------------------------ raw
with tab_raw:
    lvl = st.radio("Level", ["per graph x method", "individual runs"], horizontal=True)
    t = gm if lvl.startswith("per") else fdf.drop(columns=["key"])
    st.dataframe(t, width="stretch", hide_index=True)
    st.download_button("Download CSV", t.to_csv(index=False), "filtered.csv", "text/csv")