# Detyra 2: Kërkimi i informuar, SAT, CSP dhe metaheuristikat

| # | Problemi | Implementimi | Dokumentimi |
| --- | --- | --- | --- |
| 1 | Blocked N-Queens | A* me tri heuristika (h1, h2, h3), h2 e propozuar si admissible; lexon instancat në formatin e ASP-competition | [N-Queens/README.md](N-Queens/README.md) |
| 2 | Ulja e mysafirëve (SAT) | Formula CNF (K1–K5) me sequential counter, zgjidhur me Glucose3 (`python-sat`) | [guests/README.md](guests/README.md) |
| 3 | Killer Sudoku (CSP) | Backtracking, forward checking, propagim i kafazeve, rregulli i 45-ës, MRV/LCV; krahasim me OR-Tools CP-SAT | [sudokuKiller/README.md](sudokuKiller/README.md) |
| 4 | Torso Decompositions (SpOC-3) | HC, SA, GRASP, VNS, algoritëm evolutiv dhe neuro-evolution mbi të dhënat zyrtare të ESA | [torse/README.md](torse/README.md), [rezultatet](torse/results/RESULTS.md) |

Secili problem e ka kodin dhe shpjegimin në folderin e vet. Komandat në dokumentim ekzekutohen nga brenda folderit përkatës.

## Ekzekutimi i shpejtë

```bash
cd N-Queens     && python blocked_queens_astar.py --compare
cd guests       && pip install -r requirements.txt && python guests_sat.py
cd sudokuKiller && python killer_sudoku_csp.py puzzle.json && python test_killer_sudoku.py
cd torse        && python run_torso.py easy && python verify.py results/easy_submission.json easy.gr
```
