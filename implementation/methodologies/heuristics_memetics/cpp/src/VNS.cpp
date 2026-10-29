#include "VNS.hpp"
#include "LocalSearch.hpp"
#include <random>
#include <algorithm>
#include <unordered_set>
#include <omp.h>

// Fast O(k) dynamic perturbation for VNS shaking phase without n-sized allocations
static void shake(CutState& state, const Graph& graph, int k, std::mt19937_64& rng) {
    const int n = graph.vertex_count();
    if (n == 0) return;
    
    k = std::min(k, n);
    std::unordered_set<int> picked;
    picked.reserve(k);

    for (int i = 0; i < k; ++i) {
        std::uniform_int_distribution<int> dist(0, n - 1);
        int v = dist(rng);

        // Linear probing to resolve collisions in O(1) expected time
        while (picked.count(v)) {
            v = (v + 1) % n;
        }

        picked.insert(v);
        state.flip(v);
    }
}

// ----------------------------------------------------------------------------
// VARIABLE NEIGHBORHOOD SEARCH
// ----------------------------------------------------------------------------
VNSResult variable_neighborhood_search(
    const Graph& graph,
    uint64_t seed,
    const std::vector<int8_t>* initial_partition,
    int k_max,
    int max_iterations
) {
    CutState state(graph);
    if (initial_partition != nullptr) {
        state.set_partition(*initial_partition);
    } else {
        state.randomize(seed);
    }

    std::mt19937_64 rng(seed);

    auto initial_opt = local_search(graph, seed, &state.partition(), LocalSearchMode::KERNIGHAN_LIN);
    state.set_partition(initial_opt.partition);

    double best_weight = state.cut_weight();
    std::vector<int8_t> best_partition = state.partition();

    for (int iter = 0; iter < max_iterations; ++iter) {
        int k = 1;

        while (k <= k_max) {
            CutState work_state = state;

            // 1. Shake state by k flips (Optimized O(k))
            shake(work_state, graph, k, rng);

            // 2. Local Search refinement
            auto ls_res = local_search(graph, rng(), &work_state.partition(), LocalSearchMode::KERNIGHAN_LIN);
            
            // 3. Move or Expand Neighborhood
            if (ls_res.cut_weight > best_weight + 1e-9) {
                best_weight = ls_res.cut_weight;
                best_partition = ls_res.partition;
                state.set_partition(best_partition);
                k = 1;
            } else {
                k++;
            }
        }
    }

    state.set_partition(best_partition);
    return { best_partition, best_weight, state.cut_edge_count() };
}

// ----------------------------------------------------------------------------
// GREEDY RANDOMIZED ADAPTIVE SEARCH PROCEDURE (GRASP)
// ----------------------------------------------------------------------------
static std::vector<int8_t> build_rcl_partition(const Graph& graph, double alpha, std::mt19937_64& rng) {
    const int n = graph.vertex_count();
    std::vector<int8_t> partition(n, -1);
    std::vector<double> g0(n, 0.0), g1(n, 0.0);

    auto assign = [&](int v, int8_t side) {
        partition[v] = side;
        for (const auto& [u, w] : graph.adjacency()[v]) {
            if (side == 0) g1[u] += w; else g0[u] += w;
        }
    };

    std::vector<int> remaining(n - 1);
    std::iota(remaining.begin(), remaining.end(), 1);
    assign(0, static_cast<int8_t>(rng() % 2));

    std::vector<size_t> rcl;
    while (!remaining.empty()) {
        double gmin = 1e18, gmax = -1e18;
        for (int v : remaining) {
            double g = std::max(g0[v], g1[v]);
            gmin = std::min(gmin, g);
            gmax = std::max(gmax, g);
        }
        const double threshold = gmax - alpha * (gmax - gmin);

        rcl.clear();
        for (size_t i = 0; i < remaining.size(); ++i) {
            int v = remaining[i];
            if (std::max(g0[v], g1[v]) >= threshold) rcl.push_back(i);
        }

        size_t pick = rcl[rng() % rcl.size()];
        int v = remaining[pick];
        remaining[pick] = remaining.back();
        remaining.pop_back();

        int8_t side = (g1[v] > g0[v]) ? 1 : (g1[v] < g0[v] ? 0 : static_cast<int8_t>(rng() % 2));
        assign(v, side);
    }
    return partition;
}

GRASPResult grasp_search(const Graph& graph, uint64_t seed, int max_iterations, double alpha) {
    const int n = graph.vertex_count();
    double global_best_weight = -1e18;
    std::vector<int8_t> global_best_partition(n);

    #pragma omp parallel
    {
        int tid = omp_get_thread_num();
        std::mt19937_64 rng(seed + tid * 9999);

        double local_best_weight = -1e18;
        std::vector<int8_t> local_best_partition(n);

        #pragma omp for schedule(dynamic)
        for (int iter = 0; iter < max_iterations; ++iter) {
            std::vector<int8_t> rcl_part = build_rcl_partition(graph, alpha, rng);
            auto ls_res = local_search(graph, rng(), &rcl_part, LocalSearchMode::KERNIGHAN_LIN);

            if (ls_res.cut_weight > local_best_weight) {
                local_best_weight = ls_res.cut_weight;
                local_best_partition = ls_res.partition;
            }
        }

        #pragma omp critical
        {
            if (local_best_weight > global_best_weight) {
                global_best_weight = local_best_weight;
                global_best_partition = local_best_partition;
            }
        }
    }

    CutState final_state(graph);
    final_state.set_partition(global_best_partition);
    return { global_best_partition, global_best_weight, final_state.cut_edge_count() };
}


int cut_distance(const std::vector<int8_t>& a, const std::vector<int8_t>& b) {
    int d = 0;
    for (size_t i = 0; i < a.size(); ++i) d += (a[i] != b[i]);
    return std::min(d, static_cast<int>(a.size()) - d);
}

std::vector<int8_t> path_relink(const Graph& graph,
                                       const std::vector<int8_t>& a,
                                       std::vector<int8_t> b) {
    const int n = graph.vertex_count();

    int d = 0;
    for (int v = 0; v < n; ++v) d += (a[v] != b[v]);
    if (d > n / 2) for (auto& x : b) x = 1 - x;

    std::vector<int> diff;
    for (int v = 0; v < n; ++v) if (a[v] != b[v]) diff.push_back(v);
    const size_t D = diff.size();
    if (D < 2) return a;

    CutState state(graph);
    state.set_partition(a);

    const size_t s_lo = std::max<size_t>(1, D / 4);
    const size_t s_hi = std::max(s_lo, std::min(D - 1, 3 * D / 4));

    std::vector<int8_t> best = a;
    double best_w = -1e18;
    size_t remaining = D;

    for (size_t s = 1; s <= D; ++s) {
        size_t bi = 0; double bd = -1e18;
        for (size_t i = 0; i < remaining; ++i) {
            double delta = state.flip_delta(diff[i]);
            if (delta > bd) { bd = delta; bi = i; }
        }
        int v = diff[bi];
        std::swap(diff[bi], diff[remaining - 1]);
        --remaining;
        state.flip(v);

        if (s >= s_lo && s <= s_hi && state.cut_weight() > best_w) {
            best_w = state.cut_weight();
            best = state.partition();
        }
    }
    return best;
}

GRASPResult grasp_pr_search(const Graph& graph, uint64_t seed, int max_iterations,
                            double alpha, int elite_size) {
    const int n = graph.vertex_count();

    // Phase 1: normal GRASP
    std::vector<std::vector<int8_t>> sols(max_iterations);
    std::vector<double> weights(max_iterations, -1e18);

    #pragma omp parallel for schedule(dynamic)
    for (int iter = 0; iter < max_iterations; ++iter) {
        std::mt19937_64 rng(seed + 7919ULL * iter);
        auto part = build_rcl_partition(graph, alpha, rng);
        auto ls = local_search(graph, rng(), &part, LocalSearchMode::KERNIGHAN_LIN);
        sols[iter] = std::move(ls.partition);
        weights[iter] = ls.cut_weight;
    }

    // Elite set: best solutions sufficently different
    std::vector<int> order(max_iterations);
    std::iota(order.begin(), order.end(), 0);
    std::sort(order.begin(), order.end(), [&](int a, int b) { return weights[a] > weights[b]; });

    const int min_dist = std::max(1, n / 100);
    std::vector<int> elite;
    for (int idx : order) {
        if (static_cast<int>(elite.size()) >= elite_size) break;
        bool ok = true;
        for (int e : elite)
            if (cut_distance(sols[idx], sols[e]) < min_dist) { ok = false; break; }
        if (ok) elite.push_back(idx);
    }

    double best_w = weights[order[0]];
    std::vector<int8_t> best_part = sols[order[0]];

    // Phase 2: path relink each elite pair + local search
    std::vector<std::pair<int, int>> pairs;
    for (size_t i = 0; i < elite.size(); ++i)
        for (size_t j = i + 1; j < elite.size(); ++j)
            pairs.emplace_back(elite[i], elite[j]);

    #pragma omp parallel for schedule(dynamic)
    for (int p = 0; p < static_cast<int>(pairs.size()); ++p) {
        std::mt19937_64 rng(seed + 104729ULL * p);
        auto path = path_relink(graph, sols[pairs[p].first], sols[pairs[p].second]);
        auto ls = local_search(graph, rng(), &path, LocalSearchMode::KERNIGHAN_LIN);
        #pragma omp critical
        {
            if (ls.cut_weight > best_w) { best_w = ls.cut_weight; best_part = ls.partition; }
        }
    }

    CutState final_state(graph);
    final_state.set_partition(best_part);
    return { best_part, best_w, final_state.cut_edge_count() };
}