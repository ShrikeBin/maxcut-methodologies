import argparse
import os
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

SORT_COLS = ["weight", "cut_edges"]
CONFIG_KEYS = ["method", "config_idx", "config"]
TOP_ALGOS = 99         # how many algorithms to present
TOP_PER_TYPE = 10      # how many configs shown per algorithm (also K in the algo score)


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
  """Per-graph analysis."""
  header(f"GRAPH: {graph_name}")
  print(f"Rows: {len(g)} | Methods: {list(g['method'].unique())}")

  print("\nOverall medians")
  print(g[["weight", "cut_edges", "time_s"]].median())

  print("\nTop 10 configurations (highest weight / cut edges)")
  top10 = g.sort_values(by=SORT_COLS, ascending=False).head(10)
  print(top10[CONFIG_KEYS + ["weight", "cut_edges", "time_s"]].to_string(index=False))

  print(f"\nTop {TOP_PER_TYPE} configurations per method")
  for method, grp in g.groupby("method"):
    print(f"\n--- {method} ---")
    top = grp.sort_values(by=SORT_COLS, ascending=False).head(TOP_PER_TYPE)
    print(top[["config_idx", "config", "weight", "cut_edges", "time_s"]].to_string(index=False))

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


def score_graph(g):
  """Rank every row of one graph (across ALL methods) by weight, then cut_edges.
  Ties share the better rank. score = 1 for rank 1, 0 for the worst row,
  linear in between, so graphs of different sizes are comparable."""
  g = g.sort_values(by=SORT_COLS, ascending=False).copy()
  n = len(g)
  key = list(zip(g["weight"], g["cut_edges"]))
  pos = np.arange(1, n + 1)
  changed = np.array([True] + [key[i] != key[i - 1] for i in range(1, n)])
  rank = pd.Series(np.where(changed, pos, np.nan), index=g.index).ffill()
  g["rank"] = rank.astype(int)
  g["score"] = 1.0 - (g["rank"] - 1) / max(n - 1, 1)
  return g


def build_config_board(ranked, n_graphs):
  """Config score = mean per-graph score. A graph where the config has no row
  counts as 0, so configs that only exist on easy graphs are not rewarded."""
  board = (
      ranked.groupby(CONFIG_KEYS)
      .agg(score_sum=("score", "sum"),
           mean_rank=("rank", "mean"),
           best_rank=("rank", "min"),
           graphs=("graph", "nunique"),
           mean_weight=("weight", "mean"),
           mean_time_s=("time_s", "mean"))
      .reset_index()
  )
  board["score"] = board["score_sum"] / n_graphs
  return board.drop(columns="score_sum").sort_values("score", ascending=False)


def build_algo_board(board, ranked, k):
  """Algorithm score = mean score of its K best configs (padded with 0 if it has
  fewer than K). This answers "how good is this algorithm when tuned well":
    - bad configs don't drag it down (only its top K count)
    - having many configs doesn't help beyond K slots
    - having fewer than K configs is penalized (empty slots count as 0)"""
  rows = []
  for method, grp in board.groupby("method"):
    top = grp.nlargest(k, "score")
    rows.append({
        "method": method,
        "algo_score": top["score"].sum() / k,
        "best_cfg_score": top["score"].max(),
        "n_configs": len(grp),
        "top_mean_time_s": top["mean_time_s"].mean(),
    })
  out = pd.DataFrame(rows)
  wins = ranked[ranked["rank"] == 1].groupby("method")["graph"].nunique()
  out["graphs_won"] = out["method"].map(wins).fillna(0).astype(int)
  return out.sort_values("algo_score", ascending=False).reset_index(drop=True)


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument("file", help="path to CSV data file")
  ap.add_argument("--outdir", default="results", help="where to save plots/CSVs")
  ap.add_argument("--show", action="store_true", help="also display plots")
  ap.add_argument("--top-algos", type=int, default=TOP_ALGOS, help="how many algorithms to present")
  ap.add_argument("--top-configs", type=int, default=TOP_PER_TYPE, help="configs per algorithm")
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
  n_graphs = df["graph"].nunique()

  header(f"DATA OVERVIEW: {args.file}")
  print(f"Rows: {len(df)}")
  print(f"Methods: {list(df['method'].unique())}")
  print(f"Graphs: {list(df['graph'].unique())}")

  # 1. Full analysis per graph
  for graph_name, g in df.groupby("graph"):
    analyze_graph(g, graph_name, args.outdir, args.show)

  # 2. Score every row within its graph, then aggregate
  ranked = pd.concat([score_graph(g) for _, g in df.groupby("graph")])
  ranked.to_csv(os.path.join(args.outdir, "per_graph_scores.csv"), index=False)

  board = build_config_board(ranked, n_graphs)
  board.to_csv(os.path.join(args.outdir, "config_leaderboard.csv"), index=False)

  algo_board = build_algo_board(board, ranked, args.top_configs)
  algo_board.to_csv(os.path.join(args.outdir, "algorithm_leaderboard.csv"), index=False)

  # 3. Present: top algorithms, then the best configs of each
  header(f"ALGORITHM RANKING (mean score of each algorithm's top {args.top_configs} configs, "
         f"{n_graphs} graphs, 0..1)")
  print(algo_board.round(4).to_string(index=False))

  cols = ["config_idx", "config", "score", "mean_rank", "best_rank", "graphs",
          "mean_weight", "mean_time_s"]
  for i, row in algo_board.head(args.top_algos).iterrows():
    method = row["method"]
    header(f"#{i + 1} {method}  (algo score {row['algo_score']:.4f}, "
           f"graphs won {row['graphs_won']})")
    grp = board[board["method"] == method].head(args.top_configs)
    print(grp[cols].round(4).to_string(index=False))

  print(f"\nSaved plots and CSVs to: {os.path.abspath(args.outdir)}")


if __name__ == "__main__":
  main()