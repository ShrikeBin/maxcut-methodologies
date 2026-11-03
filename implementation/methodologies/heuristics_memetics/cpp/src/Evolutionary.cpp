#include "Evolutionary.hpp"
#include "LocalSearch.hpp"
#include <random>
#include <algorithm>
#include <omp.h>

struct Individual {
    std::vector<int8_t> chromosome;
    double fitness = -1e18;
};

static bool fitter(const Individual& a, const Individual& b) { return a.fitness > b.fitness; }

static Individual make_individual(const Graph& g, std::vector<int8_t> c, bool use_ls,
                                  std::mt19937_64& rng) {
    if (use_ls) {
        auto r = local_search(g, rng(), &c, LocalSearchMode::KERNIGHAN_LIN);
        return { r.partition, r.cut_weight };
    }
    CutState s(g);
    s.set_partition(c);
    double f = s.cut_weight();
    return { std::move(c), f };
}

static std::vector<Individual> init_population(const Graph& g, int size, bool use_ls,
                                               const std::vector<int8_t>* init,
                                               std::mt19937_64& rng) {
    const int n = g.vertex_count();
    std::vector<Individual> pop;
    pop.reserve(size);
    if (init) pop.push_back(make_individual(g, *init, use_ls, rng));
    while (static_cast<int>(pop.size()) < size) {
        std::vector<int8_t> c(n);
        for (auto& x : c) x = rng() & 1;
        pop.push_back(make_individual(g, std::move(c), use_ls, rng));
    }
    return pop;
}

// Selection
static int tournament_select(const std::vector<Individual>& pop, int k, std::mt19937_64& rng) {
    std::uniform_int_distribution<int> d(0, static_cast<int>(pop.size()) - 1);
    int best = d(rng);
    for (int i = 1; i < k; ++i) {
        int c = d(rng);
        if (pop[c].fitness > pop[best].fitness) best = c;
    }
    return best;
}

// Crossover
static std::vector<int8_t> crossover(const std::vector<int8_t>& a, std::vector<int8_t> b,
                                     std::mt19937_64& rng) {
    const int n = static_cast<int>(a.size());
    int diff = 0;
    for (int i = 0; i < n; ++i) diff += (a[i] != b[i]);
    if (diff > n / 2) for (auto& x : b) x = 1 - x;

    std::vector<int8_t> child(n);
    for (int i = 0; i < n; ++i) child[i] = (rng() & 1) ? a[i] : b[i];
    return child;
}

// One Generation - elite passes - rest is children
static void next_generation(const Graph& g, std::vector<Individual>& pop, const EvoParams& p,
                            double mu, bool use_ls, std::mt19937_64& rng) {
    const int P = static_cast<int>(pop.size());
    std::sort(pop.begin(), pop.end(), fitter);

    std::vector<Individual> next;
    next.reserve(P);
    const int elite = std::min(p.elite_count, P);
    for (int i = 0; i < elite; ++i) next.push_back(pop[i]);

    std::uniform_real_distribution<double> u(0.0, 1.0);
    while (static_cast<int>(next.size()) < P) {
        int i1 = tournament_select(pop, p.tournament_k, rng);
        int i2 = tournament_select(pop, p.tournament_k, rng);
        for (int t = 0; i2 == i1 && t < 5; ++t) i2 = tournament_select(pop, p.tournament_k, rng);

        std::vector<int8_t> child = (u(rng) < p.crossover_prob)
            ? crossover(pop[i1].chromosome, pop[i2].chromosome, rng)
            : pop[i1].chromosome;

        for (auto& x : child) if (u(rng) < mu) x = 1 - x;

        next.push_back(make_individual(g, std::move(child), use_ls, rng));
    }
    pop = std::move(next);
}

static double best_fitness(const std::vector<Individual>& pop) {
    double b = -1e18;
    for (const auto& ind : pop) b = std::max(b, ind.fitness);
    return b;
}

static EvolutionaryResult run_generational(const Graph& g, uint64_t seed, const EvoParams& p,
                                           bool use_ls, const std::vector<int8_t>* init) {
    const int n = g.vertex_count();
    const double mu = (p.mutation_rate < 0.0) ? 1.0 / n : p.mutation_rate;
    std::mt19937_64 rng(seed);

    auto pop = init_population(g, p.population_size, use_ls, init, rng);
    double best = best_fitness(pop);
    int no_improve = 0;

    for (int gen = 0; gen < p.generations; ++gen) {
        next_generation(g, pop, p, mu, use_ls, rng);

        double gb = best_fitness(pop);
        if (gb > best + 1e-9) { best = gb; no_improve = 0; }
        else                  { ++no_improve; }

        if (p.no_improve_limit > 0 && no_improve >= p.no_improve_limit) break;
    }

    std::sort(pop.begin(), pop.end(), fitter);
    CutState final_state(g);
    final_state.set_partition(pop[0].chromosome);
    return { pop[0].chromosome, pop[0].fitness, final_state.cut_edge_count() };
}

// ----------------------------------------------------------------------------
// 1. PURE GENETIC ALGORITHM
// ----------------------------------------------------------------------------
EvolutionaryResult genetic_algorithm(const Graph& g, uint64_t seed, const EvoParams& p,
                                     const std::vector<int8_t>* init) {
    return run_generational(g, seed, p, /*use_ls=*/false, init);
}

// ----------------------------------------------------------------------------
// 2. MEMETIC ALGORITHM WITH KERNIGHAN-LIN
// ----------------------------------------------------------------------------
EvolutionaryResult genetic_ls_algorithm(const Graph& g, uint64_t seed, const EvoParams& p,
                                        const std::vector<int8_t>* init) {
    return run_generational(g, seed, p, /*use_ls=*/true, init);
}

// ----------------------------------------------------------------------------
// 3. ISLAND MODEL MEMETIC ALGORITHM (ring migration)
// No no_improve_limit: paralelization requirement.
// ----------------------------------------------------------------------------
EvolutionaryResult island_ls_algorithm(const Graph& g, uint64_t seed, const EvoParams& p,
                                       int migration_interval,
                                       const std::vector<int8_t>* init) {
    const int n = g.vertex_count();
    const double mu = (p.mutation_rate < 0.0) ? 1.0 / n : p.mutation_rate;
    const int num_islands = (p.num_islands >= 1) ? p.num_islands : omp_get_max_threads();
    const int island_size = std::max(4, p.population_size / num_islands);

    EvoParams ip = p;
    ip.population_size = island_size;

    std::vector<std::vector<Individual>> islands(num_islands);
    std::vector<Individual> buffers(num_islands);

    #pragma omp parallel num_threads(num_islands)
    {
        const int tid = omp_get_thread_num();
        std::mt19937_64 rng(seed + tid * 777);

        auto& pop = islands[tid];
        pop = init_population(g, island_size, /*use_ls=*/true, init, rng);

        for (int gen = 0; gen < p.generations; ++gen) {
            if (gen > 0 && gen % migration_interval == 0) {
                std::sort(pop.begin(), pop.end(), fitter);
                buffers[tid] = pop[0];
                #pragma omp barrier
                pop.back() = buffers[(tid + num_islands - 1) % num_islands];
                #pragma omp barrier
            }
            next_generation(g, pop, ip, mu, /*use_ls=*/true, rng);
        }
        std::sort(pop.begin(), pop.end(), fitter);
    }

    Individual global_best;
    for (const auto& isl : islands)
        if (!isl.empty() && isl[0].fitness > global_best.fitness) global_best = isl[0];

    CutState final_state(g);
    final_state.set_partition(global_best.chromosome);
    return { global_best.chromosome, global_best.fitness, final_state.cut_edge_count() };
}