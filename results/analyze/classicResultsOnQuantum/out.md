=== GLOBAL SUMMARY ===
                                                                                                            variant   r_mean    r_max  opt_trials_pct opt_graphs  avg_time_ms
                                                                              GRASP (max_iterations=1250;alpha=0.2) 1.000000 1.000000      100.000000      11/11     0.571264
                                                             GRASP+PR (max_iterations=1000;alpha=0.3;elite_size=24) 1.000000 1.000000      100.000000      11/11     0.792236
                                                             GRASP+PR (max_iterations=1250;alpha=0.3;elite_size=16) 1.000000 1.000000      100.000000      11/11     0.961855
                                                                              GRASP (max_iterations=1250;alpha=0.5) 1.000000 1.000000      100.000000      11/11     1.099936
                                                             GRASP+PR (max_iterations=1250;alpha=0.7;elite_size=16) 1.000000 1.000000      100.000000      11/11     1.182800
                                                                              GRASP (max_iterations=1250;alpha=0.9) 1.000000 1.000000      100.000000      11/11     1.208200
                                                             GRASP+PR (max_iterations=1250;alpha=1.0;elite_size=24) 1.000000 1.000000      100.000000      11/11     1.316327
                                                                               GRASP (max_iterations=500;alpha=0.5) 1.000000 1.000000      100.000000      11/11     1.672791
           Genetic Memetic (population_size=50;generations=25;mutation_rate=0.01;tournament_k=2;crossover_prob=0.7) 1.000000 1.000000      100.000000      11/11     2.594236
           Genetic Memetic (population_size=50;generations=25;mutation_rate=0.03;tournament_k=2;crossover_prob=0.9) 1.000000 1.000000      100.000000      11/11     3.127800
Island Genetic Memetic (population_size=160;generations=50;migration_interval=10;mutation_rate=-1.0;tournament_k=2) 1.000000 1.000000      100.000000      11/11     4.060400
           Genetic Memetic (population_size=50;generations=50;mutation_rate=0.01;tournament_k=5;crossover_prob=0.7) 1.000000 1.000000      100.000000      11/11     4.673436
 Island Genetic Memetic (population_size=160;generations=50;migration_interval=5;mutation_rate=0.05;tournament_k=2) 1.000000 1.000000      100.000000      11/11     5.165291
           Genetic Memetic (population_size=50;generations=50;mutation_rate=0.03;tournament_k=5;crossover_prob=0.9) 1.000000 1.000000      100.000000      11/11     5.732018
Island Genetic Memetic (population_size=320;generations=50;migration_interval=10;mutation_rate=0.05;tournament_k=2) 1.000000 1.000000      100.000000      11/11     7.859200
                                     Simulated Annealing (max_iterations=5000000;cooling_rate=0.999;initial_temp=5) 1.000000 1.000000      100.000000      11/11    11.159067
 Island Genetic Memetic (population_size=160;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2) 1.000000 1.000000      100.000000      11/11    12.131309
                                    Simulated Annealing (max_iterations=5000000;cooling_rate=0.999;initial_temp=25) 1.000000 1.000000      100.000000      11/11    12.386697
                                    Simulated Annealing (max_iterations=5000000;cooling_rate=0.9995;initial_temp=5) 1.000000 1.000000      100.000000      11/11    22.236061
                                                                                   VNS (k_max=8;max_iterations=700) 1.000000 1.000000      100.000000      11/11    22.503855
                                   Simulated Annealing (max_iterations=5000000;cooling_rate=0.9995;initial_temp=25) 1.000000 1.000000      100.000000      11/11    24.676297
                                                                                  VNS (k_max=12;max_iterations=700) 1.000000 1.000000      100.000000      11/11    37.415509
                Genetic (population_size=200;generations=1500;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9) 1.000000 1.000000      100.000000      11/11   210.481709
               Genetic (population_size=200;generations=1500;mutation_rate=0.005;tournament_k=2;crossover_prob=0.7) 0.997752 1.000000       90.909091      11/11   130.554909
                                                                                           LocalSearch (mode=1;k=3) 0.995066 0.998377       77.272727      10/11     0.097182
                                                          TabuSearch (max_iterations=1000000;tabu_tenure=15;mode=1) 0.994375 1.000000       80.909091      11/11    41.670945
                                                                                               LocalSearch (mode=2) 0.993602 1.000000       80.000000      11/11     0.032600
               Genetic (population_size=100;generations=1500;mutation_rate=0.005;tournament_k=3;crossover_prob=0.9) 0.993402 1.000000       78.181818      11/11    67.625218
                                                          TabuSearch (max_iterations=1000000;tabu_tenure=50;mode=0) 0.992426 1.000000       73.636364      11/11    53.657664
                                                          TabuSearch (max_iterations=1000000;tabu_tenure=25;mode=0) 0.990064 1.000000       69.090909      11/11    44.671782
                                                          TabuSearch (max_iterations=1000000;tabu_tenure=25;mode=1) 0.990064 1.000000       69.090909      11/11    47.552755
                                                                                           LocalSearch (mode=1;k=2) 0.980649 1.000000       58.181818      11/11     3.528000
                                                                                               LocalSearch (mode=0) 0.956273 0.995960       24.727273      10/11     0.027822

=== LATEX SUMMARY TABLE ===
\begin{table}[ht]
\centering
\caption{Metody klasyczne na 11 instancjach z eksperymentów kwantowych: średni współczynnik aproksymacji $\bar{r}$, odsetek prób osiągających $\mathrm{OPT}$, liczba instancji z osiągniętym $\mathrm{OPT}$ oraz średni czas pojedynczego uruchomienia.}
\label{tab:classic-on-quantum}
\small
\begin{tabular}{lrrrrr}
\toprule
\textbf{Metoda} & $\bar{r}$ & $r_{\max}$ & $\mathrm{OPT}_{\text{próby}}$ [\%] & $\mathrm{OPT}_{\text{grafy}}$ & \textbf{Czas [ms]} \\
\midrule
\texttt{GRASP (max_iterations=1250;alpha=0.2)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $0{,}571$ \\
\texttt{GRASP+PR (max_iterations=1000;alpha=0.3;elite_size=24)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $0{,}792$ \\
\texttt{GRASP+PR (max_iterations=1250;alpha=0.3;elite_size=16)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $0{,}962$ \\
\texttt{GRASP (max_iterations=1250;alpha=0.5)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $1{,}100$ \\
\texttt{GRASP+PR (max_iterations=1250;alpha=0.7;elite_size=16)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $1{,}183$ \\
\texttt{GRASP (max_iterations=1250;alpha=0.9)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $1{,}208$ \\
\texttt{GRASP+PR (max_iterations=1250;alpha=1.0;elite_size=24)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $1{,}316$ \\
\texttt{GRASP (max_iterations=500;alpha=0.5)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $1{,}673$ \\
\texttt{Genetic Memetic (population_size=50;generations=25;mutation_rate=0.01;tournament_k=2;crossover_prob=0.7)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $2{,}594$ \\
\texttt{Genetic Memetic (population_size=50;generations=25;mutation_rate=0.03;tournament_k=2;crossover_prob=0.9)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $3{,}128$ \\
\texttt{Island Genetic Memetic (population_size=160;generations=50;migration_interval=10;mutation_rate=-1.0;tournament_k=2)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $4{,}060$ \\
\texttt{Genetic Memetic (population_size=50;generations=50;mutation_rate=0.01;tournament_k=5;crossover_prob=0.7)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $4{,}673$ \\
\texttt{Island Genetic Memetic (population_size=160;generations=50;migration_interval=5;mutation_rate=0.05;tournament_k=2)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $5{,}165$ \\
\texttt{Genetic Memetic (population_size=50;generations=50;mutation_rate=0.03;tournament_k=5;crossover_prob=0.9)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $5{,}732$ \\
\texttt{Island Genetic Memetic (population_size=320;generations=50;migration_interval=10;mutation_rate=0.05;tournament_k=2)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $7{,}859$ \\
\texttt{Simulated Annealing (max_iterations=5000000;cooling_rate=0.999;initial_temp=5)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $11{,}159$ \\
\texttt{Island Genetic Memetic (population_size=160;generations=50;migration_interval=2;mutation_rate=-1.0;tournament_k=2)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $12{,}131$ \\
\texttt{Simulated Annealing (max_iterations=5000000;cooling_rate=0.999;initial_temp=25)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $12{,}387$ \\
\texttt{Simulated Annealing (max_iterations=5000000;cooling_rate=0.9995;initial_temp=5)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $22{,}236$ \\
\texttt{VNS (k_max=8;max_iterations=700)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $22{,}504$ \\
\texttt{Simulated Annealing (max_iterations=5000000;cooling_rate=0.9995;initial_temp=25)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $24{,}676$ \\
\texttt{VNS (k_max=12;max_iterations=700)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $37{,}416$ \\
\texttt{Genetic (population_size=200;generations=1500;mutation_rate=-1.0;tournament_k=2;crossover_prob=0.9)} & $1{,}000$ & $1{,}000$ & $100{,}0\,\%$ & 11/11 & $210{,}482$ \\
\texttt{Genetic (population_size=200;generations=1500;mutation_rate=0.005;tournament_k=2;crossover_prob=0.7)} & $0{,}998$ & $1{,}000$ & $90{,}9\,\%$ & 11/11 & $130{,}555$ \\
\texttt{LocalSearch (mode=1;k=3)} & $0{,}995$ & $0{,}998$ & $77{,}3\,\%$ & 10/11 & $0{,}097$ \\
\texttt{TabuSearch (max_iterations=1000000;tabu_tenure=15;mode=1)} & $0{,}994$ & $1{,}000$ & $80{,}9\,\%$ & 11/11 & $41{,}671$ \\
\texttt{LocalSearch (mode=2)} & $0{,}994$ & $1{,}000$ & $80{,}0\,\%$ & 11/11 & $0{,}033$ \\
\texttt{Genetic (population_size=100;generations=1500;mutation_rate=0.005;tournament_k=3;crossover_prob=0.9)} & $0{,}993$ & $1{,}000$ & $78{,}2\,\%$ & 11/11 & $67{,}625$ \\
\texttt{TabuSearch (max_iterations=1000000;tabu_tenure=50;mode=0)} & $0{,}992$ & $1{,}000$ & $73{,}6\,\%$ & 11/11 & $53{,}658$ \\
\texttt{TabuSearch (max_iterations=1000000;tabu_tenure=25;mode=0)} & $0{,}990$ & $1{,}000$ & $69{,}1\,\%$ & 11/11 & $44{,}672$ \\
\texttt{TabuSearch (max_iterations=1000000;tabu_tenure=25;mode=1)} & $0{,}990$ & $1{,}000$ & $69{,}1\,\%$ & 11/11 & $47{,}553$ \\
\texttt{LocalSearch (mode=1;k=2)} & $0{,}981$ & $1{,}000$ & $58{,}2\,\%$ & 11/11 & $3{,}528$ \\
\texttt{LocalSearch (mode=0)} & $0{,}956$ & $0{,}996$ & $24{,}7\,\%$ & 10/11 & $0{,}028$ \\
\bottomrule
\end{tabular}
\end{table}

=== PER-GRAPH BREAKDOWN (GRASP (max_iterations=1250;alpha=0.2)) ===
graph_clean  E  OPT  c_mean  c_max  avg_time_ms
   N20E40_1 40   31    31.0   31.0       0.4662
   N20E40_2 40   34    34.0   34.0       0.3967
   N20E50_1 50   37    37.0   37.0       0.3132
   N20E50_2 50   37    37.0   37.0       0.8468
   N20E50_3 50   39    39.0   39.0       0.3346
   N20E60_1 60   44    44.0   44.0       0.8519
   N20E60_2 60   44    44.0   44.0       0.4922
   N20E60_3 60   45    45.0   45.0       0.8812
   N20E60_4 60   47    47.0   47.0       0.6780
   N20E80_1 80   56    56.0   56.0       0.5016
   N20E80_2 80   56    56.0   56.0       0.5215
