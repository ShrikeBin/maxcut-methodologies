"""
Simplified interactive explorer for benchmark_all.py results (builds on analyze_results_simple.py, same folder).

  pip install streamlit plotly scipy
  streamlit run analyze_interactive_simple.py -- bench.csv bench_warm.csv --bounds-root <root>

Tabs: Overview | Single graph | Method vs method | Warm vs cold | Statistical tests | Raw data
Sidebar (nothing is split or excluded by default): split algorithms by any config parameter (or by all of them),
exclude configs, filter graphs / methods. All of it applies to every tab, including the statistical tests.
"""
import argparse
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import analyze_static as ar

st.set_page_config(page_title="Max-Cut results explorer", layout="wide")


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="*")
    ap.add_argument("--bounds-root", default=".")
    return ap.parse_known_args(sys.argv[1:])[0]


args = cli()


@st.cache_data(show_spinner="Loading results and bounds...")
def load(paths, root, split_params, exclude):
    df = ar.attach_reference(ar.load_results(list(paths), None, list(exclude) or None, list(split_params) or None),
                             ar.load_bounds(root))
    df["config"] = df["config"].astype(str)
    return df


@st.cache_data(show_spinner="Running Friedman + Nemenyi...")
def run_tests(gm, alpha):
    return ar.friedman_nemenyi(gm, alpha)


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
        keys += [k for k in ar.config_params(cfg) if k not in keys]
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
gm = ar.per_graph_method(fdf)
n_bad = fdf.loc[fdf["weight"] > fdf["ub"] + 1e-6, "graph"].nunique()
if n_bad:
    st.sidebar.warning(f"{n_bad} graph(s) have runs ABOVE the upper bound / proven optimum - check bounds vs graphs.")
st.sidebar.caption(f"{len(fdf)} runs | {fdf.graph.nunique()} graphs | {fdf.method.nunique()} methods")
st.sidebar.caption("Gap is measured against the reference computed from all non-excluded runs (before filtering). "
                   "Ranks are computed among the currently selected methods only.")

tab_ov, tab_g, tab_cmp, tab_wc, tab_st, tab_raw = st.tabs(
    ["Overview", "Single graph", "Method vs method", "Warm vs cold", "Statistical tests", "Raw data"])

# ------------------------------------------------------------------ overview
with tab_ov:
    overall = ar.summarize(gm, ["method"])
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
    st.dataframe(ar.bound_tightness(fdf).style.format(precision=2), hide_index=True, width="stretch")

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
        try:
            from scipy.stats import wilcoxon
            if (piv["diff"].abs() > 1e-12).any() and len(piv) >= 3:
                st.write(f"Paired Wilcoxon signed-rank test for this pair: p = {wilcoxon(piv[A], piv[B]).pvalue:.3g} "
                         "(uncorrected; for many methods use the Statistical tests tab).")
        except (ImportError, ValueError):
            pass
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
        try:
            wc = ar.warm_vs_cold(ar.per_graph_method(sub))
        except ImportError:
            st.error("scipy is required (pip install scipy).")
            st.stop()
        mt = st.selectbox("Metric", ["gain_pp", "warm_better_frac", "extra_time_s", "gap_cold", "gap_warm",
                                     "hit_cold", "hit_warm"])
        show(px.bar(wc, x="method", y=mt, hover_data=["graphs", "p_holm"]))
        st.caption("gain_pp > 0: warm start reduces the gap (percentage points). Time includes the GW prep. "
                   "p_holm: paired Wilcoxon over graphs, Holm-corrected across algorithms (and splits).")
        st.dataframe(wc.style.format(precision=3), hide_index=True, width="stretch")

# ------------------------------------------------------------------ tests
with tab_st:
    st.subheader("Friedman test + Nemenyi critical difference")
    st.caption("Blocks = graphs, treatments = methods, value = per-graph mean gap. Only graphs on which ALL selected "
               "methods ran are used. Friedman: are there any differences at all? Nemenyi: methods whose average "
               "ranks differ by more than CD differ significantly. The graphs are a designed set, not a random "
               "sample, so treat p-values as descriptive.")
    alpha = st.slider("Significance level alpha", 0.001, 0.100, 0.05, 0.001, format="%.3f")
    try:
        res = run_tests(gm, alpha)
    except ImportError:
        res = None
        st.error("scipy is required (pip install scipy).")
    if res is None:
        st.info("Need at least 3 methods and 3 graphs with complete results.")
    else:
        k = st.columns(5)
        k[0].metric("Graphs", res["n"])
        k[1].metric("Methods", res["k"])
        k[2].metric("chi2", f"{res['chi2']:.2f}", help=f"df = {res['k'] - 1}")
        k[3].metric("Friedman p", f"{res['p']:.3g}")
        k[4].metric("CD", f"{res['cd']:.3f}")
        if res["p"] >= alpha:
            st.warning("No evidence of differences between methods - do not interpret the ranks.")
        rk = res["ranks"]
        best = rk["avg_rank"].iloc[0]
        fig = px.bar(rk, x="avg_rank", y="method", orientation="h", hover_data=["mean_gap"],
                     color="indistinguishable_from_best", category_orders={"method": rk.method.tolist()},
                     labels={"avg_rank": "average rank (lower = better)"})
        fig.add_vline(x=best + res["cd"], line_dash="dash", line_color="red",
                      annotation_text=f"best + CD = {best + res['cd']:.2f}")
        fig.update_layout(height=140 + 28 * len(rk))
        show(fig)
        st.caption("Methods left of the red line (colour 'True') are not significantly different from the best one.")
        st.dataframe(rk.style.format(precision=3), hide_index=True, width="stretch")
        st.download_button("Download ranks (CSV)", rk.to_csv(index=False), "friedman_ranks.csv", "text/csv")

# ------------------------------------------------------------------ raw
with tab_raw:
    lvl = st.radio("Level", ["per graph x method", "individual runs"], horizontal=True)
    t = gm if lvl.startswith("per") else fdf.drop(columns=["key"])
    st.dataframe(t, width="stretch", hide_index=True)
    st.download_button("Download CSV", t.to_csv(index=False), "filtered.csv", "text/csv")