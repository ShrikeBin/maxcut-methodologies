# Basic results (per algorithm)

- runs: 137392, graphs: 248 (20 with proven optimum), methods: 27 (16 cold, 11 warm)
- gap = 100*(ref - weight)/ref, gap_ub = 100*(ub - weight)/ub; ref = optimum or best known, ub = optimum or min(SDP, MIP upper bound)
- hit rate = fraction of runs reaching ref; std gap = std of gap across repetitions; time includes the GW preparation for warm variants

### Graphs by type and size

| gtype | N=50 | N=100 | N=500 | N=1000 |
|---|---:|---:|---:|---:|
| barabasi_albert | 8 | 12 | 12 | 8 |
| binomial | 16 | 16 | 12 | 8 |
| stochastic_block | 16 | 16 | 12 | 8 |
| uniform | 16 | 16 | 12 | 8 |
| watts_strogatz | 16 | 16 | 12 | 8 |

### Bound tightness (bound_gap = 100*(ub - ref)/ub)

| gtype | graphs | proven | mean_bound_gap_pct | max_bound_gap_pct |
|---|---:|---:|---:|---:|
| barabasi_albert | 40 | 4 | 3.31 | 5.90 |
| binomial | 52 | 4 | 3.44 | 6.36 |
| stochastic_block | 52 | 4 | 3.12 | 6.14 |
| uniform | 52 | 4 | 3.49 | 6.41 |
| watts_strogatz | 52 | 4 | 2.35 | 3.58 |

### Cold: all graphs

16 methods, 248 graphs, sorted by mean gap. Mean rank is computed among the methods of this group only.

| method | graphs | gap [%] | gap_ub [%] | std gap [pp] | hit rate | mean rank | time [s] |
|---|---:|---:|---:|---:|---:|---:|---:|
| Island Genetic Memetic | 248 | 0.01 | 3.15 | 0.01 | 0.85 | 2.93 | 0.93 |
| Genetic Memetic | 248 | 0.03 | 3.17 | 0.02 | 0.74 | 3.72 | 1.57 |
| TabuSearch [Short+Long-Term] | 248 | 0.04 | 3.17 | 0.05 | 0.83 | 3.95 | 0.67 |
| GRASP+PR | 248 | 0.05 | 3.19 | 0.02 | 0.73 | 3.87 | 0.24 |
| Simulated Annealing [Colder] | 248 | 0.08 | 3.21 | 0.06 | 0.60 | 5.68 | 0.10 |
| GRASP | 248 | 0.12 | 3.25 | 0.03 | 0.64 | 4.86 | 0.20 |
| VNS | 248 | 0.41 | 3.52 | 0.15 | 0.50 | 6.92 | 4.78 |
| TabuSearch [Short-Term] | 248 | 0.56 | 3.67 | 0.28 | 0.55 | 7.53 | 0.60 |
| Simulated Annealing [Hotter] | 248 | 0.76 | 3.86 | 0.08 | 0.61 | 6.64 | 0.19 |
| LocalSearch [KN] | 248 | 0.98 | 4.08 | 0.53 | 0.17 | 9.84 | 0.00 |
| LocalSearch [K-Flip] | 248 | 2.02 | 5.09 | 0.74 | 0.05 | 11.79 | 0.89 |
| Genetic | 248 | 2.24 | 5.28 | 0.59 | 0.13 | 11.57 | 6.33 |
| Randomized Greedy Vertices | 248 | 3.14 | 6.15 | 0.25 | 0.09 | 12.35 | 0.87 |
| LocalSearch [1-flip] | 248 | 3.66 | 6.67 | 1.07 | 0.01 | 13.42 | 0.00 |
| Randomized Greedy Edges | 248 | 9.61 | 12.38 | 0.47 | 0.00 | 14.91 | 0.52 |
| Randomized 0.5 | 248 | 14.56 | 17.14 | 0.52 | 0.00 | 16.00 | 0.38 |

### Cold: mean gap [%] by graph type

| method | barabasi_albert | binomial | stochastic_block | uniform | watts_strogatz |
|---|---:|---:|---:|---:|---:|
| Island Genetic Memetic | 0.01 | 0.02 | 0.01 | 0.01 | 0.00 |
| Genetic Memetic | 0.04 | 0.04 | 0.03 | 0.03 | 0.02 |
| TabuSearch [Short+Long-Term] | 0.05 | 0.04 | 0.03 | 0.04 | 0.03 |
| GRASP+PR | 0.08 | 0.05 | 0.06 | 0.05 | 0.04 |
| Simulated Annealing [Colder] | 0.12 | 0.07 | 0.08 | 0.07 | 0.08 |
| GRASP | 0.16 | 0.12 | 0.13 | 0.11 | 0.08 |
| VNS | 0.60 | 0.42 | 0.42 | 0.43 | 0.21 |
| TabuSearch [Short-Term] | 0.58 | 0.52 | 0.51 | 0.53 | 0.66 |
| Simulated Annealing [Hotter] | 0.90 | 0.71 | 0.73 | 0.71 | 0.78 |
| LocalSearch [KN] | 1.07 | 1.03 | 1.00 | 1.06 | 0.78 |
| LocalSearch [K-Flip] | 2.00 | 2.09 | 1.95 | 2.08 | 2.00 |
| Genetic | 2.48 | 2.33 | 2.22 | 2.32 | 1.90 |
| Randomized Greedy Vertices | 3.31 | 3.04 | 3.03 | 3.04 | 3.34 |
| LocalSearch [1-flip] | 3.20 | 3.69 | 3.60 | 3.66 | 4.06 |
| Randomized Greedy Edges | 11.21 | 9.66 | 8.99 | 9.69 | 8.88 |
| Randomized 0.5 | 17.41 | 14.91 | 13.73 | 15.09 | 12.29 |

### Cold: mean gap [%] by N

| method | 50 | 100 | 500 | 1000 |
|---|---:|---:|---:|---:|
| Island Genetic Memetic | 0.00 | 0.00 | 0.01 | 0.06 |
| Genetic Memetic | 0.00 | 0.00 | 0.04 | 0.14 |
| TabuSearch [Short+Long-Term] | 0.06 | 0.00 | 0.01 | 0.11 |
| GRASP+PR | 0.00 | 0.00 | 0.03 | 0.28 |
| Simulated Annealing [Colder] | 0.01 | 0.05 | 0.11 | 0.22 |
| GRASP | 0.00 | 0.00 | 0.14 | 0.52 |
| VNS | 0.00 | 0.09 | 0.77 | 1.20 |
| TabuSearch [Short-Term] | 0.77 | 0.01 | 0.36 | 1.51 |
| Simulated Annealing [Hotter] | 0.01 | 0.04 | 0.10 | 4.44 |
| LocalSearch [KN] | 0.69 | 0.69 | 1.27 | 1.65 |
| LocalSearch [K-Flip] | 1.95 | 1.59 | 2.22 | 2.68 |
| Genetic | 0.95 | 1.01 | 2.83 | 6.01 |
| Randomized Greedy Vertices | 0.48 | 1.76 | 5.47 | 7.08 |
| LocalSearch [1-flip] | 3.91 | 2.82 | 3.78 | 4.63 |
| Randomized Greedy Edges | 4.73 | 7.65 | 13.67 | 16.03 |
| Randomized 0.5 | 10.03 | 11.21 | 18.75 | 22.76 |

### Cold: mean gap [%] by density

| method | 0.01 | 0.02 | 0.025 | 0.05 | 0.1 | 0.25 | 0.5 | 0.75 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Island Genetic Memetic | 0.09 | 0.01 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 |
| Genetic Memetic | 0.21 | 0.07 | 0.07 | 0.04 | 0.01 | 0.00 | 0.00 | 0.00 |
| TabuSearch [Short+Long-Term] | 0.12 | 0.01 | 0.10 | 0.01 | 0.04 | 0.04 | 0.01 | 0.01 |
| GRASP+PR | 0.40 | 0.07 | 0.16 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 |
| Simulated Annealing [Colder] | 0.34 | 0.15 | 0.10 | 0.11 | 0.08 | 0.02 | 0.01 | 0.01 |
| GRASP | 0.71 | 0.25 | 0.33 | 0.10 | 0.02 | 0.00 | 0.00 | 0.00 |
| VNS | 1.42 | 1.07 | 0.98 | 0.74 | 0.23 | 0.05 | 0.03 | 0.03 |
| TabuSearch [Short-Term] | 2.43 | 0.95 | 0.59 | 0.11 | 0.44 | 0.45 | 0.22 | 0.17 |
| Simulated Annealing [Hotter] | 6.49 | 0.15 | 2.40 | 0.10 | 0.07 | 0.02 | 0.01 | 0.01 |
| LocalSearch [KN] | 2.03 | 1.92 | 1.26 | 1.15 | 1.11 | 0.76 | 0.37 | 0.31 |
| LocalSearch [K-Flip] | 3.22 | 3.14 | 2.15 | 1.99 | 2.47 | 1.98 | 1.08 | 0.97 |
| Genetic | 6.94 | 3.89 | 5.07 | 2.64 | 1.85 | 1.04 | 0.55 | 0.53 |
| Randomized Greedy Vertices | 8.05 | 7.05 | 6.12 | 5.28 | 2.60 | 1.29 | 0.78 | 0.66 |
| LocalSearch [1-flip] | 5.84 | 5.79 | 3.42 | 3.36 | 4.70 | 3.68 | 1.96 | 1.59 |
| Randomized Greedy Edges | 16.99 | 15.59 | 15.07 | 13.88 | 8.57 | 7.15 | 6.42 | 4.07 |
| Randomized 0.5 | 26.30 | 24.73 | 19.21 | 17.90 | 15.62 | 11.62 | 8.77 | 4.89 |

### Cold: mean rank by graph type

| method | barabasi_albert | binomial | stochastic_block | uniform | watts_strogatz |
|---|---:|---:|---:|---:|---:|
| Island Genetic Memetic | 2.77 | 2.92 | 2.94 | 2.90 | 3.07 |
| Genetic Memetic | 3.77 | 3.77 | 3.74 | 3.70 | 3.62 |
| TabuSearch [Short+Long-Term] | 3.92 | 4.07 | 3.74 | 4.08 | 3.95 |
| GRASP+PR | 4.04 | 3.77 | 3.90 | 3.91 | 3.78 |
| Simulated Annealing [Colder] | 5.65 | 5.63 | 5.80 | 5.69 | 5.63 |
| GRASP | 5.05 | 4.90 | 4.89 | 4.92 | 4.58 |
| VNS | 7.29 | 6.81 | 7.11 | 6.94 | 6.56 |
| TabuSearch [Short-Term] | 7.21 | 7.34 | 7.22 | 7.18 | 8.63 |
| Simulated Annealing [Hotter] | 6.99 | 6.84 | 6.62 | 6.55 | 6.28 |
| LocalSearch [KN] | 9.70 | 9.90 | 9.83 | 9.96 | 9.78 |
| LocalSearch [K-Flip] | 11.45 | 11.85 | 11.85 | 11.90 | 11.83 |
| Genetic | 11.61 | 11.65 | 11.56 | 11.69 | 11.33 |
| Randomized Greedy Vertices | 12.44 | 12.18 | 12.41 | 12.23 | 12.52 |
| LocalSearch [1-flip] | 13.10 | 13.44 | 13.48 | 13.44 | 13.58 |
| Randomized Greedy Edges | 15.00 | 14.92 | 14.90 | 14.88 | 14.87 |
| Randomized 0.5 | 16.00 | 16.00 | 16.00 | 16.00 | 16.00 |

### Warm: all graphs

11 methods, 248 graphs, sorted by mean gap. Mean rank is computed among the methods of this group only.

| method | graphs | gap [%] | gap_ub [%] | std gap [pp] | hit rate | mean rank | time [s] |
|---|---:|---:|---:|---:|---:|---:|---:|
| Warm Island Genetic Memetic | 248 | 0.02 | 3.15 | 0.01 | 0.82 | 2.73 | 3.00 |
| Warm TabuSearch [Short+Long-Term] | 248 | 0.02 | 3.16 | 0.02 | 0.84 | 3.06 | 2.78 |
| Warm Genetic Memetic | 248 | 0.03 | 3.17 | 0.02 | 0.73 | 3.31 | 3.68 |
| Warm Simulated Annealing [Colder] | 248 | 0.08 | 3.21 | 0.06 | 0.61 | 4.87 | 2.22 |
| Warm TabuSearch [Short-Term] | 248 | 0.13 | 3.26 | 0.07 | 0.67 | 5.06 | 2.71 |
| Warm VNS | 248 | 0.16 | 3.29 | 0.07 | 0.53 | 5.34 | 6.90 |
| Warm Simulated Annealing [Hotter] | 248 | 0.28 | 3.40 | 0.06 | 0.61 | 5.74 | 2.32 |
| Warm LocalSearch [KN] | 248 | 0.37 | 3.50 | 0.20 | 0.30 | 8.49 | 2.13 |
| Warm LocalSearch [K-Flip] | 248 | 0.39 | 3.51 | 0.14 | 0.32 | 8.50 | 2.60 |
| Warm Genetic | 248 | 0.63 | 3.74 | 0.12 | 0.36 | 8.50 | 7.95 |
| Warm LocalSearch [1-flip] | 248 | 0.66 | 3.77 | 0.24 | 0.19 | 10.39 | 2.13 |

### Warm: mean gap [%] by graph type

| method | barabasi_albert | binomial | stochastic_block | uniform | watts_strogatz |
|---|---:|---:|---:|---:|---:|
| Warm Island Genetic Memetic | 0.02 | 0.02 | 0.02 | 0.01 | 0.01 |
| Warm TabuSearch [Short+Long-Term] | 0.03 | 0.02 | 0.02 | 0.02 | 0.03 |
| Warm Genetic Memetic | 0.04 | 0.04 | 0.03 | 0.03 | 0.02 |
| Warm Simulated Annealing [Colder] | 0.12 | 0.07 | 0.08 | 0.06 | 0.08 |
| Warm TabuSearch [Short-Term] | 0.17 | 0.12 | 0.12 | 0.13 | 0.12 |
| Warm VNS | 0.21 | 0.19 | 0.17 | 0.16 | 0.08 |
| Warm Simulated Annealing [Hotter] | 0.39 | 0.30 | 0.30 | 0.29 | 0.17 |
| Warm LocalSearch [KN] | 0.43 | 0.39 | 0.40 | 0.40 | 0.27 |
| Warm LocalSearch [K-Flip] | 0.46 | 0.41 | 0.40 | 0.40 | 0.28 |
| Warm Genetic | 0.82 | 0.68 | 0.65 | 0.67 | 0.38 |
| Warm LocalSearch [1-flip] | 0.75 | 0.70 | 0.69 | 0.72 | 0.48 |

### Warm: mean gap [%] by N

| method | 50 | 100 | 500 | 1000 |
|---|---:|---:|---:|---:|
| Warm Island Genetic Memetic | 0.00 | 0.00 | 0.01 | 0.08 |
| Warm TabuSearch [Short+Long-Term] | 0.02 | 0.00 | 0.01 | 0.09 |
| Warm Genetic Memetic | 0.00 | 0.00 | 0.04 | 0.14 |
| Warm Simulated Annealing [Colder] | 0.01 | 0.04 | 0.11 | 0.22 |
| Warm TabuSearch [Short-Term] | 0.05 | 0.01 | 0.13 | 0.51 |
| Warm VNS | 0.00 | 0.05 | 0.29 | 0.48 |
| Warm Simulated Annealing [Hotter] | 0.01 | 0.04 | 0.11 | 1.50 |
| Warm LocalSearch [KN] | 0.15 | 0.26 | 0.55 | 0.73 |
| Warm LocalSearch [K-Flip] | 0.10 | 0.25 | 0.61 | 0.83 |
| Warm Genetic | 0.07 | 0.19 | 0.96 | 1.99 |
| Warm LocalSearch [1-flip] | 0.27 | 0.47 | 0.98 | 1.27 |

### Warm: mean gap [%] by density

| method | 0.01 | 0.02 | 0.025 | 0.05 | 0.1 | 0.25 | 0.5 | 0.75 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Warm Island Genetic Memetic | 0.13 | 0.02 | 0.04 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 |
| Warm TabuSearch [Short+Long-Term] | 0.11 | 0.01 | 0.06 | 0.01 | 0.01 | 0.02 | 0.00 | 0.01 |
| Warm Genetic Memetic | 0.20 | 0.06 | 0.08 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 |
| Warm Simulated Annealing [Colder] | 0.34 | 0.15 | 0.11 | 0.10 | 0.07 | 0.02 | 0.01 | 0.01 |
| Warm TabuSearch [Short-Term] | 0.80 | 0.32 | 0.23 | 0.06 | 0.03 | 0.03 | 0.02 | 0.02 |
| Warm VNS | 0.55 | 0.38 | 0.40 | 0.29 | 0.11 | 0.02 | 0.02 | 0.01 |
| Warm Simulated Annealing [Hotter] | 1.70 | 0.16 | 1.29 | 0.10 | 0.06 | 0.02 | 0.01 | 0.01 |
| Warm LocalSearch [KN] | 0.87 | 0.77 | 0.60 | 0.53 | 0.37 | 0.21 | 0.12 | 0.10 |
| Warm LocalSearch [K-Flip] | 0.98 | 0.80 | 0.69 | 0.59 | 0.34 | 0.20 | 0.12 | 0.10 |
| Warm Genetic | 2.23 | 1.22 | 1.76 | 0.96 | 0.39 | 0.14 | 0.08 | 0.07 |
| Warm LocalSearch [1-flip] | 1.49 | 1.33 | 1.04 | 0.95 | 0.65 | 0.39 | 0.24 | 0.21 |

### Warm: mean rank by graph type

| method | barabasi_albert | binomial | stochastic_block | uniform | watts_strogatz |
|---|---:|---:|---:|---:|---:|
| Warm Island Genetic Memetic | 2.65 | 2.73 | 2.72 | 2.69 | 2.83 |
| Warm TabuSearch [Short+Long-Term] | 3.09 | 2.99 | 2.88 | 3.04 | 3.32 |
| Warm Genetic Memetic | 3.42 | 3.43 | 3.22 | 3.33 | 3.19 |
| Warm Simulated Annealing [Colder] | 4.86 | 4.97 | 4.95 | 4.80 | 4.78 |
| Warm TabuSearch [Short-Term] | 5.03 | 4.83 | 4.85 | 4.96 | 5.65 |
| Warm VNS | 5.51 | 5.62 | 5.41 | 5.26 | 4.94 |
| Warm Simulated Annealing [Hotter] | 6.11 | 5.71 | 5.74 | 5.74 | 5.50 |
| Warm LocalSearch [KN] | 7.96 | 8.44 | 8.78 | 8.68 | 8.44 |
| Warm LocalSearch [K-Flip] | 8.35 | 8.40 | 8.66 | 8.57 | 8.47 |
| Warm Genetic | 9.21 | 8.39 | 8.26 | 8.46 | 8.33 |
| Warm LocalSearch [1-flip] | 9.80 | 10.48 | 10.53 | 10.47 | 10.55 |

### Warm start vs cold start (same graphs)

gain_pp = gap_cold - gap_warm (> 0: warm start is better), warm_better_frac = fraction of graphs where warm has a smaller gap, extra_time_s = additional time incl. GW preparation.

| method | graphs | gap_cold | gap_warm | gain_pp | warm_better_frac | hit_cold | hit_warm | extra_time_s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Genetic | 248 | 2.24 | 0.63 | 1.61 | 0.99 | 0.13 | 0.36 | 1.62 |
| Genetic Memetic | 248 | 0.03 | 0.03 | 0.00 | 0.19 | 0.74 | 0.73 | 2.12 |
| Island Genetic Memetic | 248 | 0.01 | 0.02 | -0.01 | 0.06 | 0.85 | 0.82 | 2.07 |
| LocalSearch [1-flip] | 248 | 3.66 | 0.66 | 3.00 | 1.00 | 0.01 | 0.19 | 2.13 |
| LocalSearch [K-Flip] | 248 | 2.02 | 0.39 | 1.64 | 1.00 | 0.05 | 0.32 | 1.70 |
| LocalSearch [KN] | 248 | 0.98 | 0.37 | 0.61 | 0.98 | 0.17 | 0.30 | 2.13 |
| Simulated Annealing [Colder] | 248 | 0.08 | 0.08 | 0.00 | 0.36 | 0.60 | 0.61 | 2.13 |
| Simulated Annealing [Hotter] | 248 | 0.76 | 0.28 | 0.48 | 0.39 | 0.61 | 0.61 | 2.13 |
| TabuSearch [Short+Long-Term] | 248 | 0.04 | 0.02 | 0.01 | 0.31 | 0.83 | 0.84 | 2.11 |
| TabuSearch [Short-Term] | 248 | 0.56 | 0.13 | 0.43 | 0.75 | 0.55 | 0.67 | 2.11 |
| VNS | 248 | 0.41 | 0.16 | 0.24 | 0.57 | 0.50 | 0.53 | 2.11 |
