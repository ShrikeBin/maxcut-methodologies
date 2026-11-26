"""
Interactive explorer for benchmark_all.py results (builds on analyze_results.py, put both in the same folder).

  pip install streamlit plotly
  streamlit run analyze_interactive.py -- ../classic/benchmark_results.csv bench_warm.csv \
        --bounds-root ../../implementation/data/benchmarkGraphs/

Tabs: Overview | Single graph (every trial) | Method vs method | Warm vs cold | Raw data
Sidebar filters (type / size / density / N / methods) apply to every tab.
"""
import argparse
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import analyze_results as ar

st.set_page_config(page_title="Max-Cut results explorer", layout="wide")


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="*")
    ap.add_argument("--bounds-root", default=".")
    ap.add_argument("--dens-bins", type=float, nargs="*", default=[0.075, 0.3])
    ap.add_argument("--size-bins", type=float, nargs="*", default=None)
    return ap.parse_known_args(sys.argv[1:])[0]


args = cli()


@st.cache_data(show_spinner="Loading results and bounds...")
def load(paths, root, size_bins, dens_bins):
    df = ar.attach_reference(ar.load_results(list(paths), size_bins, dens_bins), ar.load_bounds(root))
    df["config"] = df["config"].astype(str)
    if "trial" not in df.columns:
        df["trial"] = df.groupby(["graph", "method", "config"]).cumcount() + 1
    return df


# --------------------------------------------------------------------------- sidebar
st.sidebar.title("Data")
paths = st.sidebar.text_input("Result CSV(s), space-separated", " ".join(args.results)).split()
root = st.sidebar.text_input("Bounds root", args.bounds_root)
if not paths:
    st.info("Give at least one results CSV in the sidebar (or on the command line after `--`).")
    st.stop()
df = load(tuple(paths), root, tuple(args.size_bins) if args.size_bins else None, tuple(args.dens_bins))

st.sidebar.title("Filters")


def ms(label, col):
    opts = ar.ordered(col, df[col].dropna().unique())
    return st.sidebar.multiselect(label, opts, default=opts)


sel_type = ms("Graph type", "gtype")
sel_size = ms("Size class", "size_class")
sel_dens = ms("Density class", "dens_class")
sel_N = ms("N", "N")
sel_D = ms("Density (D/1000)", "density")
kind = st.sidebar.radio("Methods", ["cold + warm", "cold only", "warm only"])
pool = df if kind == "cold + warm" else df[df.is_warm == (kind == "warm only")]
all_methods = sorted(pool.method.unique())
sel_m = st.sidebar.multiselect("Method subset", all_methods, default=all_methods)

fdf = df[df.gtype.isin(sel_type) & df.size_class.isin(sel_size) & df.dens_class.isin(sel_dens)
         & df.N.isin(sel_N) & df.density.isin(sel_D) & df.method.isin(sel_m)]
if fdf.empty:
    st.warning("No runs match the filters.")
    st.stop()
gm = ar.per_graph_method(fdf)
st.sidebar.caption(f"{len(fdf)} runs | {fdf.graph.nunique()} graphs | {fdf.method.nunique()} methods")
st.sidebar.caption("Gap is always measured against the reference computed from ALL runs (before filtering).")

# --------------------------------------------------------------------------- style
PRESETS = {   # bg, secondary bg, text, accent, plotly template
    "Dark":      ("#0E1117", "#1A1F2B", "#E6EAF2", "#4F8BF9", "plotly_dark"),
    "Light":     ("#FFFFFF", "#F0F2F6", "#1F2937", "#2563EB", "plotly_white"),
    "Midnight":  ("#0B132B", "#1C2541", "#E0E6F5", "#5BC0BE", "plotly_dark"),
    "Solarized": ("#FDF6E3", "#EEE8D5", "#586E75", "#268BD2", "simple_white"),
    "Paper (print / thesis)": ("#FFFFFF", "#F7F7F7", "#000000", "#000000", "simple_white"),
}
PALETTES = {"Plotly": px.colors.qualitative.Plotly, "D3": px.colors.qualitative.D3,
            "Set2": px.colors.qualitative.Set2, "Safe (colour-blind)": px.colors.qualitative.Safe,
            "Bold": px.colors.qualitative.Bold, "Pastel": px.colors.qualitative.Pastel,
            "Dark24 (many methods)": px.colors.qualitative.Dark24}
HEAT = {"Red-Yellow-Green": ("RdYlGn", "RdYlGn"), "Viridis": ("Viridis", "viridis"),
        "Cividis (colour-blind)": ("Cividis", "cividis"), "Blue-Red": ("RdBu", "RdBu"),
        "Blues": ("Blues", "Blues"), "Plasma": ("Plasma", "plasma")}

with st.sidebar.expander("Style", expanded=False):
    preset = st.selectbox("Theme", list(PRESETS), index=0)
    palette = st.selectbox("Method colours", list(PALETTES), index=1)
    heat = st.selectbox("Heatmap / table colours", list(HEAT), index=0)
BG, BG2, TXT, ACC, TPL = PRESETS[preset]
px.defaults.template = TPL
px.defaults.color_discrete_sequence = PALETTES[palette]
px.defaults.color_continuous_scale = HEAT[heat][0]
st.markdown(f"""<style>
.stApp, [data-testid="stHeader"] {{ background: {BG}; }}
[data-testid="stSidebar"] {{ background: {BG2}; }}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp li,
[data-testid="stMarkdownContainer"], [data-testid="stMetricValue"], [data-testid="stMetricLabel"],
[data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"] {{ color: {TXT} !important; }}
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, input {{ background: {BG2} !important; color: {TXT} !important; }}
button[role="tab"] {{ color: {TXT} !important; }}
button[role="tab"][aria-selected="true"] {{ border-bottom-color: {ACC} !important; }}
</style>""", unsafe_allow_html=True)


def pscale(good_high=False):
    """plotly colour scale; reversed when low values are good (gap, time, rank)."""
    return HEAT[heat][0] + ("" if good_high else "_r")


def mscale(good_high=False):
    """matplotlib cmap for the pandas Styler tables."""
    return HEAT[heat][1] + ("" if good_high else "_r")


def show(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color=TXT)
    st.plotly_chart(fig, width="stretch", theme=None)


tab_ov, tab_g, tab_cmp, tab_wc, tab_raw = st.tabs(
    ["Overview", "Single graph", "Method vs method", "Warm vs cold", "Raw data"])

# --------------------------------------------------------------------------- overview
with tab_ov:
    overall = ar.summarize(gm, ["method"])
    st.subheader("Leaderboard")
    st.dataframe(overall.set_index("method").style.format(precision=3).background_gradient(
        subset=["mean_gap", "mean_rank", "mean_time"], cmap=mscale(False)).background_gradient(
        subset=["hit_rate", "wins"], cmap=mscale(True)), width="stretch")

    c1, c2 = st.columns(2)
    order = overall.method.tolist()
    with c1:
        st.subheader("Gap distribution over graphs")
        fig = px.box(gm, x="mean_gap", y="method", points="all", hover_name="graph",
                     hover_data=["N", "density", "gtype"], category_orders={"method": order},
                     labels={"mean_gap": "gap to reference (%)"})
        fig.update_layout(height=60 + 28 * len(order))
        show(fig)
    with c2:
        st.subheader("Quality vs time")
        s = gm.groupby("method").agg(time=("ttime", "mean"), gap=("mean_gap", "mean"),
                                     hit=("hit_rate", "mean")).reset_index()
        s["warm"] = s.method.str.startswith("Warm ")
        fig = px.scatter(s, x="time", y="gap", text=s.method.map(ar.abbr), symbol="warm", color="hit",
                         log_x=True, color_continuous_scale=pscale(True), hover_name="method",
                         labels={"time": "mean time incl. GW prep (s, log)", "gap": "mean gap (%)"})
        fig.update_traces(textposition="top center", marker_size=11)
        fig.update_layout(height=60 + 28 * len(order))
        show(fig)

    st.subheader("Heatmap: method x group")
    h1, h2 = st.columns(2)
    metric = h1.selectbox("Metric", ["mean_gap", "mean_gap_ub", "hit_rate", "ttime", "rank", "cv", "best_run_gap"])
    by = h2.selectbox("Group by", ["gtype", "size_class", "dens_class", "N", "density"])
    p = ar.pivot(gm, by, metric).reindex(order)
    good_high = metric == "hit_rate"
    fig = px.imshow(p, text_auto=".2f", aspect="auto", labels=dict(color=metric),
                    color_continuous_scale=pscale(good_high))
    fig.update_xaxes(type="category")
    fig.update_layout(height=80 + 32 * len(order))
    show(fig)

    st.subheader("Scaling")
    x = st.selectbox("x axis", ["N", "density", "E", "avg_deg"])
    y = st.selectbox("y axis", ["mean_gap", "ttime", "hit_rate", "cv"])
    a = gm.groupby(["method", x]).agg(v=(y, "mean")).reset_index()
    fig = px.line(a, x=x, y="v", color="method", markers=True, log_x=True, log_y=(y == "ttime"),
                  labels={"v": y}, category_orders={"method": order})
    show(fig)

# --------------------------------------------------------------------------- single graph
with tab_g:
    glist = (gm.drop_duplicates("graph").sort_values(["gtype", "N", "density", "graph"]).graph.tolist())
    c1, c2 = st.columns([3, 1])
    g = c1.selectbox("Graph", glist)
    if c2.button("Random graph"):
        g = glist[np.random.randint(len(glist))]
        st.write(f"Random pick: **{g}**")
    gr = fdf[fdf.graph == g]
    info = gr.iloc[0]
    m = st.columns(7)
    m[0].metric("Type", info.gtype)
    m[1].metric("N", int(info.N))
    m[2].metric("E", int(info.E))
    m[3].metric("Density", f"{info.density:.3f}")
    m[4].metric("Avg degree", f"{info.avg_deg:.1f}")
    m[5].metric("Reference", f"{info.ref:.0f}", help=f"status: {info.status}")
    m[6].metric("Upper bound", f"{info.ub:.0f}" if pd.notna(info.ub) else "n/a",
                help="low bound: " + (f"{info.low:.0f}" if pd.notna(info.low) else "n/a"))
    st.caption(f"Bound status: **{info.status}** (optimal = proven by MIP; no_bounds = not proven, reference is the best solution known, the MIP upper bound is only a loose cap)")

    gg = gm[gm.graph == g].sort_values("mean_gap")
    st.subheader("Every trial of every method")
    o1, o2, o3 = st.columns(3)
    by_cfg = o1.checkbox("Colour by config", False)
    show_ub = o2.checkbox("Include upper bound in axis", False)
    xaxis = o3.radio("x axis", ["weight", "gap (%)"], horizontal=True)
    xcol = "weight" if xaxis == "weight" else "gap"
    fig = px.strip(gr, x=xcol, y="method", color="config" if by_cfg else None,
                   hover_data=["config", "trial", "seed", "weight", "gap", "time_s"],
                   category_orders={"method": gg.method.tolist()})
    fig.update_traces(marker=dict(size=9, opacity=.75))
    if xcol == "weight":
        fig.add_vline(x=info.ref, line_dash="dash", line_color="green", annotation_text="reference")
        if show_ub and pd.notna(info.ub):
            fig.add_vline(x=info.ub, line_dash="dot", line_color="red", annotation_text="upper bound")
    else:
        fig.add_vline(x=0, line_dash="dash", line_color="green")
    fig.update_layout(height=140 + 34 * gg.shape[0], showlegend=by_cfg)
    show(fig)

    l, r = st.columns(2)
    with l:
        st.subheader("Per method")
        st.dataframe(gg[["method", "mean_gap", "best_run_gap", "mean_gap_ub", "hit_rate", "cv", "time", "ttime", "rank"]]
                     .set_index("method").style.format(precision=3).background_gradient(
            subset=["mean_gap"], cmap=mscale(False)), width="stretch")
    with r:
        st.subheader("Mean gap vs time")
        fig = px.scatter(gg, x="ttime", y="mean_gap", text=gg.method.map(ar.abbr), log_x=True,
                         color="hit_rate", color_continuous_scale=pscale(True), hover_name="method")
        fig.update_traces(textposition="top center", marker_size=10)
        show(fig)

    st.subheader("Per method x config")
    pc = gr.groupby(["method", "config"]).agg(
        trials=("trial", "size"), mean_w=("weight", "mean"), best_w=("weight", "max"), worst_w=("weight", "min"),
        std_w=("weight", "std"), mean_gap=("gap", "mean"), hit=("hit", "mean"), time=("time_s", "mean")).reset_index()
    st.dataframe(pc.sort_values("mean_gap").style.format(precision=3), width="stretch", hide_index=True)

# --------------------------------------------------------------------------- method vs method
with tab_cmp:
    ms_ = sorted(gm.method.unique())
    if len(ms_) < 2:
        st.info("Need at least two methods selected.")
    else:
        c1, c2, c3 = st.columns(3)
        A = c1.selectbox("Method A", ms_, index=0)
        B = c2.selectbox("Method B", ms_, index=1)
        colby = c3.selectbox("Colour by", ["gtype", "size_class", "dens_class", "N"])
        piv = gm.pivot_table(index=["graph", "gtype", "N", "density", "size_class", "dens_class"],
                             columns="method", values="mean_gap").reset_index()
        piv = piv.dropna(subset=[A, B])
        piv["diff"] = piv[A] - piv[B]
        lim = max(piv[A].max(), piv[B].max()) * 1.05
        fig = px.scatter(piv, x=A, y=B, color=piv[colby].astype(str), hover_name="graph",
                         hover_data=["N", "density", "diff"], labels={A: f"{A} gap (%)", B: f"{B} gap (%)"})
        fig.add_trace(go.Scatter(x=[0, lim], y=[0, lim], mode="lines", line=dict(color="gray", dash="dash"),
                                 showlegend=False))
        fig.update_layout(height=550)
        show(fig)
        st.caption("Points BELOW the diagonal: B is better (smaller gap). ABOVE: A is better.")
        a_w = (piv["diff"] < -1e-12).mean()
        b_w = (piv["diff"] > 1e-12).mean()
        st.write(f"**{A}** better on {a_w:.0%} of graphs, **{B}** better on {b_w:.0%}, tied on {1 - a_w - b_w:.0%} "
                 f"({len(piv)} graphs). Mean difference A-B: {piv['diff'].mean():.3f} pp.")
        x1, x2 = st.columns(2)
        x1.markdown(f"**Where {A} is best relative to {B}**")
        x1.dataframe(piv.nsmallest(10, "diff")[["graph", A, B, "diff"]], hide_index=True)
        x2.markdown(f"**Where {B} is best relative to {A}**")
        x2.dataframe(piv.nlargest(10, "diff")[["graph", A, B, "diff"]], hide_index=True)

# --------------------------------------------------------------------------- warm vs cold
with tab_wc:
    wc = ar.warm_vs_cold(ar.per_graph_method(df[df.graph.isin(fdf.graph.unique())]))
    if wc.empty:
        st.info("Need both warm and cold runs in the loaded CSVs.")
    else:
        by = st.selectbox("Group by", ["ALL", "gtype", "size_class", "dens_class"])
        w = wc[wc["by"] == by]
        mt = st.selectbox("Metric", ["mean_gain_pp", "warm_better_frac", "mean_extra_time_s",
                                      "mean_gap_cold", "mean_gap_warm", "hit_cold", "hit_warm"])
        fig = px.bar(w, x="base_method", y=mt, color="group" if by != "ALL" else None, barmode="group",
                     hover_data=["graphs"])
        show(fig)
        st.caption("mean_gain_pp > 0: warm start reduces the gap (percentage points). Time includes the GW prep.")
        st.dataframe(w.drop(columns=["by"]).style.format(precision=3), hide_index=True, width="stretch")

# --------------------------------------------------------------------------- raw
with tab_raw:
    lvl = st.radio("Level", ["per graph x method", "individual runs"], horizontal=True)
    t = gm if lvl.startswith("per") else fdf.drop(columns=["key"])
    st.dataframe(t, width="stretch", hide_index=True)
    st.download_button("Download CSV", t.to_csv(index=False), "filtered.csv", "text/csv")