"""
Run every config of every algorithm, M trials each, on every .graph found
(recursively) under the given paths. One CSV row per single run, appended live,
so you can stop/resume at any time and compare everything later.

  python benchmark_all.py path/to/graphs [more paths/globs] --trials 10 --out bench.csv
  python benchmark_all.py graphs/ --warm --gw-slices 200 --out bench_warm.csv
  python benchmark_all.py graphs/ --skip-n 5000              # skip graphs with N=5000
  python benchmark_all.py graphs/ --dry-run                  # just count the runs
  python benchmark_all.py graphs/ --methods tabu grasp       # subset (substring match)
  python benchmark_all.py graphs/ --save-partitions          # also dump partitions (jsonl)

Re-running with the same --out skips runs already in the CSV (resume).
To parallelise: start several processes with different --methods and different --out files.
"""
import argparse
import csv
import glob
import json
import os
import re
import sys
import time
import traceback
from datetime import datetime

try:
  from tqdm import tqdm
except ImportError:
  tqdm = None

from implementation.util.python.Graph import Graph
import implementation.methodologies.heuristics_memetics.python.cpplib_heuristics_memetics as hm

try:
  from implementation.methodologies.approximations.python.Approximate import goemans_williamson
except ImportError:
  goemans_williamson = None

# ===================================================================================================
# Elite Parameter Sets
# ===================================================================================================
CONFIGS = {
    "LocalSearch": [
        {"mode": hm.LocalSearchMode.NAIVE_ONE_FLIP},
        {"mode": hm.LocalSearchMode.K_FLIP, "k": 2, "_trials": 15},
        {"mode": hm.LocalSearchMode.K_FLIP, "k": 3, "_trials": 2},
        {"mode": hm.LocalSearchMode.KERNIGHAN_LIN},
    ],
    "TabuSearch": [
        {"max_iterations": 1_000_000, "tabu_tenure": 25, "mode": hm.TabuMode.SHORT_TERM_ONLY},
        {"max_iterations": 1_000_000, "tabu_tenure": 50, "mode": hm.TabuMode.SHORT_TERM_ONLY},

        {"max_iterations": 1_000_000, "tabu_tenure": 15, "mode": hm.TabuMode.SHORT_AND_LONG_TERM},
        {"max_iterations": 1_000_000, "tabu_tenure": 25, "mode": hm.TabuMode.SHORT_AND_LONG_TERM},
    ],
    "Simulated Annealing": [
        {"max_iterations": 5_000_000, "cooling_rate": 0.999, "initial_temp": 25},
        {"max_iterations": 5_000_000, "cooling_rate": 0.9995, "initial_temp": 25},
        {"max_iterations": 5_000_000, "cooling_rate": 0.999, "initial_temp": 5},
        {"max_iterations": 5_000_000, "cooling_rate": 0.9995, "initial_temp": 5},
    ],
    "VNS": [
        {"k_max": 8, "max_iterations": 700},
        {"k_max": 12, "max_iterations": 700},
    ],
    "GRASP": [
        {"max_iterations": 500, "alpha": 0.5},
        {"max_iterations": 1250, "alpha": 0.2},
        {"max_iterations": 1250, "alpha": 0.5},
        {"max_iterations": 1250, "alpha": 0.9},
    ],
    "GRASP+PR": [
        {"max_iterations": 1000, "alpha": 0.3, "elite_size": 24},
        {"max_iterations": 1250, "alpha": 1.0, "elite_size": 24},
        {"max_iterations": 1250, "alpha": 0.7, "elite_size": 16},
        {"max_iterations": 1250, "alpha": 0.3, "elite_size": 16},
    ],
    "Genetic": [
        {"population_size": 100, "generations": 1500, "mutation_rate": 0.005, "tournament_k": 3, "crossover_prob": 0.9},
        {"population_size": 200, "generations": 1500, "mutation_rate": 0.005, "tournament_k": 2, "crossover_prob": 0.7},
        {"population_size": 200, "generations": 1500, "mutation_rate": -1.0, "tournament_k": 2, "crossover_prob": 0.9},
    ],
    "Genetic Memetic": [
        {"population_size": 50, "generations": 25, "mutation_rate": 0.01, "tournament_k": 2, "crossover_prob": 0.7},
        {"population_size": 50, "generations": 25, "mutation_rate": 0.03, "tournament_k": 2, "crossover_prob": 0.9},
        {"population_size": 50, "generations": 50, "mutation_rate": 0.01, "tournament_k": 5, "crossover_prob": 0.7},
        {"population_size": 50, "generations": 50, "mutation_rate": 0.03, "tournament_k": 5, "crossover_prob": 0.9},
    ],
    "Island Genetic Memetic": [
        {"population_size": 160, "generations": 50, "migration_interval": 2, "mutation_rate": -1.0, "tournament_k": 2},
        {"population_size": 160, "generations": 50, "migration_interval": 10, "mutation_rate": -1.0, "tournament_k": 2},
        {"population_size": 160, "generations": 50, "migration_interval": 5, "mutation_rate": 0.05, "tournament_k": 2},
        {"population_size": 320, "generations": 50, "migration_interval": 10, "mutation_rate": 0.05, "tournament_k": 2},
    ],
}

WARM_CONFIGS = {
    "Warm LocalSearch": CONFIGS["LocalSearch"],
    "Warm TabuSearch": CONFIGS["TabuSearch"],
    "Warm Simulated Annealing": CONFIGS["Simulated Annealing"],
    "Warm VNS": CONFIGS["VNS"],
    "Warm Genetic": CONFIGS["Genetic"],
    "Warm Genetic Memetic": CONFIGS["Genetic Memetic"],
    "Warm Island Genetic Memetic": CONFIGS["Island Genetic Memetic"],
}

TRIALS_PER_ALGO = {
    "LocalSearch": 25,
    "TabuSearch": 10,
    "Simulated Annealing": 15,
    "VNS": 5,
    "GRASP": 10,
    "GRASP+PR": 5,
    "Genetic": 5,
    "Genetic Memetic": 5,
    "Island Genetic Memetic": 5,

    "Warm LocalSearch": 25,
    "Warm TabuSearch": 10,
    "Warm Simulated Annealing": 15,
    "Warm VNS": 5,
    "Warm Genetic": 5,
    "Warm Genetic Memetic": 5,
    "Warm Island Genetic Memetic": 5,
}

# ===================================================================================================


def algo_kwargs(cfg):
  """Keyword arguments forwarded to the C++ function (excludes _-prefixed metadata)."""
  return {k: v for k, v in cfg.items() if not k.startswith("_")}


def trials_for(cfg, default_trials):
  return int(cfg.get("_trials", default_trials))


def fmt(v):
  """Enums -> their int value, everything else as-is (matches your existing config strings)."""
  if hasattr(v, "value") and not isinstance(v, (int, float, str)):
    v = v.value
  elif hasattr(v, "name") and isinstance(v, int):
    v = int(v)
  return v


def cfg_str(cfg):
  return ";".join(f"{k}={fmt(v)}" for k, v in algo_kwargs(cfg).items())


def resolve(*names):
  """First function name that exists in the C++ module (None if none do)."""
  for n in names:
    if hasattr(hm, n):
      return getattr(hm, n)
  return None


def build_algorithms(include_warm=False):
  """Returns list of (name, func, trials_override_or_None, list of kwargs dicts, is_warm)."""
  cold_specs = [
      ("LocalSearch", resolve("local_search"), CONFIGS.get("LocalSearch", []), False),
      ("TabuSearch", resolve("tabu_search"), CONFIGS.get("TabuSearch", []), False),
      ("Simulated Annealing", resolve("simulated_annealing"), CONFIGS.get("Simulated Annealing", []), False),
      ("VNS", resolve("variable_neighborhood_search"), CONFIGS.get("VNS", []), False),
      ("GRASP", resolve("grasp_search"), CONFIGS.get("GRASP", []), False),
      ("GRASP+PR", resolve("grasp_pr_search", "grasp_path_relinking", "grasp_pr", "grasp_path_relinking_search"), CONFIGS.get("GRASP+PR", []), False),
      ("Genetic", resolve("genetic_algorithm"), CONFIGS.get("Genetic", []), False),
      ("Genetic Memetic", resolve("genetic_ls_algorithm"), CONFIGS.get("Genetic Memetic", []), False),
      ("Island Genetic Memetic", resolve("island_ls_algorithm"), CONFIGS.get("Island Genetic Memetic", []), False),
  ]

  warm_specs = [
      ("Warm LocalSearch", resolve("local_search"), WARM_CONFIGS.get("Warm LocalSearch", []), True),
      ("Warm TabuSearch", resolve("tabu_search"), WARM_CONFIGS.get("Warm TabuSearch", []), True),
      ("Warm Simulated Annealing", resolve("simulated_annealing"), WARM_CONFIGS.get("Warm Simulated Annealing", []), True),
      ("Warm VNS", resolve("variable_neighborhood_search"), WARM_CONFIGS.get("Warm VNS", []), True),
      ("Warm Genetic", resolve("genetic_algorithm"), WARM_CONFIGS.get("Warm Genetic", []), True),
      ("Warm Genetic Memetic", resolve("genetic_ls_algorithm"), WARM_CONFIGS.get("Warm Genetic Memetic", []), True),
      ("Warm Island Genetic Memetic", resolve("island_ls_algorithm"), WARM_CONFIGS.get("Warm Island Genetic Memetic", []), True),
  ] if include_warm else []

  return [
      (name, func, TRIALS_PER_ALGO.get(name), cfgs, is_warm)
      for name, func, cfgs, is_warm in (cold_specs + warm_specs)
  ]


def get_warm_starts(graph, num_slices=200, top_slices=1, verbose=False):
  """Calls goemans_williamson once per graph and returns (list_of_Result, gw_prep_seconds)."""
  gw_out = goemans_williamson(
      graph,
      RANDOM_SLICE_TRIALS=num_slices,
      SOLVE_VERBOSE=verbose,
      TOP_SLICES=max(1, int(top_slices)),
  )
  pool = list(gw_out) if isinstance(gw_out, (list, tuple)) else [gw_out]
  prep_s = float(getattr(pool[0], "execution_time", 0.0)) if pool else 0.0
  return pool, prep_s


def find_graphs(paths):
  files = []
  for p in paths:
    if os.path.isdir(p):
      found = glob.glob(os.path.join(p, "**", "*.graph"), recursive=True)
      if not found:
        print(f"No `.graph` files found under '{p}'")
      files += found
    else:
      expanded = glob.glob(p, recursive=True)
      files += [f for f in (expanded or [p]) if os.path.isfile(f)]
  return sorted(set(files))


_N_RE = re.compile(r"(?:^|[\\/._-])N(\d+)(?:[\\/._-]|$)", re.IGNORECASE)
_E_RE = re.compile(r"(?:^|[\\/._-])E(\d+)(?:[\\/._-]|$)", re.IGNORECASE)


def graph_sort_key(path):
  """Sort biggest N first, then biggest E, then file size as fallback."""
  base = os.path.basename(path)
  m_n = _N_RE.search(base)
  m_e = _E_RE.search(base)
  n_val = int(m_n.group(1)) if m_n else -1
  e_val = int(m_e.group(1)) if m_e else -1
  return (-n_val, -e_val, -os.path.getsize(path), path)


def filter_skip_n(paths, skip_n):
  if not skip_n:
    return paths, 0
  skip_set = set(skip_n)

  def _matches_skip(p):
    for m in _N_RE.finditer(p):
      if int(m.group(1)) in skip_set:
        return True
    return False

  kept = [p for p in paths if not _matches_skip(p)]
  return kept, len(paths) - len(kept)


def format_eta(seconds):
  if seconds is None or seconds < 0:
    return "?"
  if seconds < 60:
    return f"{seconds:.0f}s"
  if seconds < 3600:
    return f"{seconds / 60:.1f}m"
  return f"{seconds / 3600:.1f}h"


def graph_dims(graph):
  def read(names):
    for n in names:
      v = getattr(graph, n, None)
      if callable(v):
        try:
          v = v()
        except TypeError:
          continue
      if v is not None:
        return len(v) if hasattr(v, "__len__") else v
    return ""

  return (
      read(["V_count", "num_vertices", "n_vertices", "numVertices", "n", "num_nodes", "vertices", "V"]),
      read(["E_count", "num_edges", "n_edges", "numEdges", "m", "edges", "E"]),
  )


COLUMNS = ["method", "graph", "graph_path", "n_vertices", "n_edges", "config_idx", "config",
           "trial", "seed", "weight", "cut_edges", "time_s", "wall_s", "gw_prep_s", "timestamp"]


def load_done(path):
  done = set()
  if os.path.exists(path) and os.path.getsize(path) > 0:
    with open(path, newline="") as f:
      for r in csv.DictReader(f):
        done.add((r["graph_path"], r["method"], r["config"], int(r["trial"])))
  return done


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument("paths", nargs="+", help="dirs (searched recursively), files or glob patterns")
  ap.add_argument("--out", default="benchmark_results.csv")
  ap.add_argument("--trials", type=int, default=10, help="M: runs per config (default 10)")
  ap.add_argument("--seed", type=int, default=42, help="trial t uses seed + t")
  ap.add_argument("--methods", nargs="*", help="only methods whose name contains one of these (case-insens.)")
  ap.add_argument("--skip-n", type=int, nargs="*", default=[], help="skip graphs matching these N values")
  ap.add_argument("--warm", action="store_true", help="also run warm-started configs from Goemans-Williamson")
  ap.add_argument("--gw-slices", type=int, default=200, help="RANDOM_SLICE_TRIALS for GW (default: 200)")
  ap.add_argument("--gw-verbose", action="store_true", help="enable MOSEK solver verbose logs")
  ap.add_argument("--save-partitions", action="store_true", help="also write <out>.partitions.jsonl")
  ap.add_argument("--dry-run", action="store_true", help="only print how many runs there would be")
  args = ap.parse_args()

  graph_files = find_graphs(args.paths)
  graph_files, skipped_n = filter_skip_n(graph_files, args.skip_n)
  if skipped_n:
    print(f"Skipped {skipped_n} graph(s) with N in {sorted(set(args.skip_n))}\n")
  if not graph_files:
    sys.exit(f"No valid `.graph` files remaining: {args.paths}")

  graph_files.sort(key=graph_sort_key)

  # graph_path relative to the common root so it stays unique across subfolders
  root = os.path.commonpath([os.path.dirname(os.path.abspath(g)) for g in graph_files])

  algos = []
  for name, func, algo_trials, cfgs, is_warm in build_algorithms(include_warm=args.warm):
    if args.methods and not any(m.lower() in name.lower() for m in args.methods):
      continue
    if func is None:
      print(f"[!] Skipping '{name}': function not found in the C++ module (fix the name in build_algorithms)")
      continue
    n_trials = args.trials if algo_trials is None else algo_trials
    algos.append((name, func, n_trials, cfgs, is_warm))

  max_warm_trials = max(
      (trials_for(c, n_trials) for _, _, n_trials, cfgs, is_warm in algos if is_warm for c in cfgs),
      default=0,
  )

  per_graph = sum(
      sum(trials_for(c, n_trials) for c in cfgs)
      for _, _, n_trials, cfgs, _ in algos
  )
  total = per_graph * len(graph_files)
  print(f"{len(graph_files)} graph(s) (sorted by N desc, then E desc) | default {args.trials} trials/config")
  for name, _, n_trials, cfgs, _ in algos:
    algo_runs = sum(trials_for(c, n_trials) for c in cfgs)
    print(f"  {name:<26} {len(cfgs):>5} configs (default {n_trials:<2} trials) -> {algo_runs:>6} runs/graph")
  print(f"TOTAL: {per_graph} runs/graph, {total} runs overall\n")
  if args.dry_run:
    return

  done = load_done(args.out)
  if done:
    print(f"Resuming: {len(done)} runs already in {args.out}\n")
  write_header = not os.path.exists(args.out) or os.path.getsize(args.out) == 0
  out = open(args.out, "a", newline="")
  w = csv.writer(out)
  if write_header:
    w.writerow(COLUMNS)
  part_f = open(args.out + ".partitions.jsonl", "a") if args.save_partitions else None
  err_f = open(args.out + ".errors.log", "a")

  finished = len(done)
  new_runs, errors = 0, 0
  t_start = time.perf_counter()
  num_graphs = len(graph_files)

  try:
    for g_idx, gpath in enumerate(graph_files, 1):
      rel = os.path.relpath(os.path.abspath(gpath), root)
      gname = os.path.basename(gpath)
      graph = None
      warm_starts = None
      gw_prep_s = 0.0
      gw_failed = False
      g_pbar = None
      log = print

      try:
        for method, func, algo_trials, cfgs, is_warm in algos:
          if is_warm and gw_failed:
            continue
          for idx, cfg in enumerate(cfgs, 1):
            cs = cfg_str(cfg)
            call_cfg = algo_kwargs(cfg)
            n_trials = trials_for(cfg, algo_trials)

            for t in range(1, n_trials + 1):
              if (rel, method, cs, t) in done:
                continue
              if graph is None:
                graph = Graph(gpath)
                nv, ne = graph_dims(graph)
                g_done = sum(1 for (gp, _, _, _) in done if gp == rel)
                if tqdm is not None:
                  g_pbar = tqdm(
                      total=per_graph,
                      initial=g_done,
                      desc=f"[{g_idx}/{num_graphs}] {gname}",
                      unit="run",
                      dynamic_ncols=True,
                  )
                  log = g_pbar.write
                else:
                  log(f"\n=== [{g_idx}/{num_graphs}] {rel} (V={nv}, E={ne}) ===")

              if is_warm and warm_starts is None:
                try:
                  warm_starts, gw_prep_s = get_warm_starts(
                      graph,
                      num_slices=args.gw_slices,
                      top_slices=max_warm_trials,
                      verbose=args.gw_verbose,
                  )
                except Exception as e:
                  gw_failed = True
                  errors += 1
                  err_f.write(f"{rel}\t{method}\t{cs}\ttrial={t}\tGW_PREP_ERR: {e!r}\n{traceback.format_exc()}\n")
                  err_f.flush()
                  log(f"  [ERR] GW warm starts failed on {gname}: {e}")
                  break

              seed = args.seed + t
              try:
                t0 = time.perf_counter()
                if is_warm:
                  config_pool = warm_starts[:n_trials]
                  init_res = config_pool[min(t - 1, len(config_pool) - 1)]
                  res = func(graph, seed=seed, initial_result=init_res, **call_cfg)
                else:
                  res = func(graph, seed=seed, **call_cfg)
                wall = time.perf_counter() - t0
              except Exception as e:
                errors += 1
                err_f.write(f"{rel}\t{method}\t{cs}\ttrial={t}\t{e!r}\n{traceback.format_exc()}\n")
                err_f.flush()
                log(f"  [ERR] {method} #{idx} t{t}: {e}")
                continue

              prep_col = f"{gw_prep_s:.6f}" if is_warm else "0.000000"
              w.writerow([method, gname, rel, nv, ne, idx, cs, t, seed, res.cut_weight,
                          res.cut_edge_count, f"{res.execution_time:.6f}", f"{wall:.6f}", prep_col,
                          datetime.now().isoformat(timespec="seconds")])
              out.flush()
              if part_f:
                try:
                  part_f.write(json.dumps({"graph_path": rel, "method": method, "config": cs, "trial": t,
                                           "warm": is_warm,
                                           "partition": [int(x) for x in res.partition]}) + "\n")
                  part_f.flush()
                except Exception as e:
                  err_f.write(f"partition dump failed: {e!r}\n")

              finished += 1
              new_runs += 1
              rem = max(0, total - finished)
              g_eta = format_eta(((time.perf_counter() - t_start) / new_runs) * rem) if new_runs > 0 else "?"
              if g_pbar is not None:
                g_pbar.set_postfix_str(f"{method} #{idx} t{t}/{n_trials} | {res.execution_time:.4f}s | gETA={g_eta}")
                g_pbar.update(1)
              elif new_runs % 25 == 0 or t == n_trials:
                log(f"  [{g_idx}/{num_graphs}] {method} #{idx}/{len(cfgs)} t{t}/{n_trials} -> "
                    f"{res.cut_weight} ({res.execution_time:.4f}s) | gETA={g_eta} | {gname}")
            if is_warm and gw_failed:
              break
      finally:
        if g_pbar is not None:
          g_pbar.close()
  except KeyboardInterrupt:
    print("\nInterrupted - progress is saved, re-run the same command to resume.")
  finally:
    out.close()
    err_f.close()
    if part_f:
      part_f.close()

  print(f"\nDone: {new_runs} new runs, {errors} errors -> {args.out}")


if __name__ == "__main__":
  main()