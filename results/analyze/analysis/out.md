Ignoring 11 graph(s) not matching N<n>_<TYPE>_D<d>_E<e>_<i> (e.g. ['n20e80_1', 'n20e80_2', 'n20e60_2'])
Size classes   : small: N in [50, 100]; medium: N in [500]; large: N in [1000]
Density classes: sparse: D in [0.01, 0.02, 0.025, 0.05]; medium: D in [0.1, 0.25]; dense: D in [0.5, 0.75]
Bounds files:
  MIP_NOT_VERIFIED/bounds.csv: 196 rows, 0 with opt=1
  MIP_VERIFIED/bounds.csv: 62 rows, 20 with opt=1
  [!] 42 graph(s) in a verified folder but opt=0 (treated as NOT proven optimal)

167152 runs | 248 graphs | 19 methods (12 cold, 7 warm)
[!] 228 graph(s) not proven optimal -> reference = best known (max of MIP low and best weight seen)

=== Graph inventory: number of graphs by type / density (rows) and N (columns) ===
N                         50    100   500   1000
gtype            density                        
barabasi_albert  0.010       0     0     0     4
                 0.020       0     0     4     0
                 0.025       0     0     0     4
                 0.050       0     0     4     0
                 0.100       0     4     4     0
                 0.250       4     4     0     0
                 0.500       4     4     0     0
binomial         0.010       0     0     0     4
                 0.020       0     0     4     0
                 0.025       0     0     0     4
                 0.050       0     0     4     0
                 0.100       4     4     4     0
                 0.250       4     4     0     0
                 0.500       4     4     0     0
                 0.750       4     4     0     0
stochastic_block 0.010       0     0     0     4
                 0.020       0     0     4     0
                 0.025       0     0     0     4
                 0.050       0     0     4     0
                 0.100       4     4     4     0
                 0.250       4     4     0     0
                 0.500       4     4     0     0
                 0.750       4     4     0     0
uniform          0.010       0     0     0     4
                 0.020       0     0     4     0
                 0.025       0     0     0     4
                 0.050       0     0     4     0
                 0.100       4     4     4     0
                 0.250       4     4     0     0
                 0.500       4     4     0     0
                 0.750       4     4     0     0
watts_strogatz   0.010       0     0     0     4
                 0.020       0     0     4     0
                 0.025       0     0     0     4
                 0.050       0     0     4     0
                 0.100       4     4     4     0
                 0.250       4     4     0     0
                 0.500       4     4     0     0
                 0.750       4     4     0     0

=== Bound tightness by graph type (MIP/GW): how many proven optimal, mean gap between low and up ===
                  graphs  optimal  mean_bound_gap_pct  max_bound_gap_pct
gtype                                                                   
barabasi_albert       40        4               4.724              9.993
binomial              52        4               4.706             10.485
stochastic_block      52        4               4.346             10.318
uniform               52        4               4.777             10.605
watts_strogatz        52        4               3.018              5.646

=== Bound tightness by N ===
      graphs  optimal  mean_bound_gap_pct
N                                        
50        72       14               2.244
100       76        6               2.798
500       60        0               6.246
1000      40        0               7.901

####################################################################################################
# COLD  (12 methods, 248 graphs)
####################################################################################################

=== [cold] OVERALL (sorted by mean gap) ===
                            graphs  mean_gap  median_gap  p90_gap  worst_gap  best_cfg_gap  best_run_gap  mean_gap_ub  hit_rate  cv_pct  mean_rank  wins  mean_time  median_time  mean_total_time
method                                                                                                                                                                                           
Island Genetic Memetic         248     0.011       0.000    0.035      0.166         0.005         0.001        3.147     0.853   0.007      1.008   246      0.928        0.125            0.928
Genetic Memetic                248     0.033       0.000    0.109      0.335         0.022         0.003        3.168     0.741   0.023      1.573   152      1.566        0.197            1.566
GRASP+PR                       248     0.053       0.000    0.189      0.504         0.044         0.024        3.187     0.725   0.017      1.593   157      0.242        0.031            0.242
GRASP                          248     0.117       0.000    0.391      0.886         0.101         0.052        3.247     0.635   0.030      2.407   150      0.197        0.027            0.197
TabuSearch                     248     0.327       0.135    0.928      1.672         0.050         0.003        3.450     0.606   0.190      5.431    27      0.065        0.053            0.065
VNS                            248     0.408       0.109    1.223      1.977         0.380         0.207        3.525     0.497   0.154      4.581    91      4.782        0.817            4.782
Simulated Annealing            248     0.419       0.042    1.217      3.529         0.054         0.005        3.535     0.606   0.073      4.319    81      0.143        0.117            0.143
LocalSearch                    248     2.174       2.054    3.636      6.124         0.966         0.284        5.232     0.071   0.794      8.988     0      0.448        0.006            0.448
Genetic                        248     2.238       1.549    5.302      7.709         1.369         0.838        5.279     0.133   0.600      8.565     2      6.328        2.916            6.328
Randomized Greedy Vertices     248     3.144       2.154    7.298      8.538         3.144         2.751        6.147     0.092   0.254      9.169     5      0.866        0.523            0.866
Randomized Greedy Edges        248     9.609       9.080   16.285     18.370         9.609         8.772       12.385     0.000   0.511     10.960     0      0.517        0.284            0.517
Randomized 0.5                 248    14.555      13.885   26.092     28.377        14.555        13.621       17.143     0.000   0.609     12.000     0      0.379        0.226            0.379

=== [cold] mean gap to reference (%) by graph type ===
gtype                       barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                          
Island Genetic Memetic                0.014     0.015             0.011    0.010           0.004
Genetic Memetic                       0.043     0.043             0.031    0.029           0.019
GRASP+PR                              0.075     0.054             0.058    0.047           0.035
GRASP                                 0.156     0.120             0.131    0.110           0.075
TabuSearch                            0.369     0.309             0.295    0.310           0.360
VNS                                   0.600     0.419             0.423    0.430           0.211
Simulated Annealing                   0.510     0.392             0.401    0.388           0.428
LocalSearch                           2.068     2.224             2.125    2.221           2.207
Genetic                               2.482     2.329             2.215    2.319           1.902
Randomized Greedy Vertices            3.313     3.037             3.024    3.044           3.339
Randomized Greedy Edges              11.213     9.655             8.986    9.687           8.876
Randomized 0.5                       17.414    14.907            13.727   15.092          12.295

=== [cold] mean gap to reference (%) by size class (N) ===
size_class                  small  medium  large
method                                          
Island Genetic Memetic      0.000   0.006  0.058
Genetic Memetic             0.001   0.042  0.136
GRASP+PR                    0.000   0.033  0.278
GRASP                       0.000   0.136  0.518
TabuSearch                  0.204   0.236  0.917
VNS                         0.049   0.767  1.197
Simulated Annealing         0.029   0.108  2.330
LocalSearch                 1.894   2.372  2.910
Genetic                     0.979   2.833  6.006
Randomized Greedy Vertices  1.138   5.467  7.080
Randomized Greedy Edges     6.229  13.666 16.031
Randomized 0.5             10.637  18.753 22.754

=== [cold] mean gap to reference (%) by density class ===
dens_class                  sparse  medium  dense
method                                           
Island Genetic Memetic       0.033   0.000  0.000
Genetic Memetic              0.095   0.005  0.000
GRASP+PR                     0.161   0.002  0.000
GRASP                        0.348   0.011  0.000
TabuSearch                   0.621   0.253  0.098
VNS                          1.050   0.157  0.029
Simulated Annealing          1.229   0.051  0.011
LocalSearch                  2.860   2.444  1.051
Genetic                      4.635   1.512  0.543
Randomized Greedy Vertices   6.624   2.058  0.723
Randomized Greedy Edges     15.382   7.976  5.374
Randomized 0.5              22.036  13.953  7.046

=== [cold] mean gap to reference (%) by N ===
N                            50     100    500    1000
method                                                
Island Genetic Memetic      0.000  0.000  0.006  0.058
Genetic Memetic             0.000  0.001  0.042  0.136
GRASP+PR                    0.000  0.000  0.033  0.278
GRASP                       0.000  0.000  0.136  0.518
TabuSearch                  0.416  0.004  0.236  0.917
VNS                         0.001  0.093  0.767  1.197
Simulated Annealing         0.011  0.046  0.108  2.330
LocalSearch                 2.125  1.676  2.372  2.910
Genetic                     0.948  1.008  2.833  6.006
Randomized Greedy Vertices  0.476  1.765  5.467  7.080
Randomized Greedy Edges     4.726  7.653 13.666 16.031
Randomized 0.5             10.034 11.209 18.753 22.754

=== [cold] mean gap to reference (%) by density ===
density                     0.010  0.020  0.025  0.050  0.100  0.250  0.500  0.750
method                                                                            
Island Genetic Memetic      0.089  0.010  0.026  0.006  0.000  0.000  0.000  0.000
Genetic Memetic             0.202  0.068  0.071  0.038  0.008  0.001  0.000  0.000
GRASP+PR                    0.398  0.069  0.159  0.019  0.004  0.000  0.000  0.000
GRASP                       0.709  0.251  0.328  0.104  0.019  0.000  0.000  0.000
TabuSearch                  1.391  0.548  0.443  0.102  0.263  0.239  0.108  0.087
VNS                         1.411  1.069  0.982  0.737  0.233  0.050  0.032  0.025
Simulated Annealing         3.411  0.149  1.249  0.109  0.074  0.019  0.012  0.010
LocalSearch                 3.576  3.500  2.244  2.120  2.688  2.102  1.124  0.960
Genetic                     6.940  3.887  5.071  2.641  1.847  1.043  0.553  0.532
Randomized Greedy Vertices  8.043  7.055  6.118  5.282  2.605  1.293  0.775  0.658
Randomized Greedy Edges    16.990 15.588 15.072 13.877  8.568  7.147  6.420  4.067
Randomized 0.5             26.297 24.732 19.211 17.903 15.621 11.617  8.774  4.886

=== [cold] fraction of runs reaching the reference by graph type ===
gtype                       barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                          
Island Genetic Memetic                0.832     0.818             0.849    0.853           0.908
Genetic Memetic                       0.701     0.708             0.737    0.759           0.793
GRASP+PR                              0.664     0.704             0.703    0.763           0.778
GRASP                                 0.549     0.627             0.625    0.642           0.712
TabuSearch                            0.552     0.599             0.615    0.616           0.633
VNS                                   0.430     0.494             0.475    0.485           0.587
Simulated Annealing                   0.535     0.598             0.568    0.632           0.679
LocalSearch                           0.123     0.062             0.052    0.049           0.083
Genetic                               0.182     0.142             0.095    0.105           0.151
Randomized Greedy Vertices            0.113     0.104             0.073    0.129           0.046
Randomized Greedy Edges               0.000     0.000             0.000    0.000           0.000
Randomized 0.5                        0.000     0.000             0.000    0.000           0.000

=== [cold] mean rank by graph type ===
gtype                       barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                          
Island Genetic Memetic                1.000     1.038             1.000    1.000           1.000
Genetic Memetic                       1.750     1.635             1.635    1.519           1.365
GRASP+PR                              1.775     1.519             1.635    1.596           1.481
GRASP                                 2.675     2.462             2.462    2.404           2.096
TabuSearch                            5.300     5.346             5.365    5.135           5.981
VNS                                   4.875     4.500             4.827    4.596           4.173
Simulated Annealing                   4.275     4.615             4.385    4.231           4.077
LocalSearch                           8.850     9.000             9.038    9.038           8.981
Genetic                               8.325     8.635             8.577    8.692           8.538
Randomized Greedy Vertices            8.800     9.115             9.231    9.154           9.462
Randomized Greedy Edges              11.000    10.981            10.962   10.942          10.923
Randomized 0.5                       12.000    12.000            12.000   12.000          12.000

=== [cold] graphs won by graph type ===
gtype                       barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                          
Island Genetic Memetic                   40        50                52       52              52
Genetic Memetic                          20        32                30       33              37
GRASP+PR                                 21        34                32       32              38
GRASP                                    20        32                32       32              34
TabuSearch                                5         5                 4       10               3
VNS                                      13        20                17       19              22
Simulated Annealing                      13        14                16       18              20
LocalSearch                               0         0                 0        0               0
Genetic                                   2         0                 0        0               0
Randomized Greedy Vertices                3         1                 1        0               0
Randomized Greedy Edges                   0         0                 0        0               0
Randomized 0.5                            0         0                 0        0               0

=== [cold] mean gap to upper bound (%) by graph type ===
gtype                       barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                          
Island Genetic Memetic                3.328     3.454             3.133    3.503           2.357
Genetic Memetic                       3.356     3.481             3.153    3.521           2.371
GRASP+PR                              3.386     3.490             3.177    3.539           2.387
GRASP                                 3.462     3.553             3.247    3.598           2.426
TabuSearch                            3.666     3.735             3.406    3.790           2.704
VNS                                   3.885     3.836             3.526    3.902           2.558
Simulated Annealing                   3.797     3.809             3.502    3.859           2.767
LocalSearch                           5.298     5.577             5.170    5.626           4.506
Genetic                               5.684     5.661             5.239    5.703           4.202
Randomized Greedy Vertices            6.477     6.332             6.014    6.392           5.598
Randomized Greedy Edges              14.112    12.690            11.752   12.770          10.997
Randomized 0.5                       20.083    17.728            16.302   17.951          14.330

=== [cold] mean time per run (s, excl. GW prep) by graph type ===
gtype                       barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                          
Island Genetic Memetic                1.135     0.946             0.910    0.931           0.768
Genetic Memetic                       1.943     1.577             1.536    1.562           1.301
GRASP+PR                              0.292     0.245             0.239    0.245           0.201
GRASP                                 0.237     0.199             0.194    0.199           0.166
TabuSearch                            0.071     0.065             0.065    0.065           0.060
VNS                                   5.984     4.749             4.680    4.742           4.035
Simulated Annealing                   0.150     0.140             0.142    0.140           0.142
LocalSearch                           0.413     0.377             0.511    0.461           0.468
Genetic                               7.545     6.401             6.263    6.380           5.334
Randomized Greedy Vertices            1.008     0.863             0.839    0.860           0.793
Randomized Greedy Edges               0.603     0.517             0.497    0.516           0.473
Randomized 0.5                        0.447     0.380             0.366    0.378           0.340

[cold] Friedman test on mean gap (248 graphs x 12 methods): chi2=2477.65, p=0
  plots -> analysis/cold/

####################################################################################################
# WARM  (7 methods, 248 graphs)
####################################################################################################

=== [warm] OVERALL (sorted by mean gap) ===
                             graphs  mean_gap  median_gap  p90_gap  worst_gap  best_cfg_gap  best_run_gap  mean_gap_ub  hit_rate  cv_pct  mean_rank  wins  mean_time  median_time  mean_total_time
method                                                                                                                                                                                            
Warm Island Genetic Memetic     248     0.016       0.000    0.053      0.228         0.008         0.002        3.152     0.825   0.011      1.008   246      0.873        0.125            3.001
Warm Genetic Memetic            248     0.032       0.000    0.106      0.280         0.022         0.004        3.167     0.733   0.020      1.415   153      1.555        0.195            3.682
Warm TabuSearch                 248     0.103       0.036    0.274      0.642         0.033         0.002        3.235     0.665   0.072      3.431    51      0.065        0.053            2.192
Warm VNS                        248     0.163       0.044    0.477      0.813         0.155         0.077        3.292     0.534   0.073      3.065   104      4.768        0.819            6.896
Warm Simulated Annealing        248     0.180       0.039    0.771      1.236         0.053         0.006        3.307     0.610   0.063      3.262    80      0.143        0.117            2.270
Warm LocalSearch                248     0.452       0.367    0.992      1.441         0.286         0.108        3.570     0.283   0.178      6.367     7      0.235        0.007            2.362
Warm Genetic                    248     0.631       0.247    1.935      2.718         0.338         0.213        3.738     0.363   0.126      5.294    55      5.824        2.811            7.951

=== [warm] mean gap to reference (%) by graph type ===
gtype                        barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                           
Warm Island Genetic Memetic            0.022     0.018             0.017    0.013           0.010
Warm Genetic Memetic                   0.043     0.039             0.033    0.028           0.018
Warm TabuSearch                        0.129     0.098             0.096    0.100           0.095
Warm VNS                               0.215     0.194             0.172    0.164           0.084
Warm Simulated Annealing               0.250     0.183             0.187    0.174           0.121
Warm LocalSearch                       0.523     0.477             0.470    0.480           0.329
Warm Genetic                           0.817     0.683             0.654    0.669           0.378

=== [warm] mean gap to reference (%) by size class (N) ===
size_class                   small  medium  large
method                                           
Warm Island Genetic Memetic  0.000   0.011  0.082
Warm Genetic Memetic         0.000   0.040  0.137
Warm TabuSearch              0.029   0.111  0.362
Warm VNS                     0.027   0.292  0.475
Warm Simulated Annealing     0.025   0.110  0.857
Warm LocalSearch             0.232   0.689  0.913
Warm Genetic                 0.130   0.960  1.993

=== [warm] mean gap to reference (%) by density class ===
dens_class                   sparse  medium  dense
method                                            
Warm Island Genetic Memetic   0.048   0.001  0.000
Warm Genetic Memetic          0.093   0.005  0.000
Warm TabuSearch               0.255   0.039  0.018
Warm VNS                      0.405   0.074  0.014
Warm Simulated Annealing      0.494   0.046  0.009
Warm LocalSearch              0.855   0.352  0.139
Warm Genetic                  1.541   0.289  0.077

=== [warm] mean gap to reference (%) by N ===
N                            50    100   500   1000
method                                             
Warm Island Genetic Memetic 0.000 0.000 0.011 0.082
Warm Genetic Memetic        0.000 0.000 0.040 0.137
Warm TabuSearch             0.056 0.004 0.111 0.362
Warm VNS                    0.000 0.053 0.292 0.475
Warm Simulated Annealing    0.008 0.041 0.110 0.857
Warm LocalSearch            0.157 0.303 0.689 0.913
Warm Genetic                0.069 0.189 0.960 1.993

=== [warm] mean gap to reference (%) by density ===
density                      0.010  0.020  0.025  0.050  0.100  0.250  0.500  0.750
method                                                                             
Warm Island Genetic Memetic  0.126  0.022  0.038  0.008  0.001  0.000  0.000  0.000
Warm Genetic Memetic         0.195  0.065  0.078  0.033  0.008  0.000  0.000  0.000
Warm TabuSearch              0.517  0.226  0.208  0.070  0.045  0.030  0.021  0.015
Warm VNS                     0.549  0.378  0.401  0.291  0.111  0.022  0.018  0.010
Warm Simulated Annealing     1.013  0.156  0.702  0.103  0.065  0.019  0.010  0.009
Warm LocalSearch             1.073  0.928  0.753  0.667  0.424  0.251  0.149  0.127
Warm Genetic                 2.229  1.218  1.757  0.959  0.394  0.141  0.084  0.070

=== [warm] fraction of runs reaching the reference by graph type ===
gtype                        barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                           
Warm Island Genetic Memetic            0.804     0.816             0.810    0.835           0.854
Warm Genetic Memetic                   0.679     0.725             0.723    0.743           0.783
Warm TabuSearch                        0.604     0.660             0.681    0.682           0.687
Warm VNS                               0.475     0.517             0.488    0.567           0.610
Warm Simulated Annealing               0.541     0.605             0.571    0.641           0.676
Warm LocalSearch                       0.272     0.304             0.252    0.299           0.286
Warm Genetic                           0.322     0.368             0.345    0.382           0.390

=== [warm] mean rank by graph type ===
gtype                        barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                           
Warm Island Genetic Memetic            1.000     1.000             1.019    1.000           1.019
Warm Genetic Memetic                   1.475     1.404             1.442    1.481           1.288
Warm TabuSearch                        2.850     3.308             3.615    3.462           3.788
Warm VNS                               3.125     3.173             3.269    2.981           2.788
Warm Simulated Annealing               3.400     3.115             3.462    3.250           3.115
Warm LocalSearch                       5.750     6.462             6.596    6.481           6.404
Warm Genetic                           5.650     5.115             5.231    5.327           5.231

=== [warm] graphs won by graph type ===
gtype                        barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                           
Warm Island Genetic Memetic               40        52                51       52              51
Warm Genetic Memetic                      21        33                32       30              37
Warm TabuSearch                           13        12                 7       11               8
Warm VNS                                  16        21                19       23              25
Warm Simulated Annealing                  12        18                13       17              20
Warm LocalSearch                           4         1                 0        1               1
Warm Genetic                               7        13                12       11              12

=== [warm] mean gap to upper bound (%) by graph type ===
gtype                        barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                           
Warm Island Genetic Memetic            3.336     3.457             3.139    3.506           2.363
Warm Genetic Memetic                   3.356     3.476             3.155    3.520           2.371
Warm TabuSearch                        3.437     3.533             3.215    3.589           2.445
Warm VNS                               3.519     3.624             3.287    3.650           2.434
Warm Simulated Annealing               3.552     3.612             3.300    3.659           2.470
Warm LocalSearch                       3.815     3.895             3.573    3.952           2.672
Warm Genetic                           4.093     4.087             3.745    4.129           2.719

=== [warm] mean time per run (s, excl. GW prep) by graph type ===
gtype                        barabasi_albert  binomial  stochastic_block  uniform  watts_strogatz
method                                                                                           
Warm Island Genetic Memetic            1.067     0.894             0.856    0.867           0.728
Warm Genetic Memetic                   1.924     1.573             1.524    1.550           1.289
Warm TabuSearch                        0.071     0.065             0.065    0.065           0.060
Warm VNS                               5.965     4.741             4.669    4.733           4.009
Warm Simulated Annealing               0.150     0.140             0.142    0.140           0.142
Warm LocalSearch                       0.213     0.303             0.223    0.256           0.175
Warm Genetic                           7.042     5.977             5.848    5.962           4.570

[warm] Friedman test on mean gap (248 graphs x 7 methods): chi2=1023.99, p=5.79e-218
  plots -> analysis/warm/

=== Warm vs cold, all graphs (gain_pp > 0 => warm better) ===
              base_method group  graphs  warm_better_frac  mean_gain_pp  mean_gap_cold  mean_gap_warm  mean_extra_time_s  hit_cold  hit_warm
0                 Genetic   ALL     248             0.992         1.607          2.238          0.631              1.623     0.133     0.363
1         Genetic Memetic   ALL     248             0.185         0.001          0.033          0.032              2.116     0.741     0.733
2  Island Genetic Memetic   ALL     248             0.060        -0.005          0.011          0.016              2.073     0.853     0.825
3             LocalSearch   ALL     248             1.000         1.721          2.174          0.452              1.915     0.071     0.283
4     Simulated Annealing   ALL     248             0.452         0.240          0.419          0.180              2.128     0.606     0.610
5              TabuSearch   ALL     248             0.766         0.224          0.327          0.103              2.127     0.606     0.665
6                     VNS   ALL     248             0.569         0.244          0.408          0.163              2.113     0.497     0.534

=== Warm vs cold by graph type ===
               base_method             group  graphs  warm_better_frac  mean_gain_pp  mean_gap_cold  mean_gap_warm  mean_extra_time_s  hit_cold  hit_warm
7                  Genetic   barabasi_albert      40             0.950         1.665          2.482          0.817              2.159     0.182     0.322
8                  Genetic          binomial      52             1.000         1.647          2.329          0.683              1.601     0.142     0.368
9                  Genetic  stochastic_block      52             1.000         1.562          2.215          0.654              1.606     0.095     0.345
10                 Genetic           uniform      52             1.000         1.650          2.319          0.669              1.606     0.105     0.382
11                 Genetic    watts_strogatz      52             1.000         1.524          1.902          0.378              1.266     0.151     0.390
12         Genetic Memetic   barabasi_albert      40             0.200         0.000          0.043          0.043              2.643     0.701     0.679
13         Genetic Memetic          binomial      52             0.231         0.004          0.043          0.039              2.020     0.708     0.725
14         Genetic Memetic  stochastic_block      52             0.212        -0.002          0.031          0.033              2.010     0.737     0.723
15         Genetic Memetic           uniform      52             0.173         0.001          0.029          0.028              2.012     0.759     0.743
16         Genetic Memetic    watts_strogatz      52             0.115         0.000          0.019          0.018              2.018     0.793     0.783
17  Island Genetic Memetic   barabasi_albert      40             0.075        -0.008          0.014          0.022              2.593     0.832     0.804
18  Island Genetic Memetic          binomial      52             0.096        -0.003          0.015          0.018              1.972     0.818     0.816
19  Island Genetic Memetic  stochastic_block      52             0.038        -0.006          0.011          0.017              1.967     0.849     0.810
20  Island Genetic Memetic           uniform      52             0.077        -0.003          0.010          0.013              1.960     0.853     0.835
21  Island Genetic Memetic    watts_strogatz      52             0.019        -0.006          0.004          0.010              1.990     0.908     0.854
22             LocalSearch   barabasi_albert      40             1.000         1.545          2.068          0.523              2.461     0.123     0.272
23             LocalSearch          binomial      52             1.000         1.747          2.224          0.477              1.950     0.062     0.304
24             LocalSearch  stochastic_block      52             1.000         1.655          2.125          0.470              1.733     0.052     0.252
25             LocalSearch           uniform      52             1.000         1.741          2.221          0.480              1.819     0.049     0.299
26             LocalSearch    watts_strogatz      52             1.000         1.878          2.207          0.329              1.737     0.083     0.286
27     Simulated Annealing   barabasi_albert      40             0.500         0.260          0.510          0.250              2.661     0.535     0.541
28     Simulated Annealing          binomial      52             0.519         0.209          0.392          0.183              2.024     0.598     0.605
29     Simulated Annealing  stochastic_block      52             0.365         0.214          0.401          0.187              2.021     0.568     0.571
30     Simulated Annealing           uniform      52             0.481         0.213          0.388          0.174              2.024     0.632     0.641
31     Simulated Annealing    watts_strogatz      52             0.404         0.307          0.428          0.121              2.030     0.679     0.676
32              TabuSearch   barabasi_albert      40             0.800         0.240          0.369          0.129              2.661     0.552     0.604
33              TabuSearch          binomial      52             0.731         0.211          0.309          0.098              2.024     0.599     0.660
34              TabuSearch  stochastic_block      52             0.769         0.199          0.295          0.096              2.021     0.615     0.681
35              TabuSearch           uniform      52             0.692         0.210          0.310          0.100              2.024     0.616     0.682
36              TabuSearch    watts_strogatz      52             0.846         0.265          0.360          0.095              2.030     0.633     0.687
37                     VNS   barabasi_albert      40             0.675         0.385          0.600          0.215              2.643     0.430     0.475
38                     VNS          binomial      52             0.519         0.225          0.419          0.194              2.016     0.494     0.517
39                     VNS  stochastic_block      52             0.558         0.251          0.423          0.172              2.010     0.475     0.488
40                     VNS           uniform      52             0.615         0.266          0.430          0.164              2.015     0.485     0.567
41                     VNS    watts_strogatz      52             0.500         0.127          0.211          0.084              2.004     0.587     0.610
  plots -> analysis/warm_vs_cold/

Everything written to analysis/
