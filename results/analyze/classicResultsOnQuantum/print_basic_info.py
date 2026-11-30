import argparse
import pandas as pd

# Reference OPT values from the quantum benchmark graphs
OPT_MAP = {
    "N20E40_1": 31,
    "N20E40_2": 34,
    "N20E50_1": 37,
    "N20E50_2": 37,
    "N20E50_3": 39,
    "N20E60_1": 44,
    "N20E60_2": 44,
    "N20E60_3": 45,
    "N20E60_4": 47,
    "N20E80_1": 56,
    "N20E80_2": 56,
}


def fmt_pl(val: float, dec: int = 3) -> str:
    return f"{val:.{dec}f}".replace(".", "{,}")


def make_variant_label(row: pd.Series) -> str:
    cfg = str(row["config"]).strip() if pd.notna(row["config"]) else ""
    return f"{row['method']} ({cfg})" if cfg else str(row["method"])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Summarize classical Max-Cut results on quantum benchmark graphs and print a LaTeX table."
    )
    parser.add_argument("csv_path", help="Path to the input CSV file")
    args = parser.parse_args()

    df = pd.read_csv(args.csv_path)
    df["graph_clean"] = df["graph"].astype(str).str.replace(".graph", "", regex=False)
    df["OPT"] = df["graph_clean"].map(OPT_MAP)

    if df["OPT"].isna().any():
        missing = sorted(df.loc[df["OPT"].isna(), "graph_clean"].unique())
        raise ValueError(f"Missing OPT values for graphs: {missing}")

    df["total_time_s"] = df["time_s"] + df["gw_prep_s"].fillna(0.0)
    df["is_opt"] = df["weight"] >= df["OPT"]
    df["variant"] = df.apply(make_variant_label, axis=1)

    summary_rows = []
    for variant, g in df.groupby("variant", sort=False):
        per_graph = g.groupby("graph_clean").agg(
            OPT=("OPT", "first"),
            c_mean=("weight", "mean"),
            c_max=("weight", "max"),
            hit_rate=("is_opt", "mean"),
            time_ms=("total_time_s", lambda s: s.mean() * 1000.0),
        )
        per_graph["r_mean"] = per_graph["c_mean"] / per_graph["OPT"]
        per_graph["r_max"] = per_graph["c_max"] / per_graph["OPT"]

        opt_graphs_count = int((per_graph["c_max"] >= per_graph["OPT"]).sum())

        summary_rows.append({
            "variant": variant,
            "r_mean": per_graph["r_mean"].mean(),
            "r_max": per_graph["r_max"].mean(),
            "opt_trials_pct": per_graph["hit_rate"].mean() * 100.0,
            "opt_graphs": f"{opt_graphs_count}/{len(per_graph)}",
            "avg_time_ms": per_graph["time_ms"].mean(),
        })

    summary_df = pd.DataFrame(summary_rows).sort_values(
        by=["r_mean", "avg_time_ms"], ascending=[False, True]
    )

    print("=== GLOBAL SUMMARY ===")
    print(summary_df.to_string(index=False))
    print()

    print("=== LATEX SUMMARY TABLE ===")
    print(r"\begin{table}[ht]")
    print(r"\centering")
    print(
        r"\caption{Metody klasyczne na 11 instancjach z eksperymentów kwantowych: "
        r"średni współczynnik aproksymacji $\bar{r}$, odsetek prób osiągających $\mathrm{OPT}$, "
        r"liczba instancji z osiągniętym $\mathrm{OPT}$ oraz średni czas pojedynczego uruchomienia.}"
    )
    print(r"\label{tab:classic-on-quantum}")
    print(r"\small")
    print(r"\begin{tabular}{lrrrrr}")
    print(r"\toprule")
    print(
        r"\textbf{Metoda} & $\bar{r}$ & $r_{\max}$ & "
        r"$\mathrm{OPT}_{\text{próby}}$ [\%] & $\mathrm{OPT}_{\text{grafy}}$ & \textbf{Czas [ms]} \\"
    )
    print(r"\midrule")

    for _, row in summary_df.iterrows():
        print(
            f"\\texttt{{{row['variant']}}} & "
            f"${fmt_pl(row['r_mean'], 3)}$ & "
            f"${fmt_pl(row['r_max'], 3)}$ & "
            f"${fmt_pl(row['opt_trials_pct'], 1)}\\,\\%$ & "
            f"{row['opt_graphs']} & "
            f"${fmt_pl(row['avg_time_ms'], 3)}$ \\\\"
        )

    print(r"\bottomrule")
    print(r"\end{tabular}")
    print(r"\end{table}")
    print()

    best_variant = summary_df.iloc[0]["variant"]
    best_per_graph = (
        df[df["variant"] == best_variant]
        .groupby("graph_clean")
        .agg(
            E=("n_edges", "first"),
            OPT=("OPT", "first"),
            c_mean=("weight", "mean"),
            c_max=("weight", "max"),
            avg_time_ms=("total_time_s", lambda s: s.mean() * 1000.0),
        )
        .reset_index()
    )

    print(f"=== PER-GRAPH BREAKDOWN ({best_variant}) ===")
    print(best_per_graph.to_string(index=False))


if __name__ == "__main__":
    main()