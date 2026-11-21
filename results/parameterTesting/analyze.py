import argparse
import os
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

SORT_COLS = ["weight", "cut_edges"]
CONFIG_KEYS = ["method", "config_idx", "config"]


# Methods whose "mode" is really a different algorithm. Key = substring of the
# method name (case-insensitive), value = {mode: label}.
VARIANTS = {
    "tabu": {0: "short-term mem", 1: "short+long mem"},
    "local": {0: "1-flip", 1: "k-flip", 2: "Kernighan-Lin"},
}


def get_mode(row, mode_regex):
  """Mode from a 'mode' column if present, else parsed out of the config string."""
  if "mode" in row.index and pd.notna(row["mode"]):
    return int(row["mode"])
  m = mode_regex.search(str(row["config"]))
  return int(m.group(1)) if m else None


def split_variants(df, mode_regex):
  """Replace 'method' with 'method [label]' for methods listed in VARIANTS,
  so each mode is treated as its own algorithm."""
  df = df.copy()
  df["method_base"] = df["method"]
  for key, labels in VARIANTS.items():
    mask = df["method"].str.lower().str.contains(key)
    if not mask.any():
      continue
    modes = df[mask].apply(lambda r: get_mode(r, mode_regex), axis=1)
    if modes.isna().any():
      print(f"WARNING: could not find a mode for some '{key}' rows "
            f"(regex: {mode_regex.pattern}); leaving those unsplit. "
            f"Example config: {df.loc[modes[modes.isna()].index[0], 'config']!r}")
    new = [
        f"{df.at[i, 'method']} [{md}: {labels.get(md, 'mode ' + str(md))}]"
        if pd.notna(md) else df.at[i, "method"]
        for i, md in modes.items()
    ]
    df.loc[mask, "method"] = new
  return df


def header(title):
  print("\n" + "=" * 60)
  print(title)
  print("=" * 60)


def safe_name(s):
  return "".join(c if c.isalnum() or c in "-_." else "_" for c in str(s))


def analyze_graph(g, graph_name, outdir, show):
  """The original per-dataset analysis, run on one graph's rows."""
  header(f"GRAPH: {graph_name}")
  print(f"Rows: {len(g)} | Methods: {list(g['method'].unique())}")

  print("\nOverall medians")
  print(g[["weight", "cut_edges", "time_s"]].median())

  print("\nTop 10 configurations (highest weight / cut edges)")
  top10 = g.sort_values(by=SORT_COLS, ascending=False).head(10)
  print(top10[CONFIG_KEYS + ["weight", "cut_edges", "time_s"]].to_string(index=False))

  print("\nTop 5 configurations per method")
  for method, grp in g.groupby("method"):
    print(f"\n--- {method} ---")
    top5 = grp.sort_values(by=SORT_COLS, ascending=False).head(5)
    print(top5[["config_idx", "config", "weight", "cut_edges", "time_s"]].to_string(index=False))

  print("\nSummary statistics by method")
  print(
      g.groupby("method")[["weight", "cut_edges", "time_s"]]
      .agg(["median", "mean", "min", "max"])
      .round(4)
  )

  plt.figure(figsize=(10, 6))
  sns.boxplot(x="method", y="weight", data=g, palette="Set2",
              boxprops=dict(alpha=0.8), hue="method", legend=False)
  sns.stripplot(x="method", y="weight", data=g, color="black",
                alpha=0.3, jitter=0.2, size=4)
  plt.title(f"Weight Distribution by Method - {graph_name}", fontsize=14, pad=15)
  plt.xlabel("Method", fontsize=12)
  plt.ylabel("Weight", fontsize=12)
  plt.xticks(rotation=30, ha="right")
  plt.grid(True, linestyle="--", alpha=0.3, axis="y")
  plt.tight_layout()
  if outdir:
    plt.savefig(os.path.join(outdir, f"weight_{safe_name(graph_name)}.png"), dpi=150)
  if show:
    plt.show()
  plt.close()


def rank_points(g):
  """Rank every row of one graph (across ALL methods) by weight, then cut_edges.
  Best row gets N-1 points, worst gets 0. Ties share the better rank."""
  g = g.sort_values(by=SORT_COLS, ascending=False).copy()
  n = len(g)
  key = list(zip(g["weight"], g["cut_edges"]))
  pos = np.arange(1, n + 1)
  changed = np.array([True] + [key[i] != key[i - 1] for i in range(1, n)])
  rank = pd.Series(np.where(changed, pos, np.nan), index=g.index).ffill()
  g["rank"] = rank.astype(int)
  g["points"] = n - g["rank"]
  return g


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument("file", help="path to CSV data file")
  ap.add_argument("--outdir", default="results", help="where to save plots/CSVs")
  ap.add_argument("--show", action="store_true", help="also display plots")
  ap.add_argument("--top", type=int, default=5, help="top N configs per method")
  ap.add_argument("--mode-regex", default=r"mode\W*(\d+)",
                  help="regex (1 capture group) to pull the mode out of the config string, "
                       "used if there is no 'mode' column")
  args = ap.parse_args()

  try:
    df = pd.read_csv(args.file)
  except Exception as e:
    raise SystemExit(f"Error reading file '{args.file}': {e}")
  df.columns = df.columns.str.strip()
  os.makedirs(args.outdir, exist_ok=True)

  # Treat each tabu / local-search mode as a separate algorithm
  df = split_variants(df, re.compile(args.mode_regex, re.IGNORECASE))

  # Collapse accidental duplicates (e.g. repeated runs) to one row per config per graph
  num = ["weight", "cut_edges", "time_s"]
  df = df.groupby(["graph"] + CONFIG_KEYS, as_index=False)[num].mean()

  header(f"DATA OVERVIEW: {args.file}")
  print(f"Rows: {len(df)}")
  print(f"Methods: {list(df['method'].unique())}")
  print(f"Graphs: {list(df['graph'].unique())}")

  # 1. Full analysis per graph
  for graph_name, g in df.groupby("graph"):
    analyze_graph(g, graph_name, args.outdir, args.show)

  # 2. Rank configs within each graph, then sum points across graphs
  ranked = pd.concat([rank_points(g) for _, g in df.groupby("graph")])
  ranked.to_csv(os.path.join(args.outdir, "per_graph_ranks.csv"), index=False)

  board = (
      ranked.groupby(CONFIG_KEYS)
      .agg(total_points=("points", "sum"),
           mean_rank=("rank", "mean"),
           best_rank=("rank", "min"),
           graphs=("graph", "nunique"),
           mean_weight=("weight", "mean"),
           mean_time_s=("time_s", "mean"))
      .reset_index()
      .sort_values("total_points", ascending=False)
  )
  board.to_csv(os.path.join(args.outdir, "combined_leaderboard.csv"), index=False)

  n_graphs = df["graph"].nunique()
  header(f"BEST CONFIGS PER METHOD ACROSS ALL {n_graphs} GRAPHS (combined points)")
  max_pts = ranked.groupby("graph")["points"].max().sum()
  print(f"(Max possible total points = {int(max_pts)})")
  cols = ["config_idx", "config", "total_points", "mean_rank", "best_rank", "graphs", "mean_weight"]
  for method, grp in board.groupby("method"):
    print(f"\n--- {method} ---")
    print(grp.head(args.top)[cols].round(3).to_string(index=False))

  header("TOP 10 OVERALL (any method)")
  print(board.head(10)[CONFIG_KEYS + ["total_points", "mean_rank", "graphs"]].round(3).to_string(index=False))

  print(f"\nSaved plots and CSVs to: {os.path.abspath(args.outdir)}")


if __name__ == "__main__":
  main()