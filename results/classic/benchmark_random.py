"""
Run every config of the simple randomized algorithms (randomized_half,
randomized_greedy_edges, randomized_greedy_vertices), M trials each, on every
.graph found (recursively) under the given paths. One CSV row per single run,
appended live, so you can stop/resume at any time.

Same CSV columns / resume logic as benchmark_all.py, so the output can be
concatenated with the other benchmark CSVs.

  python benchmark_randoms.py path/to/graphs --trials 25 --out bench_randoms.csv
  python benchmark_randoms.py graphs/ --skip-n 5000
  python benchmark_randoms.py graphs/ --dry-run
  python benchmark_randoms.py graphs/ --methods greedy       # substring match
  python benchmark_randoms.py graphs/ --save-partitions

Re-running with the same --out skips runs already in the CSV (resume).

NOTE: the C++ functions may not accept a `seed` kwarg (run_all.py never passes
one). The script tries `seed=` first; if the call raises TypeError it falls back
to calling without it (once per function, remembered) and the seed column is
still recorded for bookkeeping, but then runs are NOT reproducible.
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
import implementation.methodologies.approximations.python.cpplib_approximations as cpplibax

# ===================================================================================================
# Parameter sets. "TRIALS" is the *internal* number of random samples inside one C++ call;
# "_trials" (optional) overrides how many independent benchmark runs are done for that config.
# ===================================================================================================
CONFIGS = {
    "Randomized 0.5": [
        {"TRIALS": 10000},
    ],
    "Randomized Greedy Edges": [
        {"TRIALS": 10000},
    ],
    "Randomized Greedy Vertices": [
        {"TRIALS": 10000},
    ],
}

TRIALS_PER_ALGO = {
    "Randomized 0.5": 10,
    "Randomized Greedy Edges": 10,
    "Randomized Greedy Vertices": 10,
}

# ===================================================================================================


def algo_kwargs(cfg):
  return {k: v for k, v in cfg.items() if not k.startswith("_")}


def trials_for(cfg, default_trials):
  return int(cfg.get("_trials", default_trials))


def fmt(v):
  if hasattr(v, "value") and not isinstance(v, (int, float, str)):
    v = v.value
  return v


def cfg_str(cfg):
  return ";".join(f"{k}={fmt(v)}" for k, v in algo_kwargs(cfg).items())


def resolve(*names):
  for n in names:
    if hasattr(cpplibax, n):
      return getattr(cpplibax, n)
  return None


def build_algorithms():
  """Returns list of (name, func, trials_override_or_None, list of kwargs dicts)."""
  specs = [
      ("Randomized 0.5", resolve("randomized_half")),
      ("Randomized Greedy Edges", resolve("randomized_greedy_edges")),
      ("Randomized Greedy Vertices", resolve("randomized_greedy_vertices")),
  ]
  return [(name, func, TRIALS_PER_ALGO.get(name), CONFIGS.get(name, [])) for name, func in specs]


# Per-function memory of whether `seed=` is accepted: None = unknown, True/False = known.
_SEED_OK = {}


def call_algo(name, func, graph, seed, call_cfg):
  """Calls func with seed if supported, otherwise without. Returns result."""
  ok = _SEED_OK.get(name)
  if ok is None or ok is True:
    try:
      res = func(graph, seed=seed, **call_cfg)
      _SEED_OK[name] = True
      return res
    except TypeError:
      if ok is True:
        raise  # seed worked before, so this is a real error
      _SEED_OK[name] = False
      print(f"[i] '{name}' does not accept seed=; running unseeded (not reproducible).")
  return func(graph, **call_cfg)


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
    return any(int(m.group(1)) in skip_set for m in _N_RE.finditer(p))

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
  ap.add_argument("--out", default="benchmark_randoms.csv")
  ap.add_argument("--trials", type=int, default=25, help="default runs per config if the algo has no override (default 25)")
  ap.add_argument("--seed", type=int, default=42, help="trial t uses seed + t")
  ap.add_argument("--methods", nargs="*", help="only methods whose name contains one of these (case-insens.)")
  ap.add_argument("--skip-n", type=int, nargs="*", default=[], help="skip graphs matching these N values")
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
  root = os.path.commonpath([os.path.dirname(os.path.abspath(g)) for g in graph_files])

  algos = []
  for name, func, algo_trials, cfgs in build_algorithms():
    if args.methods and not any(m.lower() in name.lower() for m in args.methods):
      continue
    if func is None:
      print(f"[!] Skipping '{name}': function not found in cpplib_approximations (fix the name in build_algorithms)")
      continue
    n_trials = args.trials if algo_trials is None else algo_trials
    algos.append((name, func, n_trials, cfgs))

  per_graph = sum(sum(trials_for(c, n_trials) for c in cfgs) for _, _, n_trials, cfgs in algos)
  total = per_graph * len(graph_files)
  print(f"{len(graph_files)} graph(s) (sorted by N desc, then E desc)")
  for name, _, n_trials, cfgs in algos:
    algo_runs = sum(trials_for(c, n_trials) for c in cfgs)
    print(f"  {name:<28} {len(cfgs):>3} configs (default {n_trials:<3} trials) -> {algo_runs:>5} runs/graph")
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
      nv = ne = ""
      g_pbar = None
      log = print

      try:
        for method, func, algo_trials, cfgs in algos:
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

              seed = args.seed + t
              try:
                t0 = time.perf_counter()
                res = call_algo(method, func, graph, seed, call_cfg)
                wall = time.perf_counter() - t0
              except Exception as e:
                errors += 1
                err_f.write(f"{rel}\t{method}\t{cs}\ttrial={t}\t{e!r}\n{traceback.format_exc()}\n")
                err_f.flush()
                log(f"  [ERR] {method} #{idx} t{t}: {e}")
                continue

              exec_time = getattr(res, "execution_time", wall)
              w.writerow([method, gname, rel, nv, ne, idx, cs, t, seed, res.cut_weight,
                          res.cut_edge_count, f"{exec_time:.6f}", f"{wall:.6f}", "0.000000",
                          datetime.now().isoformat(timespec="seconds")])
              out.flush()
              if part_f:
                try:
                  part_f.write(json.dumps({"graph_path": rel, "method": method, "config": cs, "trial": t,
                                           "warm": False,
                                           "partition": [int(x) for x in res.partition]}) + "\n")
                  part_f.flush()
                except Exception as e:
                  err_f.write(f"partition dump failed: {e!r}\n")

              finished += 1
              new_runs += 1
              rem = max(0, total - finished)
              g_eta = format_eta(((time.perf_counter() - t_start) / new_runs) * rem)
              if g_pbar is not None:
                g_pbar.set_postfix_str(f"{method} #{idx} t{t}/{n_trials} | {exec_time:.4f}s | gETA={g_eta}")
                g_pbar.update(1)
              elif new_runs % 25 == 0 or t == n_trials:
                log(f"  [{g_idx}/{num_graphs}] {method} #{idx}/{len(cfgs)} t{t}/{n_trials} -> "
                    f"{res.cut_weight} ({exec_time:.4f}s) | gETA={g_eta} | {gname}")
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