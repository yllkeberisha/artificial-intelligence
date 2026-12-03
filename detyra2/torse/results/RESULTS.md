# Rezultatet (score = -hypervolume, ref (n,n); më negativ = më mirë)


## easy (small-graph), n=1357, m=2280, maksimumi teorik -1,841,449

| Algoritmi | Score i vet | Score kumulativ | Kohë (s) |
|---|---:|---:|---:|
| Random initial | -1,693,908 |  |  |
| [0] Greedy min-degree initial | -1,813,181 | -1,813,181 | 0.1 |
| [1] Hill Climbing | -1,813,673 | -1,813,673 | 60.0 |
| [2] Simulated Annealing | -1,814,860 | -1,814,860 | 60.0 |
| [3] GRASP | -1,813,394 | -1,814,860 | 60.0 |
| [4] VNS | -1,816,818 | -1,816,818 | 60.0 |
| [5] Combination HC+SA+GRASP+VNS | -1,816,818 | -1,816,818 | 0 |
| [6] Evolutionary Algorithm | -1,817,776 | -1,817,776 | 60.1 |
| [7] Neuro-evolution | -1,816,053 | -1,818,799 | 90.5 |
| [9] Iterated Targeted Local Search | -1,821,669 | -1,821,669 | 900.0 |

**FINAL: -1,821,669**


## medium (medium-graph), n=1399, m=13799, maksimumi teorik -1,957,201

| Algoritmi | Score i vet | Score kumulativ | Kohë (s) |
|---|---:|---:|---:|
| Random initial | 0 |  |  |
| [0] Greedy min-degree initial | -1,602,987 | -1,602,987 | 0.6 |
| [1] Hill Climbing | -1,603,415 | -1,603,415 | 90.0 |
| [2] Simulated Annealing | -1,603,447 | -1,603,462 | 90.0 |
| [3] GRASP | -1,608,786 | -1,609,109 | 90.0 |
| [4] VNS | -1,609,036 | -1,609,161 | 90.0 |
| [5] Combination HC+SA+GRASP+VNS | -1,609,161 | -1,609,161 | 0 |
| [6] Evolutionary Algorithm | -1,611,369 | -1,611,447 | 90.9 |
| [7] Neuro-evolution | -1,618,927 | -1,619,377 | 120.8 |
| [9] Iterated Targeted Local Search | -1,622,806 | -1,622,806 | 1200.0 |

**FINAL: -1,622,806**


## hard (large-graph), n=2426, m=253895, maksimumi teorik -5,885,476

| Algoritmi | Score i vet | Score kumulativ | Kohë (s) |
|---|---:|---:|---:|
| Random initial | 0 |  |  |
| [0] Greedy min-degree initial | -4,793,652 | -4,793,652 | 0.4 |
| [1] Hill Climbing | -4,901,286 | -4,901,286 | 150.1 |
| [2] Simulated Annealing | -4,966,078 | -4,966,078 | 150.2 |
| [3] GRASP | -4,824,645 | -4,966,078 | 150.1 |
| [4] VNS | -5,021,555 | -5,021,555 | 150.2 |
| [5] Combination HC+SA+GRASP+VNS | -5,021,555 | -5,021,555 | 0 |
| [6] Evolutionary Algorithm | -5,059,986 | -5,059,986 | 154.1 |
| [7] Neuro-evolution | -4,793,652 | -5,059,986 | 201.1 |
| [9] Iterated Targeted Local Search | -5,197,288 | -5,197,288 | 1800.0 |

**FINAL: -5,197,288**
