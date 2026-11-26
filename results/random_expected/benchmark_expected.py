"""
Benchmark the randomized 0.5-approximation (uniform random partition) on every .graph found.
Trial counts are hard-coded below (CONFIG section). Results are printed live AND appended to a CSV.

  python bench_half.py graphs/
  python bench_half.py graphs/ other_graphs/*.graph --out half.csv
  python bench_half.py graphs/ --dry-run

Re-running with the same --out skips runs already in the CSV (resume).
"""
import argparse
import csv
import glob
import os
import re
import sys
import time
import traceback
from datetime import datetime

from implementation.util.python.Graph import Graph

# >>> adjust this import to wherever your ctypes wrapper (with randomized_half_stats) lives <<<
from implementation.methodologies.approximations.python.cpplib_approximations import randomized_half_stats

# ===================================================================================================
# CONFIG (edit here)
# ===================================================================================================
TRIALS_ABS = []                     # absolute trial counts
TRIALS_N_MULTS = [500]              # multiples of N  ->  N, 10N, 100N trials
REPEATS = 1                         # independent repeats per trial count (seed + repeat)
BASE_SEED = 42
MAX_TRIALS = 0                      # skip trial counts above this (0 = no cap)
SKIP_N = []                         # skip graphs with these N values (from filename), e.g. [5000]
PRINT_PERCENTILES = True            # print the percentile line under each run
PRINT_GRAPH_SUMMARY = True          # print an aggregate table per graph after its runs
# ===================================================================================================

PCTS = [1, 5, 10, 25, 50, 75, 90, 95, 99]

COLUMNS = (["graph", "graph_path", "n_vertices", "n_edges", "spec", "trials", "repeat", "seed",
            "total_weight", "expected_random", "best", "worst", "mean", "stddev", "median"]
           + [f"p{p}" for p in PCTS]
           + ["best_ratio", "mean_ratio", "worst_ratio", "time_s", "timestamp"])

_N_RE = re.compile(r"(?:^|[\\/._-])N(\d+)(?:[\\/._-]|$)", re.IGNORECASE)


def find_graphs(paths):
  files = []
  for p in paths:
    if os.path.isdir(p):
      files += glob.glob(os.path.join(p, "**", "*.graph"), recursive=True)
    else:
      expanded = glob.glob(p, recursive=True)
      files += [f for f in (expanded or [p]) if os.path.isfile(f)]
  return sorted(set(files))


def n_from_name(path):
  m = _N_RE.search(os.path.basename(path))
  return int(m.group(1)) if m else -1


def build_trial_plan(n):
  """Sorted list of (trials, spec_label), deduplicated by trial count."""
  plan = {}
  for t in TRIALS_ABS:
    plan.setdefault(int(t), f"abs:{t}")
  for m in TRIALS_N_MULTS:
    t = max(1, int(round(m * n)))
    plan.setdefault(t, f"{m:g}N")
  if MAX_TRIALS:
    plan = {t: s for t, s in plan.items() if t <= MAX_TRIALS}
  return sorted(plan.items())


def load_done(path):
  done = set()
  if os.path.exists(path) and os.path.getsize(path) > 0:
    with open(path, newline="") as f:
      for r in csv.DictReader(f):
        done.add((r["graph_path"], int(r["trials"]), int(r["repeat"])))
  return done


# ---------- terminal output ----------
ROW_HDR = (f"{'spec':>9} {'trials':>10} {'rep':>3} | {'best':>12} {'mean':>12} {'worst':>12} "
           f"{'std':>10} | {'best/W':>7} {'mean/W':>7} {'worst/W':>7} | {'time':>8}")


def print_row(spec, trials, r, s, wall):
  print(f"{spec:>9} {trials:>10} {r:>3} | {s['best']:>12.2f} {s['mean']:>12.2f} {s['worst']:>12.2f} "
        f"{s['stddev']:>10.2f} | {s['best_ratio']:>7.4f} {s['mean_ratio']:>7.4f} "
        f"{s['worst_ratio']:>7.4f} | {wall:>7.2f}s", flush=True)
  if PRINT_PERCENTILES:
    pcs = "  ".join(f"p{p}={s['percentiles'][p]:.1f}" for p in PCTS)
    print(f"{'':>9} {'':>10} {'':>3} |   {pcs}", flush=True)


def print_graph_summary(rows):
  """rows: list of (spec, trials, stats dict). Aggregates repeats per trial count."""
  by = {}
  for spec, trials, s in rows:
    by.setdefault((trials, spec), []).append(s)
  print(f"\n  Summary (avg over repeats):")
  print(f"  {'spec':>9} {'trials':>10} {'reps':>4} | {'avg best':>12} {'max best':>12} "
        f"{'avg mean':>12} | {'avg best/W':>10} {'max best/W':>10}")
  for (trials, spec), ss in sorted(by.items()):
    k = len(ss)
    print(f"  {spec:>9} {trials:>10} {k:>4} | {sum(x['best'] for x in ss)/k:>12.2f} "
          f"{max(x['best'] for x in ss):>12.2f} {sum(x['mean'] for x in ss)/k:>12.2f} | "
          f"{sum(x['best_ratio'] for x in ss)/k:>10.4f} {max(x['best_ratio'] for x in ss):>10.4f}")
  print()


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument("paths", nargs="+", help="dirs (recursive), files or globs")
  ap.add_argument("--out", default="half_results.csv")
  ap.add_argument("--dry-run", action="store_true")
  args = ap.parse_args()

  graph_files = find_graphs(args.paths)
  if SKIP_N:
    graph_files = [g for g in graph_files if n_from_name(g) not in set(SKIP_N)]
  if not graph_files:
    sys.exit(f"No valid .graph files: {args.paths}")

  # smallest N first so you get results quickly
  graph_files.sort(key=lambda p: (n_from_name(p), os.path.getsize(p), p))
  root = os.path.commonpath([os.path.dirname(os.path.abspath(g)) for g in graph_files])

  plans, graphs = {}, {}
  total_runs, total_trials = 0, 0
  for g in graph_files:
    n = n_from_name(g)
    if n < 0 and TRIALS_N_MULTS:
      graphs[g] = Graph(g)
      n = graphs[g].V_count
    plans[g] = build_trial_plan(max(n, 1))
    total_runs += len(plans[g]) * REPEATS
    total_trials += sum(t for t, _ in plans[g]) * REPEATS

  print(f"{len(graph_files)} graph(s) | {total_runs} runs | {total_trials:,} total random partitions")
  print(f"abs trials={TRIALS_ABS} | N multipliers={TRIALS_N_MULTS} | repeats={REPEATS}\n")
  if args.dry_run:
    for g in graph_files:
      print(f"  {os.path.basename(g)}: {[f'{t} ({s})' for t, s in plans[g]]}")
    return

  done = load_done(args.out)
  if done:
    print(f"Resuming: {len(done)} runs already in {args.out}\n")
  write_header = not os.path.exists(args.out) or os.path.getsize(args.out) == 0
  out = open(args.out, "a", newline="")
  w = csv.writer(out)
  if write_header:
    w.writerow(COLUMNS)
  err_f = open(args.out + ".errors.log", "a")

  new_runs, errors = 0, 0
  t_start = time.perf_counter()

  try:
    for g_idx, gpath in enumerate(graph_files, 1):
      rel = os.path.relpath(os.path.abspath(gpath), root)
      gname = os.path.basename(gpath)
      graph = graphs.get(gpath)
      header_printed = False
      graph_rows = []

      for trials, spec in plans[gpath]:
        for r in range(1, REPEATS + 1):
          if (rel, trials, r) in done:
            continue
          if graph is None:
            graph = Graph(gpath)
          nv = graph.V_count
          ne = getattr(graph, "E_count", "")

          if not header_printed:
            print("=" * len(ROW_HDR))
            print(f"[{g_idx}/{len(graph_files)}] {rel}  (V={nv}, E={ne})")
            print(ROW_HDR)
            print("-" * len(ROW_HDR))
            header_printed = True

          seed = BASE_SEED + r
          try:
            t0 = time.perf_counter()
            s = randomized_half_stats(graph, TRIALS=trials, seed=seed)
            wall = time.perf_counter() - t0
          except Exception as e:
            errors += 1
            err_f.write(f"{rel}\ttrials={trials}\trepeat={r}\t{e!r}\n{traceback.format_exc()}\n")
            err_f.flush()
            print(f"  [ERR] {spec} trials={trials} r{r}: {e}", flush=True)
            continue

          w.writerow([gname, rel, nv, ne, spec, trials, r, seed,
                      s["total_weight"], s["expected_random"], s["best"], s["worst"], s["mean"],
                      s["stddev"], s["median"]]
                     + [s["percentiles"][p] for p in PCTS]
                     + [s["best_ratio"], s["mean_ratio"], s["worst_ratio"],
                        f"{wall:.6f}", datetime.now().isoformat(timespec="seconds")])
          out.flush()
          new_runs += 1
          graph_rows.append((spec, trials, s))
          print_row(spec, trials, r, s, wall)

      if graph_rows and PRINT_GRAPH_SUMMARY:
        print_graph_summary(graph_rows)
  except KeyboardInterrupt:
    print("\nInterrupted - progress is saved, re-run the same command to resume.")
  finally:
    out.close()
    err_f.close()

  print(f"Done: {new_runs} new runs, {errors} errors, {time.perf_counter() - t_start:.1f}s -> {args.out}")


if __name__ == "__main__":
  main()