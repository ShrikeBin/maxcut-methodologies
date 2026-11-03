#ifndef EVOLUTIONARY_HPP
#define EVOLUTIONARY_HPP

#include "Graph.hpp"
#include "CutState.hpp"
#include <vector>
#include <cstdint>

struct EvolutionaryResult {
    std::vector<int8_t> partition;
    double cut_weight;
    int cut_edge_count;
};

struct EvoParams {
    int    population_size  = 30;
    int    generations      = 100;
    double mutation_rate    = -1.0;  // < 0  =>  1/n
    double crossover_prob   = 0.9;
    int    tournament_k     = 3;
    int    elite_count      = 1;
    int    no_improve_limit = 0;     // 0 = turned off - doesnt work in islands
    int    num_islands      = -1;    // < 1 => max omp parallel - and doesnt work for non island alg obviously
};

EvolutionaryResult genetic_algorithm(
    const Graph& graph,
    uint64_t seed,
    const EvoParams& params,
    const std::vector<int8_t>* initial_partition = nullptr
);

EvolutionaryResult genetic_ls_algorithm(
    const Graph& graph,
    uint64_t seed,
    const EvoParams& params,
    const std::vector<int8_t>* initial_partition = nullptr
);

// Island amout = max omp threads
EvolutionaryResult island_ls_algorithm(
    const Graph& graph,
    uint64_t seed,
    const EvoParams& params,
    int migration_interval,
    const std::vector<int8_t>* initial_partition = nullptr
);

#endif // EVOLUTIONARY_HPP