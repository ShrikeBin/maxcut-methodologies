#ifndef APPROXIMATIONS_HPP
#define APPROXIMATIONS_HPP

#include "Graph.hpp"
#include <vector>
#include <cstdint>

struct ApproxResult {
    std::vector<int8_t> partition;
    double cut_weight;
    int cut_edge_count;
};

ApproxResult randomized_half(const Graph& graph, int trials, uint64_t seed = 42);
ApproxResult randomized_greedy_edges(const Graph& graph, int trials, uint64_t seed = 42);
ApproxResult randomized_greedy_vertices(const Graph& graph, int trials, uint64_t seed = 42);

struct TrialStats {
    int    trials;
    double total_weight;      // sum of all edge weights (W)
    double expected_random;   // W / 2, the theoretical expected cut of a uniform random partition
    double best, worst, mean, stddev, median;
    double percentiles[9];    // p1, p5, p10, p25, p50, p75, p90, p95, p99
};

TrialStats randomized_half_stats(const Graph& graph, int trials, uint64_t seed = 42);

#endif // APPROXIMATIONS_HPP