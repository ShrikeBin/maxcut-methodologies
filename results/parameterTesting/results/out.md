
============================================================
DATA OVERVIEW: all_results.csv
============================================================
Rows: 13712
Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']
Graphs: ['N1000_UNIFORM_D010_E4995.graph', 'N100_UNIFORM_D100_E495.graph', 'N100_UNIFORM_D750_E3712.graph', 'N500_BARABASI_ALBERT_D050_E6331.graph', 'N500_BINOMIAL_D050_E6305.graph', 'N500_STOCHASTIC_BLOCK_D050_E6160.graph', 'N500_UNIFORM_D050_E6238.graph', 'N500_WATTS_STROGATZ_D050_E6000.graph']

============================================================
GRAPH: N1000_UNIFORM_D010_E4995.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       3613.000000
cut_edges    3613.000000
time_s          0.091696
dtype: float64

Top 10 configurations (highest weight / cut edges)
                method  config_idx                                                                                     config  weight  cut_edges   time_s
Island Genetic Memetic         181  population_size=160;generations=25;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 1.717522
Island Genetic Memetic         199  population_size=160;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 2.712812
Island Genetic Memetic         211 population_size=160;generations=50;migration_interval=10;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 2.528443
Island Genetic Memetic         253  population_size=320;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 5.883405
Island Genetic Memetic         222  population_size=320;generations=10;migration_interval=2;mutation_rate=0.05;tournament_k=5  3662.0     3662.0 1.685200
Island Genetic Memetic         228  population_size=320;generations=10;migration_interval=5;mutation_rate=0.05;tournament_k=5  3662.0     3662.0 1.638299
Island Genetic Memetic         234 population_size=320;generations=10;migration_interval=10;mutation_rate=0.05;tournament_k=5  3662.0     3662.0 1.487522
Island Genetic Memetic         235  population_size=320;generations=25;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3662.0     3662.0 3.529659
Island Genetic Memetic         237  population_size=320;generations=25;migration_interval=2;mutation_rate=0.01;tournament_k=2  3662.0     3662.0 3.593607
Island Genetic Memetic         238  population_size=320;generations=25;migration_interval=2;mutation_rate=0.01;tournament_k=5  3662.0     3662.0 3.336546

Top 5 configurations per method

--- GRASP ---
 config_idx                        config  weight  cut_edges   time_s
         33  max_iterations=500;alpha=0.0  3643.0     3643.0 0.328440
         34  max_iterations=500;alpha=0.1  3643.0     3643.0 0.331596
         41 max_iterations=1000;alpha=0.0  3643.0     3643.0 0.649123
         42 max_iterations=1000;alpha=0.1  3643.0     3643.0 0.648349
         47 max_iterations=1000;alpha=0.9  3639.0     3639.0 0.729490

--- GRASP+PR ---
 config_idx                                      config  weight  cut_edges   time_s
        225 max_iterations=1000;alpha=0.5;elite_size=24  3654.0     3654.0 0.805423
        218 max_iterations=1000;alpha=0.3;elite_size=12  3653.0     3653.0 0.687938
        219 max_iterations=1000;alpha=0.3;elite_size=16  3653.0     3653.0 0.720605
        220 max_iterations=1000;alpha=0.3;elite_size=24  3653.0     3653.0 0.800908
        229 max_iterations=1000;alpha=0.7;elite_size=16  3651.0     3651.0 0.760153

--- Genetic ---
 config_idx                                                                                    config  weight  cut_edges    time_s
         95 population_size=100;generations=2000;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.7  3568.0     3568.0  5.151791
         93 population_size=100;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  3556.0     3556.0  5.287842
         40  population_size=50;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  3555.0     3555.0  2.653228
         94 population_size=100;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  3552.0     3552.0  5.462199
        148 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  3550.0     3550.0 11.245413

--- Genetic Memetic ---
 config_idx                                                                                  config  weight  cut_edges    time_s
        121  population_size=50;generations=25;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7  3659.0     3659.0  4.852234
        139  population_size=50;generations=50;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7  3659.0     3659.0  7.903908
        157 population_size=50;generations=100;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7  3659.0     3659.0 13.965829
         72  population_size=20;generations=25;mutation_rate=0.03;tournament_k=5;crossover_prob=0.9  3657.0     3657.0  1.546118
         90  population_size=20;generations=50;mutation_rate=0.03;tournament_k=5;crossover_prob=0.9  3657.0     3657.0  2.740926

--- Island Genetic Memetic ---
 config_idx                                                                                     config  weight  cut_edges   time_s
        181  population_size=160;generations=25;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 1.717522
        199  population_size=160;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 2.712812
        211 population_size=160;generations=50;migration_interval=10;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 2.528443
        253  population_size=320;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3663.0     3663.0 5.883405
        222  population_size=320;generations=10;migration_interval=2;mutation_rate=0.05;tournament_k=5  3662.0     3662.0 1.685200

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0  3438.0     3438.0 0.001559

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          3 mode=1;k=3  3569.0     3569.0 6.688445
          2 mode=1;k=2  3530.0     3530.0 0.065418

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2  3565.0     3565.0 0.007128

--- Simulated Annealing ---
 config_idx                                                    config  weight  cut_edges   time_s
        693 max_iterations=5000000;cooling_rate=0.999;initial_temp=10  3662.0     3662.0 0.151116
        692  max_iterations=5000000;cooling_rate=0.999;initial_temp=5  3660.0     3660.0 0.111737
        691  max_iterations=5000000;cooling_rate=0.999;initial_temp=1  3656.0     3656.0 0.068282
        694 max_iterations=5000000;cooling_rate=0.999;initial_temp=25  3656.0     3656.0 0.209443
        701 max_iterations=5000000;cooling_rate=0.9995;initial_temp=1  3656.0     3656.0 0.063888

--- TabuSearch [0: short-term mem] ---
 config_idx                                       config  weight  cut_edges   time_s
         71  max_iterations=50000;tabu_tenure=100;mode=0  3637.0     3637.0 0.077473
         83 max_iterations=100000;tabu_tenure=100;mode=0  3637.0     3637.0 0.154394
         59  max_iterations=25000;tabu_tenure=100;mode=0  3624.0     3624.0 0.039031
         47  max_iterations=10000;tabu_tenure=100;mode=0  3619.0     3619.0 0.016097
         35   max_iterations=5000;tabu_tenure=100;mode=0  3617.0     3617.0 0.008446

--- TabuSearch [1: short+long mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         80 max_iterations=100000;tabu_tenure=25;mode=1  3656.0     3656.0 0.167475
         68  max_iterations=50000;tabu_tenure=25;mode=1  3655.0     3655.0 0.083248
         56  max_iterations=25000;tabu_tenure=25;mode=1  3654.0     3654.0 0.041592
         82 max_iterations=100000;tabu_tenure=50;mode=1  3652.0     3652.0 0.170814
         44  max_iterations=10000;tabu_tenure=25;mode=1  3651.0     3651.0 0.017063

--- VNS ---
 config_idx                       config  weight  cut_edges    time_s
         22  k_max=12;max_iterations=250  3607.0     3607.0  7.570193
         23  k_max=12;max_iterations=500  3607.0     3607.0 14.865902
         24 k_max=12;max_iterations=1000  3607.0     3607.0 29.353896
         20  k_max=8;max_iterations=1000  3606.0     3606.0 19.497319
         21  k_max=12;max_iterations=100  3604.0     3604.0  3.174517

Summary statistics by method
                                weight             ...  time_s         
                                median       mean  ...     min      max
method                                             ...                 
GRASP                           3626.0  3625.3333  ...  0.0132   0.7397
GRASP+PR                        3640.0  3640.0125  ...  0.0191   0.8548
Genetic                         3225.0  3187.7037  ...  0.1397  24.8890
Genetic Memetic                 3652.5  3649.7346  ...  0.5573  14.2917
Island Genetic Memetic          3654.0  3654.4222  ...  0.1982   6.2926
LocalSearch [0: 1-flip]         3438.0  3438.0000  ...  0.0016   0.0016
LocalSearch [1: k-flip]         3549.5  3549.5000  ...  0.0654   6.6884
LocalSearch [2: Kernighan-Lin]  3565.0  3565.0000  ...  0.0071   0.0071
Simulated Annealing             2736.5  3007.1778  ...  0.0009   0.3957
TabuSearch [0: short-term mem]  3560.0  3545.2619  ...  0.0022   0.1544
TabuSearch [1: short+long mem]  3633.5  3623.8571  ...  0.0024   0.1779
VNS                             3592.0  3593.0833  ...  0.4946  29.3539

[12 rows x 12 columns]

============================================================
GRAPH: N100_UNIFORM_D100_E495.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       360.000000
cut_edges    360.000000
time_s         0.006445
dtype: float64

Top 10 configurations (highest weight / cut edges)
method  config_idx                      config  weight  cut_edges   time_s
 GRASP           2 max_iterations=10;alpha=0.1   360.0      360.0 0.000334
 GRASP           3 max_iterations=10;alpha=0.2   360.0      360.0 0.000316
 GRASP           4 max_iterations=10;alpha=0.3   360.0      360.0 0.000306
 GRASP           5 max_iterations=10;alpha=0.5   360.0      360.0 0.000261
 GRASP           6 max_iterations=10;alpha=0.7   360.0      360.0 0.000336
 GRASP           7 max_iterations=10;alpha=0.9   360.0      360.0 0.000361
 GRASP           8 max_iterations=10;alpha=1.0   360.0      360.0 0.000290
 GRASP           9 max_iterations=30;alpha=0.0   360.0      360.0 0.000423
 GRASP          10 max_iterations=30;alpha=0.1   360.0      360.0 0.000421
 GRASP          11 max_iterations=30;alpha=0.2   360.0      360.0 0.000416

Top 5 configurations per method

--- GRASP ---
 config_idx                      config  weight  cut_edges   time_s
          2 max_iterations=10;alpha=0.1   360.0      360.0 0.000334
          3 max_iterations=10;alpha=0.2   360.0      360.0 0.000316
          4 max_iterations=10;alpha=0.3   360.0      360.0 0.000306
          5 max_iterations=10;alpha=0.5   360.0      360.0 0.000261
          6 max_iterations=10;alpha=0.7   360.0      360.0 0.000336

--- GRASP+PR ---
 config_idx                                    config  weight  cut_edges   time_s
          1  max_iterations=10;alpha=0.0;elite_size=4   360.0      360.0 0.000402
          2  max_iterations=10;alpha=0.0;elite_size=8   360.0      360.0 0.000555
          3 max_iterations=10;alpha=0.0;elite_size=12   360.0      360.0 0.000570
          4 max_iterations=10;alpha=0.0;elite_size=16   360.0      360.0 0.000547
          5 max_iterations=10;alpha=0.0;elite_size=24   360.0      360.0 0.000551

--- Genetic ---
 config_idx                                                                                     config  weight  cut_edges   time_s
         81  population_size=100;generations=500;mutation_rate=0.005;tournament_k=3;crossover_prob=0.7   360.0      360.0 0.139206
         82  population_size=100;generations=500;mutation_rate=0.005;tournament_k=3;crossover_prob=0.9   360.0      360.0 0.143679
         88   population_size=100;generations=500;mutation_rate=0.02;tournament_k=3;crossover_prob=0.9   360.0      360.0 0.210668
         99 population_size=100;generations=2000;mutation_rate=0.005;tournament_k=3;crossover_prob=0.7   360.0      360.0 0.535976
        100 population_size=100;generations=2000;mutation_rate=0.005;tournament_k=3;crossover_prob=0.9   360.0      360.0 0.553158

--- Genetic Memetic ---
 config_idx                                                                                  config  weight  cut_edges   time_s
         13  population_size=10;generations=25;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7   360.0      360.0 0.011526
         31  population_size=10;generations=50;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7   360.0      360.0 0.021198
         49 population_size=10;generations=100;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7   360.0      360.0 0.039887
         55  population_size=20;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7   360.0      360.0 0.022602
         56  population_size=20;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9   360.0      360.0 0.022535

--- Island Genetic Memetic ---
 config_idx                                                                                   config  weight  cut_edges   time_s
          1 population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=2   360.0      360.0 0.003566
          2 population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=5   360.0      360.0 0.003124
          3 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=2   360.0      360.0 0.003257
          4 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=5   360.0      360.0 0.003126
          5 population_size=30;generations=10;migration_interval=2;mutation_rate=0.05;tournament_k=2   360.0      360.0 0.003652

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0   344.0      344.0 0.000154

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          2 mode=1;k=2   360.0      360.0 0.010428
          3 mode=1;k=3   360.0      360.0 0.000944

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2   360.0      360.0 0.000269

--- Simulated Annealing ---
 config_idx                                                config  weight  cut_edges   time_s
          2   max_iterations=5000;cooling_rate=0.9;initial_temp=5   360.0      360.0 0.000204
         11  max_iterations=5000;cooling_rate=0.95;initial_temp=1   360.0      360.0 0.000151
         21  max_iterations=5000;cooling_rate=0.98;initial_temp=1   360.0      360.0 0.000159
         82  max_iterations=10000;cooling_rate=0.9;initial_temp=5   360.0      360.0 0.000291
         91 max_iterations=10000;cooling_rate=0.95;initial_temp=1   360.0      360.0 0.000222

--- TabuSearch [0: short-term mem] ---
 config_idx                                    config  weight  cut_edges   time_s
          1  max_iterations=1000;tabu_tenure=5;mode=0   360.0      360.0 0.000246
          3 max_iterations=1000;tabu_tenure=10;mode=0   360.0      360.0 0.000250
          5 max_iterations=1000;tabu_tenure=15;mode=0   360.0      360.0 0.000329
          7 max_iterations=1000;tabu_tenure=25;mode=0   360.0      360.0 0.000362
          9 max_iterations=1000;tabu_tenure=50;mode=0   360.0      360.0 0.000381

--- TabuSearch [1: short+long mem] ---
 config_idx                                    config  weight  cut_edges   time_s
          2  max_iterations=1000;tabu_tenure=5;mode=1   360.0      360.0 0.000309
          4 max_iterations=1000;tabu_tenure=10;mode=1   360.0      360.0 0.000335
          6 max_iterations=1000;tabu_tenure=15;mode=1   360.0      360.0 0.000371
          8 max_iterations=1000;tabu_tenure=25;mode=1   360.0      360.0 0.000392
         10 max_iterations=1000;tabu_tenure=50;mode=1   360.0      360.0 0.000410

--- VNS ---
 config_idx                      config  weight  cut_edges   time_s
          1  k_max=2;max_iterations=100   360.0      360.0 0.007648
          2  k_max=2;max_iterations=250   360.0      360.0 0.018683
          3  k_max=2;max_iterations=500   360.0      360.0 0.037293
          4 k_max=2;max_iterations=1000   360.0      360.0 0.074151
          5  k_max=3;max_iterations=100   360.0      360.0 0.011717

Summary statistics by method
                               weight                   ...  time_s                
                               median      mean    min  ...    mean     min     max
method                                                  ...                        
GRASP                           360.0  359.9792  359.0  ...  0.0029  0.0003  0.0095
GRASP+PR                        360.0  360.0000  360.0  ...  0.0034  0.0004  0.0117
Genetic                         353.5  352.9383  330.0  ...  0.3491  0.0146  2.1029
Genetic Memetic                 360.0  359.6852  359.0  ...  0.0630  0.0081  0.2458
Island Genetic Memetic          360.0  360.0000  360.0  ...  0.0210  0.0026  0.0928
LocalSearch [0: 1-flip]         344.0  344.0000  344.0  ...  0.0002  0.0002  0.0002
LocalSearch [1: k-flip]         360.0  360.0000  360.0  ...  0.0057  0.0009  0.0104
LocalSearch [2: Kernighan-Lin]  360.0  360.0000  360.0  ...  0.0003  0.0003  0.0003
Simulated Annealing             354.0  332.1722  280.0  ...  0.0127  0.0002  0.3772
TabuSearch [0: short-term mem]  360.0  360.0000  360.0  ...  0.0061  0.0002  0.0310
TabuSearch [1: short+long mem]  360.0  360.0000  360.0  ...  0.0070  0.0003  0.0319
VNS                             360.0  360.0000  360.0  ...  0.1169  0.0076  0.5593

[12 rows x 12 columns]

============================================================
GRAPH: N100_UNIFORM_D750_E3712.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       2028.000000
cut_edges    2028.000000
time_s          0.022398
dtype: float64

Top 10 configurations (highest weight / cut edges)
method  config_idx                      config  weight  cut_edges   time_s
 GRASP           3 max_iterations=10;alpha=0.2  2028.0     2028.0 0.001356
 GRASP           5 max_iterations=10;alpha=0.5  2028.0     2028.0 0.001378
 GRASP           7 max_iterations=10;alpha=0.9  2028.0     2028.0 0.001275
 GRASP           9 max_iterations=30;alpha=0.0  2028.0     2028.0 0.001713
 GRASP          10 max_iterations=30;alpha=0.1  2028.0     2028.0 0.001913
 GRASP          11 max_iterations=30;alpha=0.2  2028.0     2028.0 0.001677
 GRASP          12 max_iterations=30;alpha=0.3  2028.0     2028.0 0.001694
 GRASP          13 max_iterations=30;alpha=0.5  2028.0     2028.0 0.001731
 GRASP          14 max_iterations=30;alpha=0.7  2028.0     2028.0 0.001812
 GRASP          15 max_iterations=30;alpha=0.9  2028.0     2028.0 0.002701

Top 5 configurations per method

--- GRASP ---
 config_idx                      config  weight  cut_edges   time_s
          3 max_iterations=10;alpha=0.2  2028.0     2028.0 0.001356
          5 max_iterations=10;alpha=0.5  2028.0     2028.0 0.001378
          7 max_iterations=10;alpha=0.9  2028.0     2028.0 0.001275
          9 max_iterations=30;alpha=0.0  2028.0     2028.0 0.001713
         10 max_iterations=30;alpha=0.1  2028.0     2028.0 0.001913

--- GRASP+PR ---
 config_idx                                    config  weight  cut_edges   time_s
          1  max_iterations=10;alpha=0.0;elite_size=4  2028.0     2028.0 0.001740
          2  max_iterations=10;alpha=0.0;elite_size=8  2028.0     2028.0 0.002309
          3 max_iterations=10;alpha=0.0;elite_size=12  2028.0     2028.0 0.002358
          4 max_iterations=10;alpha=0.0;elite_size=16  2028.0     2028.0 0.002368
          5 max_iterations=10;alpha=0.0;elite_size=24  2028.0     2028.0 0.002382

--- Genetic ---
 config_idx                                                                                    config  weight  cut_edges    time_s
        159 population_size=200;generations=2000;mutation_rate=0.02;tournament_k=3;crossover_prob=0.7  2025.0     2025.0 11.674742
         40  population_size=50;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  2024.0     2024.0  1.628599
         52  population_size=50;generations=2000;mutation_rate=0.02;tournament_k=3;crossover_prob=0.9  2023.0     2023.0  2.567555
         90  population_size=100;generations=500;mutation_rate=0.02;tournament_k=5;crossover_prob=0.9  2023.0     2023.0  1.158143
        108 population_size=100;generations=2000;mutation_rate=0.02;tournament_k=5;crossover_prob=0.9  2023.0     2023.0  4.463641

--- Genetic Memetic ---
 config_idx                                                                                 config  weight  cut_edges   time_s
          1 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7  2028.0     2028.0 0.030672
          2 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9  2028.0     2028.0 0.030387
          3 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  2028.0     2028.0 0.036697
          4 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  2028.0     2028.0 0.042484
          5 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.7  2028.0     2028.0 0.030704

--- Island Genetic Memetic ---
 config_idx                                                                                   config  weight  cut_edges   time_s
          1 population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=2  2028.0     2028.0 0.014508
          2 population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=5  2028.0     2028.0 0.013597
          3 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=2  2028.0     2028.0 0.014789
          4 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=5  2028.0     2028.0 0.014025
          5 population_size=30;generations=10;migration_interval=2;mutation_rate=0.05;tournament_k=2  2028.0     2028.0 0.015318

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0  2004.0     2004.0 0.000703

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          2 mode=1;k=2  2015.0     2015.0 0.001596
          3 mode=1;k=3  2012.0     2012.0 0.006683

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2  2018.0     2018.0 0.001002

--- Simulated Annealing ---
 config_idx                                                  config  weight  cut_edges   time_s
         96 max_iterations=10000;cooling_rate=0.95;initial_temp=100  2028.0     2028.0 0.003313
        141 max_iterations=10000;cooling_rate=0.9995;initial_temp=1  2028.0     2028.0 0.000988
        176 max_iterations=25000;cooling_rate=0.95;initial_temp=100  2028.0     2028.0 0.003553
        184  max_iterations=25000;cooling_rate=0.98;initial_temp=25  2028.0     2028.0 0.004816
        211  max_iterations=25000;cooling_rate=0.999;initial_temp=1  2028.0     2028.0 0.001355

--- TabuSearch [0: short-term mem] ---
 config_idx                                    config  weight  cut_edges   time_s
          3 max_iterations=1000;tabu_tenure=10;mode=0  2028.0     2028.0 0.001025
          5 max_iterations=1000;tabu_tenure=15;mode=0  2028.0     2028.0 0.001123
         15 max_iterations=2500;tabu_tenure=10;mode=0  2028.0     2028.0 0.001383
         17 max_iterations=2500;tabu_tenure=15;mode=0  2028.0     2028.0 0.002077
         27 max_iterations=5000;tabu_tenure=10;mode=0  2028.0     2028.0 0.001988

--- TabuSearch [1: short+long mem] ---
 config_idx                                    config  weight  cut_edges   time_s
          2  max_iterations=1000;tabu_tenure=5;mode=1  2028.0     2028.0 0.001048
          4 max_iterations=1000;tabu_tenure=10;mode=1  2028.0     2028.0 0.001132
         14  max_iterations=2500;tabu_tenure=5;mode=1  2028.0     2028.0 0.001821
         16 max_iterations=2500;tabu_tenure=10;mode=1  2028.0     2028.0 0.002112
         18 max_iterations=2500;tabu_tenure=15;mode=1  2028.0     2028.0 0.002169

--- VNS ---
 config_idx                       config  weight  cut_edges   time_s
         23  k_max=12;max_iterations=500  2025.0     2025.0 1.104721
         24 k_max=12;max_iterations=1000  2025.0     2025.0 2.174899
          1   k_max=2;max_iterations=100  2022.0     2022.0 0.027970
          2   k_max=2;max_iterations=250  2022.0     2022.0 0.067132
          3   k_max=2;max_iterations=500  2022.0     2022.0 0.131534

Summary statistics by method
                                weight             ...  time_s         
                                median       mean  ...     min      max
method                                             ...                 
GRASP                           2028.0  2027.7500  ...  0.0012   0.0343
GRASP+PR                        2028.0  2028.0000  ...  0.0016   0.0397
Genetic                         2013.0  2011.1914  ...  0.0743  12.9402
Genetic Memetic                 2028.0  2028.0000  ...  0.0304   0.9997
Island Genetic Memetic          2028.0  2028.0000  ...  0.0107   0.3421
LocalSearch [0: 1-flip]         2004.0  2004.0000  ...  0.0007   0.0007
LocalSearch [1: k-flip]         2013.5  2013.5000  ...  0.0016   0.0067
LocalSearch [2: Kernighan-Lin]  2018.0  2018.0000  ...  0.0010   0.0010
Simulated Annealing             2020.0  1990.8167  ...  0.0006   2.2158
TabuSearch [0: short-term mem]  2028.0  2025.0952  ...  0.0008   0.0704
TabuSearch [1: short+long mem]  2028.0  2026.0000  ...  0.0008   0.0716
VNS                             2022.0  2022.2500  ...  0.0280   2.1749

[12 rows x 12 columns]

============================================================
GRAPH: N500_BARABASI_ALBERT_D050_E6331.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       4015.000000
cut_edges    4015.000000
time_s          0.066137
dtype: float64

Top 10 configurations (highest weight / cut edges)
  method  config_idx                                     config  weight  cut_edges   time_s
   GRASP          43              max_iterations=1000;alpha=0.2  4039.0     4039.0 0.223672
   GRASP          46              max_iterations=1000;alpha=0.7  4039.0     4039.0 0.228847
   GRASP          47              max_iterations=1000;alpha=0.9  4039.0     4039.0 0.239620
GRASP+PR          94 max_iterations=100;alpha=0.2;elite_size=16  4039.0     4039.0 0.043588
GRASP+PR          95 max_iterations=100;alpha=0.2;elite_size=24  4039.0     4039.0 0.067351
GRASP+PR         104 max_iterations=100;alpha=0.5;elite_size=16  4039.0     4039.0 0.043961
GRASP+PR         105 max_iterations=100;alpha=0.5;elite_size=24  4039.0     4039.0 0.067527
GRASP+PR         116  max_iterations=100;alpha=1.0;elite_size=4  4039.0     4039.0 0.029839
GRASP+PR         117  max_iterations=100;alpha=1.0;elite_size=8  4039.0     4039.0 0.033076
GRASP+PR         118 max_iterations=100;alpha=1.0;elite_size=12  4039.0     4039.0 0.037786

Top 5 configurations per method

--- GRASP ---
 config_idx                        config  weight  cut_edges   time_s
         43 max_iterations=1000;alpha=0.2  4039.0     4039.0 0.223672
         46 max_iterations=1000;alpha=0.7  4039.0     4039.0 0.228847
         47 max_iterations=1000;alpha=0.9  4039.0     4039.0 0.239620
         39  max_iterations=500;alpha=0.9  4037.0     4037.0 0.119431
         37  max_iterations=500;alpha=0.5  4033.0     4033.0 0.114973

--- GRASP+PR ---
 config_idx                                     config  weight  cut_edges   time_s
         94 max_iterations=100;alpha=0.2;elite_size=16  4039.0     4039.0 0.043588
         95 max_iterations=100;alpha=0.2;elite_size=24  4039.0     4039.0 0.067351
        104 max_iterations=100;alpha=0.5;elite_size=16  4039.0     4039.0 0.043961
        105 max_iterations=100;alpha=0.5;elite_size=24  4039.0     4039.0 0.067527
        116  max_iterations=100;alpha=1.0;elite_size=4  4039.0     4039.0 0.029839

--- Genetic ---
 config_idx                                                                                     config  weight  cut_edges    time_s
         42   population_size=50;generations=2000;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.9  3971.0     3971.0  2.454042
        155 population_size=200;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.7  3971.0     3971.0 12.562430
        137  population_size=200;generations=500;mutation_rate=0.005;tournament_k=5;crossover_prob=0.7  3970.0     3970.0  3.499198
         48  population_size=50;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.9  3965.0     3965.0  2.923046
        156 population_size=200;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.9  3965.0     3965.0 12.848316

--- Genetic Memetic ---
 config_idx                                                                                  config  weight  cut_edges   time_s
          1  population_size=10;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7  4039.0     4039.0 0.247427
          7  population_size=10;generations=25;mutation_rate=0.01;tournament_k=2;crossover_prob=0.7  4039.0     4039.0 0.258264
         19  population_size=10;generations=50;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7  4039.0     4039.0 0.419588
         25  population_size=10;generations=50;mutation_rate=0.01;tournament_k=2;crossover_prob=0.7  4039.0     4039.0 0.473284
         37 population_size=10;generations=100;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7  4039.0     4039.0 0.765431

--- Island Genetic Memetic ---
 config_idx                                                                                   config  weight  cut_edges   time_s
          3 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=2  4039.0     4039.0 0.110444
          4 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=5  4039.0     4039.0 0.108041
         19 population_size=30;generations=25;migration_interval=2;mutation_rate=-1.0;tournament_k=2  4039.0     4039.0 0.225058
         21 population_size=30;generations=25;migration_interval=2;mutation_rate=0.01;tournament_k=2  4039.0     4039.0 0.205090
         22 population_size=30;generations=25;migration_interval=2;mutation_rate=0.01;tournament_k=5  4039.0     4039.0 0.196350

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0  3949.0     3949.0 0.001094

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          3 mode=1;k=3  3987.0     3987.0 0.587455
          2 mode=1;k=2  3973.0     3973.0 0.015179

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2  4025.0     4025.0 0.003792

--- Simulated Annealing ---
 config_idx                                                    config  weight  cut_edges   time_s
        517  max_iterations=500000;cooling_rate=0.99;initial_temp=250  4039.0     4039.0 0.039816
        523  max_iterations=500000;cooling_rate=0.995;initial_temp=10  4039.0     4039.0 0.022558
        525  max_iterations=500000;cooling_rate=0.995;initial_temp=50  4039.0     4039.0 0.046720
        597 max_iterations=1000000;cooling_rate=0.99;initial_temp=250  4039.0     4039.0 0.048961
        603 max_iterations=1000000;cooling_rate=0.995;initial_temp=10  4039.0     4039.0 0.031720

--- TabuSearch [0: short-term mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         81 max_iterations=100000;tabu_tenure=50;mode=0  4032.0     4032.0 0.092374
         57  max_iterations=25000;tabu_tenure=50;mode=0  4031.0     4031.0 0.023782
         69  max_iterations=50000;tabu_tenure=50;mode=0  4031.0     4031.0 0.046730
         21   max_iterations=2500;tabu_tenure=50;mode=0  4029.0     4029.0 0.003184
         33   max_iterations=5000;tabu_tenure=50;mode=0  4029.0     4029.0 0.005463

--- TabuSearch [1: short+long mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         58  max_iterations=25000;tabu_tenure=50;mode=1  4037.0     4037.0 0.026595
         70  max_iterations=50000;tabu_tenure=50;mode=1  4037.0     4037.0 0.052376
         82 max_iterations=100000;tabu_tenure=50;mode=1  4037.0     4037.0 0.104546
         54  max_iterations=25000;tabu_tenure=15;mode=1  4032.0     4032.0 0.023870
         66  max_iterations=50000;tabu_tenure=15;mode=1  4032.0     4032.0 0.046883

--- VNS ---
 config_idx                      config  weight  cut_edges   time_s
          1  k_max=2;max_iterations=100  4026.0     4026.0 0.190904
          2  k_max=2;max_iterations=250  4026.0     4026.0 0.469914
          3  k_max=2;max_iterations=500  4026.0     4026.0 0.934708
          4 k_max=2;max_iterations=1000  4026.0     4026.0 1.870390
          5  k_max=3;max_iterations=100  4026.0     4026.0 0.286049

Summary statistics by method
                                weight             ...  time_s         
                                median       mean  ...     min      max
method                                             ...                 
GRASP                           4026.0  4023.3333  ...  0.0046   0.2396
GRASP+PR                        4032.0  4031.4833  ...  0.0085   0.2719
Genetic                         3830.5  3790.7037  ...  0.1438  26.4010
Genetic Memetic                 4032.0  4031.0864  ...  0.2242   5.2211
Island Genetic Memetic          4039.0  4036.9519  ...  0.0642   1.9050
LocalSearch [0: 1-flip]         3949.0  3949.0000  ...  0.0011   0.0011
LocalSearch [1: k-flip]         3980.0  3980.0000  ...  0.0152   0.5875
LocalSearch [2: Kernighan-Lin]  4025.0  4025.0000  ...  0.0038   0.0038
Simulated Annealing             3553.5  3643.6750  ...  0.0010   0.8833
TabuSearch [0: short-term mem]  4015.0  4006.6667  ...  0.0016   0.0999
TabuSearch [1: short+long mem]  4026.0  4024.8095  ...  0.0017   0.1107
VNS                             4026.0  4026.0000  ...  0.1909  11.2894

[12 rows x 12 columns]

============================================================
GRAPH: N500_BINOMIAL_D050_E6305.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       4054.000000
cut_edges    4054.000000
time_s          0.067476
dtype: float64

Top 10 configurations (highest weight / cut edges)
  method  config_idx                                     config  weight  cut_edges   time_s
GRASP+PR         103 max_iterations=100;alpha=0.5;elite_size=12  4073.0     4073.0 0.036005
GRASP+PR         104 max_iterations=100;alpha=0.5;elite_size=16  4073.0     4073.0 0.046606
GRASP+PR         105 max_iterations=100;alpha=0.5;elite_size=24  4073.0     4073.0 0.067133
GRASP+PR         144 max_iterations=250;alpha=0.5;elite_size=16  4073.0     4073.0 0.077859
GRASP+PR         145 max_iterations=250;alpha=0.5;elite_size=24  4073.0     4073.0 0.100006
GRASP+PR         177  max_iterations=500;alpha=0.3;elite_size=8  4073.0     4073.0 0.118154
GRASP+PR         178 max_iterations=500;alpha=0.3;elite_size=12  4073.0     4073.0 0.124822
GRASP+PR         179 max_iterations=500;alpha=0.3;elite_size=16  4073.0     4073.0 0.131835
GRASP+PR         180 max_iterations=500;alpha=0.3;elite_size=24  4073.0     4073.0 0.155130
GRASP+PR         216 max_iterations=1000;alpha=0.3;elite_size=4  4073.0     4073.0 0.228340

Top 5 configurations per method

--- GRASP ---
 config_idx                        config  weight  cut_edges   time_s
         38  max_iterations=500;alpha=0.7  4070.0     4070.0 0.123650
         46 max_iterations=1000;alpha=0.7  4070.0     4070.0 0.242370
         47 max_iterations=1000;alpha=0.9  4070.0     4070.0 0.260173
         31  max_iterations=250;alpha=0.9  4069.0     4069.0 0.062680
         39  max_iterations=500;alpha=0.9  4069.0     4069.0 0.120854

--- GRASP+PR ---
 config_idx                                     config  weight  cut_edges   time_s
        103 max_iterations=100;alpha=0.5;elite_size=12  4073.0     4073.0 0.036005
        104 max_iterations=100;alpha=0.5;elite_size=16  4073.0     4073.0 0.046606
        105 max_iterations=100;alpha=0.5;elite_size=24  4073.0     4073.0 0.067133
        144 max_iterations=250;alpha=0.5;elite_size=16  4073.0     4073.0 0.077859
        145 max_iterations=250;alpha=0.5;elite_size=24  4073.0     4073.0 0.100006

--- Genetic ---
 config_idx                                                                                     config  weight  cut_edges    time_s
        156 population_size=200;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.9  4031.0     4031.0 13.055066
        145  population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7  4027.0     4027.0 12.508800
         95  population_size=100;generations=2000;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.7  4008.0     4008.0  4.918741
        138  population_size=200;generations=500;mutation_rate=0.005;tournament_k=5;crossover_prob=0.9  4008.0     4008.0  3.635468
        102 population_size=100;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.9  4002.0     4002.0  6.200716

--- Genetic Memetic ---
 config_idx                                                                                  config  weight  cut_edges   time_s
        111  population_size=50;generations=25;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  4073.0     4073.0 1.298436
        129  population_size=50;generations=50;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  4073.0     4073.0 2.238544
        147 population_size=50;generations=100;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  4073.0     4073.0 4.135670
        110  population_size=50;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9  4072.0     4072.0 1.636816
        128  population_size=50;generations=50;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9  4072.0     4072.0 2.628966

--- Island Genetic Memetic ---
 config_idx                                                                                    config  weight  cut_edges   time_s
          1  population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=2  4073.0     4073.0 0.095382
          3  population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=2  4073.0     4073.0 0.107429
          4  population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=5  4073.0     4073.0 0.106651
          7  population_size=30;generations=10;migration_interval=5;mutation_rate=-1.0;tournament_k=2  4073.0     4073.0 0.093857
         13 population_size=30;generations=10;migration_interval=10;mutation_rate=-1.0;tournament_k=2  4073.0     4073.0 0.087445

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0  3954.0     3954.0 0.001149

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          3 mode=1;k=3  4031.0     4031.0 0.548198
          2 mode=1;k=2  3997.0     3997.0 0.025319

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2  4037.0     4037.0 0.004174

--- Simulated Annealing ---
 config_idx                                                    config  weight  cut_edges   time_s
        434   max_iterations=250000;cooling_rate=0.99;initial_temp=25  4070.0     4070.0 0.018859
        514   max_iterations=500000;cooling_rate=0.99;initial_temp=25  4070.0     4070.0 0.023095
        594  max_iterations=1000000;cooling_rate=0.99;initial_temp=25  4070.0     4070.0 0.031906
        674  max_iterations=5000000;cooling_rate=0.99;initial_temp=25  4070.0     4070.0 0.041120
        695 max_iterations=5000000;cooling_rate=0.999;initial_temp=50  4070.0     4070.0 0.273545

--- TabuSearch [0: short-term mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         79 max_iterations=100000;tabu_tenure=25;mode=0  4073.0     4073.0 0.086038
         43  max_iterations=10000;tabu_tenure=25;mode=0  4072.0     4072.0 0.009428
         55  max_iterations=25000;tabu_tenure=25;mode=0  4072.0     4072.0 0.022192
         67  max_iterations=50000;tabu_tenure=25;mode=0  4072.0     4072.0 0.043383
         35  max_iterations=5000;tabu_tenure=100;mode=0  4071.0     4071.0 0.005927

--- TabuSearch [1: short+long mem] ---
 config_idx                                     config  weight  cut_edges   time_s
         42 max_iterations=10000;tabu_tenure=15;mode=1  4073.0     4073.0 0.010432
         54 max_iterations=25000;tabu_tenure=15;mode=1  4073.0     4073.0 0.024391
         56 max_iterations=25000;tabu_tenure=25;mode=1  4073.0     4073.0 0.025976
         66 max_iterations=50000;tabu_tenure=15;mode=1  4073.0     4073.0 0.048226
         68 max_iterations=50000;tabu_tenure=25;mode=1  4073.0     4073.0 0.051123

--- VNS ---
 config_idx                       config  weight  cut_edges    time_s
         19   k_max=8;max_iterations=500  4045.0     4045.0  3.760959
         20  k_max=8;max_iterations=1000  4045.0     4045.0  7.495107
         23  k_max=12;max_iterations=500  4045.0     4045.0  5.666006
         24 k_max=12;max_iterations=1000  4045.0     4045.0 11.280776
         12  k_max=4;max_iterations=1000  4044.0     4044.0  3.735905

Summary statistics by method
                                weight             ...  time_s         
                                median       mean  ...     min      max
method                                             ...                 
GRASP                           4064.0  4061.9167  ...  0.0050   0.2602
GRASP+PR                        4068.0  4066.8917  ...  0.0073   0.2897
Genetic                         3849.0  3803.7284  ...  0.1543  26.6294
Genetic Memetic                 4069.0  4068.2593  ...  0.2241   5.6313
Island Genetic Memetic          4073.0  4072.1889  ...  0.0721   2.0750
LocalSearch [0: 1-flip]         3954.0  3954.0000  ...  0.0011   0.0011
LocalSearch [1: k-flip]         4014.0  4014.0000  ...  0.0253   0.5482
LocalSearch [2: Kernighan-Lin]  4037.0  4037.0000  ...  0.0042   0.0042
Simulated Annealing             3568.0  3657.3361  ...  0.0010   0.8921
TabuSearch [0: short-term mem]  4054.0  4055.5238  ...  0.0016   0.1016
TabuSearch [1: short+long mem]  4064.5  4063.5476  ...  0.0018   0.1131
VNS                             4040.0  4040.1250  ...  0.1886  11.2808

[12 rows x 12 columns]

============================================================
GRAPH: N500_STOCHASTIC_BLOCK_D050_E6160.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       3934.000000
cut_edges    3934.000000
time_s          0.065386
dtype: float64

Top 10 configurations (highest weight / cut edges)
  method  config_idx                                     config  weight  cut_edges   time_s
   GRASP          43              max_iterations=1000;alpha=0.2  3958.0     3958.0 0.220938
   GRASP          45              max_iterations=1000;alpha=0.5  3958.0     3958.0 0.229594
GRASP+PR          50  max_iterations=30;alpha=0.1;elite_size=24  3958.0     3958.0 0.051738
GRASP+PR          56   max_iterations=30;alpha=0.3;elite_size=4  3958.0     3958.0 0.013334
GRASP+PR          57   max_iterations=30;alpha=0.3;elite_size=8  3958.0     3958.0 0.016013
GRASP+PR          58  max_iterations=30;alpha=0.3;elite_size=12  3958.0     3958.0 0.020878
GRASP+PR          59  max_iterations=30;alpha=0.3;elite_size=16  3958.0     3958.0 0.029022
GRASP+PR          60  max_iterations=30;alpha=0.3;elite_size=24  3958.0     3958.0 0.054987
GRASP+PR          88 max_iterations=100;alpha=0.1;elite_size=12  3958.0     3958.0 0.034264
GRASP+PR          89 max_iterations=100;alpha=0.1;elite_size=16  3958.0     3958.0 0.042427

Top 5 configurations per method

--- GRASP ---
 config_idx                        config  weight  cut_edges   time_s
         43 max_iterations=1000;alpha=0.2  3958.0     3958.0 0.220938
         45 max_iterations=1000;alpha=0.5  3958.0     3958.0 0.229594
         41 max_iterations=1000;alpha=0.0  3954.0     3954.0 0.216333
         18  max_iterations=100;alpha=0.1  3953.0     3953.0 0.023516
         26  max_iterations=250;alpha=0.1  3953.0     3953.0 0.054443

--- GRASP+PR ---
 config_idx                                    config  weight  cut_edges   time_s
         50 max_iterations=30;alpha=0.1;elite_size=24  3958.0     3958.0 0.051738
         56  max_iterations=30;alpha=0.3;elite_size=4  3958.0     3958.0 0.013334
         57  max_iterations=30;alpha=0.3;elite_size=8  3958.0     3958.0 0.016013
         58 max_iterations=30;alpha=0.3;elite_size=12  3958.0     3958.0 0.020878
         59 max_iterations=30;alpha=0.3;elite_size=16  3958.0     3958.0 0.029022

--- Genetic ---
 config_idx                                                                                    config  weight  cut_edges    time_s
         47 population_size=50;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.7  3911.0     3911.0  2.850507
         39  population_size=50;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  3892.0     3892.0  2.463877
        150 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.9  3892.0     3892.0 10.005701
        148 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  3883.0     3883.0 10.706458
        145 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7  3878.0     3878.0 12.144674

--- Genetic Memetic ---
 config_idx                                                                                 config  weight  cut_edges   time_s
        110 population_size=50;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9  3958.0     3958.0 1.618239
        111 population_size=50;generations=25;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  3958.0     3958.0 1.253062
        113 population_size=50;generations=25;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.7  3958.0     3958.0 1.166814
        116 population_size=50;generations=25;mutation_rate=0.01;tournament_k=2;crossover_prob=0.9  3958.0     3958.0 1.550269
        120 population_size=50;generations=25;mutation_rate=0.01;tournament_k=5;crossover_prob=0.9  3958.0     3958.0 1.421261

--- Island Genetic Memetic ---
 config_idx                                                                                    config  weight  cut_edges   time_s
          1  population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3958.0     3958.0 0.103844
          5  population_size=30;generations=10;migration_interval=2;mutation_rate=0.05;tournament_k=2  3958.0     3958.0 0.106111
          6  population_size=30;generations=10;migration_interval=2;mutation_rate=0.05;tournament_k=5  3958.0     3958.0 0.094140
         11  population_size=30;generations=10;migration_interval=5;mutation_rate=0.05;tournament_k=2  3958.0     3958.0 0.094458
         17 population_size=30;generations=10;migration_interval=10;mutation_rate=0.05;tournament_k=2  3958.0     3958.0 0.086334

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0  3806.0     3806.0 0.001063

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          3 mode=1;k=3  3841.0     3841.0 0.332350
          2 mode=1;k=2  3839.0     3839.0 0.016154

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2  3895.0     3895.0 0.003813

--- Simulated Annealing ---
 config_idx                                                     config  weight  cut_edges   time_s
        621  max_iterations=1000000;cooling_rate=0.9995;initial_temp=1  3958.0     3958.0 0.014773
        695  max_iterations=5000000;cooling_rate=0.999;initial_temp=50  3958.0     3958.0 0.271145
        696 max_iterations=5000000;cooling_rate=0.999;initial_temp=100  3958.0     3958.0 0.322865
        697 max_iterations=5000000;cooling_rate=0.999;initial_temp=250  3958.0     3958.0 0.389984
        701  max_iterations=5000000;cooling_rate=0.9995;initial_temp=1  3958.0     3958.0 0.073135

--- TabuSearch [0: short-term mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         33   max_iterations=5000;tabu_tenure=50;mode=0  3956.0     3956.0 0.005531
         45  max_iterations=10000;tabu_tenure=50;mode=0  3956.0     3956.0 0.010244
         57  max_iterations=25000;tabu_tenure=50;mode=0  3956.0     3956.0 0.024286
         69  max_iterations=50000;tabu_tenure=50;mode=0  3956.0     3956.0 0.047603
         81 max_iterations=100000;tabu_tenure=50;mode=0  3956.0     3956.0 0.094585

--- TabuSearch [1: short+long mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         44  max_iterations=10000;tabu_tenure=25;mode=1  3958.0     3958.0 0.010658
         56  max_iterations=25000;tabu_tenure=25;mode=1  3958.0     3958.0 0.025281
         66  max_iterations=50000;tabu_tenure=15;mode=1  3958.0     3958.0 0.048154
         68  max_iterations=50000;tabu_tenure=25;mode=1  3958.0     3958.0 0.049960
         78 max_iterations=100000;tabu_tenure=15;mode=1  3958.0     3958.0 0.094935

--- VNS ---
 config_idx                      config  weight  cut_edges   time_s
         10  k_max=4;max_iterations=250  3933.0     3933.0 0.929415
         11  k_max=4;max_iterations=500  3933.0     3933.0 1.838974
         12 k_max=4;max_iterations=1000  3933.0     3933.0 3.656603
         20 k_max=8;max_iterations=1000  3931.0     3931.0 7.368045
         22 k_max=12;max_iterations=250  3931.0     3931.0 2.805098

Summary statistics by method
                                weight             ...  time_s         
                                median       mean  ...     min      max
method                                             ...                 
GRASP                           3944.0  3944.9375  ...  0.0086   0.2379
GRASP+PR                        3954.0  3952.0833  ...  0.0089   0.2761
Genetic                         3740.5  3701.4938  ...  0.1486  25.7802
Genetic Memetic                 3956.0  3952.7531  ...  0.2145   4.9302
Island Genetic Memetic          3958.0  3957.6704  ...  0.0620   1.8573
LocalSearch [0: 1-flip]         3806.0  3806.0000  ...  0.0011   0.0011
LocalSearch [1: k-flip]         3840.0  3840.0000  ...  0.0162   0.3324
LocalSearch [2: Kernighan-Lin]  3895.0  3895.0000  ...  0.0038   0.0038
Simulated Annealing             3459.5  3562.8042  ...  0.0010   0.8770
TabuSearch [0: short-term mem]  3932.0  3919.0476  ...  0.0016   0.1049
TabuSearch [1: short+long mem]  3940.5  3940.0476  ...  0.0017   0.1117
VNS                             3926.0  3927.0417  ...  0.1872  11.0575

[12 rows x 12 columns]

============================================================
GRAPH: N500_UNIFORM_D050_E6238.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       4005.000000
cut_edges    4005.000000
time_s          0.069135
dtype: float64

Top 10 configurations (highest weight / cut edges)
  method  config_idx                                     config  weight  cut_edges   time_s
GRASP+PR          66   max_iterations=30;alpha=0.7;elite_size=4  4030.0     4030.0 0.014247
GRASP+PR          67   max_iterations=30;alpha=0.7;elite_size=8  4030.0     4030.0 0.017309
GRASP+PR          68  max_iterations=30;alpha=0.7;elite_size=12  4030.0     4030.0 0.021486
GRASP+PR          69  max_iterations=30;alpha=0.7;elite_size=16  4030.0     4030.0 0.037453
GRASP+PR          70  max_iterations=30;alpha=0.7;elite_size=24  4030.0     4030.0 0.056744
GRASP+PR         108 max_iterations=100;alpha=0.7;elite_size=12  4030.0     4030.0 0.036784
GRASP+PR         109 max_iterations=100;alpha=0.7;elite_size=16  4030.0     4030.0 0.045829
GRASP+PR         110 max_iterations=100;alpha=0.7;elite_size=24  4030.0     4030.0 0.069300
GRASP+PR         150 max_iterations=250;alpha=0.7;elite_size=24  4030.0     4030.0 0.116753
GRASP+PR         157  max_iterations=250;alpha=1.0;elite_size=8  4030.0     4030.0 0.071686

Top 5 configurations per method

--- GRASP ---
 config_idx                        config  weight  cut_edges   time_s
         37  max_iterations=500;alpha=0.5  4028.0     4028.0 0.124785
         45 max_iterations=1000;alpha=0.5  4028.0     4028.0 0.235604
         27  max_iterations=250;alpha=0.2  4027.0     4027.0 0.058129
         35  max_iterations=500;alpha=0.2  4027.0     4027.0 0.119447
         43 max_iterations=1000;alpha=0.2  4027.0     4027.0 0.220598

--- GRASP+PR ---
 config_idx                                    config  weight  cut_edges   time_s
         66  max_iterations=30;alpha=0.7;elite_size=4  4030.0     4030.0 0.014247
         67  max_iterations=30;alpha=0.7;elite_size=8  4030.0     4030.0 0.017309
         68 max_iterations=30;alpha=0.7;elite_size=12  4030.0     4030.0 0.021486
         69 max_iterations=30;alpha=0.7;elite_size=16  4030.0     4030.0 0.037453
         70 max_iterations=30;alpha=0.7;elite_size=24  4030.0     4030.0 0.056744

--- Genetic ---
 config_idx                                                                                    config  weight  cut_edges    time_s
        148 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  3970.0     3970.0 10.834038
        150 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.9  3964.0     3964.0 10.093225
         38  population_size=50;generations=2000;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9  3962.0     3962.0  2.796473
        149 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.7  3962.0     3962.0  9.972444
        147 population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  3961.0     3961.0 10.506381

--- Genetic Memetic ---
 config_idx                                                                                  config  weight  cut_edges   time_s
          6  population_size=10;generations=25;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.9  4030.0     4030.0 0.233969
         24  population_size=10;generations=50;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.9  4030.0     4030.0 0.403876
         42 population_size=10;generations=100;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.9  4030.0     4030.0 0.748986
         79  population_size=20;generations=50;mutation_rate=0.01;tournament_k=2;crossover_prob=0.7  4030.0     4030.0 1.026292
         97 population_size=20;generations=100;mutation_rate=0.01;tournament_k=2;crossover_prob=0.7  4030.0     4030.0 1.911617

--- Island Genetic Memetic ---
 config_idx                                                                                   config  weight  cut_edges   time_s
          3 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=2  4030.0     4030.0 0.112796
         19 population_size=30;generations=25;migration_interval=2;mutation_rate=-1.0;tournament_k=2  4030.0     4030.0 0.213289
         21 population_size=30;generations=25;migration_interval=2;mutation_rate=0.01;tournament_k=2  4030.0     4030.0 0.186565
         23 population_size=30;generations=25;migration_interval=2;mutation_rate=0.05;tournament_k=2  4030.0     4030.0 0.214550
         24 population_size=30;generations=25;migration_interval=2;mutation_rate=0.05;tournament_k=5  4030.0     4030.0 0.212236

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0  3913.0     3913.0 0.001075

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          3 mode=1;k=3  3934.0     3934.0 0.537887
          2 mode=1;k=2  3932.0     3932.0 0.019870

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2  3965.0     3965.0 0.003475

--- Simulated Annealing ---
 config_idx                                                     config  weight  cut_edges   time_s
        432     max_iterations=250000;cooling_rate=0.99;initial_temp=5  4030.0     4030.0 0.008096
        512     max_iterations=500000;cooling_rate=0.99;initial_temp=5  4030.0     4030.0 0.012700
        592    max_iterations=1000000;cooling_rate=0.99;initial_temp=5  4030.0     4030.0 0.021337
        672    max_iterations=5000000;cooling_rate=0.99;initial_temp=5  4030.0     4030.0 0.029128
        696 max_iterations=5000000;cooling_rate=0.999;initial_temp=100  4030.0     4030.0 0.323970

--- TabuSearch [0: short-term mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         81 max_iterations=100000;tabu_tenure=50;mode=0  4028.0     4028.0 0.096080
         57  max_iterations=25000;tabu_tenure=50;mode=0  4024.0     4024.0 0.024752
         69  max_iterations=50000;tabu_tenure=50;mode=0  4024.0     4024.0 0.048463
         41  max_iterations=10000;tabu_tenure=15;mode=0  4015.0     4015.0 0.008786
         43  max_iterations=10000;tabu_tenure=25;mode=0  4015.0     4015.0 0.009518

--- TabuSearch [1: short+long mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         56  max_iterations=25000;tabu_tenure=25;mode=1  4030.0     4030.0 0.025847
         68  max_iterations=50000;tabu_tenure=25;mode=1  4030.0     4030.0 0.050925
         80 max_iterations=100000;tabu_tenure=25;mode=1  4030.0     4030.0 0.100933
         32   max_iterations=5000;tabu_tenure=25;mode=1  4026.0     4026.0 0.005916
         44  max_iterations=10000;tabu_tenure=25;mode=1  4026.0     4026.0 0.010913

--- VNS ---
 config_idx                       config  weight  cut_edges    time_s
         24 k_max=12;max_iterations=1000  4010.0     4010.0 11.273290
         22  k_max=12;max_iterations=250  4008.0     4008.0  2.845847
         23  k_max=12;max_iterations=500  4008.0     4008.0  5.651684
         17   k_max=8;max_iterations=100  4007.0     4007.0  0.769780
         18   k_max=8;max_iterations=250  4007.0     4007.0  1.890797

Summary statistics by method
                                weight             ...  time_s         
                                median       mean  ...     min      max
method                                             ...                 
GRASP                           4020.0  4016.0417  ...  0.0059   0.2478
GRASP+PR                        4025.0  4024.3125  ...  0.0078   0.2900
Genetic                         3810.5  3764.7901  ...  0.1605  26.3331
Genetic Memetic                 4026.0  4025.9259  ...  0.2191   5.0461
Island Genetic Memetic          4030.0  4029.3407  ...  0.0661   1.8759
LocalSearch [0: 1-flip]         3913.0  3913.0000  ...  0.0011   0.0011
LocalSearch [1: k-flip]         3933.0  3933.0000  ...  0.0199   0.5379
LocalSearch [2: Kernighan-Lin]  3965.0  3965.0000  ...  0.0035   0.0035
Simulated Annealing             3514.5  3620.9764  ...  0.0010   0.8750
TabuSearch [0: short-term mem]  4010.0  3994.3571  ...  0.0016   0.1025
TabuSearch [1: short+long mem]  4012.5  4011.0714  ...  0.0018   0.1128
VNS                             4004.0  3996.0000  ...  0.1870  11.2733

[12 rows x 12 columns]

============================================================
GRAPH: N500_WATTS_STROGATZ_D050_E6000.graph
============================================================
Rows: 1714 | Methods: ['GRASP', 'GRASP+PR', 'Genetic', 'Genetic Memetic', 'Island Genetic Memetic', 'LocalSearch [0: 1-flip]', 'LocalSearch [1: k-flip]', 'LocalSearch [2: Kernighan-Lin]', 'Simulated Annealing', 'TabuSearch [0: short-term mem]', 'TabuSearch [1: short+long mem]', 'VNS']

Overall medians
weight       3679.000000
cut_edges    3679.000000
time_s          0.059084
dtype: float64

Top 10 configurations (highest weight / cut edges)
  method  config_idx                                     config  weight  cut_edges   time_s
GRASP+PR          66   max_iterations=30;alpha=0.7;elite_size=4  3691.0     3691.0 0.012686
GRASP+PR          67   max_iterations=30;alpha=0.7;elite_size=8  3691.0     3691.0 0.014209
GRASP+PR          68  max_iterations=30;alpha=0.7;elite_size=12  3691.0     3691.0 0.021748
GRASP+PR          69  max_iterations=30;alpha=0.7;elite_size=16  3691.0     3691.0 0.027627
GRASP+PR          70  max_iterations=30;alpha=0.7;elite_size=24  3691.0     3691.0 0.042621
GRASP+PR          84 max_iterations=100;alpha=0.0;elite_size=16  3691.0     3691.0 0.036337
GRASP+PR          85 max_iterations=100;alpha=0.0;elite_size=24  3691.0     3691.0 0.053099
GRASP+PR          89 max_iterations=100;alpha=0.1;elite_size=16  3691.0     3691.0 0.035822
GRASP+PR          90 max_iterations=100;alpha=0.1;elite_size=24  3691.0     3691.0 0.052796
GRASP+PR          92  max_iterations=100;alpha=0.2;elite_size=8  3691.0     3691.0 0.027313

Top 5 configurations per method

--- GRASP ---
 config_idx                        config  weight  cut_edges   time_s
         31  max_iterations=250;alpha=0.9  3690.0     3690.0 0.051120
         39  max_iterations=500;alpha=0.9  3690.0     3690.0 0.100357
         41 max_iterations=1000;alpha=0.0  3690.0     3690.0 0.189868
         42 max_iterations=1000;alpha=0.1  3690.0     3690.0 0.191983
         43 max_iterations=1000;alpha=0.2  3690.0     3690.0 0.187788

--- GRASP+PR ---
 config_idx                                    config  weight  cut_edges   time_s
         66  max_iterations=30;alpha=0.7;elite_size=4  3691.0     3691.0 0.012686
         67  max_iterations=30;alpha=0.7;elite_size=8  3691.0     3691.0 0.014209
         68 max_iterations=30;alpha=0.7;elite_size=12  3691.0     3691.0 0.021748
         69 max_iterations=30;alpha=0.7;elite_size=16  3691.0     3691.0 0.027627
         70 max_iterations=30;alpha=0.7;elite_size=24  3691.0     3691.0 0.042621

--- Genetic ---
 config_idx                                                                                     config  weight  cut_edges    time_s
         93  population_size=100;generations=2000;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.7  3671.0     3671.0  4.458125
        145  population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.7  3671.0     3671.0 10.229023
        156 population_size=200;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.9  3658.0     3658.0 10.641898
        102 population_size=100;generations=2000;mutation_rate=0.005;tournament_k=5;crossover_prob=0.9  3653.0     3653.0  5.081787
        149  population_size=200;generations=2000;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.7  3649.0     3649.0  8.610991

--- Genetic Memetic ---
 config_idx                                                                                 config  weight  cut_edges   time_s
          2 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9  3691.0     3691.0 0.185889
          4 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=3;crossover_prob=0.9  3691.0     3691.0 0.187287
          6 population_size=10;generations=25;mutation_rate=-1.0;tournament_k=5;crossover_prob=0.9  3691.0     3691.0 0.185671
          7 population_size=10;generations=25;mutation_rate=0.01;tournament_k=2;crossover_prob=0.7  3691.0     3691.0 0.211073
          8 population_size=10;generations=25;mutation_rate=0.01;tournament_k=2;crossover_prob=0.9  3691.0     3691.0 0.211180

--- Island Genetic Memetic ---
 config_idx                                                                                   config  weight  cut_edges   time_s
          1 population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=2  3691.0     3691.0 0.097332
          2 population_size=30;generations=10;migration_interval=2;mutation_rate=-1.0;tournament_k=5  3691.0     3691.0 0.072382
          3 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=2  3691.0     3691.0 0.087869
          4 population_size=30;generations=10;migration_interval=2;mutation_rate=0.01;tournament_k=5  3691.0     3691.0 0.075478
          5 population_size=30;generations=10;migration_interval=2;mutation_rate=0.05;tournament_k=2  3691.0     3691.0 0.089557

--- LocalSearch [0: 1-flip] ---
 config_idx config  weight  cut_edges   time_s
          1 mode=0  3591.0     3591.0 0.000989

--- LocalSearch [1: k-flip] ---
 config_idx     config  weight  cut_edges   time_s
          3 mode=1;k=3  3639.0     3639.0 0.307563
          2 mode=1;k=2  3634.0     3634.0 0.015484

--- LocalSearch [2: Kernighan-Lin] ---
 config_idx config  weight  cut_edges   time_s
          4 mode=2  3658.0     3658.0 0.003762

--- Simulated Annealing ---
 config_idx                                                      config  weight  cut_edges   time_s
        609 max_iterations=1000000;cooling_rate=0.995;initial_temp=1000  3691.0     3691.0 0.100458
        689 max_iterations=5000000;cooling_rate=0.995;initial_temp=1000  3691.0     3691.0 0.145192
        692    max_iterations=5000000;cooling_rate=0.999;initial_temp=5  3691.0     3691.0 0.128573
        694   max_iterations=5000000;cooling_rate=0.999;initial_temp=25  3691.0     3691.0 0.228510
        696  max_iterations=5000000;cooling_rate=0.999;initial_temp=100  3691.0     3691.0 0.328168

--- TabuSearch [0: short-term mem] ---
 config_idx                                       config  weight  cut_edges   time_s
         57   max_iterations=25000;tabu_tenure=50;mode=0  3690.0     3690.0 0.022444
         69   max_iterations=50000;tabu_tenure=50;mode=0  3690.0     3690.0 0.044115
         81  max_iterations=100000;tabu_tenure=50;mode=0  3690.0     3690.0 0.087538
         45   max_iterations=10000;tabu_tenure=50;mode=0  3687.0     3687.0 0.009445
         83 max_iterations=100000;tabu_tenure=100;mode=0  3686.0     3686.0 0.093221

--- TabuSearch [1: short+long mem] ---
 config_idx                                      config  weight  cut_edges   time_s
         54  max_iterations=25000;tabu_tenure=15;mode=1  3691.0     3691.0 0.023204
         56  max_iterations=25000;tabu_tenure=25;mode=1  3691.0     3691.0 0.023881
         66  max_iterations=50000;tabu_tenure=15;mode=1  3691.0     3691.0 0.045663
         68  max_iterations=50000;tabu_tenure=25;mode=1  3691.0     3691.0 0.047166
         78 max_iterations=100000;tabu_tenure=15;mode=1  3691.0     3691.0 0.091038

--- VNS ---
 config_idx                       config  weight  cut_edges   time_s
         23  k_max=12;max_iterations=500  3680.0     3680.0 4.741416
         24 k_max=12;max_iterations=1000  3680.0     3680.0 9.399992
          1   k_max=2;max_iterations=100  3658.0     3658.0 0.156755
          2   k_max=2;max_iterations=250  3658.0     3658.0 0.387226
          3   k_max=2;max_iterations=500  3658.0     3658.0 0.767663

Summary statistics by method
                                weight             ...  time_s         
                                median       mean  ...     min      max
method                                             ...                 
GRASP                           3688.0  3685.8958  ...  0.0041   0.1957
GRASP+PR                        3690.0  3689.4833  ...  0.0062   0.2247
Genetic                         3479.5  3474.4753  ...  0.1326  23.8000
Genetic Memetic                 3691.0  3690.4259  ...  0.1754   4.1323
Island Genetic Memetic          3691.0  3690.9037  ...  0.0558   1.6063
LocalSearch [0: 1-flip]         3591.0  3591.0000  ...  0.0010   0.0010
LocalSearch [1: k-flip]         3636.5  3636.5000  ...  0.0155   0.3076
LocalSearch [2: Kernighan-Lin]  3658.0  3658.0000  ...  0.0038   0.0038
Simulated Annealing             3242.0  3378.0931  ...  0.0010   0.8399
TabuSearch [0: short-term mem]  3657.0  3664.8571  ...  0.0015   0.0932
TabuSearch [1: short+long mem]  3686.5  3683.6429  ...  0.0016   0.1042
VNS                             3658.0  3659.8333  ...  0.1568   9.4000

[12 rows x 12 columns]

============================================================
ALGORITHM RANKING (mean score of each algorithm's top 5 configs, 8 graphs, 0..1)
============================================================
                        method  algo_score  best_cfg_score  n_configs  top_mean_time_s  graphs_won
        Island Genetic Memetic      0.9999          1.0000        270           1.0276           8
               Genetic Memetic      0.9632          0.9644        162           3.2956           7
                      GRASP+PR      0.9627          0.9822        240           0.2529           7
TabuSearch [1: short+long mem]      0.9299          0.9616         42           0.0611           6
           Simulated Annealing      0.8418          0.8769        720           0.1758           6
                         GRASP      0.8057          0.8409         48           0.2294           4
TabuSearch [0: short-term mem]      0.7524          0.7946         42           0.0494           3
                           VNS      0.5522          0.5692         24           5.9465           1
                       Genetic      0.4126          0.4203        162           8.9258           1
       LocalSearch [1: k-flip]      0.1710          0.4335          2           0.5737           1
LocalSearch [2: Kernighan-Lin]      0.0958          0.4792          1           0.0034           1
       LocalSearch [0: 1-flip]      0.0579          0.2893          1           0.0010           0

============================================================
#1 Island Genetic Memetic  (algo score 0.9999, graphs won 8)
============================================================
 config_idx                                                                                     config  score  mean_rank  best_rank  graphs  mean_weight  mean_time_s
        211 population_size=160;generations=50;migration_interval=10;mutation_rate=-1.0;tournament_k=2 1.0000        1.0          1       8     3230.250       0.8320
        199  population_size=160;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2 1.0000        1.0          1       8     3230.250       0.8525
        181  population_size=160;generations=25;migration_interval=2;mutation_rate=-1.0;tournament_k=2 1.0000        1.0          1       8     3230.250       0.5334
        253  population_size=320;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2 1.0000        1.0          1       8     3230.250       1.8021
        237  population_size=320;generations=25;migration_interval=2;mutation_rate=0.01;tournament_k=2 0.9997        1.5          1       8     3230.125       1.1181

============================================================
#2 Genetic Memetic  (algo score 0.9632, graphs won 7)
============================================================
 config_idx                                                                                  config  score  mean_rank  best_rank  graphs  mean_weight  mean_time_s
        139  population_size=50;generations=50;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7 0.9644     62.000          1       8     3229.250       2.6878
        157 population_size=50;generations=100;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7 0.9644     62.000          1       8     3229.250       4.9168
        121  population_size=50;generations=25;mutation_rate=0.03;tournament_k=2;crossover_prob=0.7 0.9644     62.000          1       8     3229.250       1.5713
        144  population_size=50;generations=50;mutation_rate=0.03;tournament_k=5;crossover_prob=0.9 0.9614     67.125          1       8     3228.875       2.5369
        162 population_size=50;generations=100;mutation_rate=0.03;tournament_k=5;crossover_prob=0.9 0.9614     67.125          1       8     3228.875       4.7651

============================================================
#3 GRASP+PR  (algo score 0.9627, graphs won 7)
============================================================
 config_idx                                      config  score  mean_rank  best_rank  graphs  mean_weight  mean_time_s
        220 max_iterations=1000;alpha=0.3;elite_size=24 0.9822     31.500          1       8     3229.000       0.2619
        240 max_iterations=1000;alpha=1.0;elite_size=24 0.9638     63.000          1       8     3227.875       0.2795
        218 max_iterations=1000;alpha=0.3;elite_size=12 0.9595     70.375          1       8     3228.875       0.2316
        219 max_iterations=1000;alpha=0.3;elite_size=16 0.9595     70.375          1       8     3228.875       0.2393
        229 max_iterations=1000;alpha=0.7;elite_size=16 0.9486     89.125          1       8     3228.500       0.2521

============================================================
#4 TabuSearch [1: short+long mem]  (algo score 0.9299, graphs won 6)
============================================================
 config_idx                                      config  score  mean_rank  best_rank  graphs  mean_weight  mean_time_s
         80 max_iterations=100000;tabu_tenure=25;mode=1 0.9616      66.75          1       8     3228.500       0.0956
         68  max_iterations=50000;tabu_tenure=25;mode=1 0.9587      71.75          1       8     3228.375       0.0479
         56  max_iterations=25000;tabu_tenure=25;mode=1 0.9470      91.75          1       8     3228.125       0.0242
         78 max_iterations=100000;tabu_tenure=15;mode=1 0.8910     187.75          1       8     3225.875       0.0916
         66  max_iterations=50000;tabu_tenure=15;mode=1 0.8910     187.75          1       8     3225.875       0.0461

============================================================
#5 Simulated Annealing  (algo score 0.8418, graphs won 6)
============================================================
 config_idx                                                     config  score  mean_rank  best_rank  graphs  mean_weight  mean_time_s
        694  max_iterations=5000000;cooling_rate=0.999;initial_temp=25 0.8769    211.875          1       8     3226.625       0.1895
        702  max_iterations=5000000;cooling_rate=0.9995;initial_temp=5 0.8746    215.750          1       8     3226.875       0.1381
        692   max_iterations=5000000;cooling_rate=0.999;initial_temp=5 0.8338    285.750          1       8     3226.375       0.1051
        704 max_iterations=5000000;cooling_rate=0.9995;initial_temp=25 0.8223    305.375          1       8     3168.375       0.3087
        693  max_iterations=5000000;cooling_rate=0.999;initial_temp=10 0.8013    341.375          1       8     3226.875       0.1378

Saved plots and CSVs to: /home/h20/Documents/maxcut-solving-overwiev/results/parameterTesting/results
