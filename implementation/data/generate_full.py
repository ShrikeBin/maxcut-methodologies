import os
import networkx as nx
import numpy as np


def _build_graph(model, n, directed, num_edges, p, m, k, rewire_p, sizes, probs, seed):
    """Create one raw NetworkX graph for the chosen model."""
    if model == "uniform":
        max_possible = n * (n - 1) if directed else n * (n - 1) // 2
        if num_edges > max_possible:
            raise ValueError(f"EDGES ({num_edges}) > MAX_POSSIBLE_EDGES ({max_possible})")
        return nx.gnm_random_graph(n, num_edges, seed=seed, directed=directed)

    if model == "binomial":
        return nx.erdos_renyi_graph(n, p, seed=seed, directed=directed)

    if model == "barabasi_albert":
        G = nx.barabasi_albert_graph(n, m, seed=seed)
        return G.to_directed() if directed else G

    if model == "watts_strogatz":
        G = nx.watts_strogatz_graph(n, k, rewire_p, seed=seed)
        return G.to_directed() if directed else G

    if model == "stochastic_block":
        return nx.stochastic_block_model(sizes, probs, seed=seed, directed=directed)


def _is_connected(G, directed):
    return nx.is_strongly_connected(G) if directed else nx.is_connected(G)


def _bridge_components(G, directed, rng):
    """Add the minimum number of edges needed to make G connected
    (strongly connected if directed). Returns the number of edges added."""
    if directed:
        comps = [list(c) for c in nx.strongly_connected_components(G)]
    else:
        comps = [list(c) for c in nx.connected_components(G)]

    if len(comps) <= 1:
        return 0

    order = rng.permutation(len(comps))
    comps = [comps[i] for i in order]
    added = 0

    if directed:
        # Link components in a cycle -> one big strongly connected component
        for i in range(len(comps)):
            u = int(rng.choice(comps[i]))
            v = int(rng.choice(comps[(i + 1) % len(comps)]))
            G.add_edge(u, v)
            added += 1
    else:
        # Link components in a chain -> a spanning connection with (#components - 1) edges
        for i in range(len(comps) - 1):
            u = int(rng.choice(comps[i]))
            v = int(rng.choice(comps[i + 1]))
            G.add_edge(u, v)
            added += 1
    return added


def generate_random_graph(
        model_choice=4,        # 1: uniform, 2: binomial, 3: barabasi_albert, 4: watts_strogatz, 5: stochastic_block
        num_vertices=1000,
        num_edges=15000,       # 'uniform' (G(n, M))
        p=0.005,               # 'binomial' (G(n, p))
        m=5,                   # 'barabasi_albert'
        k=6,                   # 'watts_strogatz'
        rewire_p=0.1,          # 'watts_strogatz'
        sizes=None,            # 'stochastic_block'
        probs=None,            # 'stochastic_block'
        min_weight=1.0,
        max_weight=5.0,
        directed=False,
        weighted=False,
        ensure_connected=True, # connected (strongly connected if directed)
        max_tries=200,         # retries before falling back to bridging
        seed=None):            # set for reproducible output

    model_map = {1: "uniform", 2: "binomial", 3: "barabasi_albert",
                 4: "watts_strogatz", 5: "stochastic_block"}
    if model_choice not in model_map:
        raise ValueError(f"Invalid model choice: {model_choice}. Choose between 1 and 5.")

    model = model_map[model_choice]
    n = int(num_vertices)
    num_edges = int(num_edges)
    rng = np.random.default_rng(seed)

    if model == "stochastic_block":
        if sizes is None:
            sizes = [n // 3, n // 3, n - 2 * (n // 3)]
        if probs is None:
            probs = [[0.15, 0.01, 0.01],
                     [0.01, 0.20, 0.02],
                     [0.01, 0.02, 0.10]]

    # 1. Generate: retry until connected, otherwise bridge the last attempt
    G, tries, bridge_edges = None, 0, 0
    for tries in range(1, max_tries + 1):
        nx_seed = int(rng.integers(0, 2**31 - 1))
        candidate = _build_graph(model, n, directed, num_edges, p, m, k,
                                 rewire_p, sizes, probs, nx_seed)
        G = candidate
        if not ensure_connected or _is_connected(candidate, directed):
            break
    else:
        # All retries failed -> add the minimum number of bridging edges
        bridge_edges = _bridge_components(G, directed, rng)

    if ensure_connected:
        assert _is_connected(G, directed), "Internal error: graph still not connected"

    # 2. Extract edges (shift to 1-indexed, drop self-loops)
    final_edges = []
    for u, v in G.edges():
        if u == v:
            continue
        weight = round(float(rng.uniform(min_weight, max_weight)), 1) if weighted else 1.0
        final_edges.append((u + 1, v + 1, weight))

    actual_edges = len(final_edges)
    actual_vertices = G.number_of_nodes()
    avg_degree = (actual_edges if directed else 2 * actual_edges) / actual_vertices

    # 3. Description string
    desc_parts = [f"model={model}", f"vertices={actual_vertices}", f"edges={actual_edges}",
                  f"avg_degree={avg_degree:.2f}",
                  f"connected={1 if ensure_connected else 'unchecked'}",
                  f"tries={tries}", f"bridge_edges={bridge_edges}"]
    if model == "uniform":
        desc_parts.append(f"num_edges={num_edges}")
    elif model == "binomial":
        desc_parts.append(f"p={p:.5f}")
    elif model == "barabasi_albert":
        desc_parts.append(f"m={m}")
    elif model == "watts_strogatz":
        desc_parts += [f"k={k}", f"rewire_p={rewire_p}"]
    elif model == "stochastic_block":
        desc_parts.append(f"sizes={sizes}")
    description_str = ", ".join(desc_parts)

    # 4. Output layout
    output = [
        f"# directed = {1 if directed else 0}",
        f"# weighted = {1 if weighted else 0}",
        f"# vertices = {actual_vertices}",
        f"# edges    = {actual_edges}",
        f"# description = {description_str}",
        "/*"
    ]
    for u, v, weight in sorted(final_edges):
        output.append(f"    {u};{v};{weight}")
    output.append("*/")

    return "\n".join(output), actual_vertices, actual_edges, model, tries, bridge_edges


# --- Configuration ---
GEN_ID = 4
DENSITY_PLAN = {
    # 10_000: [0.010, 0.025],
    # 5000:   [0.010, 0.025],
    1000: [0.010, 0.025],
    500:  [0.02, 0.05, 0.10],
    100:  [0.10, 0.25, 0.50, 0.75],
    50:   [0.10, 0.25, 0.50, 0.75],
}
MODELS = [1, 2, 3, 4, 5]
REWIRE_VALUES = [0.05, 0.1, 0.2, 0.3, 0.5]   # cycled for Watts-Strogatz
BA_TOLERANCE = 0.15       # skip BA if its closest achievable density is >15% off target

MIN_WEIGHT = 1.0
MAX_WEIGHT = 5.0
DIRECTED = False
WEIGHTED = False
ENSURE_CONNECTED = True
MAX_TRIES = 200
BASE_SEED = None      # e.g. 42 for a fully reproducible batch

BASE_PROBS = np.array([[0.15, 0.01, 0.01],
                       [0.01, 0.20, 0.02],
                       [0.01, 0.02, 0.10]])


def sbm_setup(n, target_deg):
    """Block sizes + probability matrix, scaled (with clipping at 1) by bisection
    so the expected average degree matches target_deg."""
    sizes = [n // 3, n // 3, n - 2 * (n // 3)]
    s = np.array(sizes, dtype=float)

    def expected_deg(P):
        return (s @ P @ s - np.sum(s * np.diag(P))) / n

    lo, hi = 0.0, 1.0
    while expected_deg(np.clip(BASE_PROBS * hi, 0, 1)) < target_deg and hi < 1e4:
        hi *= 2
    for _ in range(60):
        mid = (lo + hi) / 2
        if expected_deg(np.clip(BASE_PROBS * mid, 0, 1)) < target_deg:
            lo = mid
        else:
            hi = mid
    probs = np.clip(BASE_PROBS * hi, 0, 1)
    return sizes, probs.tolist()


def ba_m_for_edges(n, target_edges):
    """BA graph has m*(n-m) edges; pick m closest to the target."""
    return min(range(1, n), key=lambda m: abs(m * (n - m) - target_edges))


total_expected = sum(len(v) for v in DENSITY_PLAN.values()) * len(MODELS)
total = 0       # graphs written
index = 0       # running index for seeding
skipped = []

for n, densities in DENSITY_PLAN.items():
    dir_path = f"testGraphs/MIP_NOT_VERIFIED/N{n}"
    os.makedirs(dir_path, exist_ok=True)

    for model_choice in MODELS:
        for i, dens in enumerate(densities, start=1):
            index += 1
            pairs = n * (n - 1) / (1 if DIRECTED else 2)
            target_edges = int(round(dens * pairs))
            d = dens * (n - 1)                           # target average degree

            num_edges = target_edges                     # uniform
            p = dens                                     # binomial
            m = ba_m_for_edges(n, target_edges)          # barabasi_albert
            k = max(2, 2 * int(round(d / 2)))            # watts_strogatz (even k)
            k = min(k, n - 1 - ((n - 1) % 2))            # keep k < n and even
            rewire_p = REWIRE_VALUES[(i - 1) % len(REWIRE_VALUES)]
            sizes, probs = sbm_setup(n, d)

            # BA cannot reach high densities -> skip instead of writing a wrong graph
            if model_choice == 3:
                ba_edges = m * (n - m)
                if abs(ba_edges - target_edges) / target_edges > BA_TOLERANCE:
                    msg = (f"barabasi_albert N={n} target D={dens:.3f} "
                           f"(max reachable ~{ba_edges / pairs:.3f})")
                    skipped.append(msg)
                    print(f"[skip] {msg}")
                    continue

            seed = None if BASE_SEED is None else BASE_SEED + index

            g_string, v_count, e_count, model_name, tries, bridged = generate_random_graph(
                model_choice=model_choice, num_vertices=n,
                num_edges=num_edges, p=p, m=m, k=k, rewire_p=rewire_p,
                sizes=sizes, probs=probs,
                min_weight=MIN_WEIGHT, max_weight=MAX_WEIGHT,
                directed=DIRECTED, weighted=WEIGHTED,
                ensure_connected=ENSURE_CONNECTED, max_tries=MAX_TRIES, seed=seed,
            )
            density = (e_count if DIRECTED else 2 * e_count) / (v_count * (v_count - 1))

            # density in the name keeps files distinguishable and avoids overwrites
            filename = (f"{dir_path}/N{n}_{model_name.upper()}_D{int(round(dens * 1000)):03d}"
                        f"_E{e_count}{'WG' if WEIGHTED else ''}_{GEN_ID}.graph")
            with open(filename, "w", encoding="utf-8") as file:
                file.write(g_string)

            total += 1
            note = f" (bridged +{bridged})" if bridged else ""
            print(f"[{total:2d}/{total_expected}] {model_name:16s} N={n:<5d} "
                  f"target D={dens:.3f} actual D={density:.4f} tries={tries}{note} -> {filename}")

print(f"\nDone: {total} graphs written, {len(skipped)} skipped.")
for s in skipped:
    print("  skipped:", s)